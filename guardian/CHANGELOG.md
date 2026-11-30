# Changelog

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
