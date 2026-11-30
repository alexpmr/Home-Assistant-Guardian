"""Ações de correção oferecidas no relatório e executadas pelo painel.

Cada ação é gerada pela análise (nunca vem do navegador): o painel só envia o id de
uma ação que existe na última varredura, e o servidor executa a especificação
guardada aqui. Ações destrutivas exigem confirmação explícita.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Any

import aiohttp

KINDS = {"ws", "ws_multi", "core_rest", "supervisor"}


@dataclass
class Action:
    label: str                 # texto do botão
    kind: str                  # ws | core_rest | supervisor
    payload: dict[str, Any]    # ws: mensagem; ws_multi: {"messages": [...]}; rest: {"method", "path", "json"}
    command: str               # equivalente para fazer à mão (CLI, YAML ou caminho na interface)
    destructive: bool = False
    confirm: str = ""          # texto da confirmação (destrutivas)
    id: str = field(default="")

    def __post_init__(self) -> None:
        if self.kind not in KINDS:
            raise ValueError(self.kind)
        if not self.id:
            raw = json.dumps([self.kind, self.payload], sort_keys=True, default=str)
            self.id = hashlib.sha1(raw.encode()).hexdigest()[:12]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# --- Fábricas para as ações usadas pelo analisador -------------------------------------
def reload_entry(entry_id: str, title: str) -> Action:
    return Action(f"Recarregar {title}", "core_rest",
                  {"method": "POST", "path": f"/api/config/config_entries/entry/{entry_id}/reload"},
                  f"Configurações > Dispositivos e serviços > {title} > ⋮ > Recarregar")


def delete_entry(entry_id: str, title: str) -> Action:
    return Action(f"Remover {title}", "core_rest",
                  {"method": "DELETE", "path": f"/api/config/config_entries/entry/{entry_id}"},
                  f"Configurações > Dispositivos e serviços > {title} > ⋮ > Excluir",
                  destructive=True,
                  confirm=f"Remover a integração '{title}' e todos os seus dispositivos e entidades? Não dá para desfazer.")


def remove_entity(entity_id: str) -> Action:
    return Action(f"Remover {entity_id}", "ws", {"type": "config/entity_registry/remove", "entity_id": entity_id},
                  f"Configurações > Entidades > {entity_id} > ⚙ > Excluir", destructive=True,
                  confirm=f"Remover a entidade órfã {entity_id} do registro?")


def remove_entities(entity_ids: list[str]) -> Action:
    return Action(f"Remover todas as {len(entity_ids)} entidades órfãs", "ws_multi",
                  {"messages": [{"type": "config/entity_registry/remove", "entity_id": e} for e in entity_ids]},
                  "Configurações > Entidades > filtro 'Não fornecida' > selecionar todas > Excluir selecionadas",
                  destructive=True, confirm=f"Remover as {len(entity_ids)} entidades órfãs do registro?")


def call_service(label: str, domain: str, service: str, data: dict | None = None,
                 target: dict | None = None, destructive: bool = False, confirm: str = "") -> Action:
    msg: dict[str, Any] = {"type": "call_service", "domain": domain, "service": service}
    if data:
        msg["service_data"] = data
    if target:
        msg["target"] = target
    yaml_lines = [f"action: {domain}.{service}"]
    if target:
        yaml_lines.append("target: " + json.dumps(target, ensure_ascii=False))
    if data:
        yaml_lines.append("data: " + json.dumps(data, ensure_ascii=False))
    return Action(label, "ws", msg, "Ferramentas do desenvolvedor > Ações:\n" + "\n".join(yaml_lines),
                  destructive=destructive, confirm=confirm)


def supervisor(label: str, method: str, path: str, command: str, body: dict | None = None,
               destructive: bool = False, confirm: str = "") -> Action:
    return Action(label, "supervisor", {"method": method, "path": path, "json": body}, command,
                  destructive=destructive, confirm=confirm)


def uninstall_addon(slug: str, name: str) -> Action:
    return supervisor(f"Desinstalar {name}", "POST", f"/addons/{slug}/uninstall", f"ha apps uninstall {slug}",
                      destructive=True, confirm=f"Desinstalar o add-on '{name}'? A configuração dele será apagada.")


def hacs_remove(repo_id: str, name: str) -> Action:
    return Action(f"Remover {name} do HACS", "ws", {"type": "hacs/repository/remove", "repository": repo_id},
                  f"HACS > {name} > ⋮ > Remover", destructive=True,
                  confirm=f"Remover '{name}' do HACS? Os arquivos serão apagados (reinicie o HA depois, se for integração).")


def ignore_repair(domain: str, issue_id: str, title: str) -> Action:
    return Action(f"Ignorar reparo {title}", "ws",
                  {"type": "repairs/ignore_issue", "domain": domain, "issue_id": issue_id, "ignore": True},
                  "Configurações > Reparos > ⋮ > Ignorar")


# --- Execução ---------------------------------------------------------------------------
async def execute(action: dict[str, Any], token: str, supervisor_url: str) -> dict[str, Any]:
    """Executa uma ação já validada. Retorna {"ok": bool, "message": str}."""
    from .collector import HAWebSocket  # evita import circular

    kind, payload = action["kind"], action["payload"]
    headers = {"Authorization": f"Bearer {token}"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=300)) as session:
        if kind in ("ws", "ws_multi"):
            ws = HAWebSocket(session, supervisor_url.replace("http", "ws", 1) + "/core/websocket", token)
            await ws.connect()
            done, errors = 0, []
            try:
                for msg in (payload["messages"] if kind == "ws_multi" else [payload]):
                    msg = dict(msg)
                    try:
                        await ws.call(msg.pop("type"), **msg)
                        done += 1
                    except Exception as err:  # noqa: BLE001 - segue com as outras
                        if kind == "ws":
                            raise
                        errors.append(str(err))
            finally:
                await ws.close()
            if errors:
                return {"ok": done > 0, "message": f"{done} feita(s), {len(errors)} falharam: {errors[0][:200]}"}
            return {"ok": True, "message": "Feito." if kind == "ws" else f"{done} feita(s)."}
        base = supervisor_url + ("/core" if kind == "core_rest" else "")
        async with session.request(payload["method"], base + payload["path"], headers=headers,
                                   json=payload.get("json")) as resp:
            text = await resp.text()
            if resp.status >= 400:
                return {"ok": False, "message": f"HTTP {resp.status}: {text[:300]}"}
            return {"ok": True, "message": "Feito."}
