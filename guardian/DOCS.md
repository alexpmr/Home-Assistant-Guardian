# Guardian

O Guardian varre toda a sua instalação do Home Assistant e gera uma **documentação completa e profissional**,
com diagnóstico de problemas e sugestões de melhoria.

## O que é documentado

| Seção | Conteúdo |
|---|---|
| Resumo executivo | Nota de saúde (0–100), totais e pontos de atenção prioritários |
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

- Integrações com falha, desativadas ou ignoradas; integrações personalizadas
- Dispositivos offline e sem área; entidades indisponíveis, órfãs e com nome duplicado
- Baterias baixas
- Automações com erro, desligadas, nunca disparadas, paradas há muito tempo, sem `id`, sem descrição,
  com gatilhos de dispositivo e **referenciando entidades que não existem**
- Scripts com erro ou referências quebradas
- Atualizações pendentes (Core, add-ons, integrações)
- Backups: inexistentes, antigos ou só no próprio dispositivo
- Reparos (Repairs) e Resolution Center do Supervisor
- Erros e avisos do log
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

## Privacidade

- Tudo roda localmente; nada sai da sua rede.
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

## Permissões

O add-on usa `homeassistant_api`, `hassio_api` com papel `manager` (necessário para ler logs, add-ons e backups)
e monta a pasta de configuração **somente leitura**. Ele só altera algo quando você clica num botão de correção.
