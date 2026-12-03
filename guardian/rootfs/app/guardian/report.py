"""Gera a documentação da instalação em Markdown e HTML a partir do resultado da análise.

O documento é montado uma única vez como uma lista de seções/blocos e depois
renderizado nos dois formatos, para que Markdown e HTML tenham o mesmo conteúdo.
"""
from __future__ import annotations

import html
from pathlib import Path
import json
from datetime import datetime
from typing import Any

from .analyzer import SEVERITIES, SEVERITY_LABEL as _SEV
from .i18n import tr


class _SevLabels(dict):
    def __getitem__(self, k):
        return tr(_SEV[k])

    def get(self, k, default=None):
        return tr(_SEV[k]) if k in _SEV else default


SEVERITY_LABEL = _SevLabels(_SEV)

Block = tuple  # ("p", txt) | ("kv", dict) | ("table", headers, rows) | ("list", items)
               # ("code", lang, text, title) | ("findings", list) | ("h3", txt) | ("details", summary, [blocks])


def _fmt_dt(value: Any) -> str:
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return str(value)


def _yn(value: Any) -> str:
    return "Sim" if value else "Não"


def _s(value: Any) -> str:
    return "—" if value in (None, "") else str(value)


def _size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def build_document(result: dict[str, Any], options: dict[str, Any] | None = None) -> dict[str, Any]:
    options = options or {}
    inv = result["inventory"]
    findings = result["findings"]
    sections: list[tuple[str, str, list[Block]]] = []  # (id, título, blocos)

    # 1. Resumo executivo
    counts = result["counts"]
    summary: list[Block] = [
        ("p", f"Documento gerado automaticamente pelo Home Assistant Guardian em {_fmt_dt(result['generated_at'])}. "
              "Ele descreve a instalação como ela está agora e lista problemas encontrados e recomendações."),
        ("kv", {"Nota de saúde": f"{result['score']}/100",
                **{SEVERITY_LABEL[s]: counts.get(s, 0) for s in SEVERITIES}}),
        ("table", ["Item", "Quantidade"], [[k.capitalize(), v] for k, v in inv["totals"].items()]),
    ]
    top = [f for f in findings if f["severity"] in ("critical", "warning")][:8]
    if top:
        summary.append(("h3", "Pontos de atenção prioritários"))
        summary.append(("list", [f"**{SEVERITY_LABEL[f['severity']]}** · {f['category']}: {f['title']}" for f in top]))
    ch = result.get("changes")
    if ch:
        score_txt = f"{ch.get('previous_score')} → {result['score']}"
        summary.append(("h3", tr("Desde a última varredura ({}, nota {})".format(_fmt_dt(ch.get("previous_at")), score_txt))))
        if ch["new"] or ch["resolved"]:
            summary.append(("list", [f"🆕 {tr('Novo')}: {c} · {t}" for c, t in ch["new"]]
                            + [f"✅ {tr('Resolvido')}: {c} · {t}" for c, t in ch["resolved"]]))
        else:
            summary.append(("p", tr("Nada mudou nos achados.")))
    sections.append(("resumo", "Resumo executivo", summary))

    # 2. Sistema
    sys_blocks: list[Block] = [("kv", inv["system"])]
    if inv.get("people"):
        sys_blocks += [("h3", "Pessoas"), ("list", inv["people"])]
    if inv.get("file_sizes"):
        sys_blocks += [("h3", "Arquivos principais"),
                       ("table", ["Arquivo", "Tamanho"], [[k, _size(v)] for k, v in sorted(inv["file_sizes"].items())])]
    sections.append(("sistema", "Sistema", sys_blocks))

    # 3. Problemas e recomendações
    if findings:
        sections.append(("diagnostico", "Diagnóstico: problemas e recomendações", [("findings", findings)]))
    else:
        sections.append(("diagnostico", "Diagnóstico: problemas e recomendações",
                         [("p", "Nenhum problema encontrado. 🎉")]))

    # 4. Integrações
    rows = [[i["name"], i["title"], i["state"] + (" (desativada)" if i["disabled"] else ""), i["devices"], i["entities"],
             _s(i["iot_class"]), "Sim" if i["custom"] else ""] for i in inv["integrations"]]
    int_blocks: list[Block] = [("table", ["Integração", "Instância", "Estado", "Disp.", "Ent.", "Comunicação", "Custom"], rows)]
    if inv.get("custom_components"):
        int_blocks += [("h3", "Pasta custom_components"), ("list", inv["custom_components"])]
    sections.append(("integracoes", f"Integrações ({len(rows)})", int_blocks))

    # 5. Áreas
    if inv["areas"]:
        sections.append(("areas", f"Áreas ({len(inv['areas'])})", [
            ("table", ["Área", "Andar", "Dispositivos", "Entidades"],
             [[a["name"], _s(a["floor"]), a["devices"], a["entities"]] for a in inv["areas"]])]))

    # 6. Dispositivos
    sections.append(("dispositivos", f"Dispositivos ({len(inv['devices'])})", [
        ("table", ["Dispositivo", "Fabricante", "Modelo", "Área", "Integração", "Firmware", "Ent."],
         [[d["name"] + (" (desativado)" if d["disabled"] else ""), _s(d["manufacturer"]), _s(d["model"]),
           _s(d["area"]), _s(d["integration"]), _s(d["sw_version"]), d["entities"]] for d in inv["devices"]])]))

    # 7. Entidades
    ent_blocks: list[Block] = [("h3", "Por domínio"),
                               ("table", ["Domínio", "Entidades"], [[k, v] for k, v in inv["domains"].items()])]
    if options.get("include_entity_list", True):
        ent_blocks += [("h3", "Lista completa"),
                       ("table", ["Entidade", "Nome", "Estado", "Área", "Plataforma"],
                        [[e["entity_id"], _s(e["name"]), f"{_s(e['state'])}{' ' + e['unit'] if e['unit'] else ''}",
                          _s(e["area"]), _s(e["platform"])] for e in inv["entities"]])]
    sections.append(("entidades", f"Entidades ({len(inv['entities'])})", ent_blocks))

    # 8. Automações
    auto_blocks: list[Block] = [("table", ["Automação", "Estado", "Modo", "Último disparo"],
                                 [[_s(a["name"]), _s(a["state"]), _s(a["mode"]), _fmt_dt(a["last_triggered"])]
                                  for a in inv["automations"]])]
    if options.get("include_automation_details", True):
        for a in inv["automations"]:
            inner: list[Block] = []
            if a["description"]:
                inner.append(("p", a["description"]))
            inner.append(("kv", {"Entidade": a["entity_id"], "Estado": a["state"], "Modo": _s(a["mode"]),
                                 "Último disparo": _fmt_dt(a["last_triggered"])}))
            for label, key in (("Gatilhos", "triggers"), ("Condições", "conditions"), ("Ações", "actions")):
                if a[key]:
                    inner.append(("p", f"**{tr(label)}:**"))
                    inner.append(("list", a[key]))
            auto_blocks.append(("details", _s(a["name"]), inner))
    sections.append(("automacoes", f"Automações ({len(inv['automations'])})", auto_blocks))

    # 9. Scripts e cenas
    if inv["scripts"]:
        sections.append(("scripts", f"Scripts ({len(inv['scripts'])})", [
            ("table", ["Script", "Descrição", "Último uso"],
             [[_s(s["name"]), _s(s["description"]), _fmt_dt(s["last_triggered"])] for s in inv["scripts"]])]))
    if inv["scenes"]:
        sections.append(("cenas", f"Cenas ({len(inv['scenes'])})", [
            ("table", ["Cena", "Entidade", "Entidades na cena"],
             [[_s(s["name"]), s["entity_id"], s["entities"]] for s in inv["scenes"]])]))

    # 10. Add-ons
    if inv["addons"]:
        sections.append(("addons", f"Add-ons ({len(inv['addons'])})", [
            ("table", ["Add-on", "Versão", "Atualização", "Estado", "Início automático", "Atualização automática"],
             [[a["name"], _s(a["version"]), a["version_latest"] if a["update_available"] else "—", _s(a["state"]),
               _s(a["boot"]), _yn(a["auto_update"])] for a in inv["addons"]])]))

    # Painéis e HACS
    if inv.get("dashboards"):
        sections.append(("paineis", f"Painéis ({len(inv['dashboards'])})", [
            ("table", ["Painel", "Caminho", "Modo", "Abas", "Cards"],
             [[_s(d["title"]), d["url_path"], _s(d["mode"]), d["views"], d["cards"]] for d in inv["dashboards"]])]))
    if inv.get("hacs"):
        cat = {"integration": "Integração", "plugin": "Card do painel", "theme": "Tema", "template": "Template",
               "python_script": "Script Python", "appdaemon": "AppDaemon"}
        sections.append(("hacs", f"HACS ({len(inv['hacs'])})", [
            ("table", ["Item", "Tipo", "Versão"],
             [[_s(h["name"]), cat.get(h["category"], _s(h["category"])), _s(h["version"])] for h in inv["hacs"]])]))

    # Análise de logs
    logs = inv.get("logs") or {}
    if logs.get("stats"):
        lb: list[Block] = [
            ("p", "Linhas recentes dos logs do Core, do Supervisor e dos add-ons. Mensagens iguais (que só mudam números, "
                  "IPs ou ids) são agrupadas. Os problemas reconhecidos trazem a causa provável e a correção."),
            ("table", ["Fonte", "Linhas", "Erros", "Avisos"],
             [[_source_label(k), v["linhas"], v["erros"], v["avisos"]] for k, v in sorted(logs["stats"].items())]),
        ]
        groups = logs.get("groups") or []
        if groups:
            lb += [("h3", "Mensagens recorrentes (avisos e erros)"),
                   ("table", ["Gravidade", "Fonte", "Componente", "Nível", "Vezes", "Última vez", "Mensagem"],
                    [[SEVERITY_LABEL.get(g["severity"], g["severity"]), _source_label(g["source"]),
                      g["component"] or g["logger"], g["level"], g["count"], _fmt_dt(g["last_seen"] or g["first_seen"]),
                      g["example"][:160]] for g in groups[:100]])]
            lb.append(("h3", "O que fazer em cada problema"))
            for g in groups[:60]:
                inner: list[Block] = []
                if g.get("explanation"):
                    inner.append(("p", g["explanation"]))
                if g.get("fix"):
                    inner.append(("p", f"**{tr('Como corrigir:')}** {g['fix']}"))
                if g.get("links"):
                    inner.append(("links", g["links"]))
                inner += [("kv", {"Fonte": _source_label(g["source"]), "Logger": g["logger"], "Ocorrências": g["count"],
                                  "Período": f"{_fmt_dt(g['first_seen'])} a {_fmt_dt(g['last_seen'])}"}),
                          ("code", "text", "\n".join([g["example"]] + g["traceback"]), "")]
                lb.append(("details", f"{SEVERITY_LABEL[g['severity']]} · {g['title']} ({g['count']}x)", inner))
        else:
            lb.append(("p", "Nenhum aviso ou erro encontrado nos logs. 🎉"))
        sections.append(("logs", "Análise de logs", lb))

    # 11. Configuração YAML
    y = inv.get("yaml") or {}
    if y.get("available"):
        yb: list[Block] = [
            ("p", "Configuração declarada em arquivos YAML, a partir do configuration.yaml e de todos os arquivos "
                  "incluídos (!include, !include_dir_*, packages). Senhas e tokens em texto puro aparecem como "
                  "«oculto pelo Guardian»; o conteúdo de secrets.yaml nunca é lido, apenas o nome das chaves."),
            ("h3", "Domínios no configuration.yaml"),
            ("table", ["Domínio", "Origem"], [[d["domain"], d["source"]] for d in y.get("domains", [])]),
        ]
        if y.get("homeassistant"):
            yb += [("h3", "Bloco homeassistant:"), ("code", "json", json.dumps(y["homeassistant"], ensure_ascii=False, indent=2), "")]
        if y.get("packages"):
            yb += [("h3", "Packages"), ("table", ["Package", "Domínios"],
                                        [[k, ", ".join(v) if isinstance(v, list) else v] for k, v in y["packages"].items()])]
        for key, label in (("recorder", "Recorder"), ("logger", "Logger"), ("http", "HTTP")):
            if y.get(key) is not None:
                yb += [("h3", label), ("code", "json", json.dumps(y[key], ensure_ascii=False, indent=2), "")]
        if y.get("secret_names"):
            yb += [("h3", "Segredos (apenas nomes)"), ("p", ", ".join(f"`{n}`" for n in y["secret_names"]))]
        yb += [("h3", "Mapa de arquivos"),
               ("table", ["Arquivo", "Incluído por", "Linhas", "Chaves principais"],
                [[f["path"], _s(f["included_by"]), f["lines"], ", ".join(f.get("top_keys", [])[:12])] for f in y["files"]])]
        for f in y["files"]:
            yb.append(("details", f["path"], [("code", "yaml", f["content"], f["path"])]))
        sections.append(("yaml", "Configuração YAML", yb))

    return {"title": f"Documentação do Home Assistant — {inv['system'].get('Nome', 'Casa')}",
            "generated_at": result["generated_at"], "score": result["score"], "sections": sections,
            "ha_url": result.get("ha_url") or ""}


def _source_label(src: str) -> str:
    if src == "core":
        return "Home Assistant Core"
    if src == "supervisor":
        return "Supervisor"
    if src.startswith("addon:"):
        return "Add-on " + src.split(":", 1)[1]
    return src


# ----------------------------------------------------------------------- Markdown
def _md_cell(v: Any) -> str:
    return str(v).replace("|", "\\|").replace("\n", " ")


def _md_link(link: dict, base: str) -> str:
    href = link["href"]
    if href.startswith("/"):
        return f"[{link['label']}]({base}{href})" if base else f"{link['label']} (`{href}`)"
    return f"[{link['label']}]({href})"


def _md_blocks(blocks: list[Block], level: int = 3, base: str = "") -> list[str]:
    out: list[str] = []
    for b in blocks:
        kind = b[0]
        if kind == "p":
            out += [b[1], ""]
        elif kind == "h3":
            out += [f"{'#' * level} {b[1]}", ""]
        elif kind == "kv":
            out += ["| Campo | Valor |", "|---|---|"] + [f"| {_md_cell(k)} | {_md_cell(v)} |" for k, v in b[1].items()] + [""]
        elif kind == "table":
            headers, rows = b[1], b[2]
            if not rows:
                out += [f"_{tr('Nenhum item.')}_", ""]
                continue
            out += ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
            out += ["| " + " | ".join(_md_cell(c) for c in r) + " |" for r in rows] + [""]
        elif kind == "list":
            out += [f"- {i}" for i in b[1]] + [""]
        elif kind == "links":
            out += ["🔗 " + " · ".join(_md_link(l, base) for l in b[1]), ""]
        elif kind == "code":
            fence = "````" if "```" in b[2] else "```"
            out += [f"{fence}{b[1]}", b[2], fence, ""]
        elif kind == "findings":
            for f in b[1]:
                out += [f"{'#' * level} {SEVERITY_LABEL[f['severity']]} · {f['category']}: {f['title']}", ""]
                if f["detail"]:
                    out += [f["detail"], ""]
                if f["items"]:
                    il = f.get("item_links") or {}
                    idt = f.get("item_details") or {}
                    for i in f["items"][:100]:
                        out.append(f"- {i}" + (f" ({_md_link({'label': tr('abrir'), 'href': il[i]}, base)})" if i in il and base else ""))
                        d = idt.get(i)
                        if d:
                            if d.get("error"):
                                out.append(f"  - **{tr('Erro:')}** `{d['error'].replace(chr(10), ' ')[:400]}`")
                            if d.get("what"):
                                out.append(f"  - {d['what']}")
                            if d.get("fix"):
                                out.append(f"  - **{tr('O que fazer:')}** {d['fix']}")
                            if d.get("file"):
                                out.append(f"  - {tr('Arquivo:')} `{d['file']}`, {tr('linha')} {d.get('line') or '?'}")
                    if len(f["items"]) > 100:
                        out.append(f"- … e mais {len(f['items']) - 100}")
                    out.append("")
                if f["suggestion"]:
                    out += [f"> 💡 {f['suggestion']}", ""]
                if f.get("links"):
                    out += ["🔗 " + " · ".join(_md_link(l, base) for l in f["links"]), ""]
                if f.get("actions"):
                    out += [f"**{tr('Como corrigir (pelo painel do Guardian ou à mão):')}**", ""]
                    for a in f["actions"][:50]:
                        out += [f"- {a['label']}{' ⚠️' if a['destructive'] else ''}: " +
                                ("`" + a["command"].replace(chr(10), " · ") + "`")]
                    out.append("")
        elif kind == "details":
            out += [f"{'#' * (level + 1)} {b[1]}", ""] + _md_blocks(b[2], level + 2, base)
    return out


def render_markdown(doc: dict[str, Any]) -> str:
    out = [f"# {doc['title']}", "", f"_{tr('Gerado em')} {_fmt_dt(doc['generated_at'])} · {tr('Nota de saúde')}: **{doc['score']}/100**_", "",
           f"## {tr('Sumário')}", ""]
    out += [f"{n}. [{title}](#{sid})" for n, (sid, title, _) in enumerate(doc["sections"], 1)] + [""]
    for n, (sid, title, blocks) in enumerate(doc["sections"], 1):
        out += [f'<a id="{sid}"></a>', "", f"## {n}. {title}", ""] + _md_blocks(blocks, base=doc.get("ha_url") or "")
    out += ["---", f"_{tr('Gerado pelo Home Assistant Guardian.')}_", ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- HTML
def _e(v: Any) -> str:
    return html.escape(str(v), quote=True)


def _inline(text: str) -> str:
    """Escapa e aplica **negrito** e `código` simples."""
    import re
    t = _e(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def _a(link: dict, text: str | None = None) -> str:
    href, label = link["href"], _e(text if text is not None else link["label"])
    if href.startswith("/"):  # tela do HA: abre na janela principal (fora do iframe do Ingress)
        return f'<a class="ha" href="{_e(href)}" data-path="{_e(href)}" target="_top">{label}</a>'
    return f'<a href="{_e(href)}" target="_blank" rel="noopener">{label} ↗</a>'


def _html_item_detail(d: dict | None) -> str:
    if not d:
        return ""
    parts = []
    if d.get("error"):
        parts.append(f'<p><strong>{tr("Erro:")}</strong> <code>{_e(d["error"])}</code></p>')
    if d.get("what"):
        parts.append(f"<p>{_e(d['what'])}</p>")
    if d.get("fix"):
        parts.append(f"<p><strong>{tr('O que fazer:')}</strong> {_e(d['fix'])}</p>")
    if d.get("file"):
        parts.append(f'<p class="muted">{tr("Arquivo:")} <code>{_e(d["file"])}</code>, {tr("linha")} {_e(d.get("line") or "?")}</p>')
    if d.get("snippet"):
        parts.append(f'<pre class="code"><code>{_e(d["snippet"])}</code></pre>')
    return f'<details class="idet"><summary>{tr("erro e como corrigir")}</summary>{"".join(parts)}</details>'


def _html_links(links: list[dict]) -> str:
    return f'<div class="links">{"".join(_a(l, "↪ " + l["label"]) for l in links)}</div>' if links else ""


def _html_blocks(blocks: list[Block]) -> str:
    out: list[str] = []
    for b in blocks:
        kind = b[0]
        if kind == "p":
            out.append(f"<p>{_inline(b[1])}</p>")
        elif kind == "h3":
            out.append(f"<h3>{_e(b[1])}</h3>")
        elif kind == "kv":
            out.append('<dl class="kv">' + "".join(f"<dt>{_e(k)}</dt><dd>{_e(v)}</dd>" for k, v in b[1].items()) + "</dl>")
        elif kind == "table":
            headers, rows = b[1], b[2]
            if not rows:
                out.append(f'<p class="muted">{tr("Nenhum item.")}</p>')
                continue
            filt = f'<input class="filter" type="search" placeholder="{tr("Filtrar…")}" aria-label="{tr("Filtrar tabela")}">' if len(rows) > 15 else ""
            out.append(f'{filt}<div class="tw"><table><thead><tr>' + "".join(f"<th>{_e(h)}</th>" for h in headers)
                       + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{_e(c)}</td>" for c in r) + "</tr>" for r in rows)
                       + "</tbody></table></div>")
        elif kind == "list":
            out.append("<ul>" + "".join(f"<li>{_inline(i)}</li>" for i in b[1]) + "</ul>")
        elif kind == "code":
            out.append(f'<pre class="code"><code>{_e(b[2])}</code></pre>')
        elif kind == "links":
            out.append(_html_links(b[1]))
        elif kind == "findings":
            for f in b[1]:
                il, idt = f.get("item_links") or {}, f.get("item_details") or {}
                items = "".join(f"<li>{_a({'href': il[i]}, i) if i in il else _e(i)}{_html_item_detail(idt.get(i))}</li>"
                                for i in f["items"])
                out.append(
                    f'<article class="finding sev-{f["severity"]}" data-sev="{f["severity"]}">'
                    f'<header><span class="badge">{SEVERITY_LABEL[f["severity"]]}</span>'
                    + (f'<span class="badge new">{tr("novo")}</span>' if f.get("new") else "")
                    + f'<span class="cat">{_e(f["category"])}</span><h4>{_e(f["title"])}</h4></header>'
                    + (f"<p>{_e(f['detail'])}</p>" if f["detail"] else "")
                    + (f'<details{" open" if len(f["items"]) <= 8 else ""}><summary>{tr(f"{len(f['items'])} item(ns)")}</summary><ul>{items}</ul></details>' if items else "")
                    + (f'<p class="tip">💡 {_e(f["suggestion"])}</p>' if f["suggestion"] else "")
                    + _html_actions(f.get("actions") or [])
                    + _html_links(f.get("links") or [])
                    + "</article>")
        elif kind == "details":
            out.append(f"<details class=\"block\"><summary>{_e(b[1])}</summary>{_html_blocks(b[2])}</details>")
    return "\n".join(out)


def _html_actions(actions: list[dict]) -> str:
    if not actions:
        return ""
    buttons = "".join(
        f'<button class="fix{" danger" if a["destructive"] else ""}" data-action="{_e(a["id"])}" '
        f'data-confirm="{_e(a["confirm"])}">{"🗑️ " if a["destructive"] else "🔧 "}{_e(a["label"])}</button>'
        for a in actions)
    cmds = "\n\n".join(f"# {a['label']}\n{a['command']}" for a in actions)
    return (f'<div class="fixes live-only">{buttons}</div>'
            f'<details class="cmds"><summary>{tr('Como corrigir à mão')} ({len(actions)})</summary>'
            f'<pre class="code"><code>{_e(cmds)}</code></pre></details>')


LOGO_SVG = (Path(__file__).with_name("icon.svg").read_text(encoding="utf-8")
            if Path(__file__).with_name("icon.svg").exists() else "")


CSS = """
:root{--bg:#f6f7f9;--card:#fff;--fg:#1c2330;--muted:#5d6878;--line:#e2e6ec;--accent:#0b73d9;
--crit:#c62828;--warn:#d97706;--sugg:#0b73d9;--info:#64748b;--code:#f1f3f6}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#11151b;--card:#1a2029;--fg:#e6e9ee;
--muted:#9aa4b2;--line:#2b3340;--accent:#4ea1ff;--crit:#ef5350;--warn:#f59e0b;--sugg:#4ea1ff;--info:#94a3b8;--code:#141920}}
:root[data-theme=dark]{--bg:#11151b;--card:#1a2029;--fg:#e6e9ee;
--muted:#9aa4b2;--line:#2b3340;--accent:#4ea1ff;--crit:#ef5350;--warn:#f59e0b;--sugg:#4ea1ff;--info:#94a3b8;--code:#141920}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.layout{display:grid;grid-template-columns:260px minmax(0,1fr);min-height:100vh}
nav{position:sticky;top:0;height:100vh;overflow:auto;padding:24px 16px;border-right:1px solid var(--line);background:var(--card)}
nav h1{font-size:16px;margin:0 0 4px}nav .score{font-size:13px;color:var(--muted);margin-bottom:16px}
nav ol{padding-left:20px;margin:0}nav a{color:var(--fg);text-decoration:none;display:block;padding:3px 0;font-size:14px}nav a:hover{color:var(--accent)}
main{padding:32px 40px;max-width:1200px}section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px 24px;margin-bottom:24px}
h2{margin-top:0;font-size:22px}h3{font-size:16px;margin:20px 0 8px}h4{margin:0;font-size:15px}
.cover{display:flex;gap:24px;align-items:center;flex-wrap:wrap}.ring{width:96px;height:96px;border-radius:50%;display:grid;place-items:center;
font-size:28px;font-weight:700;background:conic-gradient(var(--accent) calc(var(--p)*1%),var(--line) 0)}.ring span{background:var(--card);border-radius:50%;width:76px;height:76px;display:grid;place-items:center}
.muted{color:var(--muted)}dl.kv{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:0}dt{color:var(--muted)}dd{margin:0}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{position:sticky;top:0;background:var(--card);font-weight:600}tbody tr:hover{background:var(--code)}
.filter{margin:4px 0 8px;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);width:min(320px,100%)}
pre.code{background:var(--code);padding:12px;border-radius:8px;overflow:auto;font-size:13px;max-height:600px}code{font-family:ui-monospace,Consolas,monospace}
.finding{border-left:4px solid var(--info);padding:10px 14px;margin:10px 0;background:var(--bg);border-radius:6px}
.finding header{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}.badge{font-size:12px;font-weight:700;text-transform:uppercase;color:#fff;background:var(--info);padding:1px 8px;border-radius:99px}
.cat{font-size:13px;color:var(--muted)}.tip{color:var(--muted);margin:6px 0 0}
.sev-critical{border-color:var(--crit)}.sev-critical .badge{background:var(--crit)}.sev-warning{border-color:var(--warn)}.sev-warning .badge{background:var(--warn)}
.badge.new{background:#2e9e5b!important}.sev-suggestion{border-color:var(--sugg)}.sev-suggestion .badge{background:var(--sugg)}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}.chips button{border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:99px;padding:4px 12px;cursor:pointer}
.chips button[aria-pressed=false]{opacity:.45}
details.block{border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:8px 0}details.block>summary{cursor:pointer;font-weight:600}
.actions{margin-top:8px}.actions a,.actions button{font:inherit;font-size:13px;color:var(--accent);background:none;border:1px solid var(--line);border-radius:6px;padding:4px 10px;cursor:pointer;text-decoration:none;margin-right:6px}
@media (max-width:860px){.layout{grid-template-columns:1fr}nav{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line)}main{padding:16px}section{padding:16px}}
.live-only{display:none}body.live .live-only{display:flex}
.fixes{gap:6px;flex-wrap:wrap;margin-top:8px}.fix{font:inherit;font-size:13px;border:1px solid var(--accent);color:var(--accent);background:transparent;border-radius:6px;padding:4px 10px;cursor:pointer}
.fix.danger{border-color:var(--crit);color:var(--crit)}.fix.arming{background:var(--crit);color:#fff}
.links{display:flex;gap:6px 14px;flex-wrap:wrap;margin-top:8px;font-size:13px}.links a,li a.ha{color:var(--accent);text-decoration:none}.links a:hover,li a.ha:hover{text-decoration:underline}
#toast a{color:var(--accent);margin-left:6px}.fix[disabled]{opacity:.6;cursor:default}.fix.done{border-color:#2e9e5b;color:#2e9e5b}
details.idet{margin:2px 0 8px;font-size:13px}details.idet>summary{cursor:pointer;color:var(--muted)}details.idet p{margin:4px 0}
details.cmds{margin-top:6px;font-size:13px}details.cmds summary{cursor:pointer;color:var(--muted)}
nav .brand{display:flex;align-items:center;gap:8px}nav .brand svg{width:34px;height:34px}
#toast{position:fixed;bottom:16px;right:16px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;box-shadow:0 4px 16px rgba(0,0,0,.25);display:none;max-width:420px}
@media print{nav,.filter,.chips,.actions,.fixes,#toast{display:none!important}.layout{display:block}section{break-inside:avoid-page;border:0}details{display:block}details>*{display:block}}
"""

# Segue o tema do HA: o painel Ingress roda na mesma origem do HA, então dá para ler o tema da janela pai.
THEME_JS = """
(function(){try{const p=window.parent;if(!p||p===window)return;
const ha=p.document.querySelector('home-assistant');const dark=ha&&ha.hass&&ha.hass.themes&&ha.hass.themes.darkMode;
const root=document.documentElement;if(typeof dark==='boolean')root.dataset.theme=dark?'dark':'light';
const cs=p.getComputedStyle(p.document.documentElement);const map={'--bg':'--primary-background-color',
'--card':'--card-background-color','--fg':'--primary-text-color','--muted':'--secondary-text-color',
'--line':'--divider-color','--accent':'--primary-color','--code':'--secondary-background-color'};
for(const k in map){const v=cs.getPropertyValue(map[k]).trim();if(v)root.style.setProperty(k,v)}}catch(e){}})();
"""

# Roda no fim do <body>. Não redeclare aqui nada do THEME_JS (const duplicada quebra o script inteiro).
JS = r"""
const toast=(m,ms)=>{const t=document.getElementById('toast');t.textContent=m;t.style.display='block';clearTimeout(t._h);t._h=setTimeout(()=>t.style.display='none',ms||8000)};
const live=document.body.classList.contains('live');
async function rescan(btn){if(btn){btn.disabled=true;btn.textContent='⏳ Processando…'}
 toast('Processando novamente… a página recarrega sozinha quando terminar.',600000);
 try{await fetch('scan',{method:'POST'});}catch(e){}
 const poll=async()=>{try{const s=await (await fetch('status',{cache:'no-store'})).json();if(!s.scanning){location.reload();return}}catch(e){}setTimeout(poll,2500)};
 setTimeout(poll,2500)}
document.querySelectorAll('[data-rescan]').forEach(b=>b.addEventListener('click',e=>{e.preventDefault();rescan(b)}));
// Confirmação no próprio botão (o iframe do Ingress pode bloquear diálogos do navegador)
document.querySelectorAll('button.fix').forEach(b=>b.addEventListener('click',async()=>{
 if(b.disabled)return;
 const label=b.dataset.label||b.textContent;b.dataset.label=label;const bare=label.replace(/^\S+\s/,'');
 if(b.dataset.confirm&&!b.classList.contains('arming')){b.classList.add('arming');b.textContent='⚠️ Clique de novo para confirmar';
  toast(b.dataset.confirm);clearTimeout(b._t);b._t=setTimeout(()=>{b.classList.remove('arming');b.textContent=label},6000);return}
 clearTimeout(b._t);b.classList.remove('arming');b.disabled=true;b.textContent='⏳ '+bare;
 try{const r=await fetch('action/'+b.dataset.action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({confirm:true})});
  let j;try{j=await r.json()}catch(e){j={ok:false,message:'HTTP '+r.status}}
  if(j.ok){b.textContent='✓ '+bare;b.classList.add('done');
   const t=document.getElementById('toast');toast(j.message+' ');const a=document.createElement('a');a.href='#';a.textContent='Processar novamente';
   a.onclick=e=>{e.preventDefault();rescan()};t.appendChild(a)}
  else{b.disabled=false;b.textContent=label;toast('Erro: '+j.message)}}catch(e){b.disabled=false;b.textContent=label;toast('Erro: '+e)}}));
// Links para telas do HA: no painel abrem no próprio HA; no arquivo, usam o endereço do HA (se conhecido)
if(!live){const base=document.body.dataset.ha;document.querySelectorAll('a.ha').forEach(a=>{
 if(base)a.href=base+a.dataset.path;else{a.removeAttribute('href');a.title='No HA: '+a.dataset.path}})}
document.querySelectorAll('input.filter').forEach(inp=>{const t=inp.nextElementSibling.querySelector('tbody');
inp.addEventListener('input',()=>{const q=inp.value.toLowerCase();t.querySelectorAll('tr').forEach(r=>{r.hidden=q&&!r.textContent.toLowerCase().includes(q)})})});
document.querySelectorAll('.chips button').forEach(b=>b.addEventListener('click',()=>{const on=b.getAttribute('aria-pressed')!=='true';
b.setAttribute('aria-pressed',on);document.querySelectorAll('.finding[data-sev='+b.dataset.sev+']').forEach(f=>f.hidden=!on)}));
"""


JS_PHRASES = ("Clique de novo para confirmar", "Processando novamente… a página recarrega sozinha quando terminar.",
              "Processando…", "Processar novamente", "No HA: ", "Erro: ")


def _js() -> str:
    js = JS
    for ph in JS_PHRASES:
        js = js.replace(ph, tr(ph) if ph != "Erro: " else tr("Erro:") + " ")
    return js


def render_html(doc: dict[str, Any], actions_html: str = "", live: bool = False) -> str:
    # Apoie o projeto (PT2VHF Support): só no painel ao vivo, nunca nos relatórios gravados em arquivo.
    support_css = support_button = support_tail = ""
    if live:
        from . import support_ui
        support_css, support_button = support_ui.CSS, support_ui.button_html()
        support_tail = support_ui.dialog_html() + f"<script>{support_ui.script(doc.get('lang') or 'pt-BR')}</script>"
    nav = "".join(f'<li><a href="#{sid}">{_e(title)}</a></li>' for sid, title, _ in doc["sections"])
    body = []
    for n, (sid, title, blocks) in enumerate(doc["sections"], 1):
        extra = ""
        if sid == "diagnostico":
            extra = '<div class="chips">' + "".join(
                f'<button data-sev="{s}" aria-pressed="true">{SEVERITY_LABEL[s]}</button>' for s in SEVERITIES) + "</div>"
        if sid == "resumo":
            extra = (f'<div class="cover"><div class="ring" style="--p:{doc["score"]}"><span>{doc["score"]}</span></div>'
                     f'<div><h2 style="margin:0">{_e(doc["title"])}</h2><div class="muted">{tr("Gerado em")} {_fmt_dt(doc["generated_at"])}</div>'
                     f'{actions_html}</div></div>')
        body.append(f'<section id="{sid}"><h2>{n}. {_e(title)}</h2>{extra}{_html_blocks(blocks)}</section>')
    return f"""<!doctype html>
<html lang="{doc.get('lang') or 'pt-BR'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tr('Guardian: documentação do HA')}</title><style>{CSS}{support_css}</style><script>{THEME_JS}</script></head>
<body class="{'live' if live else ''}" data-ha="{_e(doc.get('ha_url') or '')}"><div class="layout"><nav><h1 class="brand">{LOGO_SVG or '🛡️'}<span>Guardian</span></h1><div class="score">{tr('Nota de saúde')} {doc['score']}/100</div>
<div class="actions">{('<button class="live-only" data-rescan style="display:inline-block">🔄 ' + tr('Processar novamente') + '</button>') if live else ''}<button onclick="window.print()">{tr('Exportar PDF')}</button>{support_button}</div><ol>{nav}</ol></nav>
<main>{''.join(body)}<p class="muted">{tr('Gerado pelo Home Assistant Guardian.')}</p></main></div><div id="toast" role="status"></div><script>{_js()}</script>{support_tail}</body></html>"""
