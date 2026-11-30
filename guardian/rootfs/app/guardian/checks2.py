"""Checagens da 0.6.0: reparos agrupados, origem de templates, custom não configurada, arquivos públicos,
estatísticas, versão incompatível, Assist/painéis. Cada função recebe o Analyzer (az)."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from typing import Any

from . import actions as A

# --- 1. Reparos agrupados por causa ----------------------------------------------------
# translation_key -> (título, o que fazer, tela do HA)
REPAIR_KINDS: dict[str, tuple[str, str, str | None]] = {
    "unused_blueprints": ("Blueprints sem uso", "Apague os blueprints que nenhuma automação/script usa.", "/config/blueprint/dashboard"),
    "automation_unknown_entity_references": ("Automações citam entidades inexistentes",
                                             "Abra cada automação e troque as entidades citadas.", "/config/automation/dashboard"),
    "script_unknown_entity_references": ("Scripts citam entidades inexistentes",
                                         "Abra cada script e troque as entidades citadas.", "/config/script/dashboard"),
    "lovelace_unknown_entity_references": ("Painéis citam entidades inexistentes",
                                           "Edite o painel e troque ou remova os cards dessas entidades.", "/config/lovelace/dashboards"),
    "repository_removed": ("Repositórios removidos do catálogo do HACS",
                           "O autor tirou o repositório do HACS: procure um substituto e remova-o.", "/hacs/dashboard"),
    "removed": ("Repositórios removidos do catálogo do HACS",
                "O autor tirou o repositório do HACS: procure um substituto e remova-o.", "/hacs/dashboard"),
    "public_files": ("Arquivos públicos em /local", "Mova para fora da pasta www o que não precisa ser público.", None),
    "deprecated_yaml": ("Configuração YAML obsoleta", "Migre a integração para a interface e remova o bloco do YAML.",
                        "/config/integrations/dashboard"),
}


def _humanize(key: str) -> str:
    return (key or "?").replace("_", " ").strip().capitalize()


def repairs_grouped(az) -> None:
    active = [i for i in az.s.get("repairs") or [] if not i.get("dismissed_version") and not i.get("ignored")]
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for issue in active:
        key = issue.get("translation_key") or issue.get("issue_id") or "?"
        groups[(issue.get("domain") or "?", key)].append(issue)
    sev_rank = {"critical": 0, "warning": 1, "suggestion": 2, "info": 3}
    for (domain, key), issues in sorted(groups.items()):
        sev = min(({"critical": "critical", "error": "critical", "warning": "warning"}.get(i.get("severity"), "warning")
                   for i in issues), key=lambda s: sev_rank[s])
        title, fix, page = REPAIR_KINDS.get(key, (None, None, None))
        title = title or _humanize(key)
        items, links, item_links = [], [], {}
        for i in issues:
            ph = i.get("translation_placeholders") or {}
            main = ph.get("automation") or ph.get("script") or ph.get("name") or ph.get("blueprint") or ph.get("repository") \
                or ph.get("integration") or ph.get("entity_id") or i.get("issue_id")
            rest = ", ".join(f"{k}: {v}" for k, v in ph.items() if k not in ("edit", "automation", "script", "name") and v != main)
            text = f"{main}" + (f" — {rest}" if rest else "")
            items.append(text)
            if ph.get("edit"):
                item_links[text] = ph["edit"]
            elif i.get("learn_more_url"):
                item_links[text] = i["learn_more_url"]
        if page:
            links.append({"label": "Resolver no HA", "href": page})
        links.append({"label": "Abrir Reparos", "href": "/config/repairs"})
        acts = [A.ignore_repair(i.get("domain"), i.get("issue_id"), str(i.get("issue_id")))
                for i in issues if i.get("issue_id")][:20]
        az.add(sev, "Reparos", f"[{domain}] {title} ({len(issues)})", items=items, item_links=item_links,
               actions=acts, links=links,
               suggestion=fix or "Abra Configurações > Reparos: cada item explica o problema e como resolver.")


# --- 2. Origem dos erros de template ---------------------------------------------------
TEMPLATE_IN_MSG = re.compile(r"(?:rendering|template)\s+(?:template\s+)?['\"](?P<t>.+?)['\"](?:\s|$|:|,)", re.I | re.S)


def _norm(t: str) -> str:
    return re.sub(r"\s+", "", t or "")


def template_origins(az) -> dict[str, str]:
    """Para cada grupo de log de template, procura o texto do template nos YAML e nos painéis."""
    groups = az.log_analysis()["groups"]
    yaml_files = ((az.s.get("files") or {}).get("yaml") or {}).get("files") or []
    dashboards = az.s.get("dashboards") or []
    found: dict[str, str] = {}
    for g in groups:
        if g.get("pattern") != "template_error":
            continue
        text = g["example"] + "\n" + "\n".join(g.get("traceback") or [])
        m = TEMPLATE_IN_MSG.search(text)
        if not m:
            continue
        needle = _norm(m.group("t"))
        if len(needle) < 6:
            continue
        origin = None
        for f in yaml_files:
            for n, ln in enumerate((f.get("content") or "").splitlines(), 1):
                if needle[:60] in _norm(ln) or (len(needle) > 60 and needle[:40] in _norm(ln)):
                    origin = f"{f['path']}, linha {n}"
                    break
            if origin:
                break
        if not origin:
            for d in dashboards:
                if needle[:60] in _norm(json.dumps(d.get("config") or {}, ensure_ascii=False)).replace("\\n", ""):
                    origin = f"painel '{d.get('title') or d.get('url_path') or 'Visão geral'}'"
                    g.setdefault("links", []).insert(0, {"label": "Abrir painel", "href": "/" + (d.get("url_path") or "lovelace")})
                    break
        if origin:
            g["origin"] = origin
            g["explanation"] = (g.get("explanation") or "") + f" Origem: {origin}."
            found[g["signature"]] = origin
    return found


# --- 3. Integração personalizada instalada e não configurada -----------------------------
def custom_not_configured(az) -> None:
    files = az.s.get("files") or {}
    custom = files.get("custom_components") or []
    if not custom:
        return
    loaded = set((az.s.get("config") or {}).get("components") or [])
    loaded_domains = {c.split(".")[-1] for c in loaded} | {c.split(".")[0] for c in loaded}
    entry_domains = {e.get("domain") for e in az.entries.values()}
    yaml_domains = {d.get("domain") for d in ((files.get("yaml") or {}).get("domains") or [])}
    hacs_by_domain = {h.get("domain"): h for h in az.s.get("hacs") or [] if h.get("installed") and h.get("domain")}
    idle = [d for d in custom if d not in loaded_domains and d not in entry_domains and d not in yaml_domains and d != "hacs"]
    if not idle:
        return
    acts = [A.hacs_remove(str(hacs_by_domain[d]["id"]), hacs_by_domain[d].get("name") or d) for d in idle if d in hacs_by_domain]
    details = {d: {"what": "A pasta existe em custom_components, mas a integração não tem configuração nem está carregada.",
                   "fix": (f"Se não vai usar, remova pelo HACS ({hacs_by_domain[d].get('name')}) e reinicie o HA."
                           if d in hacs_by_domain else
                           f"Se não vai usar, apague a pasta /config/custom_components/{d} e reinicie o HA. Se vai usar, "
                           "adicione em Configurações > Dispositivos e serviços.")} for d in idle}
    az.add("suggestion", "Itens sem uso", f"{len(idle)} integração(ões) personalizada(s) instalada(s) e não configurada(s)",
           items=idle, item_details=details, actions=acts,
           links=[{"label": "Abrir HACS", "href": "/hacs/dashboard"}],
           suggestion="Integrações personalizadas sem uso deixam o boot mais lento e podem quebrar em atualizações.")


# --- 4. Arquivos públicos em /local ---------------------------------------------------
SENSITIVE_NAME = re.compile(r"(audit|auditoria|relat|report|invent|backup|secret|senha|password|token|config|guardian|"
                            r"snapshot|dump|export|planilha|\.db$|\.sqlite|\.ya?ml$|\.env$|\.log$|\.csv$)", re.I)
DATA_EXT = (".json", ".yaml", ".yml", ".csv", ".txt", ".log", ".db", ".sqlite", ".md", ".env", ".xml", ".zip", ".tar", ".gz")


def public_files(az) -> None:
    www = (az.s.get("files") or {}).get("www") or []
    risky = []
    for f in www:
        p, size = f["path"], f.get("size") or 0
        low = p.lower()
        if low.endswith(DATA_EXT) and (SENSITIVE_NAME.search(low) or (low.endswith(".json") and size > 50 * 1024)):
            risky.append((p, size))
    if not risky:
        return
    items = [f"/local/{p} ({size / 1024:.0f} KB)" for p, size in sorted(risky)]
    details = {i: {"what": "Tudo que está em config/www fica acessível em http://seu-ha/local/... sem login. "
                           "Este arquivo parece conter dados da casa (inventário, relatório, configuração ou backup).",
                   "fix": f"Mova o arquivo para fora de www (por exemplo para /share) ou apague-o: www/{p}."}
               for i, (p, _) in zip(items, sorted(risky))}
    az.add("warning", "Segurança", f"{len(risky)} arquivo(s) público(s) em /local com dados da casa",
           items=items, item_details=details,
           suggestion="Qualquer pessoa que alcance o HA (ou o endereço externo) baixa esses arquivos sem senha.")


# --- 5. Estatísticas órfãs e sensores sem state_class ----------------------------------
STAT_ISSUES = {
    "entity_no_longer_recorded": ("A entidade não é mais gravada (excluída do recorder).", True),
    "entity_not_recorded": ("A entidade está excluída do recorder, então não gera estatísticas.", False),
    "no_state": ("A entidade não existe mais, mas o histórico de longo prazo dela ficou no banco.", True),
    "state_class_removed": ("O sensor perdeu o state_class: as estatísticas de longo prazo pararam.", True),
    "units_changed": ("A unidade do sensor mudou e não bate com as estatísticas antigas.", False),
    "mean_type_changed": ("O tipo de média do sensor mudou.", False),
}


def statistics(az) -> None:
    issues = az.s.get("statistics_issues") or {}
    if not isinstance(issues, dict) or not issues:
        return
    orphan_ids, items, details, others = [], [], {}, []
    for sid, lst in sorted(issues.items()):
        for it in lst or []:
            kind = it.get("type")
            what, clearable = STAT_ISSUES.get(kind, (f"Problema nas estatísticas ({kind}).", False))
            label = f"{sid} ({kind})"
            if clearable:
                orphan_ids.append(sid)
                items.append(label)
                details[label] = {"what": what,
                                  "fix": "Se o sensor foi removido ou não precisa de histórico longo, limpe as estatísticas. "
                                         "Se deveria ter, adicione state_class (measurement/total/total_increasing) ao sensor."}
            else:
                others.append(label)
                details[label] = {"what": what, "fix": "Corrija em Ferramentas do desenvolvedor > Estatísticas (botão 'Corrigir')."}
    acts = []
    if orphan_ids:
        acts.append(A.Action(f"Limpar estatísticas de {len(set(orphan_ids))} entidade(s)", "ws",
                             {"type": "recorder/clear_statistics", "statistic_ids": sorted(set(orphan_ids))},
                             "Ferramentas do desenvolvedor > Estatísticas > Corrigir problema > Apagar",
                             destructive=True,
                             confirm="Apagar o histórico de longo prazo dessas entidades? Não dá para desfazer."))
    az.add("suggestion", "Banco de dados", f"{len(items) + len(others)} problema(s) nas estatísticas de longo prazo",
           items=items + others, item_details=details, actions=acts,
           links=[{"label": "Abrir Ferramentas > Estatísticas", "href": "/developer-tools/statistics"}],
           suggestion="Estatísticas órfãs ocupam espaço e poluem os gráficos de energia e histórico.")


# --- 6. O que fazer em cada integração com falha (inclui versão incompatível) -------------
ENTRY_REASONS = [
    (re.compile(r"version|incompat|unsupported|firmware|api level", re.I),
     "Versão incompatível entre a integração e o dispositivo/serviço.",
     "Atualize o lado mais antigo: o app/serviço no dispositivo (ex.: System Bridge no PC, firmware) ou a integração "
     "(atualização do HA/HACS). Depois recarregue."),
    (re.compile(r"auth|credential|password|token|401|403|login", re.I),
     "Credenciais recusadas.", "Use 'Reconfigurar'/'Reautenticar' na integração e informe a senha ou token novos."),
    (re.compile(r"timeout|timed out|connect|unreachable|refused|no route|host", re.I),
     "O HA não alcança o dispositivo ou serviço.",
     "Confira se está ligado e na rede e se o IP não mudou (reserve IP fixo no roteador). Depois recarregue."),
]


def entry_advice(entry: dict, log_text: str = "") -> dict[str, str]:
    text = f"{entry.get('reason') or ''} {log_text}"
    for rx, what, fix in ENTRY_REASONS:
        if rx.search(text):
            return {"what": what, "fix": fix}
    if entry.get("state") == "setup_retry":
        return {"what": "A integração não ficou pronta e o HA está tentando de novo.",
                "fix": "Verifique se o dispositivo/serviço está ligado e acessível; veja o erro na página da integração."}
    return {"what": "A integração não carregou.", "fix": "Abra a integração para ver o erro; recarregue ou reconfigure."}


# --- 7. Assist e painéis --------------------------------------------------------------
BUILTIN_AGENTS = {"homeassistant", "conversation.home_assistant", None, ""}


def assist_pipelines(az) -> None:
    data = az.s.get("assist_pipelines") or {}
    pipes = data.get("pipelines") if isinstance(data, dict) else data
    bad = []
    for p in pipes or []:
        eng = p.get("conversation_engine")
        if eng in BUILTIN_AGENTS:
            continue
        if eng not in az.states and eng not in az.entity_reg and eng not in {e["entry_id"] for e in az.entries.values()}:
            bad.append(f"{p.get('name')} → {eng}")
    if bad:
        az.add("warning", "Assist", f"{len(bad)} assistente(s) de voz com agente de conversa inexistente",
               items=bad, links=[{"label": "Abrir Assistentes de voz", "href": "/config/voice-assistants/assistants"}],
               suggestion="Abra o assistente e escolha um agente de conversa que exista (ex.: Home Assistant).")


def _walk_cards(obj: Any, path: str = ""):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk_cards(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk_cards(v)


ENTITY_RX = re.compile(r"^[a-z_]+\.[a-z0-9_]+$")


def dashboards(az) -> None:
    services = az.s.get("services")
    known_actions = {f"{d}.{s}" for d, svcs in (services or {}).items() for s in (svcs or {})} if isinstance(services, dict) else None
    known_entities = set(az.states) | set(az.entity_reg)
    missing_ent: dict[str, set[str]] = defaultdict(set)
    missing_act: dict[str, set[str]] = defaultdict(set)
    links: dict[str, str] = {}
    for d in az.s.get("dashboards") or []:
        cfg = d.get("config")
        if not isinstance(cfg, dict):
            continue
        name = d.get("title") or d.get("url_path") or "Visão geral"
        links[name] = "/" + (d.get("url_path") or "lovelace")
        for node in _walk_cards(cfg):
            for key in ("entity", "entity_id"):
                v = node.get(key)
                for e in (v if isinstance(v, list) else [v]):
                    if isinstance(e, str) and ENTITY_RX.match(e) and e not in known_entities and "{" not in e:
                        missing_ent[name].add(e)
            for e in node.get("entities") or [] if isinstance(node.get("entities"), list) else []:
                eid = e if isinstance(e, str) else (e.get("entity") if isinstance(e, dict) else None)
                if isinstance(eid, str) and ENTITY_RX.match(eid) and eid not in known_entities:
                    missing_ent[name].add(eid)
            act = node.get("perform_action") or node.get("service")
            if known_actions is not None and isinstance(act, str) and "." in act and "{" not in act \
                    and node.get("action") in (None, "perform-action", "call-service") and act not in known_actions:
                missing_act[name].add(act)
    if missing_ent:
        items = [f"{n}: {', '.join(sorted(v)[:15])}{' …' if len(v) > 15 else ''}" for n, v in sorted(missing_ent.items())]
        az.add("warning", "Painéis", f"{sum(len(v) for v in missing_ent.values())} entidade(s) inexistente(s) em painéis",
               items=items, item_links={i: links[n] for i, n in zip(items, sorted(missing_ent))},
               suggestion="Edite o painel e troque ou remova os cards dessas entidades (aparecem como 'Entidade não encontrada').")
    if missing_act:
        items = [f"{n}: {', '.join(sorted(v))}" for n, v in sorted(missing_act.items())]
        az.add("warning", "Painéis", f"{sum(len(v) for v in missing_act.values())} ação(ões) inexistente(s) em botões de painéis",
               items=items, item_links={i: links[n] for i, n in zip(items, sorted(missing_act))},
               suggestion="O botão não faz nada ao ser tocado. Troque a ação por uma existente ou remova o botão.")


# --- 8. Comparação com a varredura anterior -------------------------------------------
def finding_key(f: dict) -> str:
    return f"{f.get('category')}|{re.sub(r'[0-9]+', '#', f.get('title') or '')}"


def compare(previous: dict | None, current: dict) -> dict | None:
    """Compara pelas chaves em pt-BR (independem do idioma do relatório). Marca f["new"] nos achados novos."""
    cur = {finding_key(f): [f["category"], f["title"]] for f in current["findings"]}
    current["_keys"] = cur
    prev = (previous or {}).get("_keys")
    if not prev:
        return None
    for f in current["findings"]:
        f["new"] = finding_key(f) not in prev
    return {"previous_at": previous.get("generated_at"), "previous_score": previous.get("score"),
            "new": [v for k, v in cur.items() if k not in prev],
            "resolved": [v for k, v in prev.items() if k not in cur]}
