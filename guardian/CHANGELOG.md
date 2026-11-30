# Changelog

## 0.1.2
- Corrige "SUPERVISOR_TOKEN não encontrado": o run.sh agora usa with-contenv, e o coletor também lê o token do ambiente do s6.

## 0.1.1
- Remove o build.yaml (obsoleto no Supervisor): a imagem base agora fica no Dockerfile.
- Remove a arquitetura armv7, marcada como obsoleta pelo Supervisor.

## 0.1.0
- Protótipo inicial: coleta via WebSocket e Supervisor API, análise de problemas e melhorias, relatórios em Markdown, HTML e JSON, painel via Ingress.
