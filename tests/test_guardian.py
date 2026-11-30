"""Teste ponta a ponta: servidor falso -> coletor -> análise -> relatórios."""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

import pytest
from aiohttp.test_utils import TestServer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "guardian" / "rootfs" / "app"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mock_ha  # noqa: E402
from guardian.__main__ import write_reports  # noqa: E402
from guardian.analyzer import Analyzer, Options  # noqa: E402
from guardian.collector import Collector  # noqa: E402
from guardian.yaml_config import REDACTED, read_config  # noqa: E402

CONFIG_DIR = Path(__file__).parent / "fixtures" / "config"


async def _collect() -> dict:
    server = TestServer(mock_ha.make_app())
    await server.start_server()
    try:
        collector = Collector(token=mock_ha.TOKEN, supervisor_url=str(server.make_url("")), config_dir=str(CONFIG_DIR))
        return await collector.collect()
    finally:
        await server.close()


@pytest.fixture(scope="module")
def snapshot() -> dict:
    return asyncio.run(_collect())


@pytest.fixture(scope="module")
def result(snapshot) -> dict:
    return Analyzer(snapshot, Options(), now=mock_ha.NOW).run()


def titles(result) -> str:
    return "\n".join(f["title"] for f in result["findings"])


def test_collects_everything(snapshot):
    main_errors = {k: v for k, v in snapshot["errors"].items() if ":" not in k}
    assert main_errors == {}
    assert len(snapshot["states"]) == len(mock_ha.STATES)
    assert set(snapshot["automation_configs"]) == set(mock_ha.AUTOMATION_CONFIGS)
    assert snapshot["repairs"][0]["issue_id"] == "deprecated_yaml_mqtt_statestream"
    assert snapshot["addon_details"]["core_samba"]["auto_update"] is False
    assert snapshot["files"]["custom_components"] == ["hacs"]


def test_findings(result):
    t = titles(result)
    assert "1 integração(ões) com falha" in t                      # Tuya setup_retry
    assert "dispositivo(s) offline" in t                            # tomada Tuya
    assert "bateria(s) abaixo de 20%" in t                         # porta cozinha 12%
    assert "entidade(s) órfã(s)" in t                               # sensor restaurado
    assert "referenciam entidades inexistentes" in t                # binary_sensor.porta_lavanderia
    assert "nunca disparada" in t
    assert "gatilhos de dispositivo" in t
    assert "Pouco espaço em disco" in t
    assert "Último backup há 12 dias" in t
    assert "Backups apenas no próprio dispositivo" in t
    assert "Configuração YAML obsoleta" in t                          # reparo agrupado por causa
    assert "senha(s)/token(s) em texto puro" in t
    assert "segredo(s) definido(s) e não usado(s)" in t
    assert "integração(ões) personalizada(s)" in t
    assert 0 <= result["score"] < 100


def test_yaml_config_documents_includes_and_redacts():
    y = read_config(str(CONFIG_DIR))
    paths = [f["path"] for f in y["files"]]
    assert paths[0] == "configuration.yaml"
    assert "packages/piscina.yaml" in paths and "automations.yaml" in paths
    assert "secrets.yaml" not in paths
    assert y["packages"]["piscina"] == ["automation", "input_boolean", "template"]
    assert {"domain": "automation", "source": "!include automations.yaml"} in y["domains"]
    main = next(f for f in y["files"] if f["path"] == "configuration.yaml")
    assert "minhasenha123" not in main["content"] and REDACTED in main["content"]
    assert "-23.55" not in main["content"]                          # localização da casa oculta
    assert "!secret telegram_chat_id" in main["content"]
    assert y["secret_names"] == ["telegram_chat_id", "old_api_key"]
    assert "123456789" not in json.dumps(y)
    assert "-23.55" not in json.dumps(y) and "minhasenha123" not in json.dumps(y)                         # valor do segredo nunca sai


def test_reports_written(snapshot, tmp_path):
    out = write_reports(snapshot, {"output_dir": str(tmp_path), "include_entity_list": True,
                                   "include_automation_details": True})
    md = (tmp_path / "guardian-report.md").read_text(encoding="utf-8")
    html = (tmp_path / "guardian-report.html").read_text(encoding="utf-8")
    for text in ("Resumo executivo", "Integrações", "Dispositivos", "Automações", "Configuração YAML",
                 "Luz da varanda ao anoitecer", "packages/piscina.yaml"):
        assert text in md and text in html
    assert "minhasenha123" not in md + html
    assert html.startswith("<!doctype html>")
    assert out["result"]["inventory"]["totals"]["automações"] == 7
    assert list((tmp_path / "history").glob("guardian-*.md"))


def test_bad_token_reports_error():
    async def run():
        server = TestServer(mock_ha.make_app())
        await server.start_server()
        try:
            return await Collector(token="wrong", supervisor_url=str(server.make_url("")),
                                   config_dir="/nonexistent").collect()
        finally:
            await server.close()
    snap = asyncio.run(run())
    assert "websocket" in snap["errors"] and "core_info" in snap["errors"]
    Analyzer(snap).run()  # não pode quebrar com dados faltando


def test_token_from_s6_env(tmp_path, monkeypatch):
    from guardian import collector
    monkeypatch.delenv("SUPERVISOR_TOKEN", raising=False)
    monkeypatch.delenv("HASSIO_TOKEN", raising=False)
    monkeypatch.setattr(collector, "S6_ENV_DIR", str(tmp_path))
    assert collector.find_token() == ""
    (tmp_path / "SUPERVISOR_TOKEN").write_text("abc\n")
    assert collector.find_token() == "abc"
    monkeypatch.setenv("SUPERVISOR_TOKEN", "env")
    assert collector.find_token() == "env"


def test_log_analysis(snapshot, result):
    assert set(snapshot["logs"]) >= {"core", "supervisor", "addon:core_mosquitto"}
    logs = result["inventory"]["logs"]
    pats = {g["pattern"] for g in logs["groups"]}
    for key in ("db_unclean", "setup_failed", "invalid_login", "service_not_found", "template_error",
                "blocking_call", "addon_deprecated_opt", "custom_untested", "oom"):
        assert key in pats, key
    login = next(g for g in logs["groups"] if g["pattern"] == "invalid_login")
    assert login["count"] == 2                          # IPs diferentes, mesma assinatura
    unknown = [g for g in logs["groups"] if not g["pattern"] and g["level"] == "ERROR"
               and g["logger"] == "custom_components.meu_inversor"]
    assert len(unknown) == 1 and unknown[0]["count"] == 2
    setup = next(g for g in logs["groups"] if g["pattern"] == "setup_failed")
    assert setup["component"] == "tuya" and setup["traceback"]
    assert logs["stats"]["core"]["erros"] >= 3
    t = titles(result)
    assert "Tentativas de login inválidas" in t and "sem diagnóstico automático" in t
    assert "Chamada bloqueante em meu_inversor" in t


def test_theme_follows_ha(snapshot, tmp_path):
    write_reports(snapshot, {"output_dir": str(tmp_path)})
    html = (tmp_path / "guardian-report.html").read_text(encoding="utf-8")
    assert "hass.themes" in html and ":root[data-theme=dark]" in html
    assert "Análise de logs" in html


def _finding(result, text):
    return next(f for f in result["findings"] if text in f["title"])


def test_unused_items(result):
    f = _finding(result, "sem nenhuma entidade ou dispositivo")
    assert any("Shelly antigo" in i for i in f["items"])
    assert f["actions"][0]["destructive"] and "config_entries/entry/e_shelly" in f["actions"][0]["payload"]["path"]
    addons = _finding(result, "add-on(s) instalado(s) mas parado(s)")
    assert any("core_configurator" in i for i in addons["items"]) and not any("guardian" in i for i in addons["items"])
    hacs = _finding(result, "item(ns) do HACS instalado(s) sem uso")
    names = " ".join(hacs["items"])
    assert "mini-graph-card" in names and "Localtuya" in names
    assert "button-card" not in names and "HACS (" not in names
    assert {a["payload"]["repository"] for a in hacs["actions"]} == {"190927524", "203450950"}


def test_actions_attached(result):
    acts = {a["label"]: a for f in result["findings"] for a in f.get("actions") or []}
    assert any(l.startswith("Recarregar Tuya") for l in acts)
    assert any(l.startswith("Remover sensor.antigo_sensor_chuva") for l in acts)
    assert "Criar backup completo agora" in acts
    assert any(l.startswith("Atualizar Home Assistant Core") for l in acts)
    assert any(l.startswith("Aplicar clear_full_backup") for l in acts)
    for a in acts.values():
        assert a["command"] and a["id"]
        if a["destructive"]:
            assert a["confirm"]


def test_panel_runs_actions_and_exports(snapshot, tmp_path, monkeypatch):
    import io
    import zipfile
    from aiohttp import web
    from aiohttp.test_utils import TestClient
    from guardian import __main__ as m

    async def run():
        ha = TestServer(mock_ha.make_app())
        await ha.start_server()
        monkeypatch.setenv("SUPERVISOR_TOKEN", mock_ha.TOKEN)
        monkeypatch.setenv("GUARDIAN_SUPERVISOR_URL", str(ha.make_url("")).rstrip("/"))
        monkeypatch.setenv("GUARDIAN_CONFIG_DIR", str(CONFIG_DIR))
        opts = dict(m.DEFAULTS, output_dir=str(tmp_path), scan_on_start=False)
        state = m.GuardianApp(opts)
        await state.scan()
        app = web.Application()
        app.add_routes([web.get("/", state.index), web.post("/action/{id}", state.run_action),
                        web.get("/download/zip", state.download_zip)])
        client = TestClient(TestServer(app))
        await client.start_server()
        try:
            page = await (await client.get("/")).text()
            assert 'class="live"' in page and 'data-action="' in page and "Exportar PDF" in page
            assert "data-rescan" in page and "Processar novamente" in page
            mock_ha.CALLS.clear()
            by_label = {a["label"]: a for a in state.actions.values()}
            reload_id = next(a["id"] for l, a in by_label.items() if l.startswith("Recarregar Tuya"))
            r = await client.post(f"/action/{reload_id}", json={})
            assert (await r.json())["ok"], await r.text()
            assert ("POST", "/core/api/config/config_entries/entry/e_tuya/reload") in mock_ha.CALLS
            delete = next(a for l, a in by_label.items() if l.startswith("Remover Shelly"))
            r = await client.post(f"/action/{delete['id']}", json={})
            assert r.status == 400                       # destrutiva sem confirmação
            r = await client.post(f"/action/{delete['id']}", json={"confirm": True})
            assert (await r.json())["ok"]
            assert ("DELETE", "/core/api/config/config_entries/entry/e_shelly") in mock_ha.CALLS
            orphan = next(a for l, a in by_label.items() if l.startswith("Remover sensor.antigo"))
            r = await client.post(f"/action/{orphan['id']}", json={"confirm": True})
            assert (await r.json())["ok"]
            assert any(c[0] == "ws" and c[1].get("entity_id") == "sensor.antigo_sensor_chuva" for c in mock_ha.CALLS)
            r = await client.post("/action/naoexiste", json={"confirm": True})
            assert r.status == 404
            z = await (await client.get("/download/zip")).read()
            names = zipfile.ZipFile(io.BytesIO(z)).namelist()
            assert "config/configuration.yaml" in names and "config/packages/piscina.yaml" in names
            assert "config/secrets.yaml" not in names and "LEIA-ME.txt" in names
            assert "guardian/guardian-report.md" in names
        finally:
            await client.close()
            await ha.close()
    asyncio.run(run())


def test_every_finding_has_fix_path(result):
    for f in result["findings"]:
        if f["category"] == "Guardian":
            continue
        assert f["actions"] or f["links"], f["title"]
    auto = _finding(result, "nunca disparada")
    assert not auto["item_links"]          # 'Alerta porta aberta' não está no automations.yaml: editor não abre
    offline = _finding(result, "dispositivo(s) offline")
    assert all(h.startswith("/config/devices/device/") for h in offline["item_links"].values())
    orphans = _finding(result, "entidade(s) órfã(s)")
    assert orphans["actions"][0]["kind"] in ("ws", "ws_multi")


def test_log_groups_say_what_to_do(result):
    for g in result["inventory"]["logs"]["groups"]:
        assert g["fix"], g["title"]
    unknown = next(g for g in result["inventory"]["logs"]["groups"] if g["logger"] == "custom_components.meu_inversor")
    assert "HACS" in unknown["fix"] and any("/config/integrations/integration/meu_inversor" == l["href"] for l in unknown["links"])
    logs_finding = _finding(result, "sem diagnóstico automático")
    assert logs_finding["links"]


def test_panel_scripts_are_valid(snapshot, tmp_path):
    """THEME_JS e JS rodam no mesmo escopo global: uma const repetida quebra todos os botões."""
    import re
    from guardian.report import JS, THEME_JS
    top_js = set(re.findall(r"^(?:const|let|async function|function)\s+([A-Za-z_$][\w$]*)", JS, re.M))
    top_theme = set(re.findall(r"^(?:const|let|async function|function)\s+([A-Za-z_$][\w$]*)", THEME_JS, re.M))
    assert not (top_js & top_theme)
    assert "window.confirm" not in JS          # o iframe do Ingress pode bloquear diálogos
    out = write_reports(snapshot, {"output_dir": str(tmp_path)})
    html = (tmp_path / "guardian-report.html").read_text(encoding="utf-8")
    assert 'class="ha"' in html and 'target="_top"' in html


def test_unavailable_automations_explained(result):
    broken = _finding(result, "com erro de configuração")
    assert broken["title"].startswith("2 ")
    det = broken["item_details"]
    portao = det["Portão noturno (automation.portao_noturno)"]
    assert "Unknown device" in portao["error"] and "dispositivo" in portao["what"] and portao["file"] == "automations.yaml"
    assert broken["item_links"]["Portão noturno (automation.portao_noturno)"] == "/config/automation/edit/1700000000009"
    piscina = det["Piscina liga bomba (automation.piscina_liga_bomba)"]
    assert "extra keys" in piscina["error"] and piscina["file"] == "packages/piscina.yaml" and piscina["line"]
    assert "plataform" in piscina["snippet"] and "não é editável" in piscina["fix"]
    assert "Piscina liga bomba (automation.piscina_liga_bomba)" not in broken["item_links"]
    orphans = _finding(result, "não existem mais")
    assert orphans["items"] == ["Velha apagada (automation.velha_apagada)"]
    assert orphans["actions"][0]["payload"]["entity_id"] == "automation.velha_apagada"


def test_duplicate_automation_ids(result):
    f = _finding(result, "id(s) de automação duplicado(s)")
    assert "1700000000001" in f["items"][0] and "Varanda cópia" in f["items"][0]
    assert any(g["pattern"] == "duplicate_id" for g in result["inventory"]["logs"]["groups"])


def test_english_report(snapshot, tmp_path):
    from guardian import i18n
    assert i18n.resolve("auto", "en-GB") == "en" and i18n.resolve("auto", "pt-BR") == "pt-BR" and i18n.resolve("en", "pt") == "en"
    out = write_reports(snapshot, {"output_dir": str(tmp_path), "language": "en"})
    html = (tmp_path / "guardian-report.html").read_text(encoding="utf-8")
    md = (tmp_path / "guardian-report.md").read_text(encoding="utf-8")
    for text in ("Executive summary", "Diagnostics: problems and recommendations", "Log analysis", "Export PDF",
                 "automation(s) with configuration errors", "automation(s) that no longer exist", "What to do"):
        assert text in html, text
    for pt in ("Resumo executivo", "Exportar PDF", "com erro de configuração", "O que fazer", "Como corrigir"):
        assert pt not in html and pt not in md, pt
    assert '<html lang="en">' in html
    titles = [f["title"] for f in out["result"]["findings"]]
    assert not [t for t in titles if any(w in t for w in ("ção", "ões", " sem ", " com "))], titles
    i18n.set_lang("pt-BR")



def _run(snapshot, mutate):
    import copy
    snap = copy.deepcopy(snapshot)
    mutate(snap)
    return Analyzer(snap, Options(), now=mock_ha.NOW).run()


def test_v06_false_alarms(snapshot):
    def m(s):
        s["config_entries"].append({"entry_id": "e_ign", "domain": "meshtastic", "title": "192.168.10.40", "state": "not_loaded",
                                    "source": "ignore", "disabled_by": None})
        s["backup_info"] = {"backups": [{"backup_id": "x", "date": mock_ha.NOW.isoformat(),
                                         "agents": {"hassio.local": {}, "cloud.cloud": {}}}]}
        y = s["files"]["yaml"]
        y["files"].append({"path": "automations_anchor.yaml", "content":
                           "- &id001\n  id: manter_pressurizador_polling\n  alias: Pressurizador\n  triggers: []\n"
                           "- *id001\n- *id001\n- *id001\n"})
    r = _run(snapshot, m)
    t = "\n".join(f["title"] for f in r["findings"])
    fail = next(f for f in r["findings"] if "integração(ões) com falha" in f["title"])
    assert not any("meshtastic" in i for i in fail["items"])
    assert "Timeout" in "".join(fail["items"]) and fail["item_details"][fail["items"][0]]["fix"]
    assert "Backups apenas no próprio dispositivo" not in t and "Último backup há" not in t
    anchor = next(f for f in r["findings"] if "âncora YAML" in f["title"])
    d = anchor["item_details"][anchor["items"][0]]
    assert "Pressurizador" in anchor["items"][0] and "5, 6, 7" in d["fix"]


def test_v06_new_checks(snapshot):
    def m(s):
        s["files"]["custom_components"] = ["hacs", "solarman"]
        s["files"]["www"] = [{"path": "auditoria_home_assistant.json", "size": 126000}, {"path": "fundo.png", "size": 90000}]
        s["statistics_issues"] = {"sensor.velho": [{"type": "no_state", "data": {"statistic_id": "sensor.velho"}}]}
        s["assist_pipelines"] = {"pipelines": [{"name": "Alexa", "conversation_engine": "conversation.agente_apagado"}]}
        s["services"] = {"light": {"turn_on": {}}}
        s["dashboards"] = [{"url_path": "dashboard-principal", "title": "Principal", "config": {"views": [{"cards": [
            {"type": "entity", "entity": "sensor.nao_existe"},
            {"type": "button", "tap_action": {"action": "perform-action", "perform_action": "script.sumiu"}}]}]}}]
        s["logs"]["core"].append("2026-11-29 22:09:00.000 ERROR (MainThread) [homeassistant.helpers.template] "
                                 "Template variable error: 'x' is undefined when rendering '{{ states(entity) | float | round(0) }}'")
        s["dashboards"][0]["config"]["views"][0]["cards"].append(
            {"type": "custom:mushroom-template-card", "primary": "{{ states(entity) | float | round(0) }}"})
    r = _run(snapshot, m)
    t = "\n".join(f["title"] for f in r["findings"])
    assert "instalada(s) e não configurada(s)" in t
    pub = next(f for f in r["findings"] if "arquivo(s) público(s)" in f["title"])
    assert pub["items"] == ["/local/auditoria_home_assistant.json (123 KB)"]
    stats = next(f for f in r["findings"] if "estatísticas" in f["title"])
    assert stats["actions"][0]["payload"]["statistic_ids"] == ["sensor.velho"]
    assert "agente de conversa inexistente" in t
    assert "entidade(s) inexistente(s) em painéis" in t and "ação(ões) inexistente(s)" in t
    tpl = next(g for g in r["inventory"]["logs"]["groups"] if g.get("pattern") == "template_error" and g.get("origin"))
    assert "Principal" in tpl["origin"]


def test_v06_compare_with_previous(snapshot, tmp_path):
    out = write_reports(snapshot, {"output_dir": str(tmp_path)})
    assert out["result"]["changes"] is None
    import json as _j
    prev = _j.loads((tmp_path / "guardian-result.json").read_text(encoding="utf-8"))
    k = next(iter(prev["_keys"]))
    prev["_keys"]["Antigo|Problema resolvido"] = ["Antigo", "Problema resolvido"]
    del prev["_keys"][k]
    (tmp_path / "guardian-result.json").write_text(_j.dumps(prev), encoding="utf-8")
    out = write_reports(snapshot, {"output_dir": str(tmp_path)})
    ch = out["result"]["changes"]
    assert ["Antigo", "Problema resolvido"] in ch["resolved"] and len(ch["new"]) == 1
    md = (tmp_path / "guardian-report.md").read_text(encoding="utf-8")
    assert "Desde a última varredura" in md and "Resolvido" in md
