"""Idiomas do Guardian. O texto-fonte é pt-BR; aqui fica a tradução para inglês.

A tradução é aplicada ao resultado da análise e ao documento já montado: cada texto é procurado
primeiro no dicionário exato e depois nos modelos com lacunas ({}), que preservam números e nomes.
Texto sem tradução fica em português (nunca quebra o relatório).
"""
from __future__ import annotations

import re
from typing import Any

SUPPORTED = ("pt-BR", "en")
CURRENT = "pt-BR"


def resolve(option: str | None, ha_language: str | None = None, accept_language: str | None = None) -> str:
    """'auto' segue o idioma do HA (ou do navegador, antes da primeira varredura)."""
    if option in SUPPORTED:
        return option
    lang = (ha_language or accept_language or "pt-BR").strip().lower()
    return "pt-BR" if lang.startswith("pt") else "en"


def set_lang(lang: str) -> None:
    global CURRENT
    CURRENT = lang if lang in SUPPORTED else "pt-BR"


# ----------------------------------------------------------------------------- catálogo
EXACT: dict[str, str] = {
    # gravidade e categorias
    "Crítico": "Critical", "Alerta": "Warning", "Sugestão": "Suggestion", "Informação": "Info",
    "Automações": "Automations", "Documentação": "Documentation", "Integrações": "Integrations",
    "Integrações não usadas": "Unused integrations", "Áreas": "Areas", "Manutenção": "Maintenance",
    "Atualizações": "Updates", "Banco de dados": "Database", "Segurança": "Security", "Itens sem uso": "Unused items",
    "Configuração YAML": "YAML configuration", "Dispositivos": "Devices", "Entidades": "Entities", "Baterias": "Batteries",
    "Sistema": "System", "Reparos": "Repairs", "Desempenho": "Performance", "Rede": "Network", "Logs": "Logs",
    "Scripts": "Scripts", "Backups": "Backups", "Templates": "Templates", "Supervisor": "Supervisor",
    "Add-ons": "Add-ons", "Guardian": "Guardian",
    # estados de integração
    "carregada": "loaded", "erro de configuração": "setup error", "tentando novamente": "retrying",
    "não carregada": "not loaded", "falha ao descarregar": "failed to unload", "erro de migração": "migration error",
    # links para telas do HA
    "Abrir Automações": "Open Automations", "Abrir Scripts": "Open Scripts",
    "Abrir Dispositivos e serviços": "Open Devices & services", "Abrir Dispositivos": "Open Devices",
    "Abrir Entidades": "Open Entities", "Abrir Áreas": "Open Areas", "Abrir Backups": "Open Backups",
    "Abrir Reparos": "Open Repairs", "Abrir Armazenamento": "Open Storage", "Abrir Atualizações": "Open Updates",
    "Abrir Configurações > Sistema": "Open Settings > System", "Abrir Logs": "Open Logs",
    "Abrir Ferramentas > Modelo": "Open Developer tools > Template", "Abrir Rede": "Open Network",
    "Abrir Add-ons": "Open Add-ons", "Abrir Ferramentas > YAML": "Open Developer tools > YAML", "Abrir HACS": "Open HACS",
    "Recarregar automações": "Reload automations", "Log do add-on": "Add-on log", "Log do Supervisor": "Supervisor log",
    "Procurar nas issues do HA": "Search Home Assistant issues",
    # ações
    "Criar backup completo agora": "Create a full backup now",
    "Limpar histórico com mais de 10 dias e compactar": "Purge history older than 10 days and repack",
    "Apagar o histórico com mais de 10 dias e compactar o banco? Pode levar alguns minutos.":
        "Delete history older than 10 days and repack the database? It may take a few minutes.",
    "Configurações > Reparos > ⋮ > Ignorar": "Settings > Repairs > ⋮ > Ignore",
    "Configurações > Entidades > filtro 'Não fornecida' > selecionar todas > Excluir selecionadas":
        "Settings > Entities > filter 'Not provided' > select all > Delete selected",
    "Feito.": "Done.", "Ação destrutiva exige confirmação.": "Destructive action requires confirmation.",
    "Ação desconhecida ou desatualizada. Clique em Processar novamente.": "Unknown or outdated action. Click Scan again.",
    # títulos e textos de achados
    "Algumas informações não puderam ser coletadas": "Some information could not be collected",
    "O relatório pode estar incompleto.": "The report may be incomplete.",
    "Instalação marcada como não suportada": "Installation marked as unsupported",
    "Veja os motivos na seção Resolution Center.": "See the reasons in the Resolution Center section.",
    "Sistema marcado como não saudável (unhealthy)": "System marked as unhealthy",
    "Motivos de instalação não suportada": "Reasons for unsupported installation",
    "Nenhuma área criada": "No areas created", "Nenhum andar (floor) definido": "No floors defined",
    "Nenhum backup encontrado": "No backups found", "Backups apenas no próprio dispositivo": "Backups only on the device itself",
    "default_config não está habilitado": "default_config is not enabled",
    "Recorder sem configuração personalizada": "Recorder without custom configuration",
    "Remova backups antigos, reduza o histórico do recorder (purge_keep_days) ou expanda o disco.":
        "Remove old backups, reduce recorder history (purge_keep_days) or expand the disk.",
    "Corrija os motivos listados; o Supervisor pode bloquear atualizações.":
        "Fix the listed reasons; the Supervisor may block updates.",
    "Verifique credenciais/rede do dispositivo ou recarregue a integração.":
        "Check the device credentials/network or reload the integration.",
    "Se não são mais usadas, remova-as para manter a instalação limpa.":
        "If they are no longer used, remove them to keep the installation clean.",
    "Verifique energia, bateria ou conectividade; remova os que não existem mais.":
        "Check power, battery or connectivity; remove the ones that no longer exist.",
    "Atribuir áreas melhora painéis, Assist e automações por área.":
        "Assigning areas improves dashboards, Assist and area-based automations.",
    "Crie áreas (cômodos) e agrupe-as em andares.": "Create areas (rooms) and group them into floors.",
    "Andares permitem comandos como 'desligue as luzes do térreo'.":
        "Floors allow commands such as 'turn off the ground floor lights'.",
    "Remova-as em Configurações > Entidades (status 'Não fornecida').":
        "Remove them in Settings > Entities (status 'Not provided').",
    "Nomes únicos evitam ambiguidade no Assist e em buscas.": "Unique names avoid ambiguity in Assist and searches.",
    "Considere remover dispositivos/integrações que não usa.": "Consider removing devices/integrations you don't use.",
    "Troque as baterias antes que os dispositivos fiquem offline.": "Replace the batteries before the devices go offline.",
    "Se não são mais necessárias, apague-as.": "If they are no longer needed, delete them.",
    "Confira se os gatilhos estão corretos ou se a automação ainda faz sentido.":
        "Check that the triggers are correct and that the automation still makes sense.",
    "Atualize os entity_id (provavelmente renomeados ou removidos).": "Update the entity_ids (probably renamed or removed).",
    "Sem id não dá para editar pela interface nem ver rastreamentos (traces).":
        "Without an id they can't be edited in the UI and have no traces.",
    "Uma descrição curta explica o 'porquê' da automação para o futuro você.":
        "A short description explains the 'why' of the automation to your future self.",
    "Gatilhos de estado (entity_id) são mais legíveis e sobrevivem à troca do dispositivo.":
        "State triggers (entity_id) are more readable and survive a device replacement.",
    "Corrija cada uma (no editor, se estiver no automations.yaml, ou no arquivo indicado) e recarregue as automações.":
        "Fix each one (in the editor if it is in automations.yaml, otherwise in the indicated file) and reload automations.",
    "A automação foi apagada, renomeada ou deixou de ser carregada, mas a entidade ficou no registro e aparece como indisponível. Não há erro de configuração para corrigir.":
        "The automation was deleted, renamed or is no longer loaded, but its entity stayed in the registry and shows as "
        "unavailable. There is no configuration error to fix.",
    "Remova as entidades das automações que você não usa mais.": "Remove the entities of automations you no longer use.",
    "Veja o erro em Configurações > Sistema > Logs logo após recarregar os scripts.":
        "See the error in Settings > System > Logs right after reloading scripts.",
    "O script foi apagado ou renomeado, mas a entidade ficou no registro.":
        "The script was deleted or renamed, but its entity stayed in the registry.",
    "Remova as entidades dos scripts que você não usa mais.": "Remove the entities of scripts you no longer use.",
    "Duas automações usam o mesmo id. O HA carrega só uma e ignora a outra, sem avisar na interface.":
        "Two automations use the same id. Home Assistant loads only one and silently ignores the other.",
    "Troque o id de uma delas por um valor único (qualquer texto ou número que não se repita) e recarregue as automações.":
        "Change the id of one of them to a unique value (any text or number not used elsewhere) and reload automations.",
    "Leia as notas de versão (breaking changes) e faça backup antes de atualizar.":
        "Read the release notes (breaking changes) and make a backup before updating.",
    "Configure backups automáticos em Configurações > Sistema > Backups, com cópia externa.":
        "Set up automatic backups in Settings > System > Backups, with an off-device copy.",
    "Ative backups automáticos diários.": "Enable daily automatic backups.",
    "Adicione um local externo (NAS, Google Drive, Home Assistant Cloud); se o disco falhar, perde tudo.":
        "Add an external location (NAS, Google Drive, Home Assistant Cloud); if the disk fails, you lose everything.",
    "Erros que o Guardian ainda não reconhece pelo texto. Cada um traz o que fazer na seção Análise de logs, de acordo com a origem (integração, integração personalizada ou add-on).":
        "Errors Guardian does not recognize by their text yet. Each one shows what to do in the Log analysis section, "
        "based on its source (integration, custom integration or add-on).",
    "Comece pelos que se repetem mais: abra a integração (link em cada item), recarregue-a e, se o erro voltar, procure a mensagem na documentação ou nas issues do projeto.":
        "Start with the most frequent ones: open the integration (link on each item), reload it and, if the error "
        "comes back, search for the message in the documentation or the project's issues.",
    "Exclua entidades ruidosas do recorder (exclude) e/ou reduza purge_keep_days.":
        "Exclude noisy entities from the recorder (exclude) and/or reduce purge_keep_days.",
    "Banco lento ou disco sobrecarregado.": "Slow database or overloaded disk.",
    "Integrações personalizadas são a causa mais comum de quebras após atualizações.":
        "Custom integrations are the most common cause of breakage after updates.",
    "Rode 'Verificar configuração' em Ferramentas do desenvolvedor antes de reiniciar.":
        "Run 'Check configuration' in Developer tools before restarting.",
    "Mova esses valores para secrets.yaml e use '!secret nome'. Eles foram ocultados neste relatório.":
        "Move these values to secrets.yaml and use '!secret name'. They were hidden in this report.",
    "Podem ser usados por add-ons ou ter sobrado de configurações antigas.":
        "They may be used by add-ons or be leftovers from old configurations.",
    "Sem default_config você precisa habilitar manualmente integrações como history, logbook, energy etc.":
        "Without default_config you must enable integrations such as history, logbook and energy manually.",
    "Configure recorder: com purge_keep_days e exclude para entidades que mudam muito.":
        "Configure recorder: with purge_keep_days and exclude for entities that change a lot.",
    "Provavelmente sobras de testes ou de equipamentos que não existem mais. Remova se não usa.":
        "Probably leftovers from tests or equipment that no longer exists. Remove them if unused.",
    "Elas podem ser úteis só para histórico ou para o app; confira antes de remover.":
        "They may be useful only for history or the app; check before removing.",
    "Add-ons parados ocupam espaço e entram nos backups. Desinstale os que não usa.":
        "Stopped add-ons take up space and are included in backups. Uninstall the ones you don't use.",
    "Itens do HACS sem uso deixam o boot mais lento e podem quebrar em atualizações.":
        "Unused HACS items slow down startup and may break on updates.",
    "Abra Configurações > Reparos para resolver.": "Open Settings > Repairs to resolve.",
    "Mais informações: ": "More information: ",
    # autodiag
    "Usa um dispositivo que não existe mais (removido ou re-pareado, o id mudou).":
        "Uses a device that no longer exists (removed or re-paired, its id changed).",
    "Abra a automação e troque o gatilho/condição/ação de dispositivo pelo novo dispositivo, ou use um gatilho de estado com o entity_id (sobrevive à troca de dispositivo).":
        "Open the automation and point the device trigger/condition/action to the new device, or use a state trigger "
        "with the entity_id (survives a device replacement).",
    "Usa uma integração ou plataforma que não está instalada/carregada.":
        "Uses an integration or platform that is not installed/loaded.",
    "Reinstale/configure a integração citada ou remova o gatilho que depende dela.":
        "Reinstall/configure the integration mentioned or remove the trigger that depends on it.",
    "Chama uma ação (serviço) que não existe.": "Calls an action (service) that does not exist.",
    "Troque a ação por uma existente (Ferramentas do desenvolvedor > Ações lista todas) ou reinstale a integração dela.":
        "Replace the action with an existing one (Developer tools > Actions lists them all) or reinstall its integration.",
    "Tem um entity_id escrito errado.": "Has a misspelled entity_id.",
    "Corrija o entity_id (formato dominio.nome, minúsculas, sem espaços).":
        "Fix the entity_id (format domain.name, lowercase, no spaces).",
    "Tem uma chave que não existe nesse lugar (erro de digitação ou indentação, ou opção removida do HA).":
        "Has a key that doesn't belong there (typo, wrong indentation, or an option removed from Home Assistant).",
    "Veja a chave citada no erro: corrija o nome ou a indentação, ou apague-a.":
        "Look at the key named in the error: fix its name or indentation, or delete it.",
    "Falta uma chave obrigatória.": "A required key is missing.",
    "Adicione a chave citada no erro (por exemplo trigger/platform, action/service ou entity_id).":
        "Add the key named in the error (for example trigger/platform, action/service or entity_id).",
    "Tem um template (Jinja) com erro de sintaxe.": "Has a (Jinja) template with a syntax error.",
    "Teste o template em Ferramentas do desenvolvedor > Modelo e corrija chaves {{ }} e aspas.":
        "Test the template in Developer tools > Template and fix the {{ }} braces and quotes.",
    "Usa um blueprint que não está mais na pasta blueprints.": "Uses a blueprint that is no longer in the blueprints folder.",
    "Reimporte o blueprint (Configurações > Automações > Blueprints) ou converta a automação para uma comum.":
        "Re-import the blueprint (Settings > Automations > Blueprints) or convert the automation to a regular one.",
    "O blueprint ganhou entradas novas e a automação não as preenche.":
        "The blueprint has new inputs that the automation does not fill in.",
    "Abra a automação e preencha as entradas que faltam do blueprint.": "Open the automation and fill in the missing blueprint inputs.",
    "Um valor está no formato errado (texto, número, hora ou lista).": "A value has the wrong format (text, number, time or list).",
    "Corrija o valor apontado no erro para o formato esperado.": "Change the value named in the error to the expected format.",
    "O Home Assistant recusou a configuração desta automação.": "Home Assistant rejected this automation's configuration.",
    "Leia o erro acima: ele aponta a chave e a posição (por exemplo, triggers[0]). Corrija no arquivo indicado ou no editor e recarregue as automações.":
        "Read the error above: it points to the key and position (for example, triggers[0]). Fix it in the indicated "
        "file or in the editor and reload automations.",
    "A automação não existe mais na configuração (foi apagada, renomeada ou o arquivo dela deixou de ser carregado), mas a entidade ficou no registro.":
        "The automation no longer exists in the configuration (it was deleted, renamed or its file is no longer "
        "loaded), but its entity stayed in the registry.",
    "Se não sente falta dela, remova a entidade. Se deveria existir, confira o arquivo/pacote que a definia.":
        "If you don't miss it, remove the entity. If it should exist, check the file/package that defined it.",
    "O HA marcou a automação como indisponível, mas o erro não está nos logs recentes.":
        "Home Assistant marked the automation unavailable, but the error is not in the recent logs.",
    "Reinicie o HA ou recarregue as automações (Ferramentas do desenvolvedor > YAML > Automações) e rode o Guardian de novo: o erro aparece no log logo após a recarga.":
        "Restart Home Assistant or reload automations (Developer tools > YAML > Automations) and run Guardian again: "
        "the error shows up in the log right after the reload.",
    " Ela não foi encontrada nos arquivos YAML lidos.": " It was not found in the YAML files that were read.",
    # logs: padrões conhecidos
    "Tentativas de login inválidas": "Invalid login attempts",
    "Alguém (ou algum app/dispositivo com senha antiga) está tentando acessar o HA com credenciais erradas.":
        "Someone (or an app/device with an old password) is trying to access Home Assistant with wrong credentials.",
    "Se o IP for desconhecido, verifique a exposição na internet. Ative 'ip_ban_enabled' e 'login_attempts_threshold' em http:. Se for um app seu, refaça o login nele.":
        "If the IP is unknown, check your internet exposure. Enable 'ip_ban_enabled' and 'login_attempts_threshold' "
        "under http:. If it is one of your apps, log in again there.",
    "IP banido por excesso de tentativas": "IP banned after too many attempts",
    "O HA bloqueou um IP após várias falhas de login.": "Home Assistant blocked an IP after several failed logins.",
    "Confira ip_bans.yaml; remova o IP se for de um dispositivo seu.": "Check ip_bans.yaml; remove the IP if it is one of your devices.",
    "Banco de dados não foi fechado corretamente": "Database was not closed properly",
    "O HA foi desligado sem encerrar o banco (queda de energia, desligamento à força ou falta de memória).":
        "Home Assistant stopped without closing the database (power loss, forced shutdown or out of memory).",
    "Use sempre Reiniciar/Desligar pela interface. Considere um nobreak. Se se repetir, verifique memória e cartão SD/SSD.":
        "Always restart/shut down from the UI. Consider a UPS. If it repeats, check memory and the SD card/SSD.",
    "Fila do recorder estourou": "Recorder queue overflowed",
    "O banco não está conseguindo gravar no ritmo dos eventos e o HA está descartando histórico.":
        "The database can't keep up with events and Home Assistant is dropping history.",
    "Exclua do recorder entidades que mudam muito (exclude), reduza purge_keep_days e verifique a velocidade do disco.":
        "Exclude fast-changing entities from the recorder, reduce purge_keep_days and check disk speed.",
    "Erro no banco de dados": "Database error",
    "O SQLite reportou bloqueio, erro de disco ou corrupção.": "SQLite reported a lock, disk error or corruption.",
    "Faça backup, verifique o disco. Se estiver corrompido, o HA renomeia o arquivo e cria um novo automaticamente.":
        "Make a backup and check the disk. If it is corrupted, Home Assistant renames the file and creates a new one.",
    "Disco cheio": "Disk full",
    "Não há espaço livre: o HA pode parar de gravar histórico, logs e backups.":
        "No free space: Home Assistant may stop recording history, logs and backups.",
    "Apague backups antigos, reduza o histórico do recorder ou expanda o disco.":
        "Delete old backups, reduce recorder history or expand the disk.",
    "Falta de memória": "Out of memory", "Um processo foi encerrado por falta de memória.": "A process was killed for lack of memory.",
    "Veja quais add-ons consomem mais memória e desative os que não usa.":
        "See which add-ons use the most memory and disable the ones you don't use.",
    "A integração não conseguiu iniciar; as entidades dela ficam indisponíveis.":
        "The integration failed to start; its entities are unavailable.",
    "Abra Configurações > Dispositivos e serviços e veja o erro da integração. Confira credenciais, IP do dispositivo e conectividade.":
        "Open Settings > Devices & services and look at the integration's error. Check credentials, device IP and connectivity.",
    "A inicialização desta integração está atrasando o boot do HA.": "This integration's setup is delaying Home Assistant startup.",
    "Verifique se o dispositivo/serviço está acessível. Se for uma integração personalizada, procure atualização.":
        "Check that the device/service is reachable. If it is a custom integration, look for an update.",
    "O HA está tentando de novo em segundo plano porque o dispositivo ou serviço não respondeu.":
        "Home Assistant keeps retrying in the background because the device or service did not respond.",
    "Verifique se o dispositivo está ligado e na rede, e se o IP não mudou (reserve IP fixo no roteador).":
        "Check that the device is on and on the network, and that its IP did not change (reserve a fixed IP on the router).",
    "A consulta (polling) a esta entidade demora mais que o intervalo de atualização.":
        "Polling this entity takes longer than its update interval.",
    "Aumente o scan_interval, desative o polling ou verifique a rede até o dispositivo.":
        "Increase scan_interval, disable polling or check the network to the device.",
    "A integração faz operações que travam o loop principal do HA, deixando tudo mais lento.":
        "The integration performs operations that block Home Assistant's event loop, slowing everything down.",
    "Atualize a integração. Se já estiver na última versão, abra uma issue no repositório dela.":
        "Update the integration. If it is already on the latest version, open an issue in its repository.",
    "A integração usa uma API do HA que será removida numa próxima versão; ela vai quebrar após atualizar.":
        "The integration uses a Home Assistant API that will be removed in an upcoming release; it will break after updating.",
    "Atualize a integração pelo HACS antes de atualizar o Home Assistant.": "Update the integration in HACS before updating Home Assistant.",
    "Integrações personalizadas carregadas": "Custom integrations loaded",
    "Integrações de terceiros não são testadas pelo Home Assistant.": "Third-party integrations are not tested by Home Assistant.",
    "Mantenha-as atualizadas e remova as que não usa.": "Keep them up to date and remove the ones you don't use.",
    "Configuração YAML obsoleta": "Deprecated YAML configuration",
    "Parte da configuração em YAML foi descontinuada e vai parar de funcionar.": "Part of the YAML configuration is deprecated and will stop working.",
    "Migre a integração para a interface (Configurações > Dispositivos e serviços) e remova o bloco do YAML.":
        "Migrate the integration to the UI (Settings > Devices & services) and remove the YAML block.",
    "Algo na configuração ou numa integração usa um recurso que será removido.":
        "Something in the configuration or an integration uses a feature that will be removed.",
    "Leia a mensagem completa e ajuste antes da versão citada.": "Read the full message and adjust before the version mentioned.",
    "Ação (serviço) inexistente sendo chamada": "Non-existent action (service) being called",
    "Uma automação/script chama uma ação que não existe (integração removida ou nome errado).":
        "An automation/script calls an action that does not exist (removed integration or wrong name).",
    "Corrija o nome da ação ou reinstale a integração que a fornece.": "Fix the action name or reinstall the integration that provides it.",
    "Automação/script falhando": "Automation/script failing",
    "Uma automação ou script começou mas parou com erro no meio.": "An automation or script started but stopped with an error.",
    "Abra o rastreamento (trace) da automação para ver o passo que falhou.": "Open the automation trace to see the step that failed.",
    "Duas configurações (automações, sensores template etc.) usam o mesmo id/unique_id. O HA carrega a primeira e ignora a outra a cada início.":
        "Two configurations (automations, template sensors etc.) use the same id/unique_id. Home Assistant loads the "
        "first one and ignores the other on every start.",
    "Procure o id citado na mensagem nos seus YAML (automations.yaml, packages, configuration.yaml) e troque um deles por um valor único. Depois recarregue a configuração.":
        "Search for the id from the message in your YAML (automations.yaml, packages, configuration.yaml) and change "
        "one of them to a unique value. Then reload the configuration.",
    "Automação com configuração inválida": "Automation with invalid configuration",
    "A automação não carrega e fica indisponível.": "The automation does not load and is unavailable.",
    "Corrija a automação no editor; a mensagem indica o campo com problema.":
        "Fix the automation in the editor; the message points to the problematic field.",
    "Automação disparada enquanto ainda rodava": "Automation triggered while still running",
    "Com mode: single, os novos disparos são ignorados enquanto a execução anterior não termina.":
        "With mode: single, new triggers are ignored until the previous run finishes.",
    "Se o comportamento esperado é reiniciar ou enfileirar, use mode: restart ou queued.":
        "If you expect it to restart or queue, use mode: restart or queued.",
    "Automação/script referencia entidades inexistentes": "Automation/script references missing entities",
    "Entidades renomeadas ou removidas continuam citadas em automações, scripts ou cenas.":
        "Renamed or removed entities are still referenced in automations, scripts or scenes.",
    "Atualize os entity_id citados na mensagem.": "Update the entity_ids mentioned in the message.",
    "Erro em template": "Template error",
    "Um template acessa algo que não existe ou retorna valor inválido.": "A template accesses something that doesn't exist or returns an invalid value.",
    "Use default/has_value (ex.: states('x') | float(0)) e teste em Ferramentas do desenvolvedor > Modelo.":
        "Use default/has_value (e.g. states('x') | float(0)) and test in Developer tools > Template.",
    "Conexão com o MQTT caindo": "MQTT connection dropping",
    "O HA perdeu a conexão com o broker MQTT; dispositivos MQTT ficam indisponíveis nesse período.":
        "Home Assistant lost the connection to the MQTT broker; MQTT devices are unavailable meanwhile.",
    "Verifique o add-on Mosquitto (log e memória) e a estabilidade da rede.": "Check the Mosquitto add-on (log and memory) and network stability.",
    "Falhas de comunicação Zigbee": "Zigbee communication failures",
    "Mensagens Zigbee não chegam: dispositivo longe, sem bateria ou interferência.":
        "Zigbee messages are not delivered: device too far, low battery or interference.",
    "Use extensão USB no coordenador (longe de USB 3.0 e Wi-Fi), adicione roteadores Zigbee e troque baterias.":
        "Use a USB extension for the coordinator (away from USB 3.0 and Wi-Fi), add Zigbee routers and replace batteries.",
    "A integração não alcança o dispositivo ou serviço na rede/internet.": "The integration can't reach the device or service on the network/internet.",
    "Confirme o IP do dispositivo (reserve no roteador), DNS e acesso à internet.": "Confirm the device IP (reserve it on the router), DNS and internet access.",
    "Erro de certificado SSL": "SSL certificate error", "Um certificado está inválido ou expirado.": "A certificate is invalid or expired.",
    "Renove o certificado (Let's Encrypt/DuckDNS) ou confira data/hora do sistema.":
        "Renew the certificate (Let's Encrypt/DuckDNS) or check the system date/time.",
    "A integração perdeu o acesso (senha trocada ou token expirado).": "The integration lost access (password changed or token expired).",
    "Use 'Reconfigurar' ou 'Reautenticar' na integração.": "Use 'Reconfigure' or 'Re-authenticate' on the integration.",
    "Add-on usa opções obsoletas": "Add-on uses deprecated options",
    "O add-on declara opções que o Supervisor marcou como obsoletas; pode parar de funcionar em versões futuras.":
        "The add-on declares options the Supervisor marked as deprecated; it may stop working in future versions.",
    "Atualize o add-on; se não houver atualização, avise o autor.": "Update the add-on; if there is no update, tell the author.",
    "Add-on local usa build.yaml obsoleto": "Local add-on uses deprecated build.yaml",
    "O formato de build do add-on está desatualizado.": "The add-on build format is outdated.", "Atualize o add-on.": "Update the add-on.",
    "Add-on travando e sendo reiniciado": "Add-on crashing and being restarted",
    "O watchdog encontrou o add-on parado e precisou reiniciá-lo.": "The watchdog found the add-on stopped and had to restart it.",
    "Veja o log do add-on para a causa (memória, configuração).": "Check the add-on log for the cause (memory, configuration).",
    "Supervisor reporta sistema não suportado/não saudável": "Supervisor reports an unsupported/unhealthy system",
    "O Supervisor detectou uma condição que pode bloquear atualizações.": "The Supervisor detected a condition that may block updates.",
    "Veja Configurações > Sistema > Reparos.": "See Settings > System > Repairs.",
    "Falha ao atualizar": "Update failed", "Uma atualização do HA, do sistema ou de add-on falhou.": "A Home Assistant, OS or add-on update failed.",
    "Verifique espaço em disco e conexão; tente de novo. Veja o log do Supervisor.":
        "Check disk space and connection; try again. See the Supervisor log.",
    "Erro registrado pelo Supervisor.": "Error logged by the Supervisor.",
    "Veja o log do Supervisor em Configurações > Sistema > Logs, confira Reparos e reinicie o Supervisor se travado.":
        "See the Supervisor log in Settings > System > Logs, check Repairs and restart the Supervisor if it is stuck.",
    "Veja o contexto em Configurações > Sistema > Logs (mensagens logo antes) e procure o texto da mensagem na documentação ou nas issues do Home Assistant.":
        "See the context in Settings > System > Logs (messages right before it) and search for the message in the "
        "documentation or Home Assistant issues.",
    # relatório: seções, tabelas e rótulos
    "Resumo executivo": "Executive summary", "Diagnóstico: problemas e recomendações": "Diagnostics: problems and recommendations",
    "Pontos de atenção prioritários": "Top priorities", "Nota de saúde": "Health score", "Análise de logs": "Log analysis",
    "Nenhum problema encontrado. 🎉": "No problems found. 🎉", "Nenhum aviso ou erro encontrado nos logs. 🎉": "No warnings or errors found in the logs. 🎉",
    "Linhas recentes dos logs do Core, do Supervisor e dos add-ons. Mensagens iguais (que só mudam números, IPs ou ids) são agrupadas. Os problemas reconhecidos trazem a causa provável e a correção.":
        "Recent lines from the Core, Supervisor and add-on logs. Identical messages (differing only by numbers, IPs or "
        "ids) are grouped. Recognized problems include the likely cause and the fix.",
    "Mensagens recorrentes (avisos e erros)": "Recurring messages (warnings and errors)", "O que fazer em cada problema": "What to do about each problem",
    "Configuração declarada em arquivos YAML, a partir do configuration.yaml e de todos os arquivos incluídos (!include, !include_dir_*, packages). Senhas e tokens em texto puro aparecem como «oculto pelo Guardian»; o conteúdo de secrets.yaml nunca é lido, apenas o nome das chaves.":
        "Configuration declared in YAML files, starting from configuration.yaml and every included file (!include, "
        "!include_dir_*, packages). Plain-text passwords and tokens are shown as «oculto pelo Guardian» (hidden); the "
        "contents of secrets.yaml are never read, only the key names.",
    "Domínios no configuration.yaml": "Domains in configuration.yaml", "Mapa de arquivos": "File map",
    "Arquivos principais": "Main files", "Segredos (apenas nomes)": "Secrets (names only)", "Lista completa": "Full list",
    "Por domínio": "By domain", "Componentes carregados": "Loaded components", "Entidades na cena": "Entities in the scene",
    "Pasta custom_components": "custom_components folder", "Chaves principais": "Top-level keys",
    "Sim": "Yes", "Não": "No", "não": "no", "Arquivo": "File", "Entidade": "Entity", "Área": "Area", "Andar": "Floor",
    "Condições": "Conditions", "Ações": "Actions", "Gatilhos": "Triggers", "Incluído por": "Included by", "Nível": "Level",
    "Última vez": "Last seen", "Domínios": "Domains", "Domínio": "Domain", "Descrição": "Description", "Último uso": "Last used",
    "Versão": "Version", "Atualização": "Update", "Início automático": "Start on boot", "Atualização automática": "Auto update",
    "Ocorrências": "Occurrences", "Período": "Period", "Instância": "Instance", "Comunicação": "Communication",
    "Automação": "Automation", "Último disparo": "Last triggered", "Integração": "Integration", "Card do painel": "Dashboard card",
    "Versão do Home Assistant": "Home Assistant version", "Tipo de instalação": "Installation type",
    "Placa / máquina": "Board / machine", "Fuso horário": "Time zone", "País / moeda": "Country / currency",
    "Sistema operacional": "Operating system", "Idioma": "Language", "Unidades": "Units", "Disco": "Disk",
    "Nome": "Name", "Estado": "State", "Modelo": "Model", "Fabricante": "Manufacturer", "Tipo": "Type", "Tamanho": "Size",
    "Caminho": "Path", "Origem": "Source", "Plataforma": "Platform", "Fonte": "Source", "Gravidade": "Severity",
    "Componente": "Component", "Mensagem": "Message", "Vezes": "Count", "Linhas": "Lines", "Erros": "Errors", "Avisos": "Warnings",
    "Quantidade": "Count", "Item": "Item", "Modo": "Mode", "Cena": "Scene", "Pessoas": "People", "Painel": "Dashboard",
    "Abas": "Views", "Cards": "Cards", "Tema": "Theme", "Dispositivo": "Device", "Erro": "Error", "Aviso": "Warning",
    "Script Python": "Python script", "Casa": "Home",
    "integrações": "integrations", "áreas": "areas", "automações": "automations", "dispositivos": "devices",
    "entidades": "entities", "cenas": "scenes", "scripts": "scripts", "add-ons": "add-ons", "painéis": "dashboards",
    "Integrações": "Integrations", "Cenas": "Scenes", "Painéis": "Dashboards", "Pessoas ": "People ",
    "integração": "integration", "card do painel": "dashboard card", "se/então": "if/then", "variáveis": "variables",
    "sequência": "sequence", "habilitado (sem opções)": "enabled (no options)", "(diretório)": "(directory)",
    "Home Assistant OS": "Home Assistant OS",
    "Visão geral (padrão)": "Overview (default)",
    # 0.6.0
    "Assist": "Assist", "Painéis": "Dashboards", "Resolver no HA": "Fix in Home Assistant", "Abrir painel": "Open dashboard",
    "novo": "new", "Novo": "New", "Resolvido": "Resolved", "Nada mudou nos achados.": "No changes in the findings.",
    "Blueprints sem uso": "Unused blueprints", "Apague os blueprints que nenhuma automação/script usa.": "Delete the blueprints no automation/script uses.",
    "Automações citam entidades inexistentes": "Automations reference missing entities",
    "Abra cada automação e troque as entidades citadas.": "Open each automation and replace the entities mentioned.",
    "Scripts citam entidades inexistentes": "Scripts reference missing entities",
    "Abra cada script e troque as entidades citadas.": "Open each script and replace the entities mentioned.",
    "Painéis citam entidades inexistentes": "Dashboards reference missing entities",
    "Edite o painel e troque ou remova os cards dessas entidades.": "Edit the dashboard and replace or remove those entities' cards.",
    "Repositórios removidos do catálogo do HACS": "Repositories removed from the HACS catalog",
    "O autor tirou o repositório do HACS: procure um substituto e remova-o.": "The author removed the repository from HACS: find a replacement and remove it.",
    "Arquivos públicos em /local": "Public files in /local",
    "Mova para fora da pasta www o que não precisa ser público.": "Move anything that doesn't need to be public out of the www folder.",
    "Migre a integração para a interface e remova o bloco do YAML.": "Migrate the integration to the UI and remove the YAML block.",
    "Abra Configurações > Reparos: cada item explica o problema e como resolver.": "Open Settings > Repairs: each item explains the problem and how to fix it.",
    "A pasta existe em custom_components, mas a integração não tem configuração nem está carregada.":
        "The folder exists in custom_components, but the integration has no configuration and is not loaded.",
    "Integrações personalizadas sem uso deixam o boot mais lento e podem quebrar em atualizações.":
        "Unused custom integrations slow down startup and may break on updates.",
    "Qualquer pessoa que alcance o HA (ou o endereço externo) baixa esses arquivos sem senha.":
        "Anyone who can reach Home Assistant (or its external address) can download these files without a password.",
    "Tudo que está em config/www fica acessível em http://seu-ha/local/... sem login. Este arquivo parece conter dados da casa (inventário, relatório, configuração ou backup).":
        "Everything in config/www is available at http://your-ha/local/... without login. This file seems to contain "
        "data about the home (inventory, report, configuration or backup).",
    "A entidade não é mais gravada (excluída do recorder).": "The entity is no longer recorded (excluded from the recorder).",
    "A entidade está excluída do recorder, então não gera estatísticas.": "The entity is excluded from the recorder, so it has no statistics.",
    "A entidade não existe mais, mas o histórico de longo prazo dela ficou no banco.": "The entity no longer exists, but its long-term history is still in the database.",
    "O sensor perdeu o state_class: as estatísticas de longo prazo pararam.": "The sensor lost its state_class: long-term statistics stopped.",
    "A unidade do sensor mudou e não bate com as estatísticas antigas.": "The sensor's unit changed and doesn't match the old statistics.",
    "O tipo de média do sensor mudou.": "The sensor's mean type changed.",
    "Se o sensor foi removido ou não precisa de histórico longo, limpe as estatísticas. Se deveria ter, adicione state_class (measurement/total/total_increasing) ao sensor.":
        "If the sensor was removed or doesn't need long-term history, clear its statistics. If it should have them, add "
        "state_class (measurement/total/total_increasing) to the sensor.",
    "Corrija em Ferramentas do desenvolvedor > Estatísticas (botão 'Corrigir').": "Fix it in Developer tools > Statistics ('Fix' button).",
    "Ferramentas do desenvolvedor > Estatísticas > Corrigir problema > Apagar": "Developer tools > Statistics > Fix issue > Delete",
    "Apagar o histórico de longo prazo dessas entidades? Não dá para desfazer.": "Delete the long-term history of these entities? This can't be undone.",
    "Abrir Ferramentas > Estatísticas": "Open Developer tools > Statistics",
    "Estatísticas órfãs ocupam espaço e poluem os gráficos de energia e histórico.": "Orphaned statistics take up space and clutter energy and history graphs.",
    "Versão incompatível entre a integração e o dispositivo/serviço.": "Version mismatch between the integration and the device/service.",
    "Atualize o lado mais antigo: o app/serviço no dispositivo (ex.: System Bridge no PC, firmware) ou a integração (atualização do HA/HACS). Depois recarregue.":
        "Update the older side: the app/service on the device (e.g. System Bridge on the PC, firmware) or the integration "
        "(Home Assistant/HACS update). Then reload.",
    "Credenciais recusadas.": "Credentials rejected.",
    "Use 'Reconfigurar'/'Reautenticar' na integração e informe a senha ou token novos.": "Use 'Reconfigure'/'Re-authenticate' on the integration and enter the new password or token.",
    "O HA não alcança o dispositivo ou serviço.": "Home Assistant can't reach the device or service.",
    "Confira se está ligado e na rede e se o IP não mudou (reserve IP fixo no roteador). Depois recarregue.":
        "Check that it is on and on the network and that its IP did not change (reserve a fixed IP on the router). Then reload.",
    "A integração não ficou pronta e o HA está tentando de novo.": "The integration did not become ready and Home Assistant is retrying.",
    "Verifique se o dispositivo/serviço está ligado e acessível; veja o erro na página da integração.": "Check that the device/service is on and reachable; see the error on the integration page.",
    "A integração não carregou.": "The integration did not load.",
    "Abra a integração para ver o erro; recarregue ou reconfigure.": "Open the integration to see the error; reload or reconfigure it.",
    "Abrir Assistentes de voz": "Open Voice assistants",
    "Abra o assistente e escolha um agente de conversa que exista (ex.: Home Assistant).": "Open the assistant and pick a conversation agent that exists (e.g. Home Assistant).",
    "Edite o painel e troque ou remova os cards dessas entidades (aparecem como 'Entidade não encontrada').":
        "Edit the dashboard and replace or remove those entities' cards (they show 'Entity not found').",
    "O botão não faz nada ao ser tocado. Troque a ação por uma existente ou remova o botão.": "The button does nothing when tapped. Replace the action with an existing one or remove the button.",
    "Cópias criadas por âncoras YAML, não automações diferentes com o mesmo id.": "Copies created by YAML anchors, not different automations with the same id.",
    "Procure o id citado na mensagem nos seus YAML (automations.yaml, packages, configuration.yaml) e troque um deles por um valor único. Depois recarregue a configuração. Se o arquivo tiver linhas '- *id001', são cópias da mesma automação criadas por âncora YAML: apague essas linhas.":
        "Search for the id from the message in your YAML (automations.yaml, packages, configuration.yaml) and change one of "
        "them to a unique value. Then reload the configuration. If the file has '- *id001' lines, they are copies of the "
        "same automation created by a YAML anchor: delete those lines.",

    # painel e páginas simples
    "Processar novamente": "Scan again", "Processar agora": "Scan now", "Exportar PDF": "Export PDF",
    "Baixar Markdown": "Download Markdown", "Baixar HTML": "Download HTML", "Baixar dados (JSON)": "Download data (JSON)",
    "Baixar ZIP da configuração": "Download configuration ZIP", "Gerado pelo Home Assistant Guardian.": "Generated by Home Assistant Guardian.",
    "Varredura em andamento… esta página atualiza sozinha.": "Scan in progress… this page refreshes by itself.",
    "Varredura iniciada. Esta página volta ao relatório quando terminar.": "Scan started. This page returns to the report when it finishes.",
    "Acesso permitido somente pelo Ingress do Home Assistant.": "Access allowed only through Home Assistant Ingress.",
    "Como corrigir à mão": "How to fix it by hand", "erro e como corrigir": "error and how to fix it",
    "O que fazer:": "What to do:", "Erro:": "Error:", "Como corrigir:": "How to fix:", "Arquivo:": "File:", "linha": "line",
    "Nenhum item.": "No items.", "Filtrar…": "Filter…", "Filtrar tabela": "Filter table", "abrir": "open", "Sumário": "Contents",
    "Gerado em": "Generated on", "Como corrigir (pelo painel do Guardian ou à mão):": "How to fix (from the Guardian panel or by hand):",
    "Clique de novo para confirmar": "Click again to confirm",
    "Processando novamente… a página recarrega sozinha quando terminar.": "Scanning again… the page reloads by itself when done.",
    "Processando…": "Scanning…", "No HA: ": "In Home Assistant: ",
    "Guardian: documentação do HA": "Guardian: Home Assistant documentation",
    # Apoie o projeto (PT2VHF Support); textos do Mesh Analyzer v0.7.0, adaptados ao Guardian
    "Apoie o projeto": "Support the project",
    "Apoie o projeto: contribuição voluntária. O Guardian é e continuará gratuito.":
        "Support the project: voluntary contribution. Guardian is and will remain free.",
    "Todos os aplicativos PT2VHF são 100% gratuitos, sem publicidade, assinaturas obrigatórias ou limitações de "
    "funcionalidades. Sua contribuição voluntária ajuda a manter a infraestrutura, os equipamentos de teste e o "
    "desenvolvimento de novas funcionalidades.":
        "All PT2VHF applications are 100% free, with no advertising, mandatory subscriptions or feature limitations. "
        "Your voluntary contribution helps maintain the infrastructure, the test equipment and the development of "
        "new features.",
    "Verificando os meios de contribuição...": "Checking the contribution methods...",
    "Contribuições temporariamente indisponíveis. As demais funcionalidades permanecem operacionais.":
        "Contributions are temporarily unavailable. All other features remain operational.",
    "Pix — contribuição em reais": "Pix — contribution in Brazilian reais",
    "Escolha um valor para gerar o QR Code e o Pix Copia e Cola.":
        "Choose an amount to generate the QR code and the Pix copy-and-paste code.",
    "Valor da contribuição": "Contribution amount", "Outro valor (R$)": "Other amount (R$)", "Gerar Pix": "Generate Pix",
    "Valor livre": "Open amount", "O valor é informado por você no aplicativo do banco": "You enter the amount in your banking app",
    "Valor livre (informado por você no aplicativo do banco)": "Open amount (you enter it in your banking app)",
    "Mínimo": "Minimum", "máximo": "maximum", "Beneficiário esperado:": "Expected recipient:", "Valor:": "Amount:",
    "Pix Copia e Cola": "Pix copy and paste", "Copiar código Pix": "Copy Pix code",
    "Salvar QR Code (PNG)": "Save QR code (PNG)", "QR Code Pix": "Pix QR code",
    "Como pagar: abra o aplicativo do seu banco, escolha Pix e leia o QR Code, ou cole o código em Pix Copia e Cola.":
        "How to pay: open your banking app, choose Pix and scan the QR code, or paste the code under Pix copy and paste.",
    "Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco.":
        "Before confirming the Pix, check the recipient's name and details shown by your bank.",
    "O Guardian nunca pede senha, token, código de autenticação ou dados de cartão, e não acompanha nem confirma "
    "pagamentos.":
        "Guardian never asks for passwords, tokens, authentication codes or card details, and it does not track or "
        "confirm payments.",
    "contribuição internacional": "international contribution",
    "contribuição avulsa ou recorrente": "one-time or recurring contribution",
    "Os links abrem em uma nova aba do seu navegador. O pagamento é feito no site do serviço, nunca dentro do "
    "Guardian.":
        "Links open in a new tab of your browser. Payment happens on the service's website, never inside Guardian.",
    "Obrigado pelo apoio! 73 de PT2VHF": "Thank you for your support! 73 de PT2VHF", "Fechar": "Close",
    "Código Pix copiado. Copiar não confirma o pagamento: conclua no aplicativo do seu banco.":
        "Pix code copied. Copying does not confirm the payment: complete it in your banking app.",
    "Não foi possível copiar. Selecione o código e copie manualmente.":
        "Could not copy. Select the code and copy it manually.",
    "Download do QR Code solicitado. Verifique a pasta de downloads.":
        "QR code download requested. Check your downloads folder.",
    "Não foi possível salvar o QR Code.": "Could not save the QR code.",
    "Informe um valor.": "Enter an amount.", "Valor inválido.": "Invalid amount.",
    "Valor fora da faixa permitida.": "Amount outside the allowed range.",
}

# Modelos com lacunas {}: a ordem das lacunas em inglês pode mudar com {0}, {1}...
TEMPLATES: list[tuple[str, str]] = [
    *((f"{{}}: {pt}{{}}", f"{{}}: {en}{{}}") for pt, en in (
        ("erro de configuração", "setup error"), ("tentando novamente", "retrying"), ("não carregada", "not loaded"),
        ("falha ao descarregar", "failed to unload"), ("erro de migração", "migration error"))),
    ("{} id(s) de automação duplicado(s): automações ignoradas", "{} duplicate automation id(s): automations ignored"),
    ("Pouco espaço em disco: {} GB livres de {} GB", "Low disk space: {} GB free of {} GB"),
    ("{} problema(s) no Resolution Center", "{} issue(s) in the Resolution Center"),
    ("{} sugestão(ões) do Supervisor", "{} Supervisor suggestion(s)"),
    ("{} integração(ões) com falha", "{} failed integration(s)"),
    ("{} integração(ões) desativada(s)", "{} disabled integration(s)"),
    ("{} descoberta(s) ignorada(s)", "{} ignored discovery(ies)"),
    ("{} dispositivo(s) offline (todas as entidades indisponíveis)", "{} offline device(s) (all entities unavailable)"),
    ("{} dispositivo(s) sem área", "{} device(s) without an area"),
    ("{} entidade(s) indisponível(is)", "{} unavailable entity(ies)"),
    ("{} entidade(s) órfã(s) (integração não fornece mais)", "{} orphaned entity(ies) (no longer provided by the integration)"),
    ("{} nome(s) amigável(is) duplicado(s)", "{} duplicate friendly name(s)"),
    ("{} entidades desativadas pelo usuário", "{} entities disabled by the user"),
    ("{} bateria(s) abaixo de {}%", "{} battery(ies) below {}%"),
    ("{} automação(ões) desligada(s)", "{} automation(s) turned off"),
    ("{} automação(ões) nunca disparada(s)", "{} automation(s) never triggered"),
    ("{} automação(ões) sem disparar há mais de {} dias", "{} automation(s) not triggered for more than {} days"),
    ("{} automação(ões) referenciam entidades inexistentes", "{} automation(s) reference missing entities"),
    ("{} automação(ões) sem 'id'", "{} automation(s) without an 'id'"),
    ("{} automação(ões) sem descrição", "{} automation(s) without a description"),
    ("{} automação(ões) usam gatilhos de dispositivo", "{} automation(s) use device triggers"),
    ("{} automação(ões) com erro de configuração", "{} automation(s) with configuration errors"),
    ("{} automação(ões) que não existem mais (entidades órfãs)", "{} automation(s) that no longer exist (orphaned entities)"),
    ("{} script(s) referenciam entidades inexistentes", "{} script(s) reference missing entities"),
    ("{} script(s) com erro", "{} script(s) with errors"),
    ("{} script(s) que não existem mais (entidades órfãs)", "{} script(s) that no longer exist (orphaned entities)"),
    ("{} atualização(ões) disponível(is)", "{} update(s) available"),
    ("Último backup há {} dias", "Last backup {} days ago"),
    ("{} tipo(s) de erro sem diagnóstico automático", "{} error type(s) without automatic diagnosis"),
    ("Banco do recorder com {} MB", "Recorder database is {} MB"),
    ("Recorder com fila de {} eventos", "Recorder queue of {} events"),
    ("{} integração(ões) personalizada(s) (custom_components)", "{} custom integration(s) (custom_components)"),
    ("{} erro(s) ao ler os arquivos YAML", "{} error(s) reading the YAML files"),
    ("{} senha(s)/token(s) em texto puro na configuração", "{} plain-text password(s)/token(s) in the configuration"),
    ("{} segredo(s) definido(s) e não usado(s) nos YAML", "{} secret(s) defined but not used in the YAML"),
    ("{} '!secret' sem valor em secrets.yaml", "{} '!secret' without a value in secrets.yaml"),
    ("{} integração(ões) sem nenhuma entidade ou dispositivo", "{} integration(s) without any entity or device"),
    ("{} integração(ões) sem entidades usadas em automações, scripts, cenas ou painéis",
     "{} integration(s) whose entities are not used in automations, scripts, scenes or dashboards"),
    ("{} add-on(s) instalado(s) mas parado(s)", "{} add-on(s) installed but stopped"),
    ("{} item(ns) do HACS instalado(s) sem uso", "{} HACS item(s) installed but unused"),
    ("{} ({}) — parado, início {}", "{} ({}) — stopped, start {}"),
    ("{}: {} entidade(s), nenhuma usada", "{}: {} entity(ies), none used"),
    ("{} (última vez há {} dias)", "{} (last time {} days ago)"),
    ("{} ({}x no log)", "{} ({}x in the log)"),
    ("{} — {} componente(s)", "{} — {} component(s)"),
    ("Checagem {} falhou", "Check {} failed"),
    ("O erro exato e o que fazer aparecem em cada item ({} com o erro encontrado nos reparos/logs).",
     "The exact error and what to do are shown on each item ({} with the error found in repairs/logs)."),
    (" Esta automação não é editável pela interface: edite em {}, linha {}.", " This automation can't be edited in the UI: edit {}, line {}."),
    ("{} Esta automação não é editável pela interface: edite em {}, linha {}.", "{} This automation can't be edited in the UI: edit {}, line {}."),
    ("{} Ela não foi encontrada nos arquivos YAML lidos.", "{} It was not found in the YAML files that were read."),
    ("{} GB usados de {} GB", "{} GB used of {} GB"),
    ("Documentação do Home Assistant — {}", "Home Assistant documentation — {}"),
    ("Documento gerado automaticamente pelo Home Assistant Guardian em {}. Ele descreve a instalação como ela está agora e lista problemas encontrados e recomendações.",
     "Document generated automatically by Home Assistant Guardian on {}. It describes the installation as it is now and "
     "lists the problems found and recommendations."),
    ("Integrações ({})", "Integrations ({})"), ("Automações ({})", "Automations ({})"), ("Áreas ({})", "Areas ({})"),
    ("Painéis ({})", "Dashboards ({})"), ("Dispositivos ({})", "Devices ({})"), ("Entidades ({})", "Entities ({})"),
    ("Scripts ({})", "Scripts ({})"), ("Cenas ({})", "Scenes ({})"), ("Add-ons ({})", "Add-ons ({})"), ("HACS ({})", "HACS ({})"),
    ("{} item(ns)", "{} item(s)"),
    # 0.6.0
    ("[{}] {} ({})", "[{}] {} ({})"),
    ("{} Origem: {}.", "{} Source: {}."), ("painel '{}'", "dashboard '{}'"), ("{}, linha {}", "{}, line {}"),
    ("{} integração(ões) personalizada(s) instalada(s) e não configurada(s)", "{} custom integration(s) installed but not configured"),
    ("Se não vai usar, remova pelo HACS ({}) e reinicie o HA.", "If you won't use it, remove it in HACS ({}) and restart Home Assistant."),
    ("Se não vai usar, apague a pasta /config/custom_components/{} e reinicie o HA. Se vai usar, adicione em Configurações > Dispositivos e serviços.",
     "If you won't use it, delete the folder /config/custom_components/{} and restart Home Assistant. If you will, add it "
     "in Settings > Devices & services."),
    ("{} arquivo(s) público(s) em /local com dados da casa", "{} public file(s) in /local with home data"),
    ("Mova o arquivo para fora de www (por exemplo para /share) ou apague-o: www/{}.", "Move the file out of www (for example to /share) or delete it: www/{}."),
    ("Problema nas estatísticas ({}).", "Statistics issue ({})."),
    ("Limpar estatísticas de {} entidade(s)", "Clear statistics of {} entity(ies)"),
    ("{} problema(s) nas estatísticas de longo prazo", "{} long-term statistics issue(s)"),
    ("{} assistente(s) de voz com agente de conversa inexistente", "{} voice assistant(s) with a missing conversation agent"),
    ("{} entidade(s) inexistente(s) em painéis", "{} missing entity(ies) in dashboards"),
    ("{} ação(ões) inexistente(s) em botões de painéis", "{} missing action(s) in dashboard buttons"),
    ("{} item(ns) repetido(s) por âncora YAML (*id)", "{} item(s) repeated by YAML anchor (*id)"),
    ("{} ({}:{}) repetida {}x por *{}", "{} ({}:{}) repeated {}x by *{}"),
    ("O arquivo tem a âncora '&{}' e {} linha(s) '- *{}', que criam cópias idênticas do mesmo item (mesmo id). O HA carrega um e ignora as cópias, avisando no log que o id já existe.",
     "The file has the anchor '&{}' and {} '- *{}' line(s), which create identical copies of the same item (same id). "
     "Home Assistant loads one and ignores the copies, logging that the id already exists."),
    ("Apague as linhas {} ('- *{}') de {} e tire o '&{}' da linha {}. Depois recarregue as automações/scripts.",
     "Delete lines {} ('- *{}') from {} and remove the '&{}' on line {}. Then reload automations/scripts."),
    ("Desde a última varredura ({}, nota {})", "Since the last scan ({}, score {})"),

    ("{} (desativada)", "{} (disabled)"), ("{} (card do painel) {}", "{} (dashboard card) {}"),
    ("{} (integração) {}", "{} (integration) {}"), ("{} (card do painel)", "{} (dashboard card)"),
    ("{} (integração)", "{} (integration)"), ("Gerado em {}", "Generated on {}"), ("Nota de saúde {}/100", "Health score {}/100"),
    ("Pasta de configuração {} indisponível", "Configuration folder {} unavailable"),
    ("Nenhum relatório ainda. {}", "No report yet. {}"),
    ("condição {}", "condition {}"), ("ação de dispositivo ({})", "device action ({})"),
    ("{}: YAML inválido — {}", "{}: invalid YAML — {}"),
    # ações e links
    ("Recarregar {}", "Reload {}"), ("Remover todas as {} entidades órfãs", "Remove all {} orphaned entities"),
    ("Remover {} do HACS", "Remove {} from HACS"), ("Remover {}", "Remove {}"), ("Atualizar {}", "Update {}"),
    ("Desinstalar {}", "Uninstall {}"), ("Aplicar {}", "Apply {}"), ("Ignorar reparo {}", "Ignore repair {}"),
    ("Configurações > Dispositivos e serviços > {} > ⋮ > Recarregar", "Settings > Devices & services > {} > ⋮ > Reload"),
    ("Configurações > Dispositivos e serviços > {} > ⋮ > Excluir", "Settings > Devices & services > {} > ⋮ > Delete"),
    ("Configurações > Entidades > {} > ⚙ > Excluir", "Settings > Entities > {} > ⚙ > Delete"),
    ("Remover a integração '{}' e todos os seus dispositivos e entidades? Não dá para desfazer.",
     "Remove the integration '{}' and all its devices and entities? This can't be undone."),
    ("Remover a entidade órfã {} do registro?", "Remove the orphaned entity {} from the registry?"),
    ("Remover as {} entidades órfãs do registro?", "Remove the {} orphaned entities from the registry?"),
    ("Desinstalar o add-on '{}'? A configuração dele será apagada.", "Uninstall the add-on '{}'? Its configuration will be deleted."),
    ("Remover '{}' do HACS? Os arquivos serão apagados (reinicie o HA depois, se for integração).",
     "Remove '{}' from HACS? Its files will be deleted (restart Home Assistant afterwards if it is an integration)."),
    ("Ferramentas do desenvolvedor > Ações:\n{}", "Developer tools > Actions:\n{}"),
    ("{} feita(s), {} falharam: {}", "{} done, {} failed: {}"), ("{} feita(s).", "{} done."),
    ("Abrir integração {}", "Open integration {}"), ("Abrir add-on {}", "Open add-on {}"), ("Documentação de {}", "{} documentation"),
    ("Mais informações: {}", "More information: {}"),
    # logs
    ("Falha ao iniciar integração {}", "Integration {} failed to start"),
    ("Integração demora para iniciar: {}", "Integration slow to start: {}"),
    ("Integração não pronta: {}", "Integration not ready: {}"),
    ("Atualização lenta de entidade ({})", "Slow entity update ({})"),
    ("Chamada bloqueante em {}", "Blocking call in {}"),
    ("Integração personalizada '{}' usa recurso que vai deixar de funcionar", "Custom integration '{}' uses a feature that will stop working"),
    ("Uso de recurso descontinuado ({})", "Use of a deprecated feature ({})"),
    ("ID duplicado em {}: uma entidade está sendo ignorada", "Duplicate ID in {}: an entity is being ignored"),
    ("Falhas de conexão ({})", "Connection failures ({})"),
    ("Falha de autenticação em integração ({})", "Integration authentication failure ({})"),
    ("Erro em {}", "Error in {}"), ("Aviso em {}", "Warning in {}"),
    ("Erro registrado pelo add-on {}.", "Error logged by the add-on {}."), ("Erro registrado por '{}'.", "Error logged by '{}'."),
    ("Erro na integração personalizada '{}' (instalada pelo HACS ou à mão, sem suporte oficial).",
     "Error in the custom integration '{}' (installed via HACS or by hand, not officially supported)."),
    ("Erro na integração '{}'.", "Error in the integration '{}'."),
    ("1) Abra o add-on {} e veja a aba Log logo antes do erro. 2) Confira as opções na aba Configuração. 3) Reinicie o add-on. 4) Se persistir, atualize-o ou procure a mensagem na documentação/issues do add-on.",
     "1) Open the add-on {} and check the Log tab right before the error. 2) Check the options in the Configuration "
     "tab. 3) Restart the add-on. 4) If it persists, update it or search for the message in the add-on's docs/issues."),
    ("1) Atualize '{0}' pelo HACS e reinicie o HA. 2) Recarregue a integração. 3) Se continuar, procure a mensagem nas issues do repositório dela (link no HACS > ⋮ > Repositório) e abra uma issue com este trecho do log. 4) Se não usa mais, remova-a.",
     "1) Update '{0}' in HACS and restart Home Assistant. 2) Reload the integration. 3) If it continues, search for the "
     "message in its repository issues (link in HACS > ⋮ > Repository) and open an issue with this log excerpt. "
     "4) If you no longer use it, remove it."),
    ("1) Abra a integração {} e veja se está carregada; recarregue-a. 2) Confira credenciais, IP e se o dispositivo/serviço está ligado e acessível. 3) Leia a documentação da integração (link abaixo). 4) Se o erro continuar após atualizar o HA, procure a mensagem nas issues do Home Assistant.",
     "1) Open the integration {} and check that it is loaded; reload it. 2) Check credentials, IP and whether the "
     "device/service is on and reachable. 3) Read the integration's documentation (link below). 4) If the error "
     "continues after updating Home Assistant, search for the message in the Home Assistant issues."),
]


def _compile(pt: str) -> re.Pattern:
    parts = pt.split("{}") if "{0}" not in pt else re.split(r"\{\d\}", pt)
    return re.compile("".join(re.escape(p) + ("(.*)" if i < len(parts) - 1 else "") for i, p in enumerate(parts)) + r"\Z", re.S)


_COMPILED = sorted(((_compile(pt), en, len(re.sub(r"\{\d?\}", "", pt))) for pt, en in TEMPLATES), key=lambda t: -t[2])


def _balanced(g: str) -> bool:
    """Evita que um modelo engula parte de outro, ex.: 'Falhas de conexão (tuya) (48x no log)'."""
    depth = 0
    for ch in g:
        depth += (ch == "(") - (ch == ")")
        if depth < 0:
            return False
    return depth == 0


def tr(text: Any, lang: str | None = None) -> Any:
    """Traduz um texto do pt-BR para o idioma pedido (ou o atual)."""
    lang = lang or CURRENT
    if lang == "pt-BR" or not isinstance(text, str) or not text.strip():
        return text
    if text in EXACT:
        return EXACT[text]
    for rx, en, _ in _COMPILED:
        m = rx.match(text)
        if m and all(_balanced(g) for g in m.groups()):
            return en.format(*(tr(g, lang) for g in m.groups()))
    return text


def translate_result(result: dict[str, Any], lang: str) -> dict[str, Any]:
    """Traduz os textos dos achados e da análise de logs (mantém dados, nomes e ids)."""
    if lang == "pt-BR":
        return result
    for f in result.get("findings", []):
        for k in ("category", "title", "detail", "suggestion"):
            f[k] = tr(f.get(k), lang)
        old_items = f.get("items") or []
        new_items = [tr(i, lang) for i in old_items]
        ren = dict(zip(old_items, new_items))
        f["items"] = new_items
        f["item_links"] = {ren.get(k, k): v for k, v in (f.get("item_links") or {}).items()}
        f["item_details"] = {ren.get(k, k): {dk: tr(dv, lang) if dk in ("what", "fix") else dv for dk, dv in d.items()}
                             for k, d in (f.get("item_details") or {}).items()}
        for a in f.get("actions") or []:
            for k in ("label", "confirm", "command"):
                a[k] = tr(a.get(k), lang)
        for link in f.get("links") or []:
            link["label"] = tr(link["label"], lang)
    ch = result.get("changes") or {}
    for k in ("new", "resolved"):
        ch[k] = [[tr(c, lang), tr(t, lang)] for c, t in ch.get(k) or []]
    for g in ((result.get("inventory") or {}).get("logs") or {}).get("groups") or []:
        for k in ("title", "explanation", "fix", "category"):
            g[k] = tr(g.get(k), lang)
        for link in g.get("links") or []:
            link["label"] = tr(link["label"], lang)
    return result


def translate_doc(doc: dict[str, Any], lang: str) -> dict[str, Any]:
    """Traduz o documento montado (títulos, tabelas, rótulos); blocos de código ficam como estão."""
    doc["lang"] = lang
    if lang == "pt-BR":
        return doc

    def blocks(bs: list) -> list:
        out = []
        for b in bs:
            kind = b[0]
            if kind in ("p", "h3"):
                out.append((kind, tr(b[1], lang)))
            elif kind == "kv":
                out.append((kind, {tr(k, lang): tr(v, lang) for k, v in b[1].items()}))
            elif kind == "table":
                out.append((kind, [tr(h, lang) for h in b[1]], [[tr(c, lang) for c in r] for r in b[2]]))
            elif kind == "list":
                out.append((kind, [tr(i, lang) for i in b[1]]))
            elif kind == "links":
                out.append((kind, [{**link, "label": tr(link["label"], lang)} for link in b[1]]))
            elif kind == "details":
                out.append((kind, tr(b[1], lang), blocks(b[2])))
            else:
                out.append(b)
        return out

    doc["title"] = tr(doc["title"], lang)
    doc["sections"] = [(sid, tr(title, lang), blocks(bs)) for sid, title, bs in doc["sections"]]
    return doc
