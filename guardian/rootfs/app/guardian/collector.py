"""Coleta de dados do Home Assistant via WebSocket API e Supervisor API.

Dentro do add-on, o Supervisor injeta a variável SUPERVISOR_TOKEN e expõe:
  - http://supervisor/...                 -> Supervisor API
  - ws://supervisor/core/websocket        -> WebSocket API do Home Assistant Core
"""
from __future__ import annotations

import asyncio
import logging
import os
from datetime import datetime, timezone
from typing import Any

import aiohttp

from .yaml_config import read_config

_LOGGER = logging.getLogger(__name__)

DEFAULT_SUPERVISOR_URL = "http://supervisor"
S6_ENV_DIR = "/run/s6/container_environment"


def find_token() -> str:
    """Token do Supervisor: variável de ambiente ou, como reserva, o ambiente salvo pelo s6-overlay."""
    for name in ("SUPERVISOR_TOKEN", "HASSIO_TOKEN"):
        if os.environ.get(name):
            return os.environ[name]
        path = os.path.join(S6_ENV_DIR, name)
        try:
            with open(path, encoding="utf-8") as fh:
                token = fh.read().strip()
            if token:
                return token
        except OSError:
            continue
    return ""

# Comandos WebSocket simples (sem parâmetros) -> chave no snapshot
WS_COMMANDS: dict[str, str] = {
    "config": "get_config",
    "states": "get_states",
    "config_entries": "config_entries/get",
    "devices": "config/device_registry/list",
    "entities": "config/entity_registry/list",
    "areas": "config/area_registry/list",
    "floors": "config/floor_registry/list",
    "labels": "config/label_registry/list",
    "repairs": "repairs/list_issues",
    "system_log": "system_log/list",
    "manifests": "manifest/list",
    "recorder": "recorder/info",
}

# Endpoints da Supervisor API -> chave no snapshot
SUPERVISOR_ENDPOINTS: dict[str, str] = {
    "core_info": "/core/info",
    "supervisor_info": "/supervisor/info",
    "os_info": "/os/info",
    "host_info": "/host/info",
    "info": "/info",
    "addons": "/addons",
    "backups": "/backups",
    "resolution": "/resolution/info",
    "network": "/network/info",
}


class WSError(Exception):
    """Erro retornado por um comando WebSocket."""


class HAWebSocket:
    """Cliente mínimo da WebSocket API do Home Assistant."""

    def __init__(self, session: aiohttp.ClientSession, url: str, token: str) -> None:
        self._session = session
        self._url = url
        self._token = token
        self._ws: aiohttp.ClientWebSocketResponse | None = None
        self._id = 0

    async def connect(self) -> None:
        self._ws = await self._session.ws_connect(self._url, max_msg_size=0, heartbeat=30)
        msg = await self._ws.receive_json()
        if msg.get("type") != "auth_required":
            raise WSError(f"Resposta inesperada na conexão: {msg}")
        await self._ws.send_json({"type": "auth", "access_token": self._token})
        msg = await self._ws.receive_json()
        if msg.get("type") != "auth_ok":
            raise WSError(f"Falha na autenticação: {msg.get('message', msg)}")
        _LOGGER.info("Conectado ao Home Assistant %s", msg.get("ha_version"))

    async def call(self, msg_type: str, **kwargs: Any) -> Any:
        assert self._ws is not None
        self._id += 1
        msg_id = self._id
        await self._ws.send_json({"id": msg_id, "type": msg_type, **kwargs})
        while True:
            msg = await self._ws.receive_json()
            if msg.get("id") != msg_id or msg.get("type") != "result":
                continue  # ignora eventos e respostas fora de ordem
            if not msg.get("success"):
                err = msg.get("error", {})
                raise WSError(f"{msg_type}: {err.get('code')} {err.get('message')}")
            return msg.get("result")

    async def close(self) -> None:
        if self._ws is not None:
            await self._ws.close()


class Collector:
    """Monta um snapshot completo (dict serializável em JSON) da instalação."""

    def __init__(self, token: str | None = None, supervisor_url: str | None = None,
                 config_dir: str = "/homeassistant", log_lines: int = 2000) -> None:
        self.token = token or find_token()
        self.supervisor_url = (supervisor_url or os.environ.get("GUARDIAN_SUPERVISOR_URL")
                               or DEFAULT_SUPERVISOR_URL).rstrip("/")
        self.config_dir = config_dir
        self.log_lines = log_lines
        if not self.token:
            raise RuntimeError("SUPERVISOR_TOKEN não encontrado. O add-on precisa de homeassistant_api/hassio_api.")

    @property
    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}

    async def collect(self) -> dict[str, Any]:
        snapshot: dict[str, Any] = {
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "errors": {},
        }
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=120)) as session:
            await self._collect_supervisor(session, snapshot)
            await self._collect_websocket(session, snapshot)
        snapshot["files"] = self._collect_files()
        return snapshot

    # --- Supervisor -------------------------------------------------------
    async def _supervisor_get(self, session: aiohttp.ClientSession, path: str) -> Any:
        async with session.get(self.supervisor_url + path, headers=self._headers) as resp:
            resp.raise_for_status()
            if resp.content_type == "application/json":
                body = await resp.json()
                return body.get("data", body)
            return await resp.text()

    async def _collect_supervisor(self, session: aiohttp.ClientSession, snap: dict) -> None:
        async def fetch(key: str, path: str) -> None:
            try:
                snap[key] = await self._supervisor_get(session, path)
            except Exception as err:  # noqa: BLE001 - registrar e seguir
                snap["errors"][key] = str(err)
                _LOGGER.warning("Falha ao coletar %s: %s", path, err)

        await asyncio.gather(*(fetch(k, p) for k, p in SUPERVISOR_ENDPOINTS.items()))

        # Detalhes de cada add-on instalado (versão, update, estado)
        addons = (snap.get("addons") or {}).get("addons", [])
        details: dict[str, Any] = {}

        async def addon_info(slug: str) -> None:
            try:
                details[slug] = await self._supervisor_get(session, f"/addons/{slug}/info")
            except Exception as err:  # noqa: BLE001
                snap["errors"][f"addon:{slug}"] = str(err)

        await asyncio.gather(*(addon_info(a["slug"]) for a in addons if a.get("slug")))
        snap["addon_details"] = details

        # Logs em texto: Core, Supervisor e cada add-on em execução
        n = max(100, int(self.log_lines))
        targets = {"core": "/core/logs", "supervisor": "/supervisor/logs"}
        for a in addons:
            if a.get("slug") and a.get("state") == "started":
                targets[f"addon:{a['slug']}"] = f"/addons/{a['slug']}/logs"
        logs: dict[str, list[str]] = {}

        async def fetch_log(key: str, path: str) -> None:
            try:
                async with session.get(self.supervisor_url + path, headers={
                        **self._headers, "Accept": "text/plain", "Range": f"entries=:-{n - 1}:{n}"}) as resp:
                    resp.raise_for_status()
                    logs[key] = (await resp.text(errors="replace")).splitlines()[-n:]
            except Exception as err:  # noqa: BLE001
                snap["errors"][f"logs:{key}"] = str(err)

        await asyncio.gather(*(fetch_log(k, p) for k, p in targets.items()))
        snap["logs"] = logs

    # --- WebSocket --------------------------------------------------------
    async def _collect_websocket(self, session: aiohttp.ClientSession, snap: dict) -> None:
        ws_url = self.supervisor_url.replace("http", "ws", 1) + "/core/websocket"
        ws = HAWebSocket(session, ws_url, self.token)
        try:
            await ws.connect()
        except Exception as err:  # noqa: BLE001
            snap["errors"]["websocket"] = str(err)
            _LOGGER.error("Não foi possível conectar ao WebSocket: %s", err)
            return
        try:
            for key, cmd in WS_COMMANDS.items():
                try:
                    snap[key] = await ws.call(cmd)
                except Exception as err:  # noqa: BLE001
                    snap["errors"][key] = str(err)
                    _LOGGER.warning("Comando %s falhou: %s", cmd, err)
            # Normaliza: repairs/list_issues retorna {"issues": [...]}
            if isinstance(snap.get("repairs"), dict):
                snap["repairs"] = snap["repairs"].get("issues", [])

            await self._collect_dashboards(ws, snap)
            try:
                snap["hacs"] = await ws.call("hacs/repositories/list")
            except Exception as err:  # noqa: BLE001 - HACS pode não estar instalado
                snap["errors"]["opcional:hacs"] = str(err)
            # Opcionais: validação de estatísticas, pipelines do Assist e lista de ações (para checar painéis)
            for key, cmd in (("statistics_issues", "recorder/validate_statistics"),
                             ("assist_pipelines", "assist_pipeline/pipeline/list"),
                             ("services", "get_services")):
                try:
                    snap[key] = await ws.call(cmd)
                except Exception as err:  # noqa: BLE001
                    snap["errors"][f"opcional:{key}"] = str(err)
            try:  # backups com os locais (agentes) de cada um: local, NAS, Home Assistant Cloud...
                snap["backup_info"] = await ws.call("backup/info")
            except Exception as err:  # noqa: BLE001 - HA antigo sem a integração backup nova
                snap["errors"]["opcional:backup_info"] = str(err)

            states = snap.get("states") or []
            snap["automation_configs"] = await self._fetch_configs(ws, states, "automation", snap)
            snap["script_configs"] = await self._fetch_configs(ws, states, "script", snap)
        finally:
            await ws.close()

    @staticmethod
    async def _collect_dashboards(ws: HAWebSocket, snap: dict) -> None:
        dashboards = [{"url_path": None, "title": "Visão geral (padrão)", "mode": "storage"}]
        try:
            dashboards += [{"url_path": d.get("url_path"), "title": d.get("title"), "mode": d.get("mode")}
                           for d in await ws.call("lovelace/dashboards/list")]
        except Exception as err:  # noqa: BLE001
            snap["errors"]["opcional:dashboards"] = str(err)
        for d in dashboards:
            try:
                d["config"] = await ws.call("lovelace/config", url_path=d["url_path"], force=False)
            except Exception as err:  # noqa: BLE001 - painel automático não tem config salva
                d["config"] = None
                d["error"] = str(err)
        snap["dashboards"] = dashboards

    @staticmethod
    async def _fetch_configs(ws: HAWebSocket, states: list, domain: str, snap: dict) -> dict:
        configs: dict[str, Any] = {}
        for st in states:
            entity_id = st.get("entity_id", "")
            if not entity_id.startswith(f"{domain}."):
                continue
            try:
                res = await ws.call(f"{domain}/config", entity_id=entity_id)
                configs[entity_id] = res.get("config") if isinstance(res, dict) else res
            except Exception as err:  # noqa: BLE001 - YAML sem id não tem config acessível
                snap["errors"][f"{domain}_config:{entity_id}"] = str(err)
        return configs

    # --- Arquivos de configuração (somente leitura) -----------------------
    def _collect_files(self) -> dict[str, Any]:
        info: dict[str, Any] = {"config_dir_available": os.path.isdir(self.config_dir)}
        if not info["config_dir_available"]:
            return info
        sizes = {}
        for name in ("home-assistant_v2.db", "home-assistant.log", "configuration.yaml",
                     "automations.yaml", "scripts.yaml", "scenes.yaml", "secrets.yaml"):
            path = os.path.join(self.config_dir, name)
            if os.path.isfile(path):
                sizes[name] = os.path.getsize(path)
        info["sizes"] = sizes
        custom = os.path.join(self.config_dir, "custom_components")
        info["custom_components"] = sorted(
            d for d in os.listdir(custom)
            if os.path.isdir(os.path.join(custom, d)) and not d.startswith(("_", "."))
        ) if os.path.isdir(custom) else []
        # Arquivos em www/ ficam públicos em /local/ (sem login): lista nomes e tamanhos
        www = os.path.join(self.config_dir, "www")
        public: list[dict[str, Any]] = []
        if os.path.isdir(www):
            for dirpath, dirnames, filenames in os.walk(www):
                dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "community"]
                for fn in filenames:
                    p = os.path.join(dirpath, fn)
                    try:
                        public.append({"path": os.path.relpath(p, www).replace(os.sep, "/"), "size": os.path.getsize(p)})
                    except OSError:
                        continue
                    if len(public) >= 2000:
                        break
        info["www"] = public
        try:
            info["yaml"] = read_config(self.config_dir)
        except Exception as err:  # noqa: BLE001
            info["yaml"] = {"available": False, "errors": [str(err)]}
        return info
