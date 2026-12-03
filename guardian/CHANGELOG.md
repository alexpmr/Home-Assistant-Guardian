# Changelog

## 0.7.0
- Novo: botão **♥ Apoie o projeto** no painel, com contribuição voluntária por Pix, Buy Me a Coffee e GitHub
  Sponsors (o PT2VHF Support do PT2VHF Mesh Analyzer v0.7.0). O Guardian continua 100% gratuito e igual para todos.
- Nada é consultado até você abrir a tela. Os meios só aparecem se a configuração baixada de `www.pt2vhf.com`
  tiver assinatura Ed25519 válida da chave embutida no add-on; em qualquer falha a tela mostra "Contribuições
  temporariamente indisponíveis" e o resto do Guardian segue normal.
- QR Code e Pix Copia e Cola gerados no próprio add-on. O valor escolhido não sai do Home Assistant.
- Dependências novas: `cryptography` (verificação Ed25519) e `segno` (QR Code).

## 0.6.0
Falsos alarmes corrigidos:
- Descobertas ignoradas não contam mais como "integrações com falha" (só aparecem em "descobertas ignoradas").
- Backups guardados no Home Assistant Cloud (ou em outro local) são reconhecidos; o aviso "apenas no próprio
  dispositivo" só aparece quando é verdade.
- Automação repetida por âncora YAML (`- &id001` / `- *id001`) agora é diagnosticada como tal, com as linhas exatas
  a apagar, em vez de "duas configurações com o mesmo id".

Novidades:
- Reparos agrupados por causa (ex.: 26 reparos do Spook viram poucos achados), sem derrubar a nota à toa.
- Erros de template mostram a origem: o painel/cartão ou o arquivo YAML onde está o template.
- Integração personalizada instalada e não configurada (pasta em custom_components sem uso).
- Arquivos públicos em /local que parecem inventário, relatório ou backup (acessíveis sem login).
- Estatísticas de longo prazo órfãs ou com problema (ex.: sensor sem state_class), com botão para limpar.
- Integração com falha: explica a causa provável (versão incompatível, autenticação, rede) e o que atualizar.
- Assistentes de voz com agente de conversa inexistente; painéis com entidades ou ações que não existem.
- Comparação com a varredura anterior: o que é novo e o que foi resolvido, com selo "novo" nos achados.

## 0.5.0
- Automações indisponíveis: agora o Guardian separa as que têm erro de configuração das **órfãs** (a automação não
  existe mais e só a entidade ficou no registro, com estado restaurado). Antes as órfãs apareciam como "erro de
  configuração". As órfãs ganham botão para remover a entidade (uma a uma ou todas).
- Para cada automação com erro: o erro exato (dos reparos, do system_log ou do log), o que significa, o que fazer,
  o arquivo, a linha e o trecho YAML.
- O link para o editor só aparece para automações do automations.yaml. As de packages e outros arquivos mostram o
  arquivo e a linha (o editor do HA não abre essas e mostrava "Somente automações em automations.yaml são editáveis").
- Novo: IDs de automação duplicados (o HA ignora uma delas sem avisar) e o erro "does not generate unique IDs" no log.
- Scripts órfãos separados dos scripts com erro.
- Inglês: painel e relatório em inglês ou português, seguindo o idioma do HA (opção `language`: auto, pt-BR, en).
  README e documentação com seção em inglês.

## 0.4.1
- Watchdog: o Supervisor reinicia o Guardian sozinho se o painel parar de responder.
- Documentação: explica o diálogo vazio "Guardian / Não / OK" que o HA mostra ao abrir o painel com o add-on
  parado (logo após instalar ou atualizar). Basta clicar em OK para iniciar.

## 0.4.0
- Corrigido: os botões de correção do painel não faziam nada (um erro de JavaScript impedia o script do painel de
  rodar; também afetava os filtros). Isso incluía recarregar integrações e remover entidades órfãs.
- Ações destrutivas agora confirmam no próprio botão (clique de novo para confirmar), sem depender de diálogos do
  navegador, que o iframe do Ingress pode bloquear.
- Novo botão "Remover todas as entidades órfãs".
- Botão **Processar novamente** no painel (e no aviso depois de cada correção): refaz a varredura e recarrega a página.
- Todo achado agora tem um botão de correção ou um link para a tela do HA onde se resolve, e os itens linkam direto
  para a automação, o script, o dispositivo ou a integração.
- Análise de logs: todo erro, inclusive os não reconhecidos, diz o que fazer, conforme a origem (integração,
  integração personalizada, add-on ou Supervisor), com links para a integração, a documentação e as issues; os
  achados de log oferecem recarregar as integrações envolvidas.

## 0.3.0
- Nova logo (ícone, logo do add-on e cabeçalho do painel).
- Correções direto no painel: botões para recarregar integração com falha, remover integração, remover entidade órfã,
  instalar atualizações, criar backup, limpar histórico do recorder, ignorar reparo, aplicar sugestão do Supervisor,
  desinstalar add-on e remover item do HACS. Ações destrutivas pedem confirmação. Cada correção mostra também
  como fazer à mão (caminho na interface, comando `ha` ou YAML da ação).
- Itens sem uso: integrações sem entidades/dispositivos ou sem nenhuma entidade usada, add-ons instalados mas
  parados e itens do HACS (integrações e cards) instalados sem uso.
- Novas seções: Painéis (dashboards) e HACS.
- Exportar PDF (botão no painel, usa a impressão do navegador) e ZIP com os arquivos de configuração + relatório
  (opções `zip_include_secrets` e `zip_include_storage`, desligadas por padrão).

## 0.2.0
- Nova análise de logs: lê os logs do Core, do Supervisor e de cada add-on, agrupa mensagens repetidas e reconhece
  mais de 30 problemas conhecidos (segurança, banco de dados, integrações, automações, templates, rede, Zigbee, MQTT,
  add-ons), explicando a causa e como corrigir. Nova seção "Análise de logs" no relatório e opção `log_lines`.
- O painel segue o tema do Home Assistant (claro/escuro e cores).

## 0.1.2
- Corrige "SUPERVISOR_TOKEN não encontrado": o run.sh agora usa with-contenv, e o coletor também lê o token do ambiente do s6.

## 0.1.1
- Remove o build.yaml (obsoleto no Supervisor): a imagem base agora fica no Dockerfile.
- Remove a arquitetura armv7, marcada como obsoleta pelo Supervisor.

## 0.1.0
- Protótipo inicial: coleta via WebSocket e Supervisor API, análise de problemas e melhorias, relatórios em Markdown, HTML e JSON, painel via Ingress.
