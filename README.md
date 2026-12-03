# Home Assistant Guardian

[![Instalações](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fanalytics.home-assistant.io%2Faddons.json&query=%24.ad87fbfb_guardian.total&label=instala%C3%A7%C3%B5es&color=0b73d9&cacheSeconds=86400)](https://analytics.home-assistant.io/)
[![Versão](https://img.shields.io/badge/dynamic/yaml?url=https%3A%2F%2Fraw.githubusercontent.com%2Falexpmr%2FHome-Assistant-Guardian%2Fmain%2Fguardian%2Fconfig.yaml&query=%24.version&label=vers%C3%A3o)](guardian/CHANGELOG.md)

<img src="guardian/logo.png" alt="Guardian" width="250">

*🇧🇷 Português · [🇬🇧 English](#english)*

Add-on para o Home Assistant que varre toda a instalação e gera uma **documentação completa e profissional**:
sistema, integrações, áreas, dispositivos, entidades, automações, scripts, cenas, add-ons e arquivos de
configuração YAML, com **diagnóstico de problemas** e **sugestões de melhoria**.

> O contador de instalações vem do [Analytics do Home Assistant](https://analytics.home-assistant.io/) e conta só
> quem tem o compartilhamento de uso ativado (Configurações > Sistema > Analytics). O número real é maior.

Veja um exemplo de relatório gerado com dados fictícios em [`docs/exemplo/`](docs/exemplo/guardian-report.md).

## Instalação

### Pelo repositório (recomendado)

[![Adicionar repositório ao Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Falexpmr%2FHome-Assistant-Guardian)

Clique no botão acima ou faça à mão:

1. Em **Configurações → Add-ons → Loja de add-ons**, menu ⋮ → **Repositórios**.
2. Adicione `https://github.com/alexpmr/Home-Assistant-Guardian` e feche a janela.
3. Instale **Guardian** (o primeiro build leva alguns minutos), inicie e abra o painel **Guardian** na barra lateral.

### Atualizações

Cada nova versão publicada aqui aparece no Home Assistant como atualização do add-on, igual aos add-ons oficiais
(o HA verifica o repositório periodicamente; para forçar, use ⋮ → **Verificar atualizações** na loja).
As novidades de cada versão estão no [CHANGELOG](guardian/CHANGELOG.md). Os relatórios ficam em `/share/guardian`
e não são apagados ao atualizar ou reinstalar.

### Como add-on local (para desenvolvimento)

1. Copie a pasta `guardian/` para a pasta `addons` do HA (pelo Samba: `\\HOMEASSISTANT\addons\guardian`).
2. Em **Loja de add-ons**, menu ⋮ → **Verificar atualizações**. O Guardian aparece em "Add-ons locais".
3. Instale e inicie. O primeiro build leva alguns minutos.

## Como funciona

```
guardian/rootfs/app/guardian/
  collector.py    Coleta via WebSocket API (registros, estados, automações, reparos, logs)
                  e Supervisor API (core/os/host, add-ons, backups, resolution center)
  yaml_config.py  Lê configuration.yaml seguindo !include/!include_dir_*/packages, mascarando segredos
  analyzer.py     Inventário + regras de diagnóstico, nota de saúde
  report.py       Monta o documento e renderiza Markdown e HTML
  actions.py      Correções oferecidas no painel (com confirmação para as destrutivas)
  export.py       ZIP com os arquivos de configuração
  logs.py         Análise dos logs do Core, Supervisor e add-ons
  __main__.py     Agendamento, painel Ingress (porta 8099) e modo --fixture
  support/        Apoie o projeto (PT2VHF Support): configuração assinada, Pix e QR Code
  support_ui.py   Tela "Apoie o projeto" do painel
```

### Apoie o projeto

O Guardian é gratuito, sem publicidade e sem funções pagas. O botão **♥ Apoie o projeto** no painel abre a
contribuição voluntária por Pix, Buy Me a Coffee ou GitHub Sponsors, com configuração assinada (Ed25519) e QR Code
gerado no add-on. Detalhes e diferenças em relação ao PT2VHF Mesh Analyzer em
[`docs/support/README.md`](docs/support/README.md).

Detalhes de uso, opções e privacidade em [`guardian/DOCS.md`](guardian/DOCS.md).

## Desenvolvimento

```bash
pip install -r guardian/requirements.txt pytest zxing-cpp pillow
python -m pytest tests -v          # teste ponta a ponta contra um HA simulado + Apoie o projeto
PYTHON=python3 node tests/ui/test_ui_support.cjs   # tela Apoie o projeto no Chromium (precisa do playwright)
python tests/mock_ha.py            # HA falso em http://127.0.0.1:8765
cd guardian/rootfs/app && SUPERVISOR_TOKEN=test-token \
  GUARDIAN_SUPERVISOR_URL=http://127.0.0.1:8765 \
  GUARDIAN_CONFIG_DIR=../../../tests/fixtures/config \
  python -m guardian --options /dev/null --output /tmp/guardian --port 8099   # painel em http://127.0.0.1:8099
```

### Grafo do código (graphify)

O repositório traz um grafo de conhecimento do código em `graphify-out/` (gerado pelo [graphify](https://pypi.org/project/graphifyy/)), usado pelo Claude Code para navegar no projeto. As regras ficam em `CLAUDE.md` e os hooks em `.claude/settings.json` (se o `graphify` não estiver instalado, os hooks não fazem nada).

```bash
uv tool install graphifyy          # ou: pip install graphifyy
graphify query "como o relatório é gerado?"
graphify update .                  # atualiza o grafo depois de mexer no código (só AST, sem custo de API)
graphify hook install              # opcional: atualiza o grafo a cada commit
```

Abra `graphify-out/graph.html` no navegador para ver o grafo. Nada disso entra na imagem do add-on.

---

## English

**Home Assistant Guardian** is an add-on that scans your whole Home Assistant installation and generates complete,
professional documentation (system, integrations, areas, devices, entities, automations, scripts, scenes, add-ons,
dashboards, HACS and the YAML configuration) with a **diagnosis of problems** and **improvement suggestions**.
The panel and the report follow your Home Assistant language (English or Portuguese).

### Install

[![Add repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Falexpmr%2FHome-Assistant-Guardian)

1. **Settings → Add-ons → Add-on store**, menu ⋮ → **Repositories**.
2. Add `https://github.com/alexpmr/Home-Assistant-Guardian`.
3. Install **Guardian** (the first build takes a few minutes), start it and open the **Guardian** panel in the sidebar.

New versions show up as regular add-on updates. Reports are stored in `/share/guardian` and survive updates.

### Highlights

- Health score and prioritized findings, each with a **fix button** or a **link to the Home Assistant screen** where it is fixed.
- Automations: exact configuration error, file, line, YAML snippet and what to do; orphaned automation entities with one-click removal.
- Log analysis that explains what to do for every error, with links to the integration, docs and issues.
- Unused integrations, add-ons and HACS items.
- Export to PDF and a ZIP with your configuration files.
- Privacy: runs locally, never reads `secrets.yaml` values, hides plain-text passwords and your home location.
- Free forever. An optional **♥ Support the project** button offers voluntary contributions (Pix, Buy Me a Coffee,
  GitHub Sponsors); nothing is fetched until you open it.

The install counter comes from [Home Assistant Analytics](https://analytics.home-assistant.io/) and only counts
installations that share usage data.
