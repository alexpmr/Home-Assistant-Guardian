"""Servidor falso que imita a Supervisor API e a WebSocket API do HA, para testes.

Uso direto (para ver o painel localmente):
    python tests/mock_ha.py          # sobe em http://127.0.0.1:8765
"""
from __future__ import annotations

import asyncio
import json
from datetime import datetime, timedelta, timezone

from aiohttp import WSMsgType, web

TOKEN = "test-token"
NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


def iso(days_ago: float) -> str:
    return (NOW - timedelta(days=days_ago)).isoformat()


def st(_eid, state, **attrs):
    return {"entity_id": _eid, "state": state, "attributes": attrs,
            "last_changed": iso(0.1), "last_updated": iso(0.1)}


AREAS = [
    {"area_id": "sala", "name": "Sala", "floor_id": "terreo"},
    {"area_id": "cozinha", "name": "Cozinha", "floor_id": "terreo"},
    {"area_id": "quarto", "name": "Quarto", "floor_id": "superior"},
    {"area_id": "varanda", "name": "Varanda", "floor_id": "terreo"},
]
FLOORS = [{"floor_id": "terreo", "name": "Térreo", "level": 0}, {"floor_id": "superior", "name": "Superior", "level": 1}]

CONFIG_ENTRIES = [
    {"entry_id": "e_hue", "domain": "hue", "title": "Hue Bridge", "state": "loaded", "source": "zeroconf", "disabled_by": None},
    {"entry_id": "e_zha", "domain": "zha", "title": "Sonoff Zigbee 3.0", "state": "loaded", "source": "usb", "disabled_by": None},
    {"entry_id": "e_tuya", "domain": "tuya", "title": "Tuya", "state": "setup_retry", "reason": "Timeout ao conectar na nuvem",
     "source": "user", "disabled_by": None},
    {"entry_id": "e_met", "domain": "met", "title": "Casa", "state": "loaded", "source": "onboarding", "disabled_by": None},
    {"entry_id": "e_cast", "domain": "cast", "title": "Google Cast", "state": "not_loaded", "source": "zeroconf", "disabled_by": "user"},
    {"entry_id": "e_hacs", "domain": "hacs", "title": "HACS", "state": "loaded", "source": "user", "disabled_by": None},
    {"entry_id": "e_shelly", "domain": "shelly", "title": "Shelly antigo", "state": "loaded", "source": "zeroconf", "disabled_by": None},
    {"entry_id": "e_mobile", "domain": "mobile_app", "title": "iPhone do Alex", "state": "loaded", "source": "registration", "disabled_by": None},
]

DEVICES = [
    {"id": "d_hue_bridge", "name": "Hue Bridge", "manufacturer": "Signify", "model": "BSB002", "area_id": "sala",
     "config_entries": ["e_hue"], "sw_version": "1.60", "disabled_by": None, "entry_type": None, "name_by_user": None},
    {"id": "d_luz_sala", "name": "Hue color lamp 1", "name_by_user": "Luz da sala", "manufacturer": "Signify", "model": "LCA001",
     "area_id": "sala", "config_entries": ["e_hue"], "sw_version": "1.104.2", "disabled_by": None, "entry_type": None},
    {"id": "d_luz_varanda", "name": "Luz varanda", "manufacturer": "Signify", "model": "LWA001", "area_id": "varanda",
     "config_entries": ["e_hue"], "sw_version": "1.104.2", "disabled_by": None, "entry_type": None, "name_by_user": None},
    {"id": "d_sensor_porta", "name": "Sensor porta cozinha", "manufacturer": "Aqara", "model": "MCCGQ11LM", "area_id": "cozinha",
     "config_entries": ["e_zha"], "sw_version": None, "disabled_by": None, "entry_type": None, "name_by_user": None},
    {"id": "d_sensor_temp", "name": "Termômetro quarto", "manufacturer": "Aqara", "model": "WSDCGQ11LM", "area_id": "quarto",
     "config_entries": ["e_zha"], "sw_version": None, "disabled_by": None, "entry_type": None, "name_by_user": None},
    {"id": "d_tomada", "name": "Tomada cafeteira", "manufacturer": "Tuya", "model": "Smart Plug", "area_id": None,
     "config_entries": ["e_tuya"], "sw_version": None, "disabled_by": None, "entry_type": None, "name_by_user": None},
    {"id": "d_iphone", "name": "iPhone do Alex", "manufacturer": "Apple", "model": "iPhone15,2", "area_id": None,
     "config_entries": ["e_mobile"], "sw_version": "18.1", "disabled_by": None, "entry_type": None, "name_by_user": None},
    {"id": "d_met", "name": "Previsão", "manufacturer": "Met.no", "model": "Forecast", "area_id": None,
     "config_entries": ["e_met"], "sw_version": None, "disabled_by": None, "entry_type": "service", "name_by_user": None},
]


def ent(entity_id, device_id=None, entry=None, platform=None, disabled_by=None, area_id=None, name=None):
    return {"entity_id": entity_id, "device_id": device_id, "config_entry_id": entry, "platform": platform,
            "disabled_by": disabled_by, "area_id": area_id, "name": name, "original_name": None}


ENTITIES = [
    ent("light.luz_da_sala", "d_luz_sala", "e_hue", "hue"),
    ent("light.varanda", "d_luz_varanda", "e_hue", "hue"),
    ent("binary_sensor.porta_cozinha", "d_sensor_porta", "e_zha", "zha"),
    ent("sensor.porta_cozinha_bateria", "d_sensor_porta", "e_zha", "zha"),
    ent("sensor.quarto_temperatura", "d_sensor_temp", "e_zha", "zha"),
    ent("sensor.quarto_bateria", "d_sensor_temp", "e_zha", "zha"),
    ent("switch.tomada_cafeteira", "d_tomada", "e_tuya", "tuya"),
    ent("sensor.tomada_cafeteira_potencia", "d_tomada", "e_tuya", "tuya"),
    ent("device_tracker.iphone_do_alex", "d_iphone", "e_mobile", "mobile_app"),
    ent("sensor.iphone_do_alex_bateria", "d_iphone", "e_mobile", "mobile_app"),
    ent("weather.casa", "d_met", "e_met", "met"),
    ent("sensor.antigo_sensor_chuva", None, None, "template"),
    ent("automation.luz_da_varanda_ao_anoitecer", None, None, "automation"),
    ent("automation.cafe_da_manha", None, None, "automation"),
    ent("automation.alerta_porta_aberta", None, None, "automation"),
    ent("automation.teste_antigo", None, None, "automation"),
    ent("script.boa_noite", None, None, "script"),
]

STATES = [
    st("light.luz_da_sala", "on", friendly_name="Luz da sala", brightness=180),
    st("light.varanda", "off", friendly_name="Luz varanda"),
    st("binary_sensor.porta_cozinha", "off", friendly_name="Porta cozinha", device_class="door"),
    st("sensor.porta_cozinha_bateria", "12", friendly_name="Porta cozinha bateria", device_class="battery", unit_of_measurement="%"),
    st("sensor.quarto_temperatura", "23.4", friendly_name="Temperatura quarto", device_class="temperature", unit_of_measurement="°C"),
    st("sensor.quarto_bateria", "87", friendly_name="Termômetro quarto bateria", device_class="battery", unit_of_measurement="%"),
    st("switch.tomada_cafeteira", "unavailable", friendly_name="Tomada cafeteira"),
    st("sensor.tomada_cafeteira_potencia", "unavailable", friendly_name="Tomada cafeteira potência", unit_of_measurement="W"),
    st("device_tracker.iphone_do_alex", "home", friendly_name="iPhone do Alex"),
    st("sensor.iphone_do_alex_bateria", "64", friendly_name="iPhone do Alex bateria", device_class="battery", unit_of_measurement="%"),
    st("weather.casa", "sunny", friendly_name="Casa", temperature=27),
    st("sensor.antigo_sensor_chuva", "unavailable", friendly_name="Sensor chuva", restored=True),
    st("sensor.temperatura_piscina_media", "26.0", friendly_name="Temperatura piscina média", unit_of_measurement="°C"),
    st("input_boolean.piscina_modo_ferias", "off", friendly_name="Piscina modo férias"),
    st("person.alex", "home", friendly_name="Alex"),
    st("sun.sun", "above_horizon", friendly_name="Sol"),
    st("automation.luz_da_varanda_ao_anoitecer", "on", friendly_name="Luz da varanda ao anoitecer", id="1700000000001",
       last_triggered=iso(0.6), mode="single"),
    st("automation.cafe_da_manha", "on", friendly_name="Café da manhã", id="1700000000002", last_triggered=iso(1), mode="single"),
    st("automation.alerta_porta_aberta", "on", friendly_name="Alerta porta aberta", id="1700000000003", last_triggered=None, mode="restart"),
    st("automation.teste_antigo", "off", friendly_name="Teste antigo", id="1700000000004", last_triggered=iso(200), mode="single"),
    st("automation.portao_noturno", "unavailable", friendly_name="Portão noturno", id="1700000000009"),
    st("automation.piscina_liga_bomba", "unavailable", friendly_name="Piscina liga bomba", id="piscina_bomba"),
    st("automation.velha_apagada", "unavailable", friendly_name="Velha apagada", restored=True,
       supported_features=0),
    st("script.boa_noite", "off", friendly_name="Boa noite", last_triggered=iso(3)),
    st("scene.cinema", "unknown", friendly_name="Cinema", entity_id=["light.luz_da_sala", "light.varanda"]),
    st("update.home_assistant_core_update", "on", friendly_name="Home Assistant Core Update", title="Home Assistant Core",
       installed_version="2026.11.1", latest_version="2026.11.3"),
    st("update.hacs_update", "off", friendly_name="HACS update", title="HACS", installed_version="2.0.1", latest_version="2.0.1"),
]

AUTOMATION_CONFIGS = {
    "automation.luz_da_varanda_ao_anoitecer": {
        "id": "1700000000001", "alias": "Luz da varanda ao anoitecer", "description": "Acende a varanda no pôr do sol",
        "triggers": [{"trigger": "sun", "event": "sunset", "offset": "-00:15:00"}],
        "actions": [{"action": "light.turn_on", "target": {"entity_id": "light.varanda"}}], "mode": "single"},
    "automation.cafe_da_manha": {
        "id": "1700000000002", "alias": "Café da manhã", "description": "",
        "triggers": [{"trigger": "time", "at": "06:30:00"}],
        "conditions": [{"condition": "time", "weekday": ["mon", "tue", "wed", "thu", "fri"]}],
        "actions": [{"action": "switch.turn_on", "target": {"entity_id": "switch.tomada_cafeteira"}},
                    {"delay": "00:20:00"},
                    {"action": "switch.turn_off", "target": {"entity_id": "switch.tomada_cafeteira"}}], "mode": "single"},
    "automation.alerta_porta_aberta": {
        "id": "1700000000003", "alias": "Alerta porta aberta",
        "triggers": [{"trigger": "device", "device_id": "d_sensor_porta", "domain": "zha", "type": "opened"},
                     {"trigger": "state", "entity_id": "binary_sensor.porta_lavanderia", "to": "on", "for": "00:05:00"}],
        "actions": [{"action": "notify.mobile_app_iphone_do_alex", "data": {"message": "Porta aberta!"}}], "mode": "restart"},
    "automation.teste_antigo": {
        "id": "1700000000004", "alias": "Teste antigo",
        "triggers": [{"trigger": "state", "entity_id": "sensor.antigo_sensor_chuva"}],
        "actions": [{"action": "light.toggle", "entity_id": "light.luz_da_sala"}], "mode": "single"},
}
SCRIPT_CONFIGS = {
    "script.boa_noite": {"alias": "Boa noite", "description": "Desliga tudo para dormir",
                         "sequence": [{"action": "light.turn_off", "target": {"entity_id": ["light.luz_da_sala", "light.varanda"]}},
                                      {"scene": "scene.cinema"}]},
}

WS_RESULTS = {
    "get_config": {"location_name": "Casa do Alex", "version": "2026.11.1", "time_zone": "America/Sao_Paulo",
                   "unit_system": {"temperature": "°C"}, "language": "pt-BR", "country": "BR", "currency": "BRL",
                   "components": ["hue", "zha", "met", "automation", "script", "hacs"], "installation_type": "Home Assistant OS"},
    "get_states": STATES,
    "config_entries/get": CONFIG_ENTRIES,
    "config/device_registry/list": DEVICES,
    "config/entity_registry/list": ENTITIES,
    "config/area_registry/list": AREAS,
    "config/floor_registry/list": FLOORS,
    "config/label_registry/list": [],
    "repairs/list_issues": {"issues": [
        {"domain": "homeassistant", "issue_id": "deprecated_yaml_mqtt_statestream", "severity": "warning",
         "translation_key": "deprecated_yaml", "translation_placeholders": {"integration": "mqtt_statestream"},
         "learn_more_url": "https://www.home-assistant.io/integrations/mqtt_statestream", "ignored": False, "dismissed_version": None},
        {"domain": "automation", "issue_id": "automation.portao_noturno_validation_failed_schema", "severity": "error",
         "translation_key": "validation_failed_schema", "ignored": False, "dismissed_version": None,
         "translation_placeholders": {"entity_id": "automation.portao_noturno", "name": "Portão noturno",
                                      "error": "Unknown device 'a1b2c3'", "edit": "/config/automation/edit/1700000000009"}}]},
    "system_log/list": [
        {"name": "homeassistant.components.tuya", "level": "ERROR", "message": ["Error connecting to Tuya cloud: timeout"], "count": 48},
        {"name": "custom_components.hacs", "level": "WARNING", "message": ["Rate limit reached"], "count": 3},
        {"name": "homeassistant.components.automation", "level": "ERROR", "count": 1,
         "message": ["Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: "
                     "extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state'"]},
    ],
    "manifest/list": [
        {"domain": "hue", "name": "Philips Hue", "iot_class": "local_push", "is_built_in": True},
        {"domain": "zha", "name": "Zigbee Home Automation", "iot_class": "local_polling", "is_built_in": True},
        {"domain": "tuya", "name": "Tuya", "iot_class": "cloud_push", "is_built_in": True},
        {"domain": "met", "name": "Meteorologisk institutt (Met.no)", "iot_class": "cloud_polling", "is_built_in": True},
        {"domain": "cast", "name": "Google Cast", "iot_class": "local_polling", "is_built_in": True},
        {"domain": "hacs", "name": "HACS", "iot_class": "cloud_polling", "is_built_in": False, "version": "2.0.1"},
        {"domain": "mobile_app", "name": "Mobile App", "iot_class": "local_push", "is_built_in": True},
    ],
    "recorder/info": {"backlog": 0, "recording": True, "migration_in_progress": False},
    "lovelace/dashboards/list": [{"id": "energia", "url_path": "dashboard-energia", "title": "Energia", "mode": "storage"}],
    "hacs/repositories/list": [
        {"id": "172733314", "name": "HACS", "full_name": "hacs/integration", "category": "integration", "domain": "hacs",
         "installed": True, "installed_version": "2.0.1"},
        {"id": "146194325", "name": "button-card", "full_name": "custom-cards/button-card", "category": "plugin",
         "installed": True, "installed_version": "4.1.2"},
        {"id": "190927524", "name": "mini-graph-card", "full_name": "kalkih/mini-graph-card", "category": "plugin",
         "installed": True, "installed_version": "0.12.1"},
        {"id": "203450950", "name": "Localtuya", "full_name": "rospogrigio/localtuya", "category": "integration",
         "domain": "localtuya", "installed": True, "installed_version": "5.2.1"},
        {"id": "999", "name": "Não instalado", "full_name": "x/y", "category": "plugin", "installed": False},
    ],
    "repairs/ignore_issue": None,
    "config/entity_registry/remove": None,
    "call_service": {"context": {}},
    "hacs/repository/remove": None,
}
LOVELACE = {
    None: {"views": [{"title": "Casa", "cards": [
        {"type": "entities", "entities": ["light.luz_da_sala", "sensor.quarto_temperatura"]},
        {"type": "custom:button-card", "entity": "switch.tomada_cafeteira"}]}]},
    "dashboard-energia": {"views": [{"title": "Energia", "cards": [{"type": "energy-usage-graph"}]}]},
}
CALLS: list = []

SUPERVISOR = {
    "/core/info": {"version": "2026.11.1", "version_latest": "2026.11.3", "update_available": True, "machine": "green"},
    "/supervisor/info": {"version": "2026.11.2", "healthy": True, "supported": True},
    "/os/info": {"version": "16.3", "board": "green", "update_available": False},
    "/host/info": {"hostname": "homeassistant", "operating_system": "Home Assistant OS 16.3",
                   "disk_total": 28.0, "disk_used": 24.6, "disk_free": 3.4},
    "/info": {"supported": True, "hassos": "16.3", "type": "Home Assistant OS", "machine": "green", "arch": "aarch64"},
    "/addons": {"addons": [
        {"name": "Mosquitto broker", "slug": "core_mosquitto", "version": "6.4.1", "version_latest": "6.4.1",
         "update_available": False, "state": "started"},
        {"name": "Samba share", "slug": "core_samba", "version": "12.3.2", "version_latest": "12.4.0",
         "update_available": True, "state": "started"},
        {"name": "File editor", "slug": "core_configurator", "version": "5.8.0", "version_latest": "5.8.0",
         "update_available": False, "state": "stopped"},
        {"name": "Guardian", "slug": "local_guardian", "version": "0.1.0", "version_latest": "0.1.0",
         "update_available": False, "state": "started"}]},
    "/backups": {"backups": [
        {"slug": "a1", "name": "Automático", "date": iso(12), "type": "full", "location": None, "locations": [None]}]},
    "/resolution/info": {"unsupported": [], "unhealthy": [], "issues": [], "suggestions": [
        {"uuid": "abc123", "type": "clear_full_backup", "context": "system", "reference": None}]},
    "/network/info": {"interfaces": []},
}
ADDON_INFO = {
    "core_mosquitto": {"boot": "auto", "auto_update": True},
    "core_samba": {"boot": "auto", "auto_update": False},
    "local_guardian": {"boot": "auto", "auto_update": False},
}


CORE_LOG = """\x1b[33m2026-11-29 22:00:01.101 WARNING (MainThread) [homeassistant.loader] We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems\x1b[0m
2026-11-29 22:00:05.200 WARNING (MainThread) [homeassistant.components.recorder] Ended unfinished session (id=41 from 2026-11-28 10:00:00)
2026-11-29 22:01:00.000 ERROR (MainThread) [homeassistant.components.tuya] Error setting up entry Tuya for tuya
Traceback (most recent call last):
  File "/usr/src/homeassistant/homeassistant/config_entries.py", line 600, in async_setup
TimeoutError
2026-11-29 22:02:00.000 WARNING (MainThread) [homeassistant.components.http.ban] Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'.
2026-11-29 22:03:00.000 WARNING (MainThread) [homeassistant.components.http.ban] Login attempt or request with invalid authentication from 203.0.113.9 (203.0.113.9). Requested URL: '/auth/token'.
2026-11-29 22:03:30.000 ERROR (MainThread) [homeassistant.components.automation] Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia
2026-11-29 22:04:00.000 ERROR (MainThread) [homeassistant.components.automation.alerta_porta_aberta] Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found
2026-11-29 22:05:00.000 WARNING (MainThread) [homeassistant.helpers.template] Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}'
2026-11-29 22:06:00.000 WARNING (MainThread) [homeassistant.util.loop] Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py, line 40
2026-11-29 22:07:00.000 ERROR (MainThread) [custom_components.meu_inversor] Coisa estranha que ninguém conhece: código 77
2026-11-29 22:08:00.000 ERROR (MainThread) [custom_components.meu_inversor] Coisa estranha que ninguém conhece: código 78
2026-11-29 22:09:00.000 INFO (MainThread) [homeassistant.core] Starting Home Assistant
"""
SUPERVISOR_LOG = """2026-11-29 22:21:08.101-03:00 WARNING (SyncWorker_1) [supervisor.apps.validate] App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead.
2026-11-29 22:21:08.101-03:00 WARNING (SyncWorker_1) [supervisor.apps.validate] App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386']
2026-11-29 22:21:13.845-03:00 INFO (MainThread) [supervisor.docker.app] Starting build for local/amd64-addon-guardian:0.1.0
"""
MQTT_LOG = """2026-11-29 21:00:00 ERROR (MainThread) [mosquitto] OOM: Out of memory while handling client
"""
LOGS = {"/core/logs": CORE_LOG, "/supervisor/logs": SUPERVISOR_LOG, "/addons/core_mosquitto/logs": MQTT_LOG,
        "/addons/core_samba/logs": "", "/addons/local_guardian/logs": ""}


def _authorized(request: web.Request) -> bool:
    return request.headers.get("Authorization") == f"Bearer {TOKEN}"


async def supervisor_handler(request: web.Request) -> web.Response:
    if not _authorized(request):
        return web.json_response({"result": "error", "message": "Unauthorized"}, status=401)
    path = request.path
    if request.method in ("POST", "DELETE"):
        CALLS.append((request.method, path))
        return web.json_response({"result": "ok", "data": {}})
    if path in LOGS:
        return web.Response(text=LOGS[path])
    if path.startswith("/addons/") and path.endswith("/info"):
        slug = path.split("/")[2]
        return web.json_response({"result": "ok", "data": ADDON_INFO.get(slug, {})})
    if path in SUPERVISOR:
        return web.json_response({"result": "ok", "data": SUPERVISOR[path]})
    return web.json_response({"result": "error"}, status=404)


async def websocket_handler(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    await ws.send_json({"type": "auth_required", "ha_version": "2026.11.1"})
    auth = await ws.receive_json()
    if auth.get("access_token") != TOKEN:
        await ws.send_json({"type": "auth_invalid", "message": "Invalid access token"})
        await ws.close()
        return ws
    await ws.send_json({"type": "auth_ok", "ha_version": "2026.11.1"})
    async for msg in ws:
        if msg.type != WSMsgType.TEXT:
            continue
        data = json.loads(msg.data)
        mtype, mid = data.get("type"), data.get("id")
        # um evento intercalado, como o HA real pode mandar
        await ws.send_json({"id": 999, "type": "event", "event": {}})
        if mtype in ("call_service", "config/entity_registry/remove", "hacs/repository/remove", "repairs/ignore_issue"):
            CALLS.append(("ws", data))
        if mtype in WS_RESULTS:
            await ws.send_json({"id": mid, "type": "result", "success": True, "result": WS_RESULTS[mtype]})
        elif mtype == "lovelace/config":
            await ws.send_json({"id": mid, "type": "result", "success": True, "result": LOVELACE.get(data.get("url_path"))})
            continue
        elif mtype in ("automation/config", "script/config"):
            source = AUTOMATION_CONFIGS if mtype.startswith("automation") else SCRIPT_CONFIGS
            cfg = source.get(data.get("entity_id"))
            if cfg is None:
                await ws.send_json({"id": mid, "type": "result", "success": False,
                                    "error": {"code": "not_found", "message": "Entity not found"}})
            else:
                await ws.send_json({"id": mid, "type": "result", "success": True, "result": {"config": cfg}})
        else:
            await ws.send_json({"id": mid, "type": "result", "success": False,
                                "error": {"code": "unknown_command", "message": "Unknown command."}})
    return ws


def make_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/core/websocket", websocket_handler)
    app.router.add_route("*", "/{tail:.*}", supervisor_handler)
    return app


if __name__ == "__main__":
    web.run_app(make_app(), host="127.0.0.1", port=8765)
