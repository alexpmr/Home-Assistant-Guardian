"""Análise do snapshot: inventário, problemas e sugestões de melhoria."""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable

from . import actions as A
from .logs import analyze_logs, from_system_log, parse_log_lines, signature

SEVERITIES = ("critical", "warning", "suggestion", "info")
SEVERITY_LABEL = {
    "critical": "Crítico",
    "warning": "Alerta",
    "suggestion": "Sugestão",
    "info": "Informação",
}
SEVERITY_WEIGHT = {"critical": 8, "warning": 3, "suggestion": 1, "info": 0}

BAD_ENTRY_STATES = {"setup_error", "setup_retry", "not_loaded", "failed_unload", "migration_error"}
ENTRY_STATE_LABEL = {
    "loaded": "carregada",
    "setup_error": "erro de configuração",
    "setup_retry": "tentando novamente",
    "not_loaded": "não carregada",
    "failed_unload": "falha ao descarregar",
    "migration_error": "erro de migração",
}
# Domínios que não representam "coisas" e geram ruído nas checagens de indisponibilidade
NOISY_DOMAINS = {"automation", "script", "scene", "zone", "person", "sun", "update",
                 "input_boolean", "input_number", "input_select", "input_text",
                 "input_datetime", "input_button", "counter", "timer", "schedule", "conversation", "tts", "stt"}

ENTITY_RX = re.compile(r"\b([a-z_]+\.[a-z0-9_]+)\b")
DOMAIN_RX = re.compile(r"\[([a-z0-9_]+)\]")
# Tela do HA onde cada categoria de achado é resolvida (aberta a partir do painel)
CATEGORY_PAGES = {
    "Automações": ("Abrir Automações", "/config/automation/dashboard"),
    "Documentação": ("Abrir Automações", "/config/automation/dashboard"),
    "Scripts": ("Abrir Scripts", "/config/script/dashboard"),
    "Integrações": ("Abrir Dispositivos e serviços", "/config/integrations/dashboard"),
    "Integrações não usadas": ("Abrir Dispositivos e serviços", "/config/integrations/dashboard"),
    "Dispositivos": ("Abrir Dispositivos", "/config/devices/dashboard"),
    "Entidades": ("Abrir Entidades", "/config/entities"),
    "Baterias": ("Abrir Entidades", "/config/entities"),
    "Áreas": ("Abrir Áreas", "/config/areas/dashboard"),
    "Backups": ("Abrir Backups", "/config/backup"),
    "Reparos": ("Abrir Reparos", "/config/repairs"),
    "Supervisor": ("Abrir Reparos", "/config/repairs"),
    "Manutenção": ("Abrir Reparos", "/config/repairs"),
    "Sistema": ("Abrir Armazenamento", "/config/storage"),
    "Atualizações": ("Abrir Atualizações", "/config/updates"),
    "Banco de dados": ("Abrir Configurações > Sistema", "/config/system"),
    "Logs": ("Abrir Logs", "/config/logs"),
    "Desempenho": ("Abrir Logs", "/config/logs"),
    "Templates": ("Abrir Ferramentas > Modelo", "/developer-tools/template"),
    "Segurança": ("Abrir Logs", "/config/logs"),
    "Rede": ("Abrir Rede", "/config/network"),
    "Add-ons": ("Abrir Add-ons", "/hassio/dashboard"),
    "Itens sem uso": ("Abrir Add-ons", "/hassio/dashboard"),
    "Configuração YAML": ("Abrir Ferramentas > YAML", "/developer-tools/yaml"),
}


@dataclass
class Finding:
    severity: str
    category: str
    title: str
    detail: str = ""
    suggestion: str = ""
    items: list[str] = field(default_factory=list)
    actions: list[dict] = field(default_factory=list)
    links: list[dict] = field(default_factory=list)          # [{"label", "href"}] telas do HA ou documentação
    item_links: dict[str, str] = field(default_factory=dict)  # texto do item -> tela do HA onde se corrige
    item_details: dict[str, dict] = field(default_factory=dict)  # texto do item -> {erro, o que é, o que fazer, arquivo...}


@dataclass
class Options:
    unused_automation_days: int = 90
    battery_threshold: int = 20
    backup_max_age_days: int = 7
    db_size_warn_mb: int = 1024
    disk_free_warn_gb: float = 5.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Options":
        known = {k: data[k] for k in cls.__dataclass_fields__ if k in data}
        return cls(**known)


def _parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _walk_entity_ids(obj: Any) -> Iterable[str]:
    """Extrai todos os entity_id referenciados numa config de automação/script."""
    if isinstance(obj, dict):
        for key, val in obj.items():
            if key in ("entity_id", "entity_ids") or (key == "target" and isinstance(val, dict)):
                if key == "target":
                    yield from _walk_entity_ids(val)
                    continue
                vals = val if isinstance(val, list) else [val]
                for v in vals:
                    if isinstance(v, str):
                        for part in v.split(","):
                            part = part.strip()
                            if "." in part and "{" not in part and part not in ("all", "none"):
                                yield part
            else:
                yield from _walk_entity_ids(val)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_entity_ids(item)


def _as_list(value: Any) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def describe_trigger(trig: dict) -> str:
    kind = trig.get("trigger") or trig.get("platform") or "?"
    ents = ", ".join(_as_list(trig.get("entity_id")))
    parts = [kind]
    if ents:
        parts.append(ents)
    for key in ("to", "from", "at", "event_type", "above", "below", "event", "offset"):
        if key in trig:
            parts.append(f"{key}={trig[key]}")
    return " ".join(str(p) for p in parts)


def describe_action(act: dict) -> str:
    if "action" in act or "service" in act:
        svc = act.get("action") or act.get("service")
        target = act.get("target") or {}
        ents = ", ".join(_as_list(target.get("entity_id") or act.get("entity_id")))
        return f"{svc}{' → ' + ents if ents else ''}"
    for key, label in (("delay", "aguardar"), ("wait_template", "aguardar template"),
                       ("wait_for_trigger", "aguardar gatilho"), ("choose", "escolher"),
                       ("if", "se/então"), ("repeat", "repetir"), ("scene", "cena"),
                       ("event", "disparar evento"), ("variables", "variáveis"),
                       ("stop", "parar"), ("parallel", "paralelo"), ("sequence", "sequência")):
        if key in act:
            return label
    if "condition" in act:
        return f"condição {act['condition']}"
    if "device_id" in act:
        return f"ação de dispositivo ({act.get('type', '?')})"
    return "?"


class Analyzer:
    def __init__(self, snapshot: dict[str, Any], options: Options | None = None,
                 now: datetime | None = None) -> None:
        self.s = snapshot
        self.o = options or Options()
        self.now = now or _parse_dt(snapshot.get("collected_at")) or datetime.now(timezone.utc)
        self.findings: list[Finding] = []
        self._log_analysis: dict[str, Any] | None = None
        self._editable_ids: set[str] | None = None

        self.states = {st["entity_id"]: st for st in snapshot.get("states") or []}
        self.entities = snapshot.get("entities") or []
        self.entity_reg = {e["entity_id"]: e for e in self.entities}
        self.devices = {d["id"]: d for d in snapshot.get("devices") or []}
        self.areas = {a["area_id"]: a for a in snapshot.get("areas") or []}
        self.floors = {f["floor_id"]: f for f in snapshot.get("floors") or []}
        self.entries = {e["entry_id"]: e for e in snapshot.get("config_entries") or []}
        self.manifests = {m["domain"]: m for m in snapshot.get("manifests") or []}

    # ------------------------------------------------------------------
    def add(self, severity: str, category: str, title: str, detail: str = "",
            suggestion: str = "", items: Iterable[str] | None = None,
            actions: Iterable[A.Action] | None = None, links: Iterable[dict] | None = None,
            item_links: dict[str, str] | None = None, item_details: dict[str, dict] | None = None) -> None:
        self.findings.append(Finding(severity, category, title, detail, suggestion, list(items or []),
                                     [a.to_dict() for a in actions or []], list(links or []), dict(item_links or {}),
                                     dict(item_details or {})))

    def name_of(self, entity_id: str) -> str:
        st = self.states.get(entity_id)
        reg = self.entity_reg.get(entity_id) or {}
        name = (st or {}).get("attributes", {}).get("friendly_name") or reg.get("name") or reg.get("original_name")
        return f"{name} ({entity_id})" if name else entity_id

    def device_name(self, dev: dict) -> str:
        return dev.get("name_by_user") or dev.get("name") or dev.get("id", "?")

    def area_of_entity(self, entity_id: str) -> str | None:
        reg = self.entity_reg.get(entity_id) or {}
        if reg.get("area_id"):
            return reg["area_id"]
        dev = self.devices.get(reg.get("device_id") or "")
        return dev.get("area_id") if dev else None

    def entity_link(self, entity_id: str) -> str | None:
        """Tela do HA onde a entidade é editada/corrigida."""
        domain = entity_id.split(".")[0]
        attrs = (self.states.get(entity_id) or {}).get("attributes", {})
        if domain == "automation":
            # o editor só abre automações que estão no automations.yaml (as de packages/outros arquivos dão erro)
            if attrs.get("id") and str(attrs["id"]) in self.editable_automation_ids():
                return f"/config/automation/edit/{attrs['id']}"
            return None
        if domain == "script":
            return f"/config/script/edit/{entity_id.split('.', 1)[1]}"
        reg = self.entity_reg.get(entity_id) or {}
        if reg.get("device_id"):
            return f"/config/devices/device/{reg['device_id']}"
        if reg.get("config_entry_id") and reg["config_entry_id"] in self.entries:
            return f"/config/integrations/integration/{self.entries[reg['config_entry_id']]['domain']}"
        return None

    def editable_automation_ids(self) -> set[str]:
        if self._editable_ids is None:
            from .autodiag import _yaml_index
            yaml_info = (self.s.get("files") or {}).get("yaml") or {}
            self._editable_ids = {str(x["id"]) for x in _yaml_index(yaml_info)
                                  if x["id"] and x["path"].split("/")[-1] == "automations.yaml"}
            if not yaml_info.get("files"):  # YAML não lido: não dá para saber, mantém o link
                self._editable_ids = {str(st["attributes"].get("id")) for st in self.states.values()
                                      if st.get("attributes", {}).get("id")}
        return self._editable_ids

    def _enrich_links(self, f: Finding) -> None:
        """Todo achado ganha um caminho para a correção: links por item e, sem botão, a tela do HA."""
        for item in f.items:
            if item in f.item_links:
                continue
            href = None
            for eid in ENTITY_RX.findall(item):
                if eid in self.states or eid in self.entity_reg:
                    href = self.entity_link(eid)
                    if href:
                        break
            if not href:
                m = DOMAIN_RX.search(item)
                if m and (m.group(1) in self.manifests or any(e.get("domain") == m.group(1) for e in self.entries.values())):
                    href = f"/config/integrations/integration/{m.group(1)}"
            if href:
                f.item_links[item] = href
        if not any(l["href"].startswith("/") for l in f.links):
            page = CATEGORY_PAGES.get(f.category)
            if page:
                f.links.insert(0, {"label": page[0], "href": page[1]})

    # ------------------------------------------------------------------
    def run(self) -> dict[str, Any]:
        for check in (self.check_collection_errors, self.check_system, self.check_resolution,
                      self.check_repairs, self.check_integrations, self.check_devices,
                      self.check_entities, self.check_batteries, self.check_automations,
                      self.check_scripts, self.check_updates, self.check_backups,
                      self.check_logs, self.check_database, self.check_custom_components,
                      self.check_yaml_config, self.check_unused_integrations,
                      self.check_unused_addons, self.check_hacs, self.check_v06):
            try:
                check()
            except Exception as err:  # noqa: BLE001 - uma checagem não derruba o relatório
                self.add("info", "Guardian", f"Checagem {check.__name__} falhou", str(err))

        for f in self.findings:
            self._enrich_links(f)
        order = {s: i for i, s in enumerate(SEVERITIES)}
        self.findings.sort(key=lambda f: (order.get(f.severity, 9), f.category))
        counts = Counter(f.severity for f in self.findings)
        penalty = sum(SEVERITY_WEIGHT[f.severity] for f in self.findings)
        return {
            "generated_at": self.now.isoformat(),
            "ha_url": ((self.s.get("config") or {}).get("internal_url") or (self.s.get("config") or {}).get("external_url")
                       or "").rstrip("/"),
            "score": round(100 * math.exp(-penalty / 100)),  # decai suavemente, nunca negativo
            "counts": {s: counts.get(s, 0) for s in SEVERITIES},
            "findings": [asdict(f) for f in self.findings],
            "inventory": self.inventory(),
        }

    # --- Checagens -----------------------------------------------------
    def check_collection_errors(self) -> None:
        errs = self.s.get("errors") or {}
        main = {k: v for k, v in errs.items() if ":" not in k}
        if main:
            self.add("info", "Guardian", "Algumas informações não puderam ser coletadas",
                     "O relatório pode estar incompleto.", items=[f"{k}: {v}" for k, v in main.items()])

    def check_system(self) -> None:
        host = self.s.get("host_info") or {}
        free = host.get("disk_free")
        if isinstance(free, (int, float)) and free < self.o.disk_free_warn_gb:
            self.add("critical" if free < 1 else "warning", "Sistema",
                     f"Pouco espaço em disco: {free:.1f} GB livres de {host.get('disk_total', '?')} GB",
                     suggestion="Remova backups antigos, reduza o histórico do recorder (purge_keep_days) ou expanda o disco.")
        info = self.s.get("info") or {}
        if info.get("supported") is False:
            self.add("warning", "Sistema", "Instalação marcada como não suportada",
                     "Veja os motivos na seção Resolution Center.")

    def check_resolution(self) -> None:
        res = self.s.get("resolution") or {}
        if res.get("unhealthy"):
            self.add("critical", "Supervisor", "Sistema marcado como não saudável (unhealthy)",
                     items=res["unhealthy"], suggestion="Corrija os motivos listados; o Supervisor pode bloquear atualizações.")
        if res.get("unsupported"):
            self.add("warning", "Supervisor", "Motivos de instalação não suportada", items=res["unsupported"])
        issues = res.get("issues") or []
        if issues:
            self.add("warning", "Supervisor", f"{len(issues)} problema(s) no Resolution Center",
                     items=[f"{i.get('type')} ({i.get('context')}{': ' + i['reference'] if i.get('reference') else ''})" for i in issues])
        sugg = res.get("suggestions") or []
        if sugg:
            self.add("suggestion", "Supervisor", f"{len(sugg)} sugestão(ões) do Supervisor",
                     actions=[A.supervisor(f"Aplicar {s.get('type')}", "POST", f"/resolution/suggestion/{s['uuid']}",
                                           f"ha resolution suggestion apply {s['uuid']}")
                              for s in sugg if s.get("uuid")],
                     items=[f"{s.get('type')} ({s.get('context')}{': ' + s['reference'] if s.get('reference') else ''})" for s in sugg])

    def check_repairs(self) -> None:
        from .checks2 import repairs_grouped
        repairs_grouped(self)

    def check_integrations(self) -> None:
        bad, disabled = [], []
        bad_actions, disabled_actions = [], []
        bad_details: dict[str, dict] = {}
        bad_links: dict[str, str] = {}
        from .checks2 import entry_advice
        for e in self.entries.values():
            label = f"{e.get('title')} [{e.get('domain')}]"
            if e.get("source") == "ignore":
                continue  # descoberta ignorada fica not_loaded por definição: não é falha nem integração desativada
            if e.get("disabled_by"):
                disabled.append(label)
                disabled_actions.append(A.delete_entry(e["entry_id"], label))
            elif e.get("state") in BAD_ENTRY_STATES:
                bad_actions.append(A.reload_entry(e["entry_id"], label))
                reason = e.get("reason") or ""
                text = f"{label}: {ENTRY_STATE_LABEL.get(e['state'], e['state'])}{' — ' + reason if reason else ''}"
                bad.append(text)
                log_text = " ".join(g["example"] for g in self.log_analysis()["groups"] if g.get("component") == e.get("domain"))
                bad_details[text] = entry_advice(e, log_text)
                bad_links[text] = f"/config/integrations/integration/{e.get('domain')}"
        if bad:
            self.add("critical", "Integrações", f"{len(bad)} integração(ões) com falha", items=bad, actions=bad_actions,
                     item_details=bad_details, item_links=bad_links,
                     suggestion="Verifique credenciais/rede do dispositivo ou recarregue a integração.")
        if disabled:
            self.add("suggestion", "Integrações", f"{len(disabled)} integração(ões) desativada(s)", items=disabled,
                     actions=disabled_actions,
                     suggestion="Se não são mais usadas, remova-as para manter a instalação limpa.")
        ignored = [e for e in self.entries.values() if e.get("source") == "ignore"]
        if ignored:
            self.add("info", "Integrações", f"{len(ignored)} descoberta(s) ignorada(s)",
                     items=[f"{e.get('title')} [{e.get('domain')}]" for e in ignored])

    def check_devices(self) -> None:
        ents_by_dev: dict[str, list[str]] = defaultdict(list)
        for e in self.entities:
            if e.get("device_id") and not e.get("disabled_by"):
                ents_by_dev[e["device_id"]].append(e["entity_id"])

        offline, no_area, dev_links = [], [], {}
        for dev_id, dev in self.devices.items():
            if dev.get("disabled_by") or dev.get("entry_type") == "service":
                continue
            ents = [eid for eid in ents_by_dev.get(dev_id, []) if eid.split(".")[0] not in NOISY_DOMAINS]
            if ents and all((self.states.get(eid) or {}).get("state") == "unavailable" for eid in ents):
                label = f"{self.device_name(dev)} ({dev.get('manufacturer') or '?'} {dev.get('model') or ''})".strip()
                offline.append(label)
                dev_links[label] = f"/config/devices/device/{dev_id}"
            if not dev.get("area_id"):
                no_area.append(self.device_name(dev))
                dev_links[self.device_name(dev)] = f"/config/devices/device/{dev_id}"
        if offline:
            self.add("warning", "Dispositivos", f"{len(offline)} dispositivo(s) offline (todas as entidades indisponíveis)",
                     items=sorted(offline), item_links=dev_links, suggestion="Verifique energia, bateria ou conectividade; remova os que não existem mais.")
        if no_area:
            self.add("suggestion", "Dispositivos", f"{len(no_area)} dispositivo(s) sem área",
                     items=sorted(no_area), item_links=dev_links, suggestion="Atribuir áreas melhora painéis, Assist e automações por área.")
        if self.devices and not self.areas:
            self.add("suggestion", "Áreas", "Nenhuma área criada", suggestion="Crie áreas (cômodos) e agrupe-as em andares.")
        elif self.areas and not self.floors:
            self.add("info", "Áreas", "Nenhum andar (floor) definido",
                     suggestion="Andares permitem comandos como 'desligue as luzes do térreo'.")

    def check_entities(self) -> None:
        unavailable, orphaned, orphan_actions = [], [], []
        for eid, st in self.states.items():
            reg = self.entity_reg.get(eid) or {}
            if eid.split(".")[0] in NOISY_DOMAINS:
                continue
            if st.get("attributes", {}).get("restored"):
                orphaned.append(self.name_of(eid))
                if eid in self.entity_reg:
                    orphan_actions.append(A.remove_entity(eid))
            elif st.get("state") == "unavailable" and not reg.get("disabled_by"):
                unavailable.append(self.name_of(eid))
        if unavailable:
            self.add("warning", "Entidades", f"{len(unavailable)} entidade(s) indisponível(is)",
                     items=sorted(unavailable))
        if orphaned:
            self.add("warning", "Entidades", f"{len(orphaned)} entidade(s) órfã(s) (integração não fornece mais)",
                     items=sorted(orphaned),
                     actions=([A.remove_entities([a.payload["entity_id"] for a in orphan_actions])] if len(orphan_actions) > 1 else [])
                     + orphan_actions,
                     suggestion="Remova-as em Configurações > Entidades (status 'Não fornecida').")

        # Nomes duplicados confundem o Assist e os painéis
        names: dict[str, list[str]] = defaultdict(list)
        for eid, st in self.states.items():
            fn = st.get("attributes", {}).get("friendly_name")
            if fn:
                names[fn.strip().lower()].append(eid)
        dups = [f"{v[0] and self.states[v[0]]['attributes']['friendly_name']}: {', '.join(v)}"
                for v in names.values() if len(v) > 1]
        if dups:
            self.add("suggestion", "Entidades", f"{len(dups)} nome(s) amigável(is) duplicado(s)", items=sorted(dups),
                     suggestion="Nomes únicos evitam ambiguidade no Assist e em buscas.")

        disabled = [e for e in self.entities if e.get("disabled_by") == "user"]
        if len(disabled) > 50:
            self.add("info", "Entidades", f"{len(disabled)} entidades desativadas pelo usuário",
                     suggestion="Considere remover dispositivos/integrações que não usa.")

    def check_batteries(self) -> None:
        low = []
        for eid, st in self.states.items():
            attrs = st.get("attributes", {})
            if attrs.get("device_class") != "battery" or not eid.startswith("sensor."):
                continue
            try:
                val = float(st.get("state"))
            except (TypeError, ValueError):
                continue
            if val <= self.o.battery_threshold:
                low.append((val, f"{self.name_of(eid)}: {val:.0f}%"))
        if low:
            self.add("warning", "Baterias", f"{len(low)} bateria(s) abaixo de {self.o.battery_threshold}%",
                     items=[t for _, t in sorted(low)], suggestion="Troque as baterias antes que os dispositivos fiquem offline.")

    def _check_references(self, domain: str, configs: dict[str, Any]) -> list[str]:
        broken = []
        known = set(self.states) | set(self.entity_reg)
        for eid, cfg in configs.items():
            missing = sorted({r for r in _walk_entity_ids(cfg) if r not in known})
            if missing:
                broken.append(f"{self.name_of(eid)} → {', '.join(missing)}")
        return broken

    def check_automations(self) -> None:
        autos = {eid: st for eid, st in self.states.items() if eid.startswith("automation.")}
        configs = self.s.get("automation_configs") or {}
        if not autos:
            return
        self._check_unavailable_automations()
        self._check_duplicate_automation_ids()
        self._check_yaml_anchor_repeats()
        off = [self.name_of(e) for e, st in autos.items() if st.get("state") == "off"]
        if off:
            self.add("info", "Automações", f"{len(off)} automação(ões) desligada(s)", items=off,
                     suggestion="Se não são mais necessárias, apague-as.")

        never, stale = [], []
        for eid, st in autos.items():
            if st.get("state") != "on":
                continue
            last = _parse_dt(st.get("attributes", {}).get("last_triggered"))
            if last is None:
                never.append(self.name_of(eid))
            elif (self.now - last).days >= self.o.unused_automation_days:
                stale.append(f"{self.name_of(eid)} (última vez há {(self.now - last).days} dias)")
        if never:
            self.add("suggestion", "Automações", f"{len(never)} automação(ões) nunca disparada(s)", items=never,
                     suggestion="Confira se os gatilhos estão corretos ou se a automação ainda faz sentido.")
        if stale:
            self.add("suggestion", "Automações",
                     f"{len(stale)} automação(ões) sem disparar há mais de {self.o.unused_automation_days} dias", items=stale)

        broken = self._check_references("automation", configs)
        if broken:
            self.add("critical", "Automações", f"{len(broken)} automação(ões) referenciam entidades inexistentes",
                     items=broken, suggestion="Atualize os entity_id (provavelmente renomeados ou removidos).")

        no_id = [self.name_of(e) for e, st in autos.items() if not st.get("attributes", {}).get("id")]
        if no_id:
            self.add("suggestion", "Automações", f"{len(no_id)} automação(ões) sem 'id'", items=no_id,
                     suggestion="Sem id não dá para editar pela interface nem ver rastreamentos (traces).")
        no_desc = [self.name_of(e) for e, c in configs.items() if isinstance(c, dict) and not c.get("description")]
        if no_desc and len(no_desc) >= max(3, len(configs) // 2):
            self.add("suggestion", "Documentação", f"{len(no_desc)} automação(ões) sem descrição",
                     suggestion="Uma descrição curta explica o 'porquê' da automação para o futuro você.")
        device_triggers = [self.name_of(e) for e, c in configs.items()
                           if isinstance(c, dict) and any(isinstance(t, dict) and (t.get("trigger") or t.get("platform")) == "device"
                                                          for t in _as_list(c.get("triggers") or c.get("trigger")))]
        if device_triggers:
            self.add("suggestion", "Automações", f"{len(device_triggers)} automação(ões) usam gatilhos de dispositivo",
                     items=device_triggers,
                     suggestion="Gatilhos de estado (entity_id) são mais legíveis e sobrevivem à troca do dispositivo.")

    def _check_unavailable_automations(self) -> None:
        from .autodiag import diagnose
        raw = self.s.get("logs") or {}
        entries = parse_log_lines(raw.get("core") or [], "core") + from_system_log(self.s.get("system_log") or [])
        diag = diagnose(self.states, self.entity_reg, self.s.get("repairs") or [],
                        (self.s.get("files") or {}).get("yaml") or {}, entries, self.s.get("automation_configs") or {})

        def item(d: dict) -> str:
            return f"{d['name']} ({d['entity_id']})"

        def details(d: dict) -> dict:
            return {k: d.get(k) for k in ("error", "what", "fix", "file", "line", "snippet") if d.get(k)}

        broken = diag["broken"]
        if broken:
            links = {item(d): f"/config/automation/edit/{d['id']}" for d in broken if d["editable"]}
            with_err = sum(1 for d in broken if d.get("error"))
            self.add("critical", "Automações", f"{len(broken)} automação(ões) com erro de configuração",
                     detail=f"O erro exato e o que fazer aparecem em cada item ({with_err} com o erro encontrado nos reparos/logs).",
                     items=[item(d) for d in broken], item_links=links, item_details={item(d): details(d) for d in broken},
                     links=[{"label": "Recarregar automações", "href": "/developer-tools/yaml"}],
                     suggestion="Corrija cada uma (no editor, se estiver no automations.yaml, ou no arquivo indicado) e "
                                "recarregue as automações.")
        orphans = diag["orphans"]
        if orphans:
            acts = [A.remove_entity(d["entity_id"]) for d in orphans]
            if len(acts) > 1:
                acts.insert(0, A.remove_entities([d["entity_id"] for d in orphans]))
            self.add("warning", "Automações", f"{len(orphans)} automação(ões) que não existem mais (entidades órfãs)",
                     detail="A automação foi apagada, renomeada ou deixou de ser carregada, mas a entidade ficou no "
                            "registro e aparece como indisponível. Não há erro de configuração para corrigir.",
                     items=[item(d) for d in orphans], item_details={item(d): details(d) for d in orphans},
                     actions=acts, links=[{"label": "Abrir Entidades", "href": "/config/entities"}],
                     suggestion="Remova as entidades das automações que você não usa mais.")

    def _check_duplicate_automation_ids(self) -> None:
        from .autodiag import duplicate_ids
        dups = duplicate_ids((self.s.get("files") or {}).get("yaml") or {})
        if not dups:
            return
        items, details = [], {}
        for d in dups:
            label = f"id {d['id']}: " + " / ".join(f"{p['alias'] or '?'} ({p['path']}:{p['line']})" for p in d["places"])
            items.append(label)
            details[label] = {"what": "Duas automações usam o mesmo id. O HA carrega só uma e ignora a outra, sem avisar na interface.",
                              "fix": "Troque o id de uma delas por um valor único (qualquer texto ou número que não se repita) "
                                     "e recarregue as automações.",
                              "file": d["places"][1]["path"], "line": d["places"][1]["line"], "snippet": d["places"][1]["snippet"]}
        self.add("critical", "Automações", f"{len(dups)} id(s) de automação duplicado(s): automações ignoradas",
                 items=items, item_details=details, links=[{"label": "Recarregar automações", "href": "/developer-tools/yaml"}])

    def _check_yaml_anchor_repeats(self) -> None:
        from .autodiag import anchor_repeats
        reps = anchor_repeats((self.s.get("files") or {}).get("yaml") or {})
        if not reps:
            return
        items, details = [], {}
        for r in reps:
            n = len(r["ref_lines"])
            label = f"{r['alias'] or r['id'] or r['anchor']} ({r['path']}:{r['def_line'] or '?'}) repetida {n}x por *{r['anchor']}"
            items.append(label)
            lines_txt = ", ".join(str(x) for x in r["ref_lines"])
            details[label] = {
                "what": f"O arquivo tem a âncora '&{r['anchor']}' e {n} linha(s) '- *{r['anchor']}', que criam cópias "
                        f"idênticas do mesmo item (mesmo id). O HA carrega um e ignora as cópias, avisando no log que o id já existe.",
                "fix": f"Apague as linhas {lines_txt} ('- *{r['anchor']}') de {r['path']} e tire o '&{r['anchor']}' da linha "
                       f"{r['def_line']}. Depois recarregue as automações/scripts.",
                "file": r["path"], "line": r["def_line"], "snippet": r["snippet"]}
        self.add("warning", "Automações", f"{len(reps)} item(ns) repetido(s) por âncora YAML (*id)",
                 detail="Cópias criadas por âncoras YAML, não automações diferentes com o mesmo id.",
                 items=items, item_details=details, links=[{"label": "Recarregar automações", "href": "/developer-tools/yaml"}])

    def check_v06(self) -> None:
        from . import checks2 as C
        for fn in (C.custom_not_configured, C.public_files, C.statistics, C.assist_pipelines, C.dashboards):
            try:
                fn(self)
            except Exception as err:  # noqa: BLE001
                self.add("info", "Guardian", f"Checagem {fn.__name__} falhou", str(err))

    def check_scripts(self) -> None:
        configs = self.s.get("script_configs") or {}
        broken = self._check_references("script", configs)
        if broken:
            self.add("critical", "Scripts", f"{len(broken)} script(s) referenciam entidades inexistentes", items=broken)
        unavailable = {e: st for e, st in self.states.items() if e.startswith("script.") and st.get("state") == "unavailable"}
        orphans = [e for e, st in unavailable.items() if st.get("attributes", {}).get("restored")]
        bad = [self.name_of(e) for e in unavailable if e not in orphans]
        if bad:
            self.add("critical", "Scripts", f"{len(bad)} script(s) com erro", items=bad,
                     suggestion="Veja o erro em Configurações > Sistema > Logs logo após recarregar os scripts.")
        if orphans:
            acts = [A.remove_entity(e) for e in orphans]
            if len(acts) > 1:
                acts.insert(0, A.remove_entities(orphans))
            self.add("warning", "Scripts", f"{len(orphans)} script(s) que não existem mais (entidades órfãs)",
                     detail="O script foi apagado ou renomeado, mas a entidade ficou no registro.",
                     items=[self.name_of(e) for e in orphans], actions=acts,
                     suggestion="Remova as entidades dos scripts que você não usa mais.")

    def check_updates(self) -> None:
        pending, upd_actions = [], []
        for eid, st in self.states.items():
            if eid.startswith("update.") and st.get("state") == "on":
                a = st.get("attributes", {})
                upd_actions.append(A.call_service(f"Atualizar {a.get('title') or eid}", "update", "install",
                                                  target={"entity_id": eid}))
                pending.append(f"{a.get('title') or self.name_of(eid)}: {a.get('installed_version')} → {a.get('latest_version')}")
        if pending:
            self.add("suggestion", "Atualizações", f"{len(pending)} atualização(ões) disponível(is)", items=sorted(pending),
                     actions=upd_actions,
                     suggestion="Leia as notas de versão (breaking changes) e faça backup antes de atualizar.")
        core = self.s.get("core_info") or {}
        if core.get("update_available") and not pending:
            self.add("suggestion", "Atualizações", f"Home Assistant {core.get('version')} → {core.get('version_latest')}")

    def check_backups(self) -> None:
        if "backups" not in self.s:
            return
        backup_now = A.supervisor("Criar backup completo agora", "POST", "/backups/new/full",
                                  "ha backups new --name \"Guardian\"", body={"name": f"Guardian {self.now:%Y-%m-%d}"})
        backups = (self.s.get("backups") or {}).get("backups", [])
        # backup/info (Core) traz os agentes de cada backup: hassio.local, cloud.cloud, NAS... Prefere essa fonte.
        info_backups = (self.s.get("backup_info") or {}).get("backups") or []
        if info_backups:
            backups = [{"date": b.get("date"), "locations": list((b.get("agents") or {}).keys()) or b.get("agent_ids") or []}
                       for b in info_backups]
        if not backups:
            self.add("critical", "Backups", "Nenhum backup encontrado", actions=[backup_now],
                     suggestion="Configure backups automáticos em Configurações > Sistema > Backups, com cópia externa.")
            return
        latest = max((_parse_dt(b.get("date")) for b in backups), default=None, key=lambda d: d or datetime.min.replace(tzinfo=timezone.utc))
        if latest and (self.now - latest).days > self.o.backup_max_age_days:
            self.add("warning", "Backups", f"Último backup há {(self.now - latest).days} dias", actions=[backup_now],
                     suggestion="Ative backups automáticos diários.")
        locations = {loc for b in backups for loc in (b.get("locations") or [b.get("location")])}
        if locations <= {None, ".local", "hassio.local", "backup.local"}:
            self.add("warning", "Backups", "Backups apenas no próprio dispositivo",
                     suggestion="Adicione um local externo (NAS, Google Drive, Home Assistant Cloud); se o disco falhar, perde tudo.")

    def log_analysis(self) -> dict[str, Any]:
        if self._log_analysis is None:
            raw = self.s.get("logs") or {}
            sources = {src: parse_log_lines(lines, src) for src, lines in raw.items()}
            # system_log (estruturado, desde o último reinício) complementa o texto do Core sem contar em dobro
            seen = {(e.logger, signature(e.message)) for e in sources.get("core", [])}
            extra = [e for e in from_system_log(self.s.get("system_log") or [])
                     if (e.logger, signature(e.message)) not in seen]
            if extra:
                sources["core"] = sources.get("core", []) + extra
            self._log_analysis = analyze_logs(sources)
        return self._log_analysis

    def check_logs(self) -> None:
        from .checks2 import template_origins
        template_origins(self)
        groups = self.log_analysis()["groups"]
        by_pattern: dict[str, list[dict]] = defaultdict(list)
        unknown_errors = []
        for g in groups:
            if g["pattern"]:
                by_pattern[g["pattern"]].append(g)
            elif g["level"] in ("ERROR", "CRITICAL"):
                unknown_errors.append(g)
        for gs in by_pattern.values():
            first = gs[0]
            total = sum(g["count"] for g in gs)
            comps = sorted({g["component"] or g["logger"] for g in gs})
            title = first["title"] if len(gs) == 1 else f"{first['title'].split(' (')[0]} — {len(comps)} componente(s)"
            items = [f"[{g['source']}] {g['component'] or g['logger']}: {g['example'][:220]} ({g['count']}x)" for g in gs[:20]]
            self.add(first["severity"], first["category"], f"{title} ({total}x no log)",
                     detail=first["explanation"], suggestion=first["fix"], items=items,
                     actions=self._log_actions(gs), links=self._log_links(gs),
                     item_links={i: g["links"][0]["href"] for i, g in zip(items, gs) if g.get("links")})
        if unknown_errors:
            items = [f"[{g['source']}] {g['component'] or g['logger']}: {g['example'][:200]} ({g['count']}x)"
                     for g in unknown_errors[:20]]
            self.add("warning", "Logs", f"{len(unknown_errors)} tipo(s) de erro sem diagnóstico automático",
                     detail="Erros que o Guardian ainda não reconhece pelo texto. Cada um traz o que fazer na seção "
                            "Análise de logs, de acordo com a origem (integração, integração personalizada ou add-on).",
                     suggestion="Comece pelos que se repetem mais: abra a integração (link em cada item), recarregue-a e, "
                                "se o erro voltar, procure a mensagem na documentação ou nas issues do projeto.",
                     items=items, actions=self._log_actions(unknown_errors), links=self._log_links(unknown_errors),
                     item_links={i: g["links"][0]["href"] for i, g in zip(items, unknown_errors) if g.get("links")})

    def _log_actions(self, groups: list[dict]) -> list[A.Action]:
        """Recarregar as integrações citadas nos erros, quando estão com problema ou falhando no log."""
        acts, seen = [], set()
        for g in groups:
            comp = g.get("component")
            for e in self.entries.values():
                if comp and e.get("domain") == comp and e["entry_id"] not in seen and not e.get("disabled_by"):
                    seen.add(e["entry_id"])
                    acts.append(A.reload_entry(e["entry_id"], f"{e.get('title')} [{comp}]"))
        return acts[:15]

    def _log_links(self, groups: list[dict]) -> list[dict]:
        links, seen = [], set()
        for g in groups:
            for link in g.get("links") or []:
                if link["href"] not in seen:
                    seen.add(link["href"])
                    links.append(link)
        return links[:8] + [{"label": "Abrir Logs", "href": "/config/logs"}]

    def check_database(self) -> None:
        size = ((self.s.get("files") or {}).get("sizes") or {}).get("home-assistant_v2.db")
        if size and size > self.o.db_size_warn_mb * 1024 * 1024:
            self.add("suggestion", "Banco de dados", f"Banco do recorder com {size / 1024 / 1024:.0f} MB",
                     actions=[A.call_service("Limpar histórico com mais de 10 dias e compactar", "recorder", "purge",
                                             data={"keep_days": 10, "repack": True}, destructive=True,
                                             confirm="Apagar o histórico com mais de 10 dias e compactar o banco? Pode levar alguns minutos.")],
                     suggestion="Exclua entidades ruidosas do recorder (exclude) e/ou reduza purge_keep_days.")
        rec = self.s.get("recorder") or {}
        if rec and rec.get("backlog", 0) > 1000:
            self.add("warning", "Banco de dados", f"Recorder com fila de {rec['backlog']} eventos",
                     suggestion="Banco lento ou disco sobrecarregado.")

    def check_custom_components(self) -> None:
        custom = [m for m in self.manifests.values() if not m.get("is_built_in", True)]
        if custom:
            self.add("info", "Integrações", f"{len(custom)} integração(ões) personalizada(s) (custom_components)",
                     items=sorted(f"{m.get('name')} [{m['domain']}] {m.get('version', '')}".strip() for m in custom),
                     suggestion="Integrações personalizadas são a causa mais comum de quebras após atualizações.")

    def check_yaml_config(self) -> None:
        y = (self.s.get("files") or {}).get("yaml") or {}
        if not y.get("available"):
            return
        if y.get("errors"):
            self.add("critical", "Configuração YAML", f"{len(y['errors'])} erro(s) ao ler os arquivos YAML",
                     items=y["errors"], suggestion="Rode 'Verificar configuração' em Ferramentas do desenvolvedor antes de reiniciar.")
        if y.get("plaintext_secrets"):
            self.add("warning", "Segurança", f"{len(y['plaintext_secrets'])} senha(s)/token(s) em texto puro na configuração",
                     items=y["plaintext_secrets"],
                     suggestion="Mova esses valores para secrets.yaml e use '!secret nome'. Eles foram ocultados neste relatório.")
        unused = sorted(set(y.get("secret_names") or []) - set(y.get("secrets_used") or []))
        if unused:
            self.add("info", "Configuração YAML", f"{len(unused)} segredo(s) definido(s) e não usado(s) nos YAML",
                     items=unused, suggestion="Podem ser usados por add-ons ou ter sobrado de configurações antigas.")
        missing = sorted(set(y.get("secrets_used") or []) - set(y.get("secret_names") or []))
        if missing and y.get("secret_names") is not None:
            self.add("critical", "Configuração YAML", f"{len(missing)} '!secret' sem valor em secrets.yaml", items=missing)
        if not y.get("default_config"):
            self.add("info", "Configuração YAML", "default_config não está habilitado",
                     suggestion="Sem default_config você precisa habilitar manualmente integrações como history, logbook, energy etc.")
        size = ((self.s.get("files") or {}).get("sizes") or {}).get("home-assistant_v2.db", 0)
        if y.get("recorder") is None and size > 500 * 1024 * 1024:
            self.add("suggestion", "Configuração YAML", "Recorder sem configuração personalizada",
                     suggestion="Configure recorder: com purge_keep_days e exclude para entidades que mudam muito.")

    # --- Itens sem uso ------------------------------------------------
    ALWAYS_USED_DOMAINS = {"hacs", "cloud", "backup", "mobile_app", "go2rtc", "sun", "radio_browser",
                           "google_translate", "shopping_list", "hassio", "homeassistant_alerts", "analytics",
                           "met", "thread", "otbr", "matter", "zha", "mqtt", "zwave_js", "esphome", "tasmota",
                           "bluetooth", "dhcp", "usb", "ssdp", "zeroconf", "upnp", "dlna_dmr", "ipp", "local_calendar",
                           "local_todo", "workday", "season", "moon", "jewish_calendar", "uptime", "systemmonitor"}

    def usage_text(self) -> str:
        """Tudo que pode 'usar' uma entidade: automações, scripts, cenas, grupos, painéis e arquivos YAML."""
        if getattr(self, "_usage", None) is None:
            parts = [json.dumps(self.s.get("automation_configs") or {}, default=str),
                     json.dumps(self.s.get("script_configs") or {}, default=str),
                     json.dumps([d.get("config") for d in self.s.get("dashboards") or []], default=str)]
            for eid, st in self.states.items():
                if eid.split(".")[0] in ("scene", "group", "light", "switch", "media_player", "cover") \
                        and isinstance(st.get("attributes", {}).get("entity_id"), list):
                    parts.append(" ".join(st["attributes"]["entity_id"]))
            y = (self.s.get("files") or {}).get("yaml") or {}
            parts += [f.get("content", "") for f in y.get("files") or []]
            self._usage = "\n".join(parts).lower()
        return self._usage

    def entity_used(self, entity_id: str, device_id: str | None = None) -> bool:
        text = self.usage_text()
        return entity_id.lower() in text or bool(device_id and device_id.lower() in text)

    def check_unused_integrations(self) -> None:
        ents_by_entry: dict[str, list[dict]] = defaultdict(list)
        for e in self.entities:
            ents_by_entry[e.get("config_entry_id")].append(e)
        devs_by_entry: dict[str, list[str]] = defaultdict(list)
        for d in self.devices.values():
            for c in d.get("config_entries") or []:
                devs_by_entry[c].append(d["id"])
        text = self.usage_text()
        empty, unused = [], []
        empty_actions, unused_actions = [], []
        for e in self.entries.values():
            dom = e.get("domain") or ""
            if e.get("disabled_by") or e.get("source") == "ignore" or dom in self.ALWAYS_USED_DOMAINS:
                continue
            if f"{dom}." in text or f"'{dom}'" in text:      # chamado como ação/serviço ou plataforma
                continue
            label = f"{e.get('title')} [{dom}]"
            ents, devs = ents_by_entry.get(e["entry_id"], []), devs_by_entry.get(e["entry_id"], [])
            if not ents and not devs:
                empty.append(label)
                empty_actions.append(A.delete_entry(e["entry_id"], label))
            elif not any(self.entity_used(x["entity_id"], x.get("device_id")) for x in ents) and \
                    not any(d.lower() in text for d in devs):
                unused.append(f"{label}: {len(ents)} entidade(s), nenhuma usada")
                unused_actions.append(A.delete_entry(e["entry_id"], label))
        if empty:
            self.add("suggestion", "Integrações não usadas", f"{len(empty)} integração(ões) sem nenhuma entidade ou dispositivo",
                     items=empty, actions=empty_actions,
                     suggestion="Provavelmente sobras de testes ou de equipamentos que não existem mais. Remova se não usa.")
        dash = self.s.get("dashboards") or []
        auto_dashboard = bool(dash) and dash[0].get("url_path") is None and dash[0].get("config") is None
        if unused and not auto_dashboard:
            self.add("info", "Integrações não usadas",
                     f"{len(unused)} integração(ões) sem entidades usadas em automações, scripts, cenas ou painéis",
                     items=unused, actions=unused_actions,
                     detail="Elas podem ser úteis só para histórico ou para o app; confira antes de remover.")

    def check_unused_addons(self) -> None:
        details = self.s.get("addon_details") or {}
        stopped, acts = [], []
        for a in (self.s.get("addons") or {}).get("addons", []):
            slug = a.get("slug") or ""
            if a.get("state") == "started" or slug.endswith("guardian"):
                continue
            det = details.get(slug) or {}
            stopped.append(f"{a.get('name')} ({slug}) — parado, início {det.get('boot') or '?'}")
            acts.append(A.uninstall_addon(slug, a.get("name") or slug))
        if stopped:
            self.add("suggestion", "Itens sem uso", f"{len(stopped)} add-on(s) instalado(s) mas parado(s)",
                     items=stopped, actions=acts,
                     suggestion="Add-ons parados ocupam espaço e entram nos backups. Desinstale os que não usa.")

    def check_hacs(self) -> None:
        repos = [r for r in self.s.get("hacs") or [] if isinstance(r, dict) and r.get("installed")]
        if not repos:
            return
        text = self.usage_text()
        entry_domains = {e.get("domain") for e in self.entries.values()}
        yaml_domains = {d["domain"] for d in ((self.s.get("files") or {}).get("yaml") or {}).get("domains", [])}
        unused, acts = [], []
        for r in repos:
            cat, name = r.get("category"), r.get("name") or r.get("full_name")
            if cat == "integration":
                dom = r.get("domain") or ""
                used = dom in entry_domains or dom in yaml_domains or f"platform: {dom}" in text \
                    or f'"platform": "{dom}"' in text or dom == "hacs"
            elif cat == "plugin":
                card = (r.get("full_name") or "").split("/")[-1].lower().removeprefix("lovelace-")
                card = card.removesuffix("-card") if card.endswith("-card") else card
                used = bool(card) and card in text
            else:
                continue  # temas, templates e scripts python: não dá para saber com segurança
            if not used:
                unused.append(f"{name} ({'integração' if cat == 'integration' else 'card do painel'}) {r.get('installed_version') or ''}".strip())
                acts.append(A.hacs_remove(str(r.get("id")), name))
        if unused:
            self.add("suggestion", "Itens sem uso", f"{len(unused)} item(ns) do HACS instalado(s) sem uso",
                     items=unused, actions=acts,
                     links=[{"label": "Abrir HACS", "href": "/hacs/dashboard"}],
                     suggestion="Itens do HACS sem uso deixam o boot mais lento e podem quebrar em atualizações.")

    # --- Inventário (documentação) ------------------------------------
    def inventory(self) -> dict[str, Any]:
        cfg = self.s.get("config") or {}
        core = self.s.get("core_info") or {}
        host = self.s.get("host_info") or {}
        os_info = self.s.get("os_info") or {}
        sup = self.s.get("supervisor_info") or {}
        info = self.s.get("info") or {}

        system = {
            "Nome": cfg.get("location_name"),
            "Versão do Home Assistant": cfg.get("version") or core.get("version"),
            "Tipo de instalação": info.get("hassos") and "Home Assistant OS" or info.get("type") or cfg.get("installation_type"),
            "Sistema operacional": os_info.get("version") and f"HAOS {os_info.get('version')}" or host.get("operating_system"),
            "Placa / máquina": os_info.get("board") or info.get("machine"),
            "Supervisor": sup.get("version"),
            "Fuso horário": cfg.get("time_zone"),
            "Unidades": (cfg.get("unit_system") or {}).get("temperature"),
            "Idioma": cfg.get("language"),
            "País / moeda": f"{cfg.get('country') or '?'} / {cfg.get('currency') or '?'}",
            "Disco": host.get("disk_total") and f"{host.get('disk_used')} GB usados de {host.get('disk_total')} GB",
            "Componentes carregados": len(cfg.get("components") or []),
        }

        integrations = []
        ent_count = Counter(e.get("config_entry_id") for e in self.entities)
        dev_count = Counter(eid for d in self.devices.values() for eid in d.get("config_entries") or [])
        for e in sorted(self.entries.values(), key=lambda x: (x.get("domain", ""), x.get("title", ""))):
            man = self.manifests.get(e.get("domain")) or {}
            integrations.append({
                "domain": e.get("domain"), "title": e.get("title"), "name": man.get("name") or e.get("domain"),
                "state": ENTRY_STATE_LABEL.get(e.get("state"), e.get("state")),
                "disabled": bool(e.get("disabled_by")), "source": e.get("source"),
                "devices": dev_count.get(e["entry_id"], 0), "entities": ent_count.get(e["entry_id"], 0),
                "iot_class": man.get("iot_class"), "custom": man.get("is_built_in") is False,
                "documentation": man.get("documentation"),
            })

        floors = {fid: f.get("name") for fid, f in self.floors.items()}
        dev_by_area = Counter(d.get("area_id") for d in self.devices.values())
        ent_by_area = Counter(self.area_of_entity(eid) for eid in self.states)
        areas = [{"name": a.get("name"), "floor": floors.get(a.get("floor_id")), "devices": dev_by_area.get(aid, 0),
                  "entities": ent_by_area.get(aid, 0)} for aid, a in sorted(self.areas.items(), key=lambda x: x[1].get("name") or "")]

        entries_title = {eid: e.get("title") for eid, e in self.entries.items()}
        ent_by_dev = Counter(e.get("device_id") for e in self.entities)
        devices = []
        for d in sorted(self.devices.values(), key=lambda x: ((self.areas.get(x.get("area_id")) or {}).get("name") or "~", self.device_name(x))):
            if d.get("entry_type") == "service":
                continue
            devices.append({
                "name": self.device_name(d), "manufacturer": d.get("manufacturer"), "model": d.get("model"),
                "area": (self.areas.get(d.get("area_id")) or {}).get("name"), "sw_version": d.get("sw_version"),
                "integration": ", ".join(filter(None, (entries_title.get(c) for c in d.get("config_entries") or []))),
                "entities": ent_by_dev.get(d["id"], 0), "disabled": bool(d.get("disabled_by")),
            })

        domains = Counter(eid.split(".")[0] for eid in self.states)
        entity_list = []
        for eid in sorted(self.states):
            st = self.states[eid]
            reg = self.entity_reg.get(eid) or {}
            entity_list.append({
                "entity_id": eid, "name": st.get("attributes", {}).get("friendly_name"), "state": st.get("state"),
                "unit": st.get("attributes", {}).get("unit_of_measurement"),
                "area": (self.areas.get(self.area_of_entity(eid) or "") or {}).get("name"),
                "platform": reg.get("platform"),
            })

        automations = []
        configs = self.s.get("automation_configs") or {}
        for eid in sorted(e for e in self.states if e.startswith("automation.")):
            st = self.states[eid]
            cfg_a = configs.get(eid) or {}
            automations.append({
                "entity_id": eid, "name": st.get("attributes", {}).get("friendly_name"), "state": st.get("state"),
                "mode": cfg_a.get("mode") or st.get("attributes", {}).get("mode"),
                "last_triggered": st.get("attributes", {}).get("last_triggered"),
                "description": cfg_a.get("description"),
                "triggers": [describe_trigger(t) for t in _as_list(cfg_a.get("triggers") or cfg_a.get("trigger")) if isinstance(t, dict)],
                "conditions": [str(c.get("condition", "?")) if isinstance(c, dict) else str(c)
                               for c in _as_list(cfg_a.get("conditions") or cfg_a.get("condition"))],
                "actions": [describe_action(a) for a in _as_list(cfg_a.get("actions") or cfg_a.get("action")) if isinstance(a, dict)],
            })

        scripts = [{"entity_id": eid, "name": st.get("attributes", {}).get("friendly_name"), "state": st.get("state"),
                    "last_triggered": st.get("attributes", {}).get("last_triggered"),
                    "description": ((self.s.get("script_configs") or {}).get(eid) or {}).get("description")}
                   for eid, st in sorted(self.states.items()) if eid.startswith("script.")]
        scenes = [{"entity_id": eid, "name": st.get("attributes", {}).get("friendly_name"),
                   "entities": len(st.get("attributes", {}).get("entity_id") or [])}
                  for eid, st in sorted(self.states.items()) if eid.startswith("scene.")]

        addons = []
        details = self.s.get("addon_details") or {}
        for a in sorted((self.s.get("addons") or {}).get("addons", []), key=lambda x: x.get("name") or ""):
            det = details.get(a.get("slug")) or {}
            addons.append({"name": a.get("name"), "slug": a.get("slug"), "version": a.get("version"),
                           "version_latest": a.get("version_latest"), "update_available": a.get("update_available"),
                           "state": a.get("state"), "boot": det.get("boot"), "auto_update": det.get("auto_update")})

        people = [st.get("attributes", {}).get("friendly_name") or eid
                  for eid, st in sorted(self.states.items()) if eid.startswith("person.")]

        return {
            "system": {k: v for k, v in system.items() if v not in (None, "", "? / ?")},
            "totals": {"integrações": len(self.entries), "dispositivos": len(devices), "entidades": len(self.states),
                       "áreas": len(self.areas), "automações": len(automations), "scripts": len(scripts),
                       "cenas": len(scenes), "add-ons": len(addons), "pessoas": len(people)},
            "domains": dict(domains.most_common()),
            "integrations": integrations, "areas": areas, "devices": devices, "entities": entity_list,
            "automations": automations, "scripts": scripts, "scenes": scenes, "addons": addons, "people": people,
            "yaml": (self.s.get("files") or {}).get("yaml") or {"available": False},
            "custom_components": (self.s.get("files") or {}).get("custom_components") or [],
            "file_sizes": (self.s.get("files") or {}).get("sizes") or {},
            "repairs": [i for i in self.s.get("repairs") or [] if not i.get("ignored")],
            "logs": self.log_analysis(),
            "dashboards": [{"title": d.get("title"), "url_path": d.get("url_path") or "lovelace", "mode": d.get("mode"),
                            "views": len((d.get("config") or {}).get("views") or []) if isinstance(d.get("config"), dict) else 0,
                            "cards": json.dumps(d.get("config") or {}).count('"type"')}
                           for d in self.s.get("dashboards") or []],
            "hacs": [{"name": r.get("name") or r.get("full_name"), "category": r.get("category"),
                      "version": r.get("installed_version")}
                     for r in self.s.get("hacs") or [] if isinstance(r, dict) and r.get("installed")],
        }
