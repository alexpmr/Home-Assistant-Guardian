# Documentação do Home Assistant — Casa do Alex

_Gerado em 30/11/2026 19:27 · Nota de saúde: **25/100**_

## Sumário

1. [Resumo executivo](#resumo)
2. [Sistema](#sistema)
3. [Diagnóstico: problemas e recomendações](#diagnostico)
4. [Integrações (8)](#integracoes)
5. [Áreas (4)](#areas)
6. [Dispositivos (7)](#dispositivos)
7. [Entidades (27)](#entidades)
8. [Automações (7)](#automacoes)
9. [Scripts (1)](#scripts)
10. [Cenas (1)](#cenas)
11. [Add-ons (4)](#addons)
12. [Painéis (2)](#paineis)
13. [HACS (4)](#hacs)
14. [Análise de logs](#logs)
15. [Configuração YAML](#yaml)

<a id="resumo"></a>

## 1. Resumo executivo

Documento gerado automaticamente pelo Home Assistant Guardian em 30/11/2026 19:27. Ele descreve a instalação como ela está agora e lista problemas encontrados e recomendações.

| Campo | Valor |
|---|---|
| Nota de saúde | 25/100 |
| Crítico | 10 |
| Alerta | 16 |
| Sugestão | 12 |
| Informação | 4 |

| Item | Quantidade |
|---|---|
| Integrações | 8 |
| Dispositivos | 7 |
| Entidades | 27 |
| Áreas | 4 |
| Automações | 7 |
| Scripts | 1 |
| Cenas | 1 |
| Add-ons | 4 |
| Pessoas | 1 |

### Pontos de atenção prioritários

- **Crítico** · Automações: 2 automação(ões) com erro de configuração
- **Crítico** · Automações: 1 id(s) de automação duplicado(s): automações ignoradas
- **Crítico** · Automações: 1 automação(ões) referenciam entidades inexistentes
- **Crítico** · Automações: ID duplicado em automation: uma entidade está sendo ignorada (1x no log)
- **Crítico** · Automações: Ação (serviço) inexistente sendo chamada (1x no log)
- **Crítico** · Automações: Automação com configuração inválida (1x no log)
- **Crítico** · Integrações: 1 integração(ões) com falha
- **Crítico** · Integrações: Falha ao iniciar integração tuya (1x no log)

<a id="sistema"></a>

## 2. Sistema

| Campo | Valor |
|---|---|
| Nome | Casa do Alex |
| Versão do Home Assistant | 2026.11.1 |
| Tipo de instalação | Home Assistant OS |
| Sistema operacional | HAOS 16.3 |
| Placa / máquina | green |
| Supervisor | 2026.11.2 |
| Fuso horário | America/Sao_Paulo |
| Unidades | °C |
| Idioma | pt-BR |
| País / moeda | BR / BRL |
| Disco | 24.6 GB usados de 28.0 GB |
| Componentes carregados | 6 |

### Pessoas

- Alex

### Arquivos principais

| Arquivo | Tamanho |
|---|---|
| automations.yaml | 536 B |
| configuration.yaml | 767 B |
| scenes.yaml | 3 B |
| scripts.yaml | 3 B |
| secrets.yaml | 48 B |

<a id="diagnostico"></a>

## 3. Diagnóstico: problemas e recomendações

### Crítico · Automações: 2 automação(ões) com erro de configuração

O erro exato e o que fazer aparecem em cada item (2 com o erro encontrado nos reparos/logs).

- Piscina liga bomba (automation.piscina_liga_bomba)
  - **Erro:** `extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state'`
  - Tem uma chave que não existe nesse lugar (erro de digitação ou indentação, ou opção removida do HA).
  - **O que fazer:** Veja a chave citada no erro: corrija o nome ou a indentação, ou apague-a. Esta automação não é editável pela interface: edite em packages/piscina.yaml, linha 5.
  - Arquivo: `packages/piscina.yaml`, linha 5
- Portão noturno (automation.portao_noturno)
  - **Erro:** `Unknown device 'a1b2c3'`
  - Usa um dispositivo que não existe mais (removido ou re-pareado, o id mudou).
  - **O que fazer:** Abra a automação e troque o gatilho/condição/ação de dispositivo pelo novo dispositivo, ou use um gatilho de estado com o entity_id (sobrevive à troca de dispositivo).
  - Arquivo: `automations.yaml`, linha 10

> 💡 Corrija cada uma (no editor, se estiver no automations.yaml, ou no arquivo indicado) e recarregue as automações.

🔗 Recarregar automações (`/developer-tools/yaml`)

### Crítico · Automações: 1 id(s) de automação duplicado(s): automações ignoradas

- id 1700000000001: Luz da varanda ao anoitecer (automations.yaml:1) / Varanda cópia (automations.yaml:21)
  - Duas automações usam o mesmo id. O HA carrega só uma e ignora a outra, sem avisar na interface.
  - **O que fazer:** Troque o id de uma delas por um valor único (qualquer texto ou número que não se repita) e recarregue as automações.
  - Arquivo: `automations.yaml`, linha 21

🔗 Recarregar automações (`/developer-tools/yaml`)

### Crítico · Automações: 1 automação(ões) referenciam entidades inexistentes

- Alerta porta aberta (automation.alerta_porta_aberta) → binary_sensor.porta_lavanderia

> 💡 Atualize os entity_id (provavelmente renomeados ou removidos).

🔗 Abrir Automações (`/config/automation/dashboard`)

### Crítico · Automações: ID duplicado em automation: uma entidade está sendo ignorada (1x no log)

Duas configurações (automações, sensores template etc.) usam o mesmo id/unique_id. O HA carrega a primeira e ignora a outra a cada início.

- [core] automation: Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia (1x)

> 💡 Procure o id citado na mensagem nos seus YAML (automations.yaml, packages, configuration.yaml) e troque um deles por um valor único. Depois recarregue a configuração. Se o arquivo tiver linhas '- *id001', são cópias da mesma automação criadas por âncora YAML: apague essas linhas.

🔗 Abrir integração automation (`/config/integrations/integration/automation`) · [Documentação de automation](https://www.home-assistant.io/integrations/automation/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22) · Abrir Logs (`/config/logs`)

### Crítico · Automações: Ação (serviço) inexistente sendo chamada (1x no log)

Uma automação/script chama uma ação que não existe (integração removida ou nome errado).

- [core] automation: Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found (1x)

> 💡 Corrija o nome da ação ou reinstale a integração que a fornece.

🔗 Abrir integração automation (`/config/integrations/integration/automation`) · [Documentação de automation](https://www.home-assistant.io/integrations/automation/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22) · Abrir Logs (`/config/logs`)

### Crítico · Automações: Automação com configuração inválida (1x no log)

A automação não carrega e fica indisponível.

- [core] automation: Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state' (1x)

> 💡 Corrija a automação no editor; a mensagem indica o campo com problema.

🔗 Abrir integração automation (`/config/integrations/integration/automation`) · [Documentação de automation](https://www.home-assistant.io/integrations/automation/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22) · Abrir Logs (`/config/logs`)

### Crítico · Integrações: 1 integração(ões) com falha

- Tuya [tuya]: tentando novamente — Timeout ao conectar na nuvem
  - O HA não alcança o dispositivo ou serviço.
  - **O que fazer:** Confira se está ligado e na rede e se o IP não mudou (reserve IP fixo no roteador). Depois recarregue.

> 💡 Verifique credenciais/rede do dispositivo ou recarregue a integração.

🔗 Abrir Dispositivos e serviços (`/config/integrations/dashboard`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Recarregar Tuya [tuya]: `Configurações > Dispositivos e serviços > Tuya [tuya] > ⋮ > Recarregar`

### Crítico · Integrações: Falha ao iniciar integração tuya (1x no log)

A integração não conseguiu iniciar; as entidades dela ficam indisponíveis.

- [core] tuya: Error setting up entry Tuya for tuya (1x)

> 💡 Abra Configurações > Dispositivos e serviços e veja o erro da integração. Confira credenciais, IP do dispositivo e conectividade.

🔗 Abrir integração tuya (`/config/integrations/integration/tuya`) · [Documentação de tuya](https://www.home-assistant.io/integrations/tuya/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22) · Abrir Logs (`/config/logs`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Recarregar Tuya [tuya]: `Configurações > Dispositivos e serviços > Tuya [tuya] > ⋮ > Recarregar`

### Crítico · Reparos: [automation] Validation failed schema (1)

- Portão noturno — entity_id: automation.portao_noturno, error: Unknown device 'a1b2c3'

> 💡 Abra Configurações > Reparos: cada item explica o problema e como resolver.

🔗 Abrir Reparos (`/config/repairs`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Ignorar reparo automation.portao_noturno_validation_failed_schema: `Configurações > Reparos > ⋮ > Ignorar`

### Crítico · Sistema: Falta de memória (1x no log)

Um processo foi encerrado por falta de memória.

- [addon:core_mosquitto] mosquitto: OOM: Out of memory while handling client (1x)

> 💡 Veja quais add-ons consomem mais memória e desative os que não usa.

🔗 Abrir add-on core_mosquitto (`/hassio/addon/core_mosquitto/info`) · Log do add-on (`/hassio/addon/core_mosquitto/logs`) · Abrir Logs (`/config/logs`)

### Alerta · Automações: 1 automação(ões) que não existem mais (entidades órfãs)

A automação foi apagada, renomeada ou deixou de ser carregada, mas a entidade ficou no registro e aparece como indisponível. Não há erro de configuração para corrigir.

- Velha apagada (automation.velha_apagada)
  - A automação não existe mais na configuração (foi apagada, renomeada ou o arquivo dela deixou de ser carregado), mas a entidade ficou no registro.
  - **O que fazer:** Se não sente falta dela, remova a entidade. Se deveria existir, confira o arquivo/pacote que a definia.

> 💡 Remova as entidades das automações que você não usa mais.

🔗 Abrir Entidades (`/config/entities`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Remover automation.velha_apagada ⚠️: `Configurações > Entidades > automation.velha_apagada > ⚙ > Excluir`

### Alerta · Backups: Último backup há 12 dias

> 💡 Ative backups automáticos diários.

🔗 Abrir Backups (`/config/backup`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Criar backup completo agora: `ha backups new --name "Guardian"`

### Alerta · Backups: Backups apenas no próprio dispositivo

> 💡 Adicione um local externo (NAS, Google Drive, Home Assistant Cloud); se o disco falhar, perde tudo.

🔗 Abrir Backups (`/config/backup`)

### Alerta · Banco de dados: Banco de dados não foi fechado corretamente (1x no log)

O HA foi desligado sem encerrar o banco (queda de energia, desligamento à força ou falta de memória).

- [core] recorder: Ended unfinished session (id=41 from 2026-11-28 10:00:00) (1x)

> 💡 Use sempre Reiniciar/Desligar pela interface. Considere um nobreak. Se se repetir, verifique memória e cartão SD/SSD.

🔗 Abrir integração recorder (`/config/integrations/integration/recorder`) · [Documentação de recorder](https://www.home-assistant.io/integrations/recorder/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+recorder%22) · Abrir Logs (`/config/logs`)

### Alerta · Baterias: 1 bateria(s) abaixo de 20%

- Porta cozinha bateria (sensor.porta_cozinha_bateria): 12%

> 💡 Troque as baterias antes que os dispositivos fiquem offline.

🔗 Abrir Entidades (`/config/entities`)

### Alerta · Dispositivos: 1 dispositivo(s) offline (todas as entidades indisponíveis)

- Tomada cafeteira (Tuya Smart Plug)

> 💡 Verifique energia, bateria ou conectividade; remova os que não existem mais.

🔗 Abrir Dispositivos (`/config/devices/dashboard`)

### Alerta · Entidades: 2 entidade(s) indisponível(is)

- Tomada cafeteira (switch.tomada_cafeteira)
- Tomada cafeteira potência (sensor.tomada_cafeteira_potencia)

🔗 Abrir Entidades (`/config/entities`)

### Alerta · Entidades: 1 entidade(s) órfã(s) (integração não fornece mais)

- Sensor chuva (sensor.antigo_sensor_chuva)

> 💡 Remova-as em Configurações > Entidades (status 'Não fornecida').

🔗 Abrir Entidades (`/config/entities`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Remover sensor.antigo_sensor_chuva ⚠️: `Configurações > Entidades > sensor.antigo_sensor_chuva > ⚙ > Excluir`

### Alerta · Integrações: Chamada bloqueante em meu_inversor (1x no log)

A integração faz operações que travam o loop principal do HA, deixando tudo mais lento.

- [core] meu_inversor: Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py, line 40 (1x)

> 💡 Atualize a integração. Se já estiver na última versão, abra uma issue no repositório dela.

🔗 Abrir integração meu_inversor (`/config/integrations/integration/meu_inversor`) · [Documentação de meu_inversor](https://www.home-assistant.io/integrations/meu_inversor/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+meu_inversor%22) · Abrir Logs (`/config/logs`)

### Alerta · Logs: 1 tipo(s) de erro sem diagnóstico automático

Erros que o Guardian ainda não reconhece pelo texto. Cada um traz o que fazer na seção Análise de logs, de acordo com a origem (integração, integração personalizada ou add-on).

- [core] meu_inversor: Coisa estranha que ninguém conhece: código 77 (2x)

> 💡 Comece pelos que se repetem mais: abra a integração (link em cada item), recarregue-a e, se o erro voltar, procure a mensagem na documentação ou nas issues do projeto.

🔗 Abrir integração meu_inversor (`/config/integrations/integration/meu_inversor`) · Abrir HACS (`/hacs/dashboard`) · Abrir Logs (`/config/logs`)

### Alerta · Rede: Falhas de conexão (tuya) (48x no log)

A integração não alcança o dispositivo ou serviço na rede/internet.

- [core] tuya: Error connecting to Tuya cloud: timeout (48x)

> 💡 Confirme o IP do dispositivo (reserve no roteador), DNS e acesso à internet.

🔗 Abrir integração tuya (`/config/integrations/integration/tuya`) · [Documentação de tuya](https://www.home-assistant.io/integrations/tuya/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22) · Abrir Logs (`/config/logs`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Recarregar Tuya [tuya]: `Configurações > Dispositivos e serviços > Tuya [tuya] > ⋮ > Recarregar`

### Alerta · Reparos: [homeassistant] Configuração YAML obsoleta (1)

- mqtt_statestream

> 💡 Migre a integração para a interface e remova o bloco do YAML.

🔗 Resolver no HA (`/config/integrations/dashboard`) · Abrir Reparos (`/config/repairs`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Ignorar reparo deprecated_yaml_mqtt_statestream: `Configurações > Reparos > ⋮ > Ignorar`

### Alerta · Segurança: Tentativas de login inválidas (2x no log)

Alguém (ou algum app/dispositivo com senha antiga) está tentando acessar o HA com credenciais erradas.

- [core] http: Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'. (2x)

> 💡 Se o IP for desconhecido, verifique a exposição na internet. Ative 'ip_ban_enabled' e 'login_attempts_threshold' em http:. Se for um app seu, refaça o login nele.

🔗 Abrir integração http (`/config/integrations/integration/http`) · [Documentação de http](https://www.home-assistant.io/integrations/http/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+http%22) · Abrir Logs (`/config/logs`)

### Alerta · Segurança: 1 senha(s)/token(s) em texto puro na configuração

- configuration.yaml: sensor.0.password

> 💡 Mova esses valores para secrets.yaml e use '!secret nome'. Eles foram ocultados neste relatório.

🔗 Abrir Logs (`/config/logs`)

### Alerta · Sistema: Pouco espaço em disco: 3.4 GB livres de 28.0 GB

> 💡 Remova backups antigos, reduza o histórico do recorder (purge_keep_days) ou expanda o disco.

🔗 Abrir Armazenamento (`/config/storage`)

### Alerta · Templates: Erro em template (1x no log)

Um template acessa algo que não existe ou retorna valor inválido.

- [core] homeassistant.helpers.template: Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}' (1x)

> 💡 Use default/has_value (ex.: states('x') | float(0)) e teste em Ferramentas do desenvolvedor > Modelo.

🔗 Abrir Logs (`/config/logs`)

### Sugestão · Add-ons: Add-on usa opções obsoletas — 1 componente(s) (2x no log)

O add-on declara opções que o Supervisor marcou como obsoletas; pode parar de funcionar em versões futuras.

- [supervisor] supervisor.apps.validate: App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead. (1x)
- [supervisor] supervisor.apps.validate: App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386'] (1x)

> 💡 Atualize o add-on; se não houver atualização, avise o autor.

🔗 Log do Supervisor (`/config/logs?provider=supervisor`) · Abrir Logs (`/config/logs`)

### Sugestão · Atualizações: 1 atualização(ões) disponível(is)

- Home Assistant Core: 2026.11.1 → 2026.11.3

> 💡 Leia as notas de versão (breaking changes) e faça backup antes de atualizar.

🔗 Abrir Atualizações (`/config/updates`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Atualizar Home Assistant Core: `Ferramentas do desenvolvedor > Ações: · action: update.install · target: {"entity_id": "update.home_assistant_core_update"}`

### Sugestão · Automações: 1 automação(ões) nunca disparada(s)

- Alerta porta aberta (automation.alerta_porta_aberta)

> 💡 Confira se os gatilhos estão corretos ou se a automação ainda faz sentido.

🔗 Abrir Automações (`/config/automation/dashboard`)

### Sugestão · Automações: 1 automação(ões) sem 'id'

- Velha apagada (automation.velha_apagada)

> 💡 Sem id não dá para editar pela interface nem ver rastreamentos (traces).

🔗 Abrir Automações (`/config/automation/dashboard`)

### Sugestão · Automações: 1 automação(ões) usam gatilhos de dispositivo

- Alerta porta aberta (automation.alerta_porta_aberta)

> 💡 Gatilhos de estado (entity_id) são mais legíveis e sobrevivem à troca do dispositivo.

🔗 Abrir Automações (`/config/automation/dashboard`)

### Sugestão · Dispositivos: 2 dispositivo(s) sem área

- Tomada cafeteira
- iPhone do Alex

> 💡 Atribuir áreas melhora painéis, Assist e automações por área.

🔗 Abrir Dispositivos (`/config/devices/dashboard`)

### Sugestão · Documentação: 3 automação(ões) sem descrição

> 💡 Uma descrição curta explica o 'porquê' da automação para o futuro você.

🔗 Abrir Automações (`/config/automation/dashboard`)

### Sugestão · Integrações: 1 integração(ões) desativada(s)

- Google Cast [cast]

> 💡 Se não são mais usadas, remova-as para manter a instalação limpa.

🔗 Abrir Dispositivos e serviços (`/config/integrations/dashboard`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Remover Google Cast [cast] ⚠️: `Configurações > Dispositivos e serviços > Google Cast [cast] > ⋮ > Excluir`

### Sugestão · Integrações não usadas: 1 integração(ões) sem nenhuma entidade ou dispositivo

- Shelly antigo [shelly]

> 💡 Provavelmente sobras de testes ou de equipamentos que não existem mais. Remova se não usa.

🔗 Abrir Dispositivos e serviços (`/config/integrations/dashboard`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Remover Shelly antigo [shelly] ⚠️: `Configurações > Dispositivos e serviços > Shelly antigo [shelly] > ⋮ > Excluir`

### Sugestão · Itens sem uso: 1 add-on(s) instalado(s) mas parado(s)

- File editor (core_configurator) — parado, início ?

> 💡 Add-ons parados ocupam espaço e entram nos backups. Desinstale os que não usa.

🔗 Abrir Add-ons (`/hassio/dashboard`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Desinstalar File editor ⚠️: `ha apps uninstall core_configurator`

### Sugestão · Itens sem uso: 2 item(ns) do HACS instalado(s) sem uso

- mini-graph-card (card do painel) 0.12.1
- Localtuya (integração) 5.2.1

> 💡 Itens do HACS sem uso deixam o boot mais lento e podem quebrar em atualizações.

🔗 Abrir HACS (`/hacs/dashboard`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Remover mini-graph-card do HACS ⚠️: `HACS > mini-graph-card > ⋮ > Remover`
- Remover Localtuya do HACS ⚠️: `HACS > Localtuya > ⋮ > Remover`

### Sugestão · Supervisor: 1 sugestão(ões) do Supervisor

- clear_full_backup (system)

🔗 Abrir Reparos (`/config/repairs`)

**Como corrigir (pelo painel do Guardian ou à mão):**

- Aplicar clear_full_backup: `ha resolution suggestion apply abc123`

### Informação · Automações: 1 automação(ões) desligada(s)

- Teste antigo (automation.teste_antigo)

> 💡 Se não são mais necessárias, apague-as.

🔗 Abrir Automações (`/config/automation/dashboard`)

### Informação · Configuração YAML: 1 segredo(s) definido(s) e não usado(s) nos YAML

- old_api_key

> 💡 Podem ser usados por add-ons ou ter sobrado de configurações antigas.

🔗 Abrir Ferramentas > YAML (`/developer-tools/yaml`)

### Informação · Integrações: Integrações personalizadas carregadas (1x no log)

Integrações de terceiros não são testadas pelo Home Assistant.

- [core] homeassistant.loader: We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems (1x)

> 💡 Mantenha-as atualizadas e remova as que não usa.

🔗 Abrir integração hacs (`/config/integrations/integration/hacs`) · [Documentação de hacs](https://www.home-assistant.io/integrations/hacs/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+hacs%22) · Abrir Logs (`/config/logs`)

### Informação · Integrações: 1 integração(ões) personalizada(s) (custom_components)

- HACS [hacs] 2.0.1

> 💡 Integrações personalizadas são a causa mais comum de quebras após atualizações.

🔗 Abrir Dispositivos e serviços (`/config/integrations/dashboard`)

<a id="integracoes"></a>

## 4. Integrações (8)

| Integração | Instância | Estado | Disp. | Ent. | Comunicação | Custom |
|---|---|---|---|---|---|---|
| Google Cast | Google Cast | não carregada (desativada) | 0 | 0 | local_polling |  |
| HACS | HACS | carregada | 0 | 0 | cloud_polling | Sim |
| Philips Hue | Hue Bridge | carregada | 3 | 2 | local_push |  |
| Meteorologisk institutt (Met.no) | Casa | carregada | 1 | 1 | cloud_polling |  |
| Mobile App | iPhone do Alex | carregada | 1 | 2 | local_push |  |
| shelly | Shelly antigo | carregada | 0 | 0 | — |  |
| Tuya | Tuya | tentando novamente | 1 | 2 | cloud_push |  |
| Zigbee Home Automation | Sonoff Zigbee 3.0 | carregada | 2 | 4 | local_polling |  |

### Pasta custom_components

- hacs

<a id="areas"></a>

## 5. Áreas (4)

| Área | Andar | Dispositivos | Entidades |
|---|---|---|---|
| Cozinha | Térreo | 1 | 2 |
| Quarto | Superior | 1 | 2 |
| Sala | Térreo | 2 | 1 |
| Varanda | Térreo | 1 | 1 |

<a id="dispositivos"></a>

## 6. Dispositivos (7)

| Dispositivo | Fabricante | Modelo | Área | Integração | Firmware | Ent. |
|---|---|---|---|---|---|---|
| Sensor porta cozinha | Aqara | MCCGQ11LM | Cozinha | Sonoff Zigbee 3.0 | — | 2 |
| Termômetro quarto | Aqara | WSDCGQ11LM | Quarto | Sonoff Zigbee 3.0 | — | 2 |
| Hue Bridge | Signify | BSB002 | Sala | Hue Bridge | 1.60 | 0 |
| Luz da sala | Signify | LCA001 | Sala | Hue Bridge | 1.104.2 | 1 |
| Luz varanda | Signify | LWA001 | Varanda | Hue Bridge | 1.104.2 | 1 |
| Tomada cafeteira | Tuya | Smart Plug | — | Tuya | — | 2 |
| iPhone do Alex | Apple | iPhone15,2 | — | iPhone do Alex | 18.1 | 2 |

<a id="entidades"></a>

## 7. Entidades (27)

### Por domínio

| Domínio | Entidades |
|---|---|
| sensor | 7 |
| automation | 7 |
| light | 2 |
| update | 2 |
| binary_sensor | 1 |
| switch | 1 |
| device_tracker | 1 |
| weather | 1 |
| input_boolean | 1 |
| person | 1 |
| sun | 1 |
| script | 1 |
| scene | 1 |

### Lista completa

| Entidade | Nome | Estado | Área | Plataforma |
|---|---|---|---|---|
| automation.alerta_porta_aberta | Alerta porta aberta | on | — | automation |
| automation.cafe_da_manha | Café da manhã | on | — | automation |
| automation.luz_da_varanda_ao_anoitecer | Luz da varanda ao anoitecer | on | — | automation |
| automation.piscina_liga_bomba | Piscina liga bomba | unavailable | — | — |
| automation.portao_noturno | Portão noturno | unavailable | — | — |
| automation.teste_antigo | Teste antigo | off | — | automation |
| automation.velha_apagada | Velha apagada | unavailable | — | — |
| binary_sensor.porta_cozinha | Porta cozinha | off | Cozinha | zha |
| device_tracker.iphone_do_alex | iPhone do Alex | home | — | mobile_app |
| input_boolean.piscina_modo_ferias | Piscina modo férias | off | — | — |
| light.luz_da_sala | Luz da sala | on | Sala | hue |
| light.varanda | Luz varanda | off | Varanda | hue |
| person.alex | Alex | home | — | — |
| scene.cinema | Cinema | unknown | — | — |
| script.boa_noite | Boa noite | off | — | script |
| sensor.antigo_sensor_chuva | Sensor chuva | unavailable | — | template |
| sensor.iphone_do_alex_bateria | iPhone do Alex bateria | 64 % | — | mobile_app |
| sensor.porta_cozinha_bateria | Porta cozinha bateria | 12 % | Cozinha | zha |
| sensor.quarto_bateria | Termômetro quarto bateria | 87 % | Quarto | zha |
| sensor.quarto_temperatura | Temperatura quarto | 23.4 °C | Quarto | zha |
| sensor.temperatura_piscina_media | Temperatura piscina média | 26.0 °C | — | — |
| sensor.tomada_cafeteira_potencia | Tomada cafeteira potência | unavailable W | — | tuya |
| sun.sun | Sol | above_horizon | — | — |
| switch.tomada_cafeteira | Tomada cafeteira | unavailable | — | tuya |
| update.hacs_update | HACS update | off | — | — |
| update.home_assistant_core_update | Home Assistant Core Update | on | — | — |
| weather.casa | Casa | sunny | — | met |

<a id="automacoes"></a>

## 8. Automações (7)

| Automação | Estado | Modo | Último disparo |
|---|---|---|---|
| Alerta porta aberta | on | restart | — |
| Café da manhã | on | single | 29/11/2026 12:00 |
| Luz da varanda ao anoitecer | on | single | 29/11/2026 21:36 |
| Piscina liga bomba | unavailable | — | — |
| Portão noturno | unavailable | — | — |
| Teste antigo | off | single | 14/05/2026 12:00 |
| Velha apagada | unavailable | — | — |

#### Alerta porta aberta

| Campo | Valor |
|---|---|
| Entidade | automation.alerta_porta_aberta |
| Estado | on |
| Modo | restart |
| Último disparo | — |

**Gatilhos:**

- device
- state binary_sensor.porta_lavanderia to=on

**Ações:**

- notify.mobile_app_iphone_do_alex

#### Café da manhã

| Campo | Valor |
|---|---|
| Entidade | automation.cafe_da_manha |
| Estado | on |
| Modo | single |
| Último disparo | 29/11/2026 12:00 |

**Gatilhos:**

- time at=06:30:00

**Condições:**

- time

**Ações:**

- switch.turn_on → switch.tomada_cafeteira
- aguardar
- switch.turn_off → switch.tomada_cafeteira

#### Luz da varanda ao anoitecer

Acende a varanda no pôr do sol

| Campo | Valor |
|---|---|
| Entidade | automation.luz_da_varanda_ao_anoitecer |
| Estado | on |
| Modo | single |
| Último disparo | 29/11/2026 21:36 |

**Gatilhos:**

- sun event=sunset offset=-00:15:00

**Ações:**

- light.turn_on → light.varanda

#### Piscina liga bomba

| Campo | Valor |
|---|---|
| Entidade | automation.piscina_liga_bomba |
| Estado | unavailable |
| Modo | — |
| Último disparo | — |

#### Portão noturno

| Campo | Valor |
|---|---|
| Entidade | automation.portao_noturno |
| Estado | unavailable |
| Modo | — |
| Último disparo | — |

#### Teste antigo

| Campo | Valor |
|---|---|
| Entidade | automation.teste_antigo |
| Estado | off |
| Modo | single |
| Último disparo | 14/05/2026 12:00 |

**Gatilhos:**

- state sensor.antigo_sensor_chuva

**Ações:**

- light.toggle → light.luz_da_sala

#### Velha apagada

| Campo | Valor |
|---|---|
| Entidade | automation.velha_apagada |
| Estado | unavailable |
| Modo | — |
| Último disparo | — |

<a id="scripts"></a>

## 9. Scripts (1)

| Script | Descrição | Último uso |
|---|---|---|
| Boa noite | Desliga tudo para dormir | 27/11/2026 12:00 |

<a id="cenas"></a>

## 10. Cenas (1)

| Cena | Entidade | Entidades na cena |
|---|---|---|
| Cinema | scene.cinema | 2 |

<a id="addons"></a>

## 11. Add-ons (4)

| Add-on | Versão | Atualização | Estado | Início automático | Atualização automática |
|---|---|---|---|---|---|
| File editor | 5.8.0 | — | stopped | — | Não |
| Guardian | 0.1.0 | — | started | auto | Não |
| Mosquitto broker | 6.4.1 | — | started | auto | Sim |
| Samba share | 12.3.2 | 12.4.0 | started | auto | Não |

<a id="paineis"></a>

## 12. Painéis (2)

| Painel | Caminho | Modo | Abas | Cards |
|---|---|---|---|---|
| Visão geral (padrão) | lovelace | storage | 1 | 2 |
| Energia | dashboard-energia | storage | 1 | 1 |

<a id="hacs"></a>

## 13. HACS (4)

| Item | Tipo | Versão |
|---|---|---|
| HACS | Integração | 2.0.1 |
| button-card | Card do painel | 4.1.2 |
| mini-graph-card | Card do painel | 0.12.1 |
| Localtuya | Integração | 5.2.1 |

<a id="logs"></a>

## 14. Análise de logs

Linhas recentes dos logs do Core, do Supervisor e dos add-ons. Mensagens iguais (que só mudam números, IPs ou ids) são agrupadas. Os problemas reconhecidos trazem a causa provável e a correção.

| Fonte | Linhas | Erros | Avisos |
|---|---|---|---|
| Add-on core_mosquitto | 1 | 1 | 0 |
| Add-on core_samba | 0 | 0 | 0 |
| Add-on local_guardian | 0 | 0 | 0 |
| Home Assistant Core | 64 | 54 | 9 |
| Supervisor | 3 | 0 | 2 |

### Mensagens recorrentes (avisos e erros)

| Gravidade | Fonte | Componente | Nível | Vezes | Última vez | Mensagem |
|---|---|---|---|---|---|---|
| Crítico | Home Assistant Core | tuya | ERROR | 1 | 29/11/2026 22:01 | Error setting up entry Tuya for tuya |
| Crítico | Home Assistant Core | automation | ERROR | 1 | 29/11/2026 22:03 | Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia |
| Crítico | Home Assistant Core | automation | ERROR | 1 | 29/11/2026 22:04 | Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found |
| Crítico | Home Assistant Core | automation | ERROR | 1 | — | Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state' |
| Crítico | Add-on core_mosquitto | mosquitto | ERROR | 1 | 29/11/2026 21:00 | OOM: Out of memory while handling client |
| Alerta | Home Assistant Core | tuya | ERROR | 48 | — | Error connecting to Tuya cloud: timeout |
| Alerta | Home Assistant Core | http | WARNING | 2 | 29/11/2026 22:03 | Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'. |
| Alerta | Home Assistant Core | meu_inversor | ERROR | 2 | 29/11/2026 22:08 | Coisa estranha que ninguém conhece: código 77 |
| Alerta | Home Assistant Core | recorder | WARNING | 1 | 29/11/2026 22:00 | Ended unfinished session (id=41 from 2026-11-28 10:00:00) |
| Alerta | Home Assistant Core | homeassistant.helpers.template | WARNING | 1 | 29/11/2026 22:05 | Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}' |
| Alerta | Home Assistant Core | meu_inversor | WARNING | 1 | 29/11/2026 22:06 | Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py,  |
| Sugestão | Supervisor | supervisor.apps.validate | WARNING | 1 | 29/11/2026 22:21 | App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead. |
| Sugestão | Supervisor | supervisor.apps.validate | WARNING | 1 | 29/11/2026 22:21 | App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386'] |
| Informação | Home Assistant Core | hacs | WARNING | 3 | — | Rate limit reached |
| Informação | Home Assistant Core | homeassistant.loader | WARNING | 1 | 29/11/2026 22:00 | We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems |

### O que fazer em cada problema

#### Crítico · Falha ao iniciar integração tuya (1x)

A integração não conseguiu iniciar; as entidades dela ficam indisponíveis.

**Como corrigir:** Abra Configurações > Dispositivos e serviços e veja o erro da integração. Confira credenciais, IP do dispositivo e conectividade.

🔗 Abrir integração tuya (`/config/integrations/integration/tuya`) · [Documentação de tuya](https://www.home-assistant.io/integrations/tuya/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.tuya |
| Ocorrências | 1 |
| Período | 29/11/2026 22:01 a 29/11/2026 22:01 |

```text
Error setting up entry Tuya for tuya
Traceback (most recent call last):
  File "/usr/src/homeassistant/homeassistant/config_entries.py", line 600, in async_setup
TimeoutError
```

#### Crítico · ID duplicado em automation: uma entidade está sendo ignorada (1x)

Duas configurações (automações, sensores template etc.) usam o mesmo id/unique_id. O HA carrega a primeira e ignora a outra a cada início.

**Como corrigir:** Procure o id citado na mensagem nos seus YAML (automations.yaml, packages, configuration.yaml) e troque um deles por um valor único. Depois recarregue a configuração. Se o arquivo tiver linhas '- *id001', são cópias da mesma automação criadas por âncora YAML: apague essas linhas.

🔗 Abrir integração automation (`/config/integrations/integration/automation`) · [Documentação de automation](https://www.home-assistant.io/integrations/automation/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.automation |
| Ocorrências | 1 |
| Período | 29/11/2026 22:03 a 29/11/2026 22:03 |

```text
Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia
```

#### Crítico · Ação (serviço) inexistente sendo chamada (1x)

Uma automação/script chama uma ação que não existe (integração removida ou nome errado).

**Como corrigir:** Corrija o nome da ação ou reinstale a integração que a fornece.

🔗 Abrir integração automation (`/config/integrations/integration/automation`) · [Documentação de automation](https://www.home-assistant.io/integrations/automation/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.automation.alerta_porta_aberta |
| Ocorrências | 1 |
| Período | 29/11/2026 22:04 a 29/11/2026 22:04 |

```text
Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found
```

#### Crítico · Automação com configuração inválida (1x)

A automação não carrega e fica indisponível.

**Como corrigir:** Corrija a automação no editor; a mensagem indica o campo com problema.

🔗 Abrir integração automation (`/config/integrations/integration/automation`) · [Documentação de automation](https://www.home-assistant.io/integrations/automation/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.automation |
| Ocorrências | 1 |
| Período | — a — |

```text
Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state'
```

#### Crítico · Falta de memória (1x)

Um processo foi encerrado por falta de memória.

**Como corrigir:** Veja quais add-ons consomem mais memória e desative os que não usa.

🔗 Abrir add-on core_mosquitto (`/hassio/addon/core_mosquitto/info`) · Log do add-on (`/hassio/addon/core_mosquitto/logs`)

| Campo | Valor |
|---|---|
| Fonte | Add-on core_mosquitto |
| Logger | mosquitto |
| Ocorrências | 1 |
| Período | 29/11/2026 21:00 a 29/11/2026 21:00 |

```text
OOM: Out of memory while handling client
```

#### Alerta · Falhas de conexão (tuya) (48x)

A integração não alcança o dispositivo ou serviço na rede/internet.

**Como corrigir:** Confirme o IP do dispositivo (reserve no roteador), DNS e acesso à internet.

🔗 Abrir integração tuya (`/config/integrations/integration/tuya`) · [Documentação de tuya](https://www.home-assistant.io/integrations/tuya/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.tuya |
| Ocorrências | 48 |
| Período | — a — |

```text
Error connecting to Tuya cloud: timeout
```

#### Alerta · Tentativas de login inválidas (2x)

Alguém (ou algum app/dispositivo com senha antiga) está tentando acessar o HA com credenciais erradas.

**Como corrigir:** Se o IP for desconhecido, verifique a exposição na internet. Ative 'ip_ban_enabled' e 'login_attempts_threshold' em http:. Se for um app seu, refaça o login nele.

🔗 Abrir integração http (`/config/integrations/integration/http`) · [Documentação de http](https://www.home-assistant.io/integrations/http/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+http%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.http.ban |
| Ocorrências | 2 |
| Período | 29/11/2026 22:02 a 29/11/2026 22:03 |

```text
Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'.
```

#### Alerta · Erro em meu_inversor (2x)

Erro na integração personalizada 'meu_inversor' (instalada pelo HACS ou à mão, sem suporte oficial).

**Como corrigir:** 1) Atualize 'meu_inversor' pelo HACS e reinicie o HA. 2) Recarregue a integração. 3) Se continuar, procure a mensagem nas issues do repositório dela (link no HACS > ⋮ > Repositório) e abra uma issue com este trecho do log. 4) Se não usa mais, remova-a.

🔗 Abrir integração meu_inversor (`/config/integrations/integration/meu_inversor`) · Abrir HACS (`/hacs/dashboard`)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | custom_components.meu_inversor |
| Ocorrências | 2 |
| Período | 29/11/2026 22:07 a 29/11/2026 22:08 |

```text
Coisa estranha que ninguém conhece: código 77
```

#### Alerta · Banco de dados não foi fechado corretamente (1x)

O HA foi desligado sem encerrar o banco (queda de energia, desligamento à força ou falta de memória).

**Como corrigir:** Use sempre Reiniciar/Desligar pela interface. Considere um nobreak. Se se repetir, verifique memória e cartão SD/SSD.

🔗 Abrir integração recorder (`/config/integrations/integration/recorder`) · [Documentação de recorder](https://www.home-assistant.io/integrations/recorder/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+recorder%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.components.recorder |
| Ocorrências | 1 |
| Período | 29/11/2026 22:00 a 29/11/2026 22:00 |

```text
Ended unfinished session (id=41 from 2026-11-28 10:00:00)
```

#### Alerta · Erro em template (1x)

Um template acessa algo que não existe ou retorna valor inválido.

**Como corrigir:** Use default/has_value (ex.: states('x') | float(0)) e teste em Ferramentas do desenvolvedor > Modelo.

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.helpers.template |
| Ocorrências | 1 |
| Período | 29/11/2026 22:05 a 29/11/2026 22:05 |

```text
Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}'
```

#### Alerta · Chamada bloqueante em meu_inversor (1x)

A integração faz operações que travam o loop principal do HA, deixando tudo mais lento.

**Como corrigir:** Atualize a integração. Se já estiver na última versão, abra uma issue no repositório dela.

🔗 Abrir integração meu_inversor (`/config/integrations/integration/meu_inversor`) · [Documentação de meu_inversor](https://www.home-assistant.io/integrations/meu_inversor/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+meu_inversor%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.util.loop |
| Ocorrências | 1 |
| Período | 29/11/2026 22:06 a 29/11/2026 22:06 |

```text
Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py, line 40
```

#### Sugestão · Add-on usa opções obsoletas (1x)

O add-on declara opções que o Supervisor marcou como obsoletas; pode parar de funcionar em versões futuras.

**Como corrigir:** Atualize o add-on; se não houver atualização, avise o autor.

🔗 Log do Supervisor (`/config/logs?provider=supervisor`)

| Campo | Valor |
|---|---|
| Fonte | Supervisor |
| Logger | supervisor.apps.validate |
| Ocorrências | 1 |
| Período | 29/11/2026 22:21 a 29/11/2026 22:21 |

```text
App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead.
```

#### Sugestão · Add-on usa opções obsoletas (1x)

O add-on declara opções que o Supervisor marcou como obsoletas; pode parar de funcionar em versões futuras.

**Como corrigir:** Atualize o add-on; se não houver atualização, avise o autor.

🔗 Log do Supervisor (`/config/logs?provider=supervisor`)

| Campo | Valor |
|---|---|
| Fonte | Supervisor |
| Logger | supervisor.apps.validate |
| Ocorrências | 1 |
| Período | 29/11/2026 22:21 a 29/11/2026 22:21 |

```text
App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386']
```

#### Informação · Aviso em hacs (3x)

Erro na integração personalizada 'hacs' (instalada pelo HACS ou à mão, sem suporte oficial).

**Como corrigir:** 1) Atualize 'hacs' pelo HACS e reinicie o HA. 2) Recarregue a integração. 3) Se continuar, procure a mensagem nas issues do repositório dela (link no HACS > ⋮ > Repositório) e abra uma issue com este trecho do log. 4) Se não usa mais, remova-a.

🔗 Abrir integração hacs (`/config/integrations/integration/hacs`) · Abrir HACS (`/hacs/dashboard`)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | custom_components.hacs |
| Ocorrências | 3 |
| Período | — a — |

```text
Rate limit reached
```

#### Informação · Integrações personalizadas carregadas (1x)

Integrações de terceiros não são testadas pelo Home Assistant.

**Como corrigir:** Mantenha-as atualizadas e remova as que não usa.

🔗 Abrir integração hacs (`/config/integrations/integration/hacs`) · [Documentação de hacs](https://www.home-assistant.io/integrations/hacs/) · [Procurar nas issues do HA](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+hacs%22)

| Campo | Valor |
|---|---|
| Fonte | Home Assistant Core |
| Logger | homeassistant.loader |
| Ocorrências | 1 |
| Período | 29/11/2026 22:00 a 29/11/2026 22:00 |

```text
We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems
```

<a id="yaml"></a>

## 15. Configuração YAML

Configuração declarada em arquivos YAML, a partir do configuration.yaml e de todos os arquivos incluídos (!include, !include_dir_*, packages). Senhas e tokens em texto puro aparecem como «oculto pelo Guardian»; o conteúdo de secrets.yaml nunca é lido, apenas o nome das chaves.

### Domínios no configuration.yaml

| Domínio | Origem |
|---|---|
| default_config | habilitado (sem opções) |
| homeassistant | inline (6 chave(s)) |
| http | inline (2 chave(s)) |
| recorder | inline (2 chave(s)) |
| logger | inline (2 chave(s)) |
| automation | !include automations.yaml |
| script | !include scripts.yaml |
| scene | !include scenes.yaml |
| mqtt_statestream | inline (1 chave(s)) |
| notify | inline (1 item(ns)) |
| sensor | inline (1 item(ns)) |

### Bloco homeassistant:

```json
{
  "name": "Casa do Alex",
  "unit_system": "metric",
  "time_zone": "America/Sao_Paulo",
  "latitude": "«oculto pelo Guardian»",
  "longitude": "«oculto pelo Guardian»"
}
```

### Packages

| Package | Domínios |
|---|---|
| piscina | automation, input_boolean, template |

### Recorder

```json
{
  "purge_keep_days": 10,
  "exclude": {
    "domains": [
      "sun"
    ]
  }
}
```

### Logger

```json
{
  "default": "warning",
  "logs": {
    "custom_components.hacs": "info"
  }
}
```

### HTTP

```json
{
  "use_x_forwarded_for": true,
  "trusted_proxies": [
    "172.30.33.0/24"
  ]
}
```

### Segredos (apenas nomes)

`telegram_chat_id`, `old_api_key`

### Mapa de arquivos

| Arquivo | Incluído por | Linhas | Chaves principais |
|---|---|---|---|
| configuration.yaml | — | 45 | automation, default_config, homeassistant, http, logger, mqtt_statestream, notify, recorder, scene, script, sensor |
| automations.yaml | configuration.yaml | 27 |  |
| packages/piscina.yaml | configuration.yaml | 19 | automation, input_boolean, template |
| scenes.yaml | configuration.yaml | 2 |  |
| scripts.yaml | configuration.yaml | 2 |  |

#### configuration.yaml

```yaml
# Configuração principal
default_config:

homeassistant:
  name: Casa do Alex
  unit_system: metric
  time_zone: America/Sao_Paulo
  latitude: «oculto pelo Guardian»
  longitude: «oculto pelo Guardian»
  packages: !include_dir_named packages

http:
  use_x_forwarded_for: true
  trusted_proxies:
    - 172.30.33.0/24

recorder:
  purge_keep_days: 10
  exclude:
    domains:
      - sun

logger:
  default: warning
  logs:
    custom_components.hacs: info

automation: !include automations.yaml
script: !include scripts.yaml
scene: !include scenes.yaml

mqtt_statestream:
  base_topic: homeassistant

notify:
  - platform: telegram
    name: alex
    chat_id: !secret telegram_chat_id

sensor:
  - platform: rest
    resource: http://192.168.1.50/api
    name: Inversor
    password: «oculto pelo Guardian»
```

#### automations.yaml

```yaml
- id: '1700000000001'
  alias: Luz da varanda ao anoitecer
  triggers:
    - trigger: sun
      event: sunset
  actions:
    - action: light.turn_on
      target:
        entity_id: light.varanda
- id: '1700000000009'
  alias: Portão noturno
  triggers:
    - trigger: device
      device_id: a1b2c3
      domain: cover
      type: opened
  actions:
    - action: notify.notify
      data:
        message: Portão aberto
- id: '1700000000001'
  alias: Varanda cópia
  triggers:
    - trigger: time
      at: "08:00:00"
  actions: []
```

#### packages/piscina.yaml

```yaml
input_boolean:
  piscina_modo_ferias:
    name: Piscina modo férias
automation:
  - id: piscina_bomba
    alias: Piscina liga bomba
    triggers:
      - plataform: state
        entity_id: input_boolean.piscina_modo_ferias
    actions:
      - action: switch.turn_on
        target:
          entity_id: switch.bomba_piscina
template:
  - sensor:
      - name: Temperatura piscina média
        unit_of_measurement: "°C"
        state: "{{ states('sensor.piscina_temp') }}"
```

#### scenes.yaml

```yaml
[]
```

#### scripts.yaml

```yaml
[]
```

---
_Gerado pelo Home Assistant Guardian._
