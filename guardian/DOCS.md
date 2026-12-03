# Guardian

*[English below](#english)*

O Guardian varre toda a sua instalação do Home Assistant e gera uma **documentação completa e profissional**,
com diagnóstico de problemas e sugestões de melhoria.

## O que é documentado

| Seção | Conteúdo |
|---|---|
| Resumo executivo | Nota de saúde (0–100), totais, pontos de atenção prioritários e o que mudou desde a varredura anterior |
| Sistema | Versões (Core, Supervisor, OS), hardware, disco, fuso, idioma, pessoas, tamanho do banco |
| Diagnóstico | Problemas (crítico/alerta) e recomendações (sugestão/informação), cada um com itens afetados e o que fazer |
| Integrações | Todas as instâncias, estado, nº de dispositivos e entidades, tipo de comunicação, custom |
| Áreas e andares | Áreas, andar, dispositivos e entidades por área |
| Dispositivos | Fabricante, modelo, área, integração, firmware |
| Entidades | Contagem por domínio e lista completa com estado, área e plataforma |
| Automações | Estado, modo, último disparo, gatilhos, condições e ações de cada uma |
| Scripts e cenas | Lista com descrição e último uso |
| Add-ons | Versão, atualização disponível, estado, início e atualização automáticos |
| Configuração YAML | `configuration.yaml` e todos os arquivos incluídos (`!include`, `!include_dir_*`, packages): mapa de arquivos, domínios, recorder/logger/http, nomes dos segredos e o conteúdo de cada arquivo |

## Checagens feitas

- Integrações com falha (com a causa provável: versão incompatível, autenticação ou rede), desativadas ou ignoradas;
  integrações personalizadas, inclusive instaladas e não configuradas
- Dispositivos offline e sem área; entidades indisponíveis, órfãs e com nome duplicado
- Baterias baixas
- Automações indisponíveis: separa as que têm **erro de configuração** (com o erro exato, arquivo, linha, trecho YAML
  e o que fazer) das **órfãs** (a automação não existe mais e só a entidade ficou no registro, com botão para remover)
- IDs de automação duplicados (o HA ignora uma delas sem avisar) e automações repetidas por âncora YAML (`*id001`),
  com as linhas a apagar
- Automações desligadas, nunca disparadas, paradas há muito tempo, sem `id`, sem descrição,
  com gatilhos de dispositivo e **referenciando entidades que não existem**
- Scripts com erro ou referências quebradas
- Atualizações pendentes (Core, add-ons, integrações)
- Backups: inexistentes, antigos ou só no próprio dispositivo (reconhece Home Assistant Cloud e outros locais)
- Reparos (Repairs), agrupados por causa, e Resolution Center do Supervisor
- Erros e avisos do log; erros de template mostram o painel ou arquivo de origem
- Estatísticas de longo prazo com problema (órfãs, sem state_class), com botão para limpar
- Assistentes de voz com agente de conversa inexistente; painéis com entidades ou ações que não existem
- Arquivos públicos em `/local` (pasta `www`) que parecem inventário, relatório ou backup
- Espaço em disco, tamanho e fila do banco do recorder
- YAML: erros de sintaxe, senhas/tokens em texto puro, `!secret` sem valor e segredos não usados

## Correções pelo painel

No painel do Guardian, cada problema que tem correção automática mostra botões (🔧 ação simples, 🗑️ ação que
apaga algo: o primeiro clique pede confirmação e o segundo executa). Depois de corrigir, clique em
**Processar novamente** para atualizar o relatório. Os problemas sem correção automática trazem links (↪) que abrem a
tela do HA onde se resolve, e os itens da lista linkam direto para a automação, o dispositivo ou a integração.
Na seção **Análise de logs**, cada erro explica o que fazer e traz links para a integração, a documentação e as issues.
Os botões só executam ações geradas pela última varredura. Em "Como corrigir à mão" aparece o equivalente na
interface, na linha de comando (`ha ...`) ou em YAML.

## Exportar

- **PDF**: botão "Exportar PDF" no painel e escolha "Salvar como PDF" na janela de impressão.
- **ZIP da configuração**: botão "Baixar ZIP da configuração". Inclui YAML, packages, blueprints, temas e o relatório.
  Não inclui banco de dados, logs, mídia, backups, custom_components nem credenciais de login. `secrets.yaml` e
  `.storage` só entram se você ativar `zip_include_secrets` / `zip_include_storage`.

## Apoie o projeto

O Guardian é e continuará gratuito, sem publicidade, sem assinatura e sem funções pagas. Quem quiser pode
contribuir voluntariamente pelo botão **♥ Apoie o projeto** no painel (Pix, Buy Me a Coffee ou GitHub Sponsors).
Nada muda para quem contribui ou não contribui.

- Nada é consultado até você abrir essa tela. Ao abrir, o add-on baixa uma configuração assinada de
  `www.pt2vhf.com` e só mostra os meios de contribuição se a assinatura conferir.
- O QR Code e o Pix Copia e Cola são gerados no próprio add-on. O valor escolhido não sai do Home Assistant.
- **Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco.**
- O Guardian nunca pede senha, token ou dados de cartão, não acompanha pagamentos e nunca diz que um
  pagamento foi confirmado.
- Se algo falhar (sem internet, site fora do ar, assinatura inválida), a tela mostra "Contribuições
  temporariamente indisponíveis" e o resto do Guardian segue normal.

## Privacidade

- A varredura roda localmente; nada da sua instalação sai da sua rede. A única conexão externa do add-on é
  a da tela **Apoie o projeto**, e só quando você a abre: dois downloads de `www.pt2vhf.com`, sem cookies e
  sem nenhum dado seu (o site registra o IP e a hora, como qualquer site).
- O conteúdo de `secrets.yaml` **nunca é lido**, apenas o nome das chaves.
- Senhas, tokens, chaves de API e a localização da casa escritos em texto puro são substituídos por
  `«oculto pelo Guardian»` no relatório.

## Onde ver o relatório

- **Painel "Guardian"** na barra lateral (Ingress), com botão "Processar novamente" e downloads.
  Se o add-on estiver parado (por exemplo, logo depois de instalar ou atualizar), o HA pergunta se quer iniciá-lo
  antes de abrir o painel. Em versões beta do HA esse diálogo pode aparecer sem texto, só com "Não" e "OK":
  clique em **OK**.
- Arquivos em `/share/guardian/` (acessíveis pelo Samba em `\\HOMEASSISTANT\share\guardian`):
  - `guardian-report.md` e `guardian-report.html`: a documentação
  - `guardian-snapshot.json`: dados brutos coletados
  - `guardian-result.json`: diagnóstico em formato estruturado
  - `history/`: as últimas 10 versões em Markdown

## Opções

| Opção | Padrão | Descrição |
|---|---|---|
| `scan_on_start` | `true` | Varre ao iniciar o add-on |
| `scan_interval_hours` | `24` | Repete a cada N horas (0 desativa) |
| `output_dir` | `/share/guardian` | Pasta dos relatórios |
| `unused_automation_days` | `90` | Dias sem disparar para considerar automação sem uso |
| `battery_threshold` | `20` | Percentual de bateria baixa |
| `backup_max_age_days` | `7` | Idade máxima aceitável do último backup |
| `include_entity_list` | `true` | Inclui a lista completa de entidades |
| `include_automation_details` | `true` | Inclui gatilhos/condições/ações de cada automação |
| `log_lines` | `2000` | Linhas recentes lidas de cada log |
| `zip_include_secrets` | `false` | Inclui `secrets.yaml` no ZIP |
| `zip_include_storage` | `false` | Inclui `.storage` no ZIP (tem credenciais de integrações) |
| `language` | `auto` | Idioma do painel e do relatório: `auto` (segue o HA), `pt-BR` ou `en` |

## Permissões

O add-on usa `homeassistant_api`, `hassio_api` com papel `manager` (necessário para ler logs, add-ons e backups)
e monta a pasta de configuração **somente leitura**. Ele só altera algo quando você clica num botão de correção.

---

## English

Guardian scans your whole Home Assistant installation and produces complete, professional documentation with a
diagnosis of problems and improvement suggestions. The panel and the report follow the Home Assistant language
(option `language`: `auto`, `pt-BR` or `en`).

**What it documents:** system, integrations, areas, devices, entities, automations, scripts, scenes, add-ons,
dashboards, HACS, log analysis and the YAML configuration (`configuration.yaml` plus every `!include` and package).

**What it checks:** failed or unused integrations, offline devices, orphaned entities, low batteries, automations
with configuration errors (exact error, file, line and what to do) versus orphaned automations (only the entity is
left), duplicate automation ids, missing entity references, pending updates, backups, repairs, log errors with what
to do for each one, disk and database, plain-text secrets in YAML. Since 0.6.0 also: repairs grouped by cause,
YAML anchor repeats (`*id001`), template error origin (dashboard or file), custom integrations installed but not
configured, public files in `/local`, long-term statistics issues, voice assistants with a missing agent, dashboards
with missing entities or actions, and a comparison with the previous scan (new and resolved).

**Fixing from the panel:** problems with an automatic fix show buttons (🔧 simple action, 🗑️ destructive action:
first click asks for confirmation, second click runs it). The others link (↪) to the Home Assistant screen where they
are fixed. After fixing, click **Scan again**.

**Export:** "Export PDF" (browser print) and "Download configuration ZIP" (YAML, packages, blueprints, themes and the
report; never the database, logs, media or login credentials).

**Support the project:** Guardian is and will remain free, with no ads, subscriptions or paid features. The
**♥ Support the project** button in the panel offers voluntary contributions (Pix, Buy Me a Coffee, GitHub Sponsors).
Nothing is fetched until you open it; then the add-on downloads a signed configuration from `www.pt2vhf.com` and only
shows methods whose Ed25519 signature checks out. The Pix QR code is generated inside the add-on. Before confirming a
Pix, check the recipient's name and details shown by your bank.

**Privacy:** the scan runs locally. The only external connection is the one made by the **Support the project**
screen, and only when you open it (two downloads from `www.pt2vhf.com`, no cookies, no data about you). The contents
of `secrets.yaml` are never read, and plain-text passwords, tokens and the home location are hidden in the report.

**Files:** `/share/guardian/` (`guardian-report.md`, `guardian-report.html`, JSON data and `history/`).

**Empty "Guardian / No / OK" dialog:** that is Home Assistant asking whether to start the add-on when you open the
panel while it is stopped (for example right after an update). Click **OK**.
