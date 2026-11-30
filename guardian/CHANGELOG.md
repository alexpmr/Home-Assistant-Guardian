# Changelog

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
