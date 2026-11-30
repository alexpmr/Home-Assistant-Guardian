"""Análise dos logs do Home Assistant (Core, Supervisor e add-ons).

Agrupa linhas parecidas pela "assinatura" da mensagem (números, IPs, ids trocados por
marcadores), conta ocorrências e compara com uma base de padrões conhecidos que dizem
o que o problema significa e como corrigir.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable

ANSI = re.compile(r"\x1b\[[0-9;]*m")
LINE = re.compile(
    r"^(?P<ts>\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?)\s+"
    r"(?P<level>DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL)\s+"
    r"(?:\((?P<thread>[^)]*)\)\s+)?\[(?P<logger>[^\]]+)\]\s?(?P<msg>.*)$")
LEVEL_ALIASES = {"WARN": "WARNING", "FATAL": "CRITICAL"}
LEVEL_RANK = {"DEBUG": 0, "INFO": 1, "WARNING": 2, "ERROR": 3, "CRITICAL": 4}


@dataclass
class LogEntry:
    source: str
    level: str
    logger: str
    message: str
    timestamp: str = ""
    count: int = 1
    traceback: list[str] = field(default_factory=list)

    @property
    def component(self) -> str | None:
        return component_of(self.logger, self.message)


def component_of(logger: str, message: str = "") -> str | None:
    m = re.match(r"(?:homeassistant\.components|custom_components)\.([a-z0-9_]+)", logger or "")
    if m:
        return m.group(1)
    m = re.search(r"custom integration '([a-z0-9_]+)'", message)
    return m.group(1) if m else None


def parse_log_lines(lines: Iterable[str], source: str) -> list[LogEntry]:
    """Converte texto de log em entradas; linhas sem cabeçalho (tracebacks) vão para a anterior."""
    entries: list[LogEntry] = []
    for raw in lines:
        line = ANSI.sub("", raw).rstrip()
        if not line:
            continue
        m = LINE.match(line)
        if m:
            level = LEVEL_ALIASES.get(m.group("level"), m.group("level"))
            entries.append(LogEntry(source, level, m.group("logger"), m.group("msg").strip(), m.group("ts")))
        elif entries:
            entries[-1].traceback.append(line)
    return entries


def from_system_log(items: list[dict[str, Any]]) -> list[LogEntry]:
    """Entradas estruturadas de system_log/list (já agrupadas pelo HA, com contagem)."""
    out = []
    for e in items or []:
        msg = e.get("message")
        msg = (msg[0] if isinstance(msg, list) and msg else msg) or ""
        exc = (e.get("exception") or "").splitlines()
        out.append(LogEntry("core", e.get("level", "ERROR"), e.get("name", "?"), str(msg),
                            str(e.get("timestamp", "")), int(e.get("count", 1) or 1), exc[-3:]))
    return out


_SIG_SUBS = [
    (re.compile(r"'[^'\n]{0,200}'|\"[^\"\n]{0,200}\""), "<str>"),
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I), "<uuid>"),
    (re.compile(r"\b[0-9a-f]{16,}\b", re.I), "<hex>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "<ip>"),
    (re.compile(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", re.I), "<mac>"),
    (re.compile(r"\d+(?:\.\d+)?"), "<n>"),
]


def signature(message: str) -> str:
    sig = message[:300]
    for rx, rep in _SIG_SUBS:
        sig = rx.sub(rep, sig)
    return sig


# --------------------------------------------------------------------------- base de conhecimento
@dataclass
class Pattern:
    key: str
    regex: re.Pattern
    severity: str           # critical | warning | suggestion | info
    category: str
    title: str              # pode usar {component} e grupos nomeados da regex
    explanation: str
    fix: str
    min_level: str = "WARNING"


def P(key, rx, severity, category, title, explanation, fix, min_level="WARNING") -> Pattern:
    return Pattern(key, re.compile(rx, re.IGNORECASE | re.MULTILINE), severity, category, title, explanation, fix, min_level)


PATTERNS: list[Pattern] = [
    # Segurança
    P("invalid_login", r"Login attempt or request with invalid authentication from (?P<who>\S+)", "warning", "Segurança",
      "Tentativas de login inválidas",
      "Alguém (ou algum app/dispositivo com senha antiga) está tentando acessar o HA com credenciais erradas.",
      "Se o IP for desconhecido, verifique a exposição na internet. Ative 'ip_ban_enabled' e 'login_attempts_threshold' em http:. "
      "Se for um app seu, refaça o login nele."),
    P("ip_banned", r"Banned IP (?P<who>\S+)", "warning", "Segurança", "IP banido por excesso de tentativas",
      "O HA bloqueou um IP após várias falhas de login.", "Confira ip_bans.yaml; remova o IP se for de um dispositivo seu."),
    # Banco de dados / recorder
    P("db_unclean", r"(Ended unfinished session|The system could not validate that the sqlite3 database|database was not shutdown cleanly)",
      "warning", "Banco de dados", "Banco de dados não foi fechado corretamente",
      "O HA foi desligado sem encerrar o banco (queda de energia, desligamento à força ou falta de memória).",
      "Use sempre Reiniciar/Desligar pela interface. Considere um nobreak. Se se repetir, verifique memória e cartão SD/SSD."),
    P("db_backlog", r"(backlog queue reached the maximum|recorder backlog|Database queue backlog)", "critical", "Banco de dados",
      "Fila do recorder estourou",
      "O banco não está conseguindo gravar no ritmo dos eventos e o HA está descartando histórico.",
      "Exclua do recorder entidades que mudam muito (exclude), reduza purge_keep_days e verifique a velocidade do disco."),
    P("db_error", r"(sqlite3\.OperationalError|database is locked|disk I/O error|database disk image is malformed)", "critical",
      "Banco de dados", "Erro no banco de dados",
      "O SQLite reportou bloqueio, erro de disco ou corrupção.",
      "Faça backup, verifique o disco. Se estiver corrompido, o HA renomeia o arquivo e cria um novo automaticamente.", "ERROR"),
    # Disco e memória
    P("disk_full", r"No space left on device", "critical", "Sistema", "Disco cheio",
      "Não há espaço livre: o HA pode parar de gravar histórico, logs e backups.",
      "Apague backups antigos, reduza o histórico do recorder ou expanda o disco.", "ERROR"),
    P("oom", r"(MemoryError|Out of memory|\bOOM\b|Killed process)", "critical", "Sistema", "Falta de memória",
      "Um processo foi encerrado por falta de memória.", "Veja quais add-ons consomem mais memória e desative os que não usa.", "ERROR"),
    # Integrações
    P("setup_failed", r"(Setup failed for|Error setting up entry|Error during setup of component) (?P<what>.+?)(?:[:.]|$)", "critical",
      "Integrações", "Falha ao iniciar integração {component}",
      "A integração não conseguiu iniciar; as entidades dela ficam indisponíveis.",
      "Abra Configurações > Dispositivos e serviços e veja o erro da integração. Confira credenciais, IP do dispositivo e conectividade.",
      "ERROR"),
    P("setup_slow", r"Setup of (?P<what>.+?) is taking over (?P<sec>\d+) seconds", "suggestion", "Desempenho",
      "Integração demora para iniciar: {component}",
      "A inicialização desta integração está atrasando o boot do HA.",
      "Verifique se o dispositivo/serviço está acessível. Se for uma integração personalizada, procure atualização."),
    P("not_ready", r"(Platform .+? not ready yet|Config entry .+? not ready yet|ConfigEntryNotReady)", "warning", "Integrações",
      "Integração não pronta: {component}",
      "O HA está tentando de novo em segundo plano porque o dispositivo ou serviço não respondeu.",
      "Verifique se o dispositivo está ligado e na rede, e se o IP não mudou (reserve IP fixo no roteador)."),
    P("update_slow", r"Update of (?P<what>\S+) is taking over", "suggestion", "Desempenho",
      "Atualização lenta de entidade ({component})",
      "A consulta (polling) a esta entidade demora mais que o intervalo de atualização.",
      "Aumente o scan_interval, desative o polling ou verifique a rede até o dispositivo."),
    P("blocking_call", r"Detected blocking call", "warning", "Integrações", "Chamada bloqueante em {component}",
      "A integração faz operações que travam o loop principal do HA, deixando tudo mais lento.",
      "Atualize a integração. Se já estiver na última versão, abra uma issue no repositório dela."),
    P("deprecated_custom", r"Detected (?:that )?custom integration '(?P<what>[a-z0-9_]+)'.*?(deprecated|will stop working|which is not)", "warning",
      "Integrações", "Integração personalizada '{component}' usa recurso que vai deixar de funcionar",
      "A integração usa uma API do HA que será removida numa próxima versão; ela vai quebrar após atualizar.",
      "Atualize a integração pelo HACS antes de atualizar o Home Assistant."),
    P("custom_untested", r"We found a custom integration (?P<what>\S+) which has not been tested", "info", "Integrações",
      "Integrações personalizadas carregadas",
      "Integrações de terceiros não são testadas pelo Home Assistant.",
      "Mantenha-as atualizadas e remova as que não usa.", "WARNING"),
    P("deprecated_yaml", r"(configuration\.yaml|YAML configuration).*?(deprecated|will be removed|no longer supported)", "warning",
      "Configuração YAML", "Configuração YAML obsoleta",
      "Parte da configuração em YAML foi descontinuada e vai parar de funcionar.",
      "Migre a integração para a interface (Configurações > Dispositivos e serviços) e remova o bloco do YAML."),
    P("deprecated_generic", r"\b(is deprecated|deprecated and will be removed|will be removed in)\b", "suggestion", "Manutenção",
      "Uso de recurso descontinuado ({component})",
      "Algo na configuração ou numa integração usa um recurso que será removido.",
      "Leia a mensagem completa e ajuste antes da versão citada."),
    # Automações, scripts e templates
    P("service_not_found", r"(Unable to find service|Action (?P<what>\S+) not found|ServiceNotFound)", "critical", "Automações",
      "Ação (serviço) inexistente sendo chamada",
      "Uma automação/script chama uma ação que não existe (integração removida ou nome errado).",
      "Corrija o nome da ação ou reinstale a integração que a fornece."),
    P("automation_error", r"(Error while executing automation (?P<what>\S+)|Error executing script|(?P<what2>\S+): Error executing script)", "critical",
      "Automações", "Automação/script falhando",
      "Uma automação ou script começou mas parou com erro no meio.",
      "Abra o rastreamento (trace) da automação para ver o passo que falhou.", "ERROR"),
    P("duplicate_id", r"Platform (?P<what>\S+) does not generate unique IDs\. ID (?P<id>\S+) already exists", "critical",
      "Automações", "ID duplicado em {component}: uma entidade está sendo ignorada",
      "Duas configurações (automações, sensores template etc.) usam o mesmo id/unique_id. O HA carrega a primeira e "
      "ignora a outra a cada início.",
      "Procure o id citado na mensagem nos seus YAML (automations.yaml, packages, configuration.yaml) e troque um deles "
      "por um valor único. Depois recarregue a configuração. Se o arquivo tiver linhas '- *id001', são cópias da mesma "
      "automação criadas por âncora YAML: apague essas linhas.", "ERROR"),
    P("automation_invalid", r"(Invalid config for '?automation'?|Automation with alias .+? (could not be validated|failed to setup))", "critical",
      "Automações", "Automação com configuração inválida",
      "A automação não carrega e fica indisponível.", "Corrija a automação no editor; a mensagem indica o campo com problema.", "ERROR"),
    P("already_running", r"Already running", "suggestion", "Automações", "Automação disparada enquanto ainda rodava",
      "Com mode: single, os novos disparos são ignorados enquanto a execução anterior não termina.",
      "Se o comportamento esperado é reiniciar ou enfileirar, use mode: restart ou queued.", "WARNING"),
    P("missing_entities", r"Referenced entities (?P<what>.+?) are missing", "warning", "Automações",
      "Automação/script referencia entidades inexistentes",
      "Entidades renomeadas ou removidas continuam citadas em automações, scripts ou cenas.",
      "Atualize os entity_id citados na mensagem."),
    P("template_error", r"(TemplateError|UndefinedError|Template variable (?:error|warning)|Error rendering|Template loop detected)",
      "warning", "Templates", "Erro em template",
      "Um template acessa algo que não existe ou retorna valor inválido.",
      "Use default/has_value (ex.: states('x') | float(0)) e teste em Ferramentas do desenvolvedor > Modelo."),
    # Rede e dispositivos
    P("mqtt_disconnect", r"(Disconnected from MQTT server|Unable to connect to the MQTT broker|MQTT .* connection (?:lost|refused))", "warning",
      "Rede", "Conexão com o MQTT caindo",
      "O HA perdeu a conexão com o broker MQTT; dispositivos MQTT ficam indisponíveis nesse período.",
      "Verifique o add-on Mosquitto (log e memória) e a estabilidade da rede."),
    P("zigbee", r"(Failed to send request|Device did not respond|NCP entered failed state|Zigbee.*(timeout|failed)|delivery failed)", "warning",
      "Rede", "Falhas de comunicação Zigbee",
      "Mensagens Zigbee não chegam: dispositivo longe, sem bateria ou interferência.",
      "Use extensão USB no coordenador (longe de USB 3.0 e Wi-Fi), adicione roteadores Zigbee e troque baterias."),
    P("network", r"(Error connecting|Unable to connect|Failed to connect|Connection refused|Cannot connect to host|ConnectTimeout|TimeoutError|timed out|Name or service not known|"
                 r"ClientConnectorError|Connection reset|Host is unreachable|No route to host|Temporary failure in name resolution)",
      "warning", "Rede", "Falhas de conexão ({component})",
      "A integração não alcança o dispositivo ou serviço na rede/internet.",
      "Confirme o IP do dispositivo (reserve no roteador), DNS e acesso à internet.", "WARNING"),
    P("ssl", r"(SSLError|CERTIFICATE_VERIFY_FAILED|certificate has expired)", "warning", "Rede", "Erro de certificado SSL",
      "Um certificado está inválido ou expirado.", "Renove o certificado (Let's Encrypt/DuckDNS) ou confira data/hora do sistema."),
    P("auth_integration", r"(401|403)\b.*(Unauthorized|Forbidden)|invalid_grant|Authentication failed|token (?:has )?expired",
      "warning", "Integrações", "Falha de autenticação em integração ({component})",
      "A integração perdeu o acesso (senha trocada ou token expirado).",
      "Use 'Reconfigurar' ou 'Reautenticar' na integração.", "WARNING"),
    # Supervisor e add-ons
    P("addon_deprecated_opt", r"App '(?P<what>[^']+)' uses deprecated (?P<opt>.+)", "suggestion", "Add-ons",
      "Add-on usa opções obsoletas",
      "O add-on declara opções que o Supervisor marcou como obsoletas; pode parar de funcionar em versões futuras.",
      "Atualize o add-on; se não houver atualização, avise o autor.", "WARNING"),
    P("addon_build_deprecated", r"uses build\.yaml which is deprecated", "info", "Add-ons", "Add-on local usa build.yaml obsoleto",
      "O formato de build do add-on está desatualizado.", "Atualize o add-on.", "WARNING"),
    P("watchdog", r"(Watchdog found (?:app|addon) (?P<what>\S+) is failed|(?:App|Addon) (?P<what2>\S+) crashed|restarting (?:app|addon))", "critical",
      "Add-ons", "Add-on travando e sendo reiniciado",
      "O watchdog encontrou o add-on parado e precisou reiniciá-lo.", "Veja o log do add-on para a causa (memória, configuração)."),
    P("supervisor_unsupported", r"(unsupported|unhealthy)\b.*(system|installation|reason)", "warning", "Supervisor",
      "Supervisor reporta sistema não suportado/não saudável",
      "O Supervisor detectou uma condição que pode bloquear atualizações.", "Veja Configurações > Sistema > Reparos."),
    P("update_failed", r"(Update of .+ failed|Can't update|Failed to update|Installation of .+ failed)", "warning", "Atualizações",
      "Falha ao atualizar", "Uma atualização do HA, do sistema ou de add-on falhou.",
      "Verifique espaço em disco e conexão; tente de novo. Veja o log do Supervisor.", "ERROR"),
]

SEVERITY_ORDER = {"critical": 0, "warning": 1, "suggestion": 2, "info": 3}


@dataclass
class LogGroup:
    source: str
    level: str
    logger: str
    component: str | None
    signature: str
    example: str
    count: int = 0
    first_seen: str = ""
    last_seen: str = ""
    pattern: str | None = None
    severity: str = "info"
    category: str = "Logs"
    title: str = ""
    explanation: str = ""
    fix: str = ""
    traceback: list[str] = field(default_factory=list)
    links: list[dict] = field(default_factory=list)


def group_links(source: str, logger: str, component: str | None) -> list[dict]:
    """Onde corrigir: tela da integração/add-on no HA, documentação e issues."""
    links: list[dict] = []
    if source.startswith("addon:"):
        slug = source.split(":", 1)[1]
        links.append({"label": f"Abrir add-on {slug}", "href": f"/hassio/addon/{slug}/info"})
        links.append({"label": "Log do add-on", "href": f"/hassio/addon/{slug}/logs"})
        return links
    if source == "supervisor":
        links.append({"label": "Log do Supervisor", "href": "/config/logs?provider=supervisor"})
    if component:
        links.append({"label": f"Abrir integração {component}", "href": f"/config/integrations/integration/{component}"})
        if (logger or "").startswith("custom_components."):
            links.append({"label": "Abrir HACS", "href": "/hacs/dashboard"})
        else:
            links.append({"label": f"Documentação de {component}",
                          "href": f"https://www.home-assistant.io/integrations/{component}/"})
            links.append({"label": "Procurar nas issues do HA",
                          "href": f"https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+{component}%22"})
    return links


def generic_fix(source: str, logger: str, component: str | None) -> tuple[str, str]:
    """Explicação e passos para erros que nenhum padrão conhecido reconhece."""
    if source.startswith("addon:"):
        slug = source.split(":", 1)[1]
        return (f"Erro registrado pelo add-on {slug}.",
                f"1) Abra o add-on {slug} e veja a aba Log logo antes do erro. 2) Confira as opções na aba Configuração. "
                "3) Reinicie o add-on. 4) Se persistir, atualize-o ou procure a mensagem na documentação/issues do add-on.")
    if (logger or "").startswith("custom_components.") and component:
        return (f"Erro na integração personalizada '{component}' (instalada pelo HACS ou à mão, sem suporte oficial).",
                f"1) Atualize '{component}' pelo HACS e reinicie o HA. 2) Recarregue a integração. "
                "3) Se continuar, procure a mensagem nas issues do repositório dela (link no HACS > ⋮ > Repositório) e "
                "abra uma issue com este trecho do log. 4) Se não usa mais, remova-a.")
    if component:
        return (f"Erro na integração '{component}'.",
                f"1) Abra a integração {component} e veja se está carregada; recarregue-a. 2) Confira credenciais, IP e se o "
                "dispositivo/serviço está ligado e acessível. 3) Leia a documentação da integração (link abaixo). "
                "4) Se o erro continuar após atualizar o HA, procure a mensagem nas issues do Home Assistant.")
    if source == "supervisor":
        return ("Erro registrado pelo Supervisor.",
                "Veja o log do Supervisor em Configurações > Sistema > Logs, confira Reparos e reinicie o Supervisor se travado.")
    return (f"Erro registrado por '{logger}'.",
            "Veja o contexto em Configurações > Sistema > Logs (mensagens logo antes) e procure o texto da mensagem "
            "na documentação ou nas issues do Home Assistant.")


def classify(entry: LogEntry) -> Pattern | None:
    text = entry.message + "\n" + "\n".join(entry.traceback[-3:])
    for p in PATTERNS:
        if LEVEL_RANK.get(entry.level, 0) < LEVEL_RANK[p.min_level]:
            continue
        if p.regex.search(text):
            return p
    return None


def analyze_logs(sources: dict[str, list[LogEntry]]) -> dict[str, Any]:
    """Agrupa e classifica as entradas de todas as fontes."""
    groups: dict[tuple, LogGroup] = {}
    stats: dict[str, dict[str, int]] = {}
    for source, entries in sources.items():
        st = stats.setdefault(source, {"linhas": 0, "erros": 0, "avisos": 0})
        for e in entries:
            st["linhas"] += e.count
            if LEVEL_RANK.get(e.level, 0) >= 3:
                st["erros"] += e.count
            elif e.level == "WARNING":
                st["avisos"] += e.count
            if LEVEL_RANK.get(e.level, 0) < 2:
                continue
            sig = signature(e.message)
            key = (source, e.logger, sig)
            g = groups.get(key)
            if g is None:
                g = groups[key] = LogGroup(source, e.level, e.logger, e.component, sig, e.message[:500],
                                           first_seen=e.timestamp, traceback=e.traceback[-6:])
                p = classify(e)
                if p:
                    comp = e.component or _what(p, e) or e.logger.split(".")[-1]
                    g.pattern, g.severity, g.category = p.key, p.severity, p.category
                    g.title = p.title.format(component=comp)
                    g.explanation, g.fix = p.explanation, p.fix
                else:
                    g.severity = "warning" if LEVEL_RANK.get(e.level, 0) >= 3 else "info"
                    g.title = f"{'Erro' if g.severity == 'warning' else 'Aviso'} em {e.component or e.logger}"
                    g.explanation, g.fix = generic_fix(source, e.logger, e.component)
                w = _what(p, e) if p else None
                g.links = group_links(source, e.logger, g.component or (w if w and re.fullmatch(r"[a-z0-9_]+", w) else None))
            g.count += e.count
            if LEVEL_RANK.get(e.level, 0) > LEVEL_RANK.get(g.level, 0):
                g.level = e.level
            if e.timestamp:
                g.first_seen = min(filter(None, [g.first_seen, e.timestamp]))
                g.last_seen = max(filter(None, [g.last_seen, e.timestamp]))
    ordered = sorted(groups.values(), key=lambda g: (SEVERITY_ORDER.get(g.severity, 9), -g.count))
    return {"stats": stats, "groups": [asdict(g) for g in ordered]}


def _what(p: Pattern, e: LogEntry) -> str | None:
    m = p.regex.search(e.message)
    if not m:
        return None
    d = m.groupdict()
    return d.get("what") or d.get("what2")
