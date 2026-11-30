# Home Assistant documentation — Casa do Alex

_Generated on 30/11/2026 19:27 · Health score: **25/100**_

## Contents

1. [Executive summary](#resumo)
2. [System](#sistema)
3. [Diagnostics: problems and recommendations](#diagnostico)
4. [Integrations (8)](#integracoes)
5. [Areas (4)](#areas)
6. [Devices (7)](#dispositivos)
7. [Entities (27)](#entidades)
8. [Automations (7)](#automacoes)
9. [Scripts (1)](#scripts)
10. [Scenes (1)](#cenas)
11. [Add-ons (4)](#addons)
12. [Dashboards (2)](#paineis)
13. [HACS (4)](#hacs)
14. [Log analysis](#logs)
15. [YAML configuration](#yaml)

<a id="resumo"></a>

## 1. Executive summary

Document generated automatically by Home Assistant Guardian on 30/11/2026 19:27. It describes the installation as it is now and lists the problems found and recommendations.

| Campo | Valor |
|---|---|
| Health score | 25/100 |
| Critical | 10 |
| Warning | 16 |
| Suggestion | 12 |
| Info | 4 |

| Item | Count |
|---|---|
| Integrations | 8 |
| Devices | 7 |
| Entities | 27 |
| Areas | 4 |
| Automations | 7 |
| Scripts | 1 |
| Scenes | 1 |
| Add-ons | 4 |
| People | 1 |

### Top priorities

- **Critical** · Automations: 2 automation(s) with configuration errors
- **Critical** · Automations: 1 duplicate automation id(s): automations ignored
- **Critical** · Automations: 1 automation(s) reference missing entities
- **Critical** · Automations: Duplicate ID in automation: an entity is being ignored (1x in the log)
- **Critical** · Automations: Non-existent action (service) being called (1x in the log)
- **Critical** · Automations: Automation with invalid configuration (1x in the log)
- **Critical** · Integrations: 1 failed integration(s)
- **Critical** · Integrations: Integration tuya (1x in the log) failed to start

<a id="sistema"></a>

## 2. System

| Campo | Valor |
|---|---|
| Name | Casa do Alex |
| Home Assistant version | 2026.11.1 |
| Installation type | Home Assistant OS |
| Operating system | HAOS 16.3 |
| Board / machine | green |
| Supervisor | 2026.11.2 |
| Time zone | America/Sao_Paulo |
| Units | °C |
| Language | pt-BR |
| Country / currency | BR / BRL |
| Disk | 24.6 GB used of 28.0 GB |
| Loaded components | 6 |

### People

- Alex

### Main files

| File | Size |
|---|---|
| automations.yaml | 536 B |
| configuration.yaml | 767 B |
| scenes.yaml | 3 B |
| scripts.yaml | 3 B |
| secrets.yaml | 48 B |

<a id="diagnostico"></a>

## 3. Diagnostics: problems and recommendations

### Critical · Automations: 2 automation(s) with configuration errors

The exact error and what to do are shown on each item (2 with the error found in repairs/logs).

- Piscina liga bomba (automation.piscina_liga_bomba)
  - **Error:** `extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state'`
  - Has a key that doesn't belong there (typo, wrong indentation, or an option removed from Home Assistant).
  - **What to do:** Look at the key named in the error: fix its name or indentation, or delete it. This automation can't be edited in the UI: edit packages/piscina.yaml, line 5.
  - File: `packages/piscina.yaml`, line 5
- Portão noturno (automation.portao_noturno)
  - **Error:** `Unknown device 'a1b2c3'`
  - Uses a device that no longer exists (removed or re-paired, its id changed).
  - **What to do:** Open the automation and point the device trigger/condition/action to the new device, or use a state trigger with the entity_id (survives a device replacement).
  - File: `automations.yaml`, line 10

> 💡 Fix each one (in the editor if it is in automations.yaml, otherwise in the indicated file) and reload automations.

🔗 Reload automations (`/developer-tools/yaml`)

### Critical · Automations: 1 duplicate automation id(s): automations ignored

- id 1700000000001: Luz da varanda ao anoitecer (automations.yaml:1) / Varanda cópia (automations.yaml:21)
  - Two automations use the same id. Home Assistant loads only one and silently ignores the other.
  - **What to do:** Change the id of one of them to a unique value (any text or number not used elsewhere) and reload automations.
  - File: `automations.yaml`, line 21

🔗 Reload automations (`/developer-tools/yaml`)

### Critical · Automations: 1 automation(s) reference missing entities

- Alerta porta aberta (automation.alerta_porta_aberta) → binary_sensor.porta_lavanderia

> 💡 Update the entity_ids (probably renamed or removed).

🔗 Open Automations (`/config/automation/dashboard`)

### Critical · Automations: Duplicate ID in automation: an entity is being ignored (1x in the log)

Two configurations (automations, template sensors etc.) use the same id/unique_id. Home Assistant loads the first one and ignores the other on every start.

- [core] automation: Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia (1x)

> 💡 Search for the id from the message in your YAML (automations.yaml, packages, configuration.yaml) and change one of them to a unique value. Then reload the configuration. If the file has '- *id001' lines, they are copies of the same automation created by a YAML anchor: delete those lines.

🔗 Open integration automation (`/config/integrations/integration/automation`) · [automation documentation](https://www.home-assistant.io/integrations/automation/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22) · Open Logs (`/config/logs`)

### Critical · Automations: Non-existent action (service) being called (1x in the log)

An automation/script calls an action that does not exist (removed integration or wrong name).

- [core] automation: Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found (1x)

> 💡 Fix the action name or reinstall the integration that provides it.

🔗 Open integration automation (`/config/integrations/integration/automation`) · [automation documentation](https://www.home-assistant.io/integrations/automation/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22) · Open Logs (`/config/logs`)

### Critical · Automations: Automation with invalid configuration (1x in the log)

The automation does not load and is unavailable.

- [core] automation: Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state' (1x)

> 💡 Fix the automation in the editor; the message points to the problematic field.

🔗 Open integration automation (`/config/integrations/integration/automation`) · [automation documentation](https://www.home-assistant.io/integrations/automation/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22) · Open Logs (`/config/logs`)

### Critical · Integrations: 1 failed integration(s)

- Tuya [tuya]: retrying — Timeout ao conectar na nuvem
  - Home Assistant can't reach the device or service.
  - **What to do:** Check that it is on and on the network and that its IP did not change (reserve a fixed IP on the router). Then reload.

> 💡 Check the device credentials/network or reload the integration.

🔗 Open Devices & services (`/config/integrations/dashboard`)

**How to fix (from the Guardian panel or by hand):**

- Reload Tuya [tuya]: `Settings > Devices & services > Tuya [tuya] > ⋮ > Reload`

### Critical · Integrations: Integration tuya (1x in the log) failed to start

The integration failed to start; its entities are unavailable.

- [core] tuya: Error setting up entry Tuya for tuya (1x)

> 💡 Open Settings > Devices & services and look at the integration's error. Check credentials, device IP and connectivity.

🔗 Open integration tuya (`/config/integrations/integration/tuya`) · [tuya documentation](https://www.home-assistant.io/integrations/tuya/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22) · Open Logs (`/config/logs`)

**How to fix (from the Guardian panel or by hand):**

- Reload Tuya [tuya]: `Settings > Devices & services > Tuya [tuya] > ⋮ > Reload`

### Critical · Repairs: [automation] Validation failed schema (1)

- Portão noturno — entity_id: automation.portao_noturno, error: Unknown device 'a1b2c3'

> 💡 Open Settings > Repairs: each item explains the problem and how to fix it.

🔗 Open Repairs (`/config/repairs`)

**How to fix (from the Guardian panel or by hand):**

- Ignore repair automation.portao_noturno_validation_failed_schema: `Settings > Repairs > ⋮ > Ignore`

### Critical · System: Out of memory (1x in the log)

A process was killed for lack of memory.

- [addon:core_mosquitto] mosquitto: OOM: Out of memory while handling client (1x)

> 💡 See which add-ons use the most memory and disable the ones you don't use.

🔗 Open add-on core_mosquitto (`/hassio/addon/core_mosquitto/info`) · Add-on log (`/hassio/addon/core_mosquitto/logs`) · Open Logs (`/config/logs`)

### Warning · Automations: 1 automation(s) that no longer exist (orphaned entities)

The automation was deleted, renamed or is no longer loaded, but its entity stayed in the registry and shows as unavailable. There is no configuration error to fix.

- Velha apagada (automation.velha_apagada)
  - The automation no longer exists in the configuration (it was deleted, renamed or its file is no longer loaded), but its entity stayed in the registry.
  - **What to do:** If you don't miss it, remove the entity. If it should exist, check the file/package that defined it.

> 💡 Remove the entities of automations you no longer use.

🔗 Open Entities (`/config/entities`)

**How to fix (from the Guardian panel or by hand):**

- Remove automation.velha_apagada ⚠️: `Settings > Entities > automation.velha_apagada > ⚙ > Delete`

### Warning · Backups: Last backup 12 days ago

> 💡 Enable daily automatic backups.

🔗 Open Backups (`/config/backup`)

**How to fix (from the Guardian panel or by hand):**

- Create a full backup now: `ha backups new --name "Guardian"`

### Warning · Backups: Backups only on the device itself

> 💡 Add an external location (NAS, Google Drive, Home Assistant Cloud); if the disk fails, you lose everything.

🔗 Open Backups (`/config/backup`)

### Warning · Database: Database was not closed properly (1x in the log)

Home Assistant stopped without closing the database (power loss, forced shutdown or out of memory).

- [core] recorder: Ended unfinished session (id=41 from 2026-11-28 10:00:00) (1x)

> 💡 Always restart/shut down from the UI. Consider a UPS. If it repeats, check memory and the SD card/SSD.

🔗 Open integration recorder (`/config/integrations/integration/recorder`) · [recorder documentation](https://www.home-assistant.io/integrations/recorder/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+recorder%22) · Open Logs (`/config/logs`)

### Warning · Batteries: 1 battery(ies) below 20%

- Porta cozinha bateria (sensor.porta_cozinha_bateria): 12%

> 💡 Replace the batteries before the devices go offline.

🔗 Open Entities (`/config/entities`)

### Warning · Devices: 1 offline device(s) (all entities unavailable)

- Tomada cafeteira (Tuya Smart Plug)

> 💡 Check power, battery or connectivity; remove the ones that no longer exist.

🔗 Open Devices (`/config/devices/dashboard`)

### Warning · Entities: 2 unavailable entity(ies)

- Tomada cafeteira (switch.tomada_cafeteira)
- Tomada cafeteira potência (sensor.tomada_cafeteira_potencia)

🔗 Open Entities (`/config/entities`)

### Warning · Entities: 1 orphaned entity(ies) (no longer provided by the integration)

- Sensor chuva (sensor.antigo_sensor_chuva)

> 💡 Remove them in Settings > Entities (status 'Not provided').

🔗 Open Entities (`/config/entities`)

**How to fix (from the Guardian panel or by hand):**

- Remove sensor.antigo_sensor_chuva ⚠️: `Settings > Entities > sensor.antigo_sensor_chuva > ⚙ > Delete`

### Warning · Integrations: Blocking call in meu_inversor (1x in the log)

The integration performs operations that block Home Assistant's event loop, slowing everything down.

- [core] meu_inversor: Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py, line 40 (1x)

> 💡 Update the integration. If it is already on the latest version, open an issue in its repository.

🔗 Open integration meu_inversor (`/config/integrations/integration/meu_inversor`) · [meu_inversor documentation](https://www.home-assistant.io/integrations/meu_inversor/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+meu_inversor%22) · Open Logs (`/config/logs`)

### Warning · Logs: 1 error type(s) without automatic diagnosis

Errors Guardian does not recognize by their text yet. Each one shows what to do in the Log analysis section, based on its source (integration, custom integration or add-on).

- [core] meu_inversor: Coisa estranha que ninguém conhece: código 77 (2x)

> 💡 Start with the most frequent ones: open the integration (link on each item), reload it and, if the error comes back, search for the message in the documentation or the project's issues.

🔗 Open integration meu_inversor (`/config/integrations/integration/meu_inversor`) · Open HACS (`/hacs/dashboard`) · Open Logs (`/config/logs`)

### Warning · Network: Connection failures (tuya) (48x in the log)

The integration can't reach the device or service on the network/internet.

- [core] tuya: Error connecting to Tuya cloud: timeout (48x)

> 💡 Confirm the device IP (reserve it on the router), DNS and internet access.

🔗 Open integration tuya (`/config/integrations/integration/tuya`) · [tuya documentation](https://www.home-assistant.io/integrations/tuya/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22) · Open Logs (`/config/logs`)

**How to fix (from the Guardian panel or by hand):**

- Reload Tuya [tuya]: `Settings > Devices & services > Tuya [tuya] > ⋮ > Reload`

### Warning · Repairs: [homeassistant] Deprecated YAML configuration (1)

- mqtt_statestream

> 💡 Migrate the integration to the UI and remove the YAML block.

🔗 Fix in Home Assistant (`/config/integrations/dashboard`) · Open Repairs (`/config/repairs`)

**How to fix (from the Guardian panel or by hand):**

- Ignore repair deprecated_yaml_mqtt_statestream: `Settings > Repairs > ⋮ > Ignore`

### Warning · Security: Invalid login attempts (2x in the log)

Someone (or an app/device with an old password) is trying to access Home Assistant with wrong credentials.

- [core] http: Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'. (2x)

> 💡 If the IP is unknown, check your internet exposure. Enable 'ip_ban_enabled' and 'login_attempts_threshold' under http:. If it is one of your apps, log in again there.

🔗 Open integration http (`/config/integrations/integration/http`) · [http documentation](https://www.home-assistant.io/integrations/http/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+http%22) · Open Logs (`/config/logs`)

### Warning · Security: 1 plain-text password(s)/token(s) in the configuration

- configuration.yaml: sensor.0.password

> 💡 Move these values to secrets.yaml and use '!secret name'. They were hidden in this report.

🔗 Open Logs (`/config/logs`)

### Warning · System: Low disk space: 3.4 GB free of 28.0 GB

> 💡 Remove old backups, reduce recorder history (purge_keep_days) or expand the disk.

🔗 Open Storage (`/config/storage`)

### Warning · Templates: Template error (1x in the log)

A template accesses something that doesn't exist or returns an invalid value.

- [core] homeassistant.helpers.template: Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}' (1x)

> 💡 Use default/has_value (e.g. states('x') | float(0)) and test in Developer tools > Template.

🔗 Open Logs (`/config/logs`)

### Suggestion · Add-ons: Add-on uses deprecated options — 1 component(s) (2x in the log)

The add-on declares options the Supervisor marked as deprecated; it may stop working in future versions.

- [supervisor] supervisor.apps.validate: App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead. (1x)
- [supervisor] supervisor.apps.validate: App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386'] (1x)

> 💡 Update the add-on; if there is no update, tell the author.

🔗 Supervisor log (`/config/logs?provider=supervisor`) · Open Logs (`/config/logs`)

### Suggestion · Updates: 1 update(s) available

- Home Assistant Core: 2026.11.1 → 2026.11.3

> 💡 Read the release notes (breaking changes) and make a backup before updating.

🔗 Open Updates (`/config/updates`)

**How to fix (from the Guardian panel or by hand):**

- Update Home Assistant Core: `Developer tools > Actions: · action: update.install · target: {"entity_id": "update.home_assistant_core_update"}`

### Suggestion · Automations: 1 automation(s) never triggered

- Alerta porta aberta (automation.alerta_porta_aberta)

> 💡 Check that the triggers are correct and that the automation still makes sense.

🔗 Open Automations (`/config/automation/dashboard`)

### Suggestion · Automations: 1 automation(s) without an 'id'

- Velha apagada (automation.velha_apagada)

> 💡 Without an id they can't be edited in the UI and have no traces.

🔗 Open Automations (`/config/automation/dashboard`)

### Suggestion · Automations: 1 automation(s) use device triggers

- Alerta porta aberta (automation.alerta_porta_aberta)

> 💡 State triggers (entity_id) are more readable and survive a device replacement.

🔗 Open Automations (`/config/automation/dashboard`)

### Suggestion · Devices: 2 device(s) without an area

- Tomada cafeteira
- iPhone do Alex

> 💡 Assigning areas improves dashboards, Assist and area-based automations.

🔗 Open Devices (`/config/devices/dashboard`)

### Suggestion · Documentation: 3 automation(s) without a description

> 💡 A short description explains the 'why' of the automation to your future self.

🔗 Open Automations (`/config/automation/dashboard`)

### Suggestion · Integrations: 1 disabled integration(s)

- Google Cast [cast]

> 💡 If they are no longer used, remove them to keep the installation clean.

🔗 Open Devices & services (`/config/integrations/dashboard`)

**How to fix (from the Guardian panel or by hand):**

- Remove Google Cast [cast] ⚠️: `Settings > Devices & services > Google Cast [cast] > ⋮ > Delete`

### Suggestion · Unused integrations: 1 integration(s) without any entity or device

- Shelly antigo [shelly]

> 💡 Probably leftovers from tests or equipment that no longer exists. Remove them if unused.

🔗 Open Devices & services (`/config/integrations/dashboard`)

**How to fix (from the Guardian panel or by hand):**

- Remove Shelly antigo [shelly] ⚠️: `Settings > Devices & services > Shelly antigo [shelly] > ⋮ > Delete`

### Suggestion · Unused items: 1 add-on(s) installed but stopped

- File editor (core_configurator) — stopped, start ?

> 💡 Stopped add-ons take up space and are included in backups. Uninstall the ones you don't use.

🔗 Open Add-ons (`/hassio/dashboard`)

**How to fix (from the Guardian panel or by hand):**

- Uninstall File editor ⚠️: `ha apps uninstall core_configurator`

### Suggestion · Unused items: 2 HACS item(s) installed but unused

- mini-graph-card (dashboard card) 0.12.1
- Localtuya (integration) 5.2.1

> 💡 Unused HACS items slow down startup and may break on updates.

🔗 Open HACS (`/hacs/dashboard`)

**How to fix (from the Guardian panel or by hand):**

- Remove mini-graph-card from HACS ⚠️: `HACS > mini-graph-card > ⋮ > Remover`
- Remove Localtuya from HACS ⚠️: `HACS > Localtuya > ⋮ > Remover`

### Suggestion · Supervisor: 1 Supervisor suggestion(s)

- clear_full_backup (system)

🔗 Open Repairs (`/config/repairs`)

**How to fix (from the Guardian panel or by hand):**

- Apply clear_full_backup: `ha resolution suggestion apply abc123`

### Info · Automations: 1 automation(s) turned off

- Teste antigo (automation.teste_antigo)

> 💡 If they are no longer needed, delete them.

🔗 Open Automations (`/config/automation/dashboard`)

### Info · YAML configuration: 1 secret(s) defined but not used in the YAML

- old_api_key

> 💡 They may be used by add-ons or be leftovers from old configurations.

🔗 Open Developer tools > YAML (`/developer-tools/yaml`)

### Info · Integrations: Custom integrations loaded (1x in the log)

Third-party integrations are not tested by Home Assistant.

- [core] homeassistant.loader: We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems (1x)

> 💡 Keep them up to date and remove the ones you don't use.

🔗 Open integration hacs (`/config/integrations/integration/hacs`) · [hacs documentation](https://www.home-assistant.io/integrations/hacs/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+hacs%22) · Open Logs (`/config/logs`)

### Info · Integrations: 1 custom integration(s) (custom_components)

- HACS [hacs] 2.0.1

> 💡 Custom integrations are the most common cause of breakage after updates.

🔗 Open Devices & services (`/config/integrations/dashboard`)

<a id="integracoes"></a>

## 4. Integrations (8)

| Integration | Instance | State | Disp. | Ent. | Communication | Custom |
|---|---|---|---|---|---|---|
| Google Cast | Google Cast | not loaded (disabled) | 0 | 0 | local_polling |  |
| HACS | HACS | loaded | 0 | 0 | cloud_polling | Yes |
| Philips Hue | Hue Bridge | loaded | 3 | 2 | local_push |  |
| Meteorologisk institutt (Met.no) | Home | loaded | 1 | 1 | cloud_polling |  |
| Mobile App | iPhone do Alex | loaded | 1 | 2 | local_push |  |
| shelly | Shelly antigo | loaded | 0 | 0 | — |  |
| Tuya | Tuya | retrying | 1 | 2 | cloud_push |  |
| Zigbee Home Automation | Sonoff Zigbee 3.0 | loaded | 2 | 4 | local_polling |  |

### custom_components folder

- hacs

<a id="areas"></a>

## 5. Areas (4)

| Area | Floor | Devices | Entities |
|---|---|---|---|
| Cozinha | Térreo | 1 | 2 |
| Quarto | Superior | 1 | 2 |
| Sala | Térreo | 2 | 1 |
| Varanda | Térreo | 1 | 1 |

<a id="dispositivos"></a>

## 6. Devices (7)

| Device | Manufacturer | Model | Area | Integration | Firmware | Ent. |
|---|---|---|---|---|---|---|
| Sensor porta cozinha | Aqara | MCCGQ11LM | Cozinha | Sonoff Zigbee 3.0 | — | 2 |
| Termômetro quarto | Aqara | WSDCGQ11LM | Quarto | Sonoff Zigbee 3.0 | — | 2 |
| Hue Bridge | Signify | BSB002 | Sala | Hue Bridge | 1.60 | 0 |
| Luz da sala | Signify | LCA001 | Sala | Hue Bridge | 1.104.2 | 1 |
| Luz varanda | Signify | LWA001 | Varanda | Hue Bridge | 1.104.2 | 1 |
| Tomada cafeteira | Tuya | Smart Plug | — | Tuya | — | 2 |
| iPhone do Alex | Apple | iPhone15,2 | — | iPhone do Alex | 18.1 | 2 |

<a id="entidades"></a>

## 7. Entities (27)

### By domain

| Domain | Entities |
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

### Full list

| Entity | Name | State | Area | Platform |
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
| weather.casa | Home | sunny | — | met |

<a id="automacoes"></a>

## 8. Automations (7)

| Automation | State | Mode | Last triggered |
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
| Entity | automation.alerta_porta_aberta |
| State | on |
| Mode | restart |
| Last triggered | — |

**Triggers:**

- device
- state binary_sensor.porta_lavanderia to=on

**Actions:**

- notify.mobile_app_iphone_do_alex

#### Café da manhã

| Campo | Valor |
|---|---|
| Entity | automation.cafe_da_manha |
| State | on |
| Mode | single |
| Last triggered | 29/11/2026 12:00 |

**Triggers:**

- time at=06:30:00

**Conditions:**

- time

**Actions:**

- switch.turn_on → switch.tomada_cafeteira
- aguardar
- switch.turn_off → switch.tomada_cafeteira

#### Luz da varanda ao anoitecer

Acende a varanda no pôr do sol

| Campo | Valor |
|---|---|
| Entity | automation.luz_da_varanda_ao_anoitecer |
| State | on |
| Mode | single |
| Last triggered | 29/11/2026 21:36 |

**Triggers:**

- sun event=sunset offset=-00:15:00

**Actions:**

- light.turn_on → light.varanda

#### Piscina liga bomba

| Campo | Valor |
|---|---|
| Entity | automation.piscina_liga_bomba |
| State | unavailable |
| Mode | — |
| Last triggered | — |

#### Portão noturno

| Campo | Valor |
|---|---|
| Entity | automation.portao_noturno |
| State | unavailable |
| Mode | — |
| Last triggered | — |

#### Teste antigo

| Campo | Valor |
|---|---|
| Entity | automation.teste_antigo |
| State | off |
| Mode | single |
| Last triggered | 14/05/2026 12:00 |

**Triggers:**

- state sensor.antigo_sensor_chuva

**Actions:**

- light.toggle → light.luz_da_sala

#### Velha apagada

| Campo | Valor |
|---|---|
| Entity | automation.velha_apagada |
| State | unavailable |
| Mode | — |
| Last triggered | — |

<a id="scripts"></a>

## 9. Scripts (1)

| Script | Description | Last used |
|---|---|---|
| Boa noite | Desliga tudo para dormir | 27/11/2026 12:00 |

<a id="cenas"></a>

## 10. Scenes (1)

| Scene | Entity | Entities in the scene |
|---|---|---|
| Cinema | scene.cinema | 2 |

<a id="addons"></a>

## 11. Add-ons (4)

| Add-on | Version | Update | State | Start on boot | Auto update |
|---|---|---|---|---|---|
| File editor | 5.8.0 | — | stopped | — | No |
| Guardian | 0.1.0 | — | started | auto | No |
| Mosquitto broker | 6.4.1 | — | started | auto | Yes |
| Samba share | 12.3.2 | 12.4.0 | started | auto | No |

<a id="paineis"></a>

## 12. Dashboards (2)

| Dashboard | Path | Mode | Views | Cards |
|---|---|---|---|---|
| Overview (default) | lovelace | storage | 1 | 2 |
| Energia | dashboard-energia | storage | 1 | 1 |

<a id="hacs"></a>

## 13. HACS (4)

| Item | Type | Version |
|---|---|---|
| HACS | Integration | 2.0.1 |
| button-card | Dashboard card | 4.1.2 |
| mini-graph-card | Dashboard card | 0.12.1 |
| Localtuya | Integration | 5.2.1 |

<a id="logs"></a>

## 14. Log analysis

Recent lines from the Core, Supervisor and add-on logs. Identical messages (differing only by numbers, IPs or ids) are grouped. Recognized problems include the likely cause and the fix.

| Source | Lines | Errors | Warnings |
|---|---|---|---|
| Add-on core_mosquitto | 1 | 1 | 0 |
| Add-on core_samba | 0 | 0 | 0 |
| Add-on local_guardian | 0 | 0 | 0 |
| Home Assistant Core | 64 | 54 | 9 |
| Supervisor | 3 | 0 | 2 |

### Recurring messages (warnings and errors)

| Severity | Source | Component | Level | Count | Last seen | Message |
|---|---|---|---|---|---|---|
| Critical | Home Assistant Core | tuya | ERROR | 1 | 29/11/2026 22:01 | Error setting up entry Tuya for tuya |
| Critical | Home Assistant Core | automation | ERROR | 1 | 29/11/2026 22:03 | Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia |
| Critical | Home Assistant Core | automation | ERROR | 1 | 29/11/2026 22:04 | Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found |
| Critical | Home Assistant Core | automation | ERROR | 1 | — | Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state' |
| Critical | Add-on core_mosquitto | mosquitto | ERROR | 1 | 29/11/2026 21:00 | OOM: Out of memory while handling client |
| Warning | Home Assistant Core | tuya | ERROR | 48 | — | Error connecting to Tuya cloud: timeout |
| Warning | Home Assistant Core | http | WARNING | 2 | 29/11/2026 22:03 | Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'. |
| Warning | Home Assistant Core | meu_inversor | ERROR | 2 | 29/11/2026 22:08 | Coisa estranha que ninguém conhece: código 77 |
| Warning | Home Assistant Core | recorder | WARNING | 1 | 29/11/2026 22:00 | Ended unfinished session (id=41 from 2026-11-28 10:00:00) |
| Warning | Home Assistant Core | homeassistant.helpers.template | WARNING | 1 | 29/11/2026 22:05 | Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}' |
| Warning | Home Assistant Core | meu_inversor | WARNING | 1 | 29/11/2026 22:06 | Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py,  |
| Suggestion | Supervisor | supervisor.apps.validate | WARNING | 1 | 29/11/2026 22:21 | App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead. |
| Suggestion | Supervisor | supervisor.apps.validate | WARNING | 1 | 29/11/2026 22:21 | App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386'] |
| Info | Home Assistant Core | hacs | WARNING | 3 | — | Rate limit reached |
| Info | Home Assistant Core | homeassistant.loader | WARNING | 1 | 29/11/2026 22:00 | We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems |

### What to do about each problem

#### Critical · Integration tuya failed to start (1x)

The integration failed to start; its entities are unavailable.

**How to fix:** Open Settings > Devices & services and look at the integration's error. Check credentials, device IP and connectivity.

🔗 Open integration tuya (`/config/integrations/integration/tuya`) · [tuya documentation](https://www.home-assistant.io/integrations/tuya/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.tuya |
| Occurrences | 1 |
| Period | 29/11/2026 22:01 a 29/11/2026 22:01 |

```text
Error setting up entry Tuya for tuya
Traceback (most recent call last):
  File "/usr/src/homeassistant/homeassistant/config_entries.py", line 600, in async_setup
TimeoutError
```

#### Critical · Duplicate ID in automation: an entity is being ignored (1x)

Two configurations (automations, template sensors etc.) use the same id/unique_id. Home Assistant loads the first one and ignores the other on every start.

**How to fix:** Search for the id from the message in your YAML (automations.yaml, packages, configuration.yaml) and change one of them to a unique value. Then reload the configuration. If the file has '- *id001' lines, they are copies of the same automation created by a YAML anchor: delete those lines.

🔗 Open integration automation (`/config/integrations/integration/automation`) · [automation documentation](https://www.home-assistant.io/integrations/automation/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.automation |
| Occurrences | 1 |
| Period | 29/11/2026 22:03 a 29/11/2026 22:03 |

```text
Platform automation does not generate unique IDs. ID 1700000000001 already exists - ignoring automation.varanda_copia
```

#### Critical · Non-existent action (service) being called (1x)

An automation/script calls an action that does not exist (removed integration or wrong name).

**How to fix:** Fix the action name or reinstall the integration that provides it.

🔗 Open integration automation (`/config/integrations/integration/automation`) · [automation documentation](https://www.home-assistant.io/integrations/automation/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.automation.alerta_porta_aberta |
| Occurrences | 1 |
| Period | 29/11/2026 22:04 a 29/11/2026 22:04 |

```text
Alerta porta aberta: Error executing script. Service not found for call_service at pos 1: Action notify.mobile_app_iphone_antigo not found
```

#### Critical · Automation with invalid configuration (1x)

The automation does not load and is unavailable.

**How to fix:** Fix the automation in the editor; the message points to the problematic field.

🔗 Open integration automation (`/config/integrations/integration/automation`) · [automation documentation](https://www.home-assistant.io/integrations/automation/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+automation%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.automation |
| Occurrences | 1 |
| Period | — a — |

```text
Automation with alias 'Piscina liga bomba' could not be validated and has been disabled: extra keys not allowed @ data['triggers'][0]['plataform']. Got 'state'
```

#### Critical · Out of memory (1x)

A process was killed for lack of memory.

**How to fix:** See which add-ons use the most memory and disable the ones you don't use.

🔗 Open add-on core_mosquitto (`/hassio/addon/core_mosquitto/info`) · Add-on log (`/hassio/addon/core_mosquitto/logs`)

| Campo | Valor |
|---|---|
| Source | Add-on core_mosquitto |
| Logger | mosquitto |
| Occurrences | 1 |
| Period | 29/11/2026 21:00 a 29/11/2026 21:00 |

```text
OOM: Out of memory while handling client
```

#### Warning · Connection failures (tuya) (48x)

The integration can't reach the device or service on the network/internet.

**How to fix:** Confirm the device IP (reserve it on the router), DNS and internet access.

🔗 Open integration tuya (`/config/integrations/integration/tuya`) · [tuya documentation](https://www.home-assistant.io/integrations/tuya/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+tuya%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.tuya |
| Occurrences | 48 |
| Period | — a — |

```text
Error connecting to Tuya cloud: timeout
```

#### Warning · Invalid login attempts (2x)

Someone (or an app/device with an old password) is trying to access Home Assistant with wrong credentials.

**How to fix:** If the IP is unknown, check your internet exposure. Enable 'ip_ban_enabled' and 'login_attempts_threshold' under http:. If it is one of your apps, log in again there.

🔗 Open integration http (`/config/integrations/integration/http`) · [http documentation](https://www.home-assistant.io/integrations/http/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+http%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.http.ban |
| Occurrences | 2 |
| Period | 29/11/2026 22:02 a 29/11/2026 22:03 |

```text
Login attempt or request with invalid authentication from 203.0.113.7 (203.0.113.7). Requested URL: '/api/'.
```

#### Warning · Error in meu_inversor (2x)

Error in the custom integration 'meu_inversor' (installed via HACS or by hand, not officially supported).

**How to fix:** 1) Update 'meu_inversor' in HACS and restart Home Assistant. 2) Reload the integration. 3) If it continues, search for the message in its repository issues (link in HACS > ⋮ > Repository) and open an issue with this log excerpt. 4) If you no longer use it, remove it.

🔗 Open integration meu_inversor (`/config/integrations/integration/meu_inversor`) · Open HACS (`/hacs/dashboard`)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | custom_components.meu_inversor |
| Occurrences | 2 |
| Period | 29/11/2026 22:07 a 29/11/2026 22:08 |

```text
Coisa estranha que ninguém conhece: código 77
```

#### Warning · Database was not closed properly (1x)

Home Assistant stopped without closing the database (power loss, forced shutdown or out of memory).

**How to fix:** Always restart/shut down from the UI. Consider a UPS. If it repeats, check memory and the SD card/SSD.

🔗 Open integration recorder (`/config/integrations/integration/recorder`) · [recorder documentation](https://www.home-assistant.io/integrations/recorder/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+recorder%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.components.recorder |
| Occurrences | 1 |
| Period | 29/11/2026 22:00 a 29/11/2026 22:00 |

```text
Ended unfinished session (id=41 from 2026-11-28 10:00:00)
```

#### Warning · Template error (1x)

A template accesses something that doesn't exist or returns an invalid value.

**How to fix:** Use default/has_value (e.g. states('x') | float(0)) and test in Developer tools > Template.

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.helpers.template |
| Occurrences | 1 |
| Period | 29/11/2026 22:05 a 29/11/2026 22:05 |

```text
Template variable warning: 'None' has no attribute 'state' when rendering '{{ states.sensor.x.state }}'
```

#### Warning · Blocking call in meu_inversor (1x)

The integration performs operations that block Home Assistant's event loop, slowing everything down.

**How to fix:** Update the integration. If it is already on the latest version, open an issue in its repository.

🔗 Open integration meu_inversor (`/config/integrations/integration/meu_inversor`) · [meu_inversor documentation](https://www.home-assistant.io/integrations/meu_inversor/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+meu_inversor%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.util.loop |
| Occurrences | 1 |
| Period | 29/11/2026 22:06 a 29/11/2026 22:06 |

```text
Detected blocking call to open with args ('/config/x',) inside the event loop by custom integration 'meu_inversor' at custom_components/meu_inversor/sensor.py, line 40
```

#### Suggestion · Add-on uses deprecated options (1x)

The add-on declares options the Supervisor marked as deprecated; it may stop working in future versions.

**How to fix:** Update the add-on; if there is no update, tell the author.

🔗 Supervisor log (`/config/logs?provider=supervisor`)

| Campo | Valor |
|---|---|
| Source | Supervisor |
| Logger | supervisor.apps.validate |
| Occurrences | 1 |
| Period | 29/11/2026 22:21 a 29/11/2026 22:21 |

```text
App 'Home Assistant Google Drive Backup' uses deprecated map option 'config'; use 'homeassistant_config' instead.
```

#### Suggestion · Add-on uses deprecated options (1x)

The add-on declares options the Supervisor marked as deprecated; it may stop working in future versions.

**How to fix:** Update the add-on; if there is no update, tell the author.

🔗 Supervisor log (`/config/logs?provider=supervisor`)

| Campo | Valor |
|---|---|
| Source | Supervisor |
| Logger | supervisor.apps.validate |
| Occurrences | 1 |
| Period | 29/11/2026 22:21 a 29/11/2026 22:21 |

```text
App 'Home Assistant Google Drive Backup' uses deprecated 'arch' values: ['armhf', 'armv7', 'i386']
```

#### Info · Warning in hacs (3x)

Error in the custom integration 'hacs' (installed via HACS or by hand, not officially supported).

**How to fix:** 1) Update 'hacs' in HACS and restart Home Assistant. 2) Reload the integration. 3) If it continues, search for the message in its repository issues (link in HACS > ⋮ > Repository) and open an issue with this log excerpt. 4) If you no longer use it, remove it.

🔗 Open integration hacs (`/config/integrations/integration/hacs`) · Open HACS (`/hacs/dashboard`)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | custom_components.hacs |
| Occurrences | 3 |
| Period | — a — |

```text
Rate limit reached
```

#### Info · Custom integrations loaded (1x)

Third-party integrations are not tested by Home Assistant.

**How to fix:** Keep them up to date and remove the ones you don't use.

🔗 Open integration hacs (`/config/integrations/integration/hacs`) · [hacs documentation](https://www.home-assistant.io/integrations/hacs/) · [Search Home Assistant issues](https://github.com/home-assistant/core/issues?q=is%3Aissue+label%3A%22integration%3A+hacs%22)

| Campo | Valor |
|---|---|
| Source | Home Assistant Core |
| Logger | homeassistant.loader |
| Occurrences | 1 |
| Period | 29/11/2026 22:00 a 29/11/2026 22:00 |

```text
We found a custom integration hacs which has not been tested by Home Assistant. This component might cause stability problems
```

<a id="yaml"></a>

## 15. YAML configuration

Configuration declared in YAML files, starting from configuration.yaml and every included file (!include, !include_dir_*, packages). Plain-text passwords and tokens are shown as «oculto pelo Guardian» (hidden); the contents of secrets.yaml are never read, only the key names.

### Domains in configuration.yaml

| Domain | Source |
|---|---|
| default_config | enabled (no options) |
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

| Package | Domains |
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

### Secrets (names only)

`telegram_chat_id`, `old_api_key`

### File map

| File | Included by | Lines | Top-level keys |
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
_Generated by Home Assistant Guardian._
