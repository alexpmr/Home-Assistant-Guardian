# Documentação do Home Assistant — Casa do Alex

_Gerado em 30/11/2026 12:00 · Nota de saúde: **59/100**_

## Sumário

1. [Resumo executivo](#resumo)
2. [Sistema](#sistema)
3. [Diagnóstico: problemas e recomendações](#diagnostico)
4. [Integrações (7)](#integracoes)
5. [Áreas (4)](#areas)
6. [Dispositivos (7)](#dispositivos)
7. [Entidades (24)](#entidades)
8. [Automações (4)](#automacoes)
9. [Scripts (1)](#scripts)
10. [Cenas (1)](#cenas)
11. [Add-ons (3)](#addons)
12. [Configuração YAML](#yaml)

<a id="resumo"></a>

## 1. Resumo executivo

Documento gerado automaticamente pelo Home Assistant Guardian em 30/11/2026 12:00. Ele descreve a instalação como ela está agora e lista problemas encontrados e recomendações.

| Campo | Valor |
|---|---|
| Nota de saúde | 59/100 |
| Crítico | 2 |
| Alerta | 10 |
| Sugestão | 7 |
| Informação | 3 |

| Item | Quantidade |
|---|---|
| Integrações | 7 |
| Dispositivos | 7 |
| Entidades | 24 |
| Áreas | 4 |
| Automações | 4 |
| Scripts | 1 |
| Cenas | 1 |
| Add-ons | 3 |
| Pessoas | 1 |

### Pontos de atenção prioritários

- **Crítico** · Automações: 1 automação(ões) referenciam entidades inexistentes
- **Crítico** · Integrações: 1 integração(ões) com falha
- **Alerta** · Backups: Último backup há 12 dias
- **Alerta** · Backups: Backups apenas no próprio dispositivo
- **Alerta** · Baterias: 1 bateria(s) abaixo de 20%
- **Alerta** · Dispositivos: 1 dispositivo(s) offline (todas as entidades indisponíveis)
- **Alerta** · Entidades: 2 entidade(s) indisponível(is)
- **Alerta** · Entidades: 1 entidade(s) órfã(s) (integração não fornece mais)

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
| automations.yaml | 196 B |
| configuration.yaml | 767 B |
| scenes.yaml | 3 B |
| scripts.yaml | 3 B |
| secrets.yaml | 48 B |

<a id="diagnostico"></a>

## 3. Diagnóstico: problemas e recomendações

### Crítico · Automações: 1 automação(ões) referenciam entidades inexistentes

- Alerta porta aberta (automation.alerta_porta_aberta) → binary_sensor.porta_lavanderia

> 💡 Atualize os entity_id (provavelmente renomeados ou removidos).

### Crítico · Integrações: 1 integração(ões) com falha

- Tuya [tuya]: tentando novamente — Timeout ao conectar na nuvem

> 💡 Verifique credenciais/rede do dispositivo ou recarregue a integração.

### Alerta · Backups: Último backup há 12 dias

> 💡 Ative backups automáticos diários.

### Alerta · Backups: Backups apenas no próprio dispositivo

> 💡 Adicione um local externo (NAS, Google Drive, Home Assistant Cloud); se o disco falhar, perde tudo.

### Alerta · Baterias: 1 bateria(s) abaixo de 20%

- Porta cozinha bateria (sensor.porta_cozinha_bateria): 12%

> 💡 Troque as baterias antes que os dispositivos fiquem offline.

### Alerta · Dispositivos: 1 dispositivo(s) offline (todas as entidades indisponíveis)

- Tomada cafeteira (Tuya Smart Plug)

> 💡 Verifique energia, bateria ou conectividade; remova os que não existem mais.

### Alerta · Entidades: 2 entidade(s) indisponível(is)

- Tomada cafeteira (switch.tomada_cafeteira)
- Tomada cafeteira potência (sensor.tomada_cafeteira_potencia)

### Alerta · Entidades: 1 entidade(s) órfã(s) (integração não fornece mais)

- Sensor chuva (sensor.antigo_sensor_chuva)

> 💡 Remova-as em Configurações > Entidades (status 'Não fornecida').

### Alerta · Logs: 1 tipo(s) de erro no log do sistema

- [homeassistant.components.tuya] Error connecting to Tuya cloud: timeout (x48)

### Alerta · Reparos: [homeassistant] deprecated_yaml

integration=mqtt_statestream

> 💡 Mais informações: https://www.home-assistant.io/integrations/mqtt_statestream

### Alerta · Segurança: 1 senha(s)/token(s) em texto puro na configuração

- configuration.yaml: sensor.0.password

> 💡 Mova esses valores para secrets.yaml e use '!secret nome'. Eles foram ocultados neste relatório.

### Alerta · Sistema: Pouco espaço em disco: 3.4 GB livres de 28.0 GB

> 💡 Remova backups antigos, reduza o histórico do recorder (purge_keep_days) ou expanda o disco.

### Sugestão · Atualizações: 1 atualização(ões) disponível(is)

- Home Assistant Core: 2026.11.1 → 2026.11.3

> 💡 Leia as notas de versão (breaking changes) e faça backup antes de atualizar.

### Sugestão · Automações: 1 automação(ões) nunca disparada(s)

- Alerta porta aberta (automation.alerta_porta_aberta)

> 💡 Confira se os gatilhos estão corretos ou se a automação ainda faz sentido.

### Sugestão · Automações: 1 automação(ões) usam gatilhos de dispositivo

- Alerta porta aberta (automation.alerta_porta_aberta)

> 💡 Gatilhos de estado (entity_id) são mais legíveis e sobrevivem à troca do dispositivo.

### Sugestão · Dispositivos: 2 dispositivo(s) sem área

- Tomada cafeteira
- iPhone do Alex

> 💡 Atribuir áreas melhora painéis, Assist e automações por área.

### Sugestão · Documentação: 3 automação(ões) sem descrição

> 💡 Uma descrição curta explica o 'porquê' da automação para o futuro você.

### Sugestão · Integrações: 1 integração(ões) desativada(s)

- Google Cast [cast]

> 💡 Se não são mais usadas, remova-as para manter a instalação limpa.

### Sugestão · Supervisor: 1 sugestão(ões) do Supervisor

- clear_full_backup (system)

### Informação · Automações: 1 automação(ões) desligada(s)

- Teste antigo (automation.teste_antigo)

> 💡 Se não são mais necessárias, apague-as.

### Informação · Configuração YAML: 1 segredo(s) definido(s) e não usado(s) nos YAML

- old_api_key

> 💡 Podem ser usados por add-ons ou ter sobrado de configurações antigas.

### Informação · Integrações: 1 integração(ões) personalizada(s) (custom_components)

- HACS [hacs] 2.0.1

> 💡 Integrações personalizadas são a causa mais comum de quebras após atualizações.

<a id="integracoes"></a>

## 4. Integrações (7)

| Integração | Instância | Estado | Disp. | Ent. | Comunicação | Custom |
|---|---|---|---|---|---|---|
| Google Cast | Google Cast | não carregada (desativada) | 0 | 0 | local_polling |  |
| HACS | HACS | carregada | 0 | 0 | cloud_polling | Sim |
| Philips Hue | Hue Bridge | carregada | 3 | 2 | local_push |  |
| Meteorologisk institutt (Met.no) | Casa | carregada | 1 | 1 | cloud_polling |  |
| Mobile App | iPhone do Alex | carregada | 1 | 2 | local_push |  |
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

## 7. Entidades (24)

### Por domínio

| Domínio | Entidades |
|---|---|
| sensor | 7 |
| automation | 4 |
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
| automation.teste_antigo | Teste antigo | off | — | automation |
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

## 8. Automações (4)

| Automação | Estado | Modo | Último disparo |
|---|---|---|---|
| Alerta porta aberta | on | restart | — |
| Café da manhã | on | single | 29/11/2026 12:00 |
| Luz da varanda ao anoitecer | on | single | 29/11/2026 21:36 |
| Teste antigo | off | single | 14/05/2026 12:00 |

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

## 11. Add-ons (3)

| Add-on | Versão | Atualização | Estado | Início automático | Atualização automática |
|---|---|---|---|---|---|
| Guardian | 0.1.0 | — | started | auto | Não |
| Mosquitto broker | 6.4.1 | — | started | auto | Sim |
| Samba share | 12.3.2 | 12.4.0 | started | auto | Não |

<a id="yaml"></a>

## 12. Configuração YAML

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
| piscina | input_boolean, template |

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
| automations.yaml | configuration.yaml | 10 |  |
| packages/piscina.yaml | configuration.yaml | 9 | input_boolean, template |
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
```

#### packages/piscina.yaml

```yaml
input_boolean:
  piscina_modo_ferias:
    name: Piscina modo férias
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
