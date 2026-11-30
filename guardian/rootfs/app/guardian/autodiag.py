"""Diagnóstico de automações indisponíveis: qual é o erro, onde está no YAML e o que fazer.

Uma automação aparece como "unavailable" por dois motivos bem diferentes:
- órfã: a entidade ficou no registro, mas a automação não existe mais na configuração
  (estado restaurado, atributo `restored`). Não há erro para corrigir: basta remover a entidade.
- erro de configuração: o HA não conseguiu validar a automação. O erro exato vem dos reparos
  (validation_failed_*), do system_log ou do log do Core.
"""
from __future__ import annotations

import re
from typing import Any

ALIAS_ERR = re.compile(
    r"Automation (?:with alias|with id)? ?'(?P<alias>[^']+)'.*?(?:could not be validated|failed to setup[^:]*|"
    r"has been disabled|failed)[^:]*:\s*(?P<err>.+)", re.I | re.S)
BLUEPRINT_ERR = re.compile(r"Blueprint '(?P<bp>[^']+)' generated invalid automation[^:]*:\s*(?P<err>.+)", re.I | re.S)
INVALID_AT = re.compile(r"Invalid config for '?automation'? at (?P<file>[^,]+), line (?P<line>\d+):\s*(?P<err>.+)", re.I | re.S)

# (regex no texto do erro, explicação, o que fazer)
FIXES: list[tuple[re.Pattern, str, str]] = [
    (re.compile(r"Unknown device|device .* (?:not found|does not exist)|invalid device", re.I),
     "Usa um dispositivo que não existe mais (removido ou re-pareado, o id mudou).",
     "Abra a automação e troque o gatilho/condição/ação de dispositivo pelo novo dispositivo, ou use um gatilho de estado "
     "com o entity_id (sobrevive à troca de dispositivo)."),
    (re.compile(r"Integration '(?P<x>[^']+)' not found|Invalid (?:trigger|platform) '?(?P<y>[a-z_]+)'?|No module named", re.I),
     "Usa uma integração ou plataforma que não está instalada/carregada.",
     "Reinstale/configure a integração citada ou remova o gatilho que depende dela."),
    (re.compile(r"(?:Action|Service) (?P<x>\S+) (?:not found|does not exist)|Unable to find service", re.I),
     "Chama uma ação (serviço) que não existe.",
     "Troque a ação por uma existente (Ferramentas do desenvolvedor > Ações lista todas) ou reinstale a integração dela."),
    (re.compile(r"is neither a valid entity ID|Entity ID .* is an invalid|not a valid value for dictionary value @ data\['entity_id'\]", re.I),
     "Tem um entity_id escrito errado.",
     "Corrija o entity_id (formato dominio.nome, minúsculas, sem espaços)."),
    (re.compile(r"extra keys not allowed", re.I),
     "Tem uma chave que não existe nesse lugar (erro de digitação ou indentação, ou opção removida do HA).",
     "Veja a chave citada no erro: corrija o nome ou a indentação, ou apague-a."),
    (re.compile(r"required key not provided", re.I),
     "Falta uma chave obrigatória.",
     "Adicione a chave citada no erro (por exemplo trigger/platform, action/service ou entity_id)."),
    (re.compile(r"(?:invalid template|TemplateSyntaxError|template value should be a string|unexpected '\}')", re.I),
     "Tem um template (Jinja) com erro de sintaxe.",
     "Teste o template em Ferramentas do desenvolvedor > Modelo e corrija chaves {{ }} e aspas."),
    (re.compile(r"Failed to load blueprint|blueprint .* (?:not found|missing)|No such file or directory.*blueprints", re.I),
     "Usa um blueprint que não está mais na pasta blueprints.",
     "Reimporte o blueprint (Configurações > Automações > Blueprints) ou converta a automação para uma comum."),
    (re.compile(r"Missing input|input .* (?:missing|required)", re.I),
     "O blueprint ganhou entradas novas e a automação não as preenche.",
     "Abra a automação e preencha as entradas que faltam do blueprint."),
    (re.compile(r"expected (?:str|int|float|a dictionary|list|time|positive)|invalid time|not a valid value|value must be", re.I),
     "Um valor está no formato errado (texto, número, hora ou lista).",
     "Corrija o valor apontado no erro para o formato esperado."),
]


def explain(error: str) -> tuple[str, str]:
    for rx, what, fix in FIXES:
        if rx.search(error or ""):
            return what, fix
    return ("O Home Assistant recusou a configuração desta automação.",
            "Leia o erro acima: ele aponta a chave e a posição (por exemplo, triggers[0]). Corrija no arquivo indicado "
            "ou no editor e recarregue as automações.")


def _yaml_index(yaml_info: dict[str, Any]) -> list[dict[str, Any]]:
    """Localiza cada automação nos arquivos YAML lidos: [{"path", "line", "id", "alias", "snippet"}]."""
    found = []
    for f in (yaml_info or {}).get("files") or []:
        lines = (f.get("content") or "").splitlines()
        starts = [i for i, ln in enumerate(lines) if re.match(r"\s*-\s+(id|alias)\s*:", ln)]
        for n, start in enumerate(starts):
            indent = len(lines[start]) - len(lines[start].lstrip())
            end = start + 1
            while end < len(lines) and end - start < 400:
                ln = lines[end]
                if ln.strip() and (len(ln) - len(ln.lstrip())) <= indent and ln.lstrip().startswith("- ") \
                        and (len(ln) - len(ln.lstrip())) == indent:
                    break
                if ln.strip() and (len(ln) - len(ln.lstrip())) < indent:
                    break
                end += 1
            block = lines[start:end]
            text = "\n".join(block)
            aid = re.search(r"^\s*-?\s*id\s*:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", text, re.M)
            alias = re.search(r"^\s*-?\s*alias\s*:\s*['\"]?(.+?)['\"]?\s*$", text, re.M)
            if not alias and not aid:
                continue
            found.append({"path": f["path"], "line": start + 1, "id": aid.group(1).strip() if aid else None,
                          "alias": alias.group(1).strip() if alias else None,
                          "is_automation": bool(re.search(r"^\s*(triggers?|platform)\s*:", text, re.M)),
                          "snippet": "\n".join(block[:40]) + ("\n…" if len(block) > 40 else "")})
    return found


def duplicate_ids(yaml_info: dict[str, Any]) -> list[dict[str, Any]]:
    """Automações com o mesmo id: o HA carrega a primeira e ignora as outras."""
    by_id: dict[str, list[dict]] = {}
    for x in _yaml_index(yaml_info):
        if x["id"] and x["is_automation"]:
            by_id.setdefault(x["id"], []).append(x)
    return [{"id": k, "places": v} for k, v in by_id.items() if len(v) > 1]


def anchor_repeats(yaml_info: dict[str, Any]) -> list[dict[str, Any]]:
    """Itens repetidos por âncora YAML: '- &id001' define e cada '- *id001' cria uma cópia idêntica.

    Acontece quando o arquivo é salvo por uma ferramenta que reaproveita o mesmo objeto. O HA carrega as
    cópias com o mesmo id e ignora as repetidas ("does not generate unique IDs").
    """
    out = []
    for f in (yaml_info or {}).get("files") or []:
        lines = (f.get("content") or "").splitlines()
        refs: dict[str, list[int]] = {}
        for i, ln in enumerate(lines):
            m = re.match(r"^\s*-\s+\*([\w-]+)\s*$", ln)
            if m:
                refs.setdefault(m.group(1), []).append(i + 1)
        for name, ref_lines in refs.items():
            def_line = next((i for i, ln in enumerate(lines) if re.search(r"&" + re.escape(name) + r"\b", ln)), None)
            alias = aid = None
            if def_line is not None:
                block = "\n".join(lines[def_line:def_line + 15])
                m = re.search(r"^\s*-?\s*(?:&\S+\s+)?alias\s*:\s*['\"]?(.+?)['\"]?\s*$", block, re.M)
                alias = m.group(1) if m else None
                m = re.search(r"^\s*-?\s*(?:&\S+\s+)?id\s*:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", block, re.M)
                aid = m.group(1) if m else None
            out.append({"path": f["path"], "anchor": name, "def_line": def_line + 1 if def_line is not None else None,
                        "ref_lines": ref_lines, "alias": alias, "id": aid,
                        "snippet": "\n".join(lines[def_line:def_line + 12]) if def_line is not None else None})
    return out


def _errors_from_logs(log_entries: list[Any]) -> tuple[dict[str, str], dict[tuple[str, int], str]]:
    by_alias: dict[str, str] = {}
    by_place: dict[tuple[str, int], str] = {}
    for e in log_entries:
        text = e.message + ("\n" + "\n".join(e.traceback) if e.traceback else "")
        m = ALIAS_ERR.search(text)
        if m:
            by_alias.setdefault(m.group("alias").strip().lower(), m.group("err").strip()[:600])
            continue
        m = INVALID_AT.search(text)
        if m:
            by_place.setdefault((m.group("file").strip().split("/")[-1], int(m.group("line"))), m.group("err").strip()[:600])
    return by_alias, by_place


def diagnose(states: dict[str, dict], entity_reg: dict[str, dict], repairs: list[dict], yaml_info: dict[str, Any],
             log_entries: list[Any], automation_configs: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Retorna {"orphans": [...], "broken": [...]} com detalhes por automação indisponível."""
    index = _yaml_index(yaml_info)
    by_alias, by_place = _errors_from_logs(log_entries)
    by_repair: dict[str, str] = {}
    for issue in repairs or []:
        ph = issue.get("translation_placeholders") or {}
        if issue.get("domain") == "automation" and ph.get("entity_id"):
            by_repair[ph["entity_id"]] = ph.get("error") or issue.get("translation_key") or ""

    orphans, broken = [], []
    for eid, st in sorted(states.items()):
        if not eid.startswith("automation.") or st.get("state") != "unavailable":
            continue
        attrs = st.get("attributes") or {}
        name = attrs.get("friendly_name") or eid
        reg = entity_reg.get(eid) or {}
        aid = attrs.get("id") or reg.get("unique_id")
        # Com id, só o id identifica (outra automação pode ter o mesmo alias); sem id, procura pelo alias
        loc = next((x for x in index if x["id"] == str(aid)), None) if aid else \
            next((x for x in index if x["alias"] and x["alias"].lower() == str(name).lower()), None)
        info: dict[str, Any] = {"entity_id": eid, "name": name, "id": aid,
                                "file": loc["path"] if loc else None, "line": loc["line"] if loc else None,
                                "snippet": loc["snippet"] if loc else None,
                                "editable": bool(loc and aid and loc["path"].endswith("automations.yaml")
                                                 and loc["id"] == str(aid))}
        error = by_repair.get(eid) or by_alias.get(str(name).lower()) \
            or (by_place.get((loc["path"].split("/")[-1], loc["line"])) if loc else None)
        if attrs.get("restored") and not loc and not error:
            info["what"] = ("A automação não existe mais na configuração (foi apagada, renomeada ou o arquivo dela "
                            "deixou de ser carregado), mas a entidade ficou no registro.")
            info["fix"] = "Se não sente falta dela, remova a entidade. Se deveria existir, confira o arquivo/pacote que a definia."
            orphans.append(info)
            continue
        info["error"] = error
        if error:
            info["what"], info["fix"] = explain(error)
        else:
            info["what"] = "O HA marcou a automação como indisponível, mas o erro não está nos logs recentes."
            info["fix"] = ("Reinicie o HA ou recarregue as automações (Ferramentas do desenvolvedor > YAML > Automações) "
                           "e rode o Guardian de novo: o erro aparece no log logo após a recarga.")
        if not info["editable"]:
            info["fix"] += (f" Esta automação não é editável pela interface: edite em {info['file']}, linha {info['line']}."
                            if info["file"] else " Ela não foi encontrada nos arquivos YAML lidos.")
        broken.append(info)
    return {"orphans": orphans, "broken": broken}
