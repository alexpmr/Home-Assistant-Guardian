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
    assert "deprecated_yaml" in t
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
    assert y["packages"]["piscina"] == ["input_boolean", "template"]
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
    assert out["result"]["inventory"]["totals"]["automações"] == 4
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
