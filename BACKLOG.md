# Backlog

## Em andamento

### Apoie o projeto (PT2VHF Support) — 0.7.0 · issue #7

Portar a tela de contribuição voluntária do PT2VHF Mesh Analyzer v0.7.0, com o mesmo contrato.
Detalhes em [`docs/support/README.md`](docs/support/README.md).

Critérios de aceite:

- [x] Nada é consultado até abrir a tela; consulta em segundo plano; falha nunca afeta o resto do add-on.
- [x] HTTPS com cadeia e nome conferidos, TLS 1.2+, 8 s, sem redirecionamento, sem cookies, tetos de 16 KiB e 1 KiB.
- [x] Assinatura Ed25519 antes de ler o JSON; chave embutida = exatamente a chave de produção; revogadas vazia.
- [x] JSON estrito, esquema fechado, validade, versão sem rollback/replay, gravação atômica.
- [x] Cache de até 24 h na falha de rede; bloqueio na falha de segurança; recuo de 60 s até 1 h; nova consulta após 1 h.
- [x] Endereços só por comparação exata; conferidos de novo ao abrir; abrem em aba do navegador.
- [x] Pix e QR gerados no add-on, idênticos à referência; R$ 1,00 a R$ 10.000,00 e valor livre; aviso sempre visível.
- [x] Botão ♥ no painel; pt-BR e en; dados como texto puro; rotas só pelo Ingress.
- [x] Testes portados, teste no Chromium com chave descartável.
- [ ] CI aprovado no PR e configuração publicada no site validada pela imagem montada.
- [ ] Mantenedor: ler o QR Code no aplicativo do banco e conferir o beneficiário.
- [ ] Mantenedor: abrir a tela no painel do HA (Ingress) depois de instalar a 0.7.0.

## Propostas

- Assinatura da distribuição do add-on (hoje o Supervisor constrói a partir do código do repositório, sem
  assinatura própria): reduziria o maior risco que sobra para o PT2VHF Support.
- `pip-audit` (ou Dependabot) no CI para as dependências fixas.
