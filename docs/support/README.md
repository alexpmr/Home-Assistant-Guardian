# Apoie o projeto (PT2VHF Support) no Guardian

Tela de contribuição voluntária por Pix, Buy Me a Coffee e GitHub Sponsors, portada do
**PT2VHF Mesh Analyzer v0.7.0** com o mesmo contrato. O Guardian continua 100% gratuito, sem
publicidade, sem assinatura obrigatória e sem nenhuma diferença de funções entre quem contribui e
quem não contribui.

A documentação completa do módulo fica no Mesh Analyzer, tag `v0.7.0`, pasta `docs/support/`:
`ARCHITECTURE.md`, `SECURITY.md`, `THREAT_MODEL.md`, `TEST_PLAN.md`, `KEY_MANAGEMENT.md`,
`INCIDENT_RESPONSE.md` e `DEPLOYMENT.md`. Ela vale aqui. Este arquivo descreve só o que é diferente
no Guardian. [`support.schema.json`](support.schema.json) e [`support.example.json`](support.example.json)
são cópias do formato (um teste confere que batem com o código).

## O que é igual à referência

O pacote `guardian/rootfs/app/guardian/support/` é a cópia de `mesh_analyzer/support/`, com as
mesmas regras, limites e mensagens:

- configuração assinada única, a mesma de todos os programas: `https://www.pt2vhf.com/api/support.json`
  e `support.json.sig`;
- chave pública de produção `c166fd0e203c8a4c` (`wq5Jb4iLSJ4G1O1eb8aH+rUFa2HTVQFMLYbb8PUE9GQ=`), com o
  `key_id` recalculado pelos testes; lista de revogadas vazia;
- assinatura Ed25519 sobre os bytes recebidos antes de ler o JSON; JSON estrito; esquema fechado;
  validade; proteção contra rollback e replay; cache de até 24 h revalidado a cada carga; bloqueio
  depois de falha de segurança; recuo de 60 s dobrando até 1 h; nova consulta só depois de 1 h;
- endereços por comparação exata (`https://github.com/sponsors/alexpmr`, `https://buymeacoffee.com/pt2vhf`,
  `https://www.pt2vhf.com`);
- BR Code idêntico, caractere por caractere, ao da referência (vetores em `tests/test_support_pix.py`).

## O que muda no Guardian

| Ponto | Mesh Analyzer | Guardian | Por quê |
|---|---|---|---|
| Interface | `ui.html`, botão na barra superior, cartões em Ajuda e Sobre | `support_ui.py`: botão **♥ Apoie o projeto** na barra lateral do painel, junto de "Processar novamente" e "Exportar PDF" | O Guardian não tem telas de Ajuda nem Sobre. Os relatórios gravados em arquivo (`/share/guardian`, downloads) **não** têm botão, tela nem script de apoio. |
| Rotas | `/api/support/status`, `/api/support/pix`, `/api/support/open` | `support/status` e `support/pix`, relativas ao painel do Ingress | Não há rota `open`: o add-on roda num container, sem navegador. O link abre em **nova aba do navegador do usuário** (`target="_blank" rel="noopener noreferrer"`), nunca dentro do painel. |
| Proteção das rotas | Endereço local e cabeçalho CSRF | Middleware `only_ingress` (só o proxy do Ingress do HA chega ao add-on) e cabeçalho `X-Guardian-Support: 1` | O cabeçalho próprio obriga uma pré-verificação CORS, que o painel não autoriza: outro site não consegue disparar as rotas pelo navegador do usuário. |
| Conferência do endereço ao abrir | Backend confere de novo; a interface confere o servidor | O backend confere na validação; a interface compara **o endereço inteiro** com os dois endereços embutidos na hora de exibir e de novo no clique | Sem rota `open`, a conferência no clique fica na interface, por comparação exata. |
| TLS | Contexto único do app (`net.ssl_context`) | `ssl.create_default_context()` com as autoridades certificadoras da imagem do add-on, TLS 1.2 no mínimo, cadeia e nome conferidos | O Guardian não tinha cliente HTTPS: o `aiohttp` dele só fala HTTP com o Supervisor, dentro da rede interna. Usar `urllib` mantém o cliente e os testes da referência sem mudança. |
| QR Code | Codificador do ReportLab (já era dependência) | `segno` (nível M fixo, sem micro QR) | O Guardian não tinha gerador de QR. O texto do BR Code é o mesmo; o desenho da matriz pode escolher outra máscara, o que não muda o conteúdo lido. Um teste lê o QR de volta com outro decodificador (zxing-cpp) e compara com o Copia e Cola. |
| Pasta do cache | Perfil do app | `/data/support` (pasta persistente do add-on, apagada só ao desinstalar) | |
| Log | `pt2vhf.mesh` | `guardian.support`, só códigos de motivo e versão | |
| Idiomas | pt, en, es | pt-BR e en (os do Guardian) | |
| User-Agent | `PT2VHF-Mesh-Analyzer/<versão>` | `PT2VHF-Home-Assistant-Guardian/<versão>` | |
| Salvar PNG | Ponte nativa (pywebview) ou download | Download do navegador | |

## "Só acesso local" no Guardian

O Guardian não tem página remota nem modo visitante: o único caminho até ele é o **Ingress do Home
Assistant**. O add-on não abre porta na rede (não há `ports:` no `config.yaml`), e o middleware
`only_ingress` recusa qualquer conexão que não venha do proxy do Ingress (`172.30.32.2`) ou do
próprio container. O Ingress só atende usuários autenticados no HA, e o painel do Guardian só aparece
para administradores (o `config.yaml` não define `panel_admin: false`). As rotas de apoio passam pelas
mesmas proteções.

Quem abre o HA de fora de casa (Nabu Casa, VPN) continua sendo o mesmo usuário administrador logado,
pelo mesmo Ingress. O Guardian não tem como distinguir "dentro de casa" de "fora de casa" e não tenta:
não há visitante nem página pública a esconder.

## Dependências novas

| Pacote | Versão | Origem e licença | Por quê |
|---|---|---|---|
| `cryptography` | 51.0.0 (fixa) | Python Cryptographic Authority (pyca), Apache-2.0 ou BSD-3-Clause, mantida ativamente | Verificação Ed25519 (`Ed25519PublicKey.verify`), a mesma biblioteca da referência. Suporte a Ed25519 existe desde a 2.6; a 51.0.0 traz o OpenSSL embutido no pacote e tem pacote pronto (`musllinux_1_2`) para amd64 e aarch64, as duas arquiteturas do add-on. Não há criptografia própria no código. |
| `segno` | 1.6.6 (fixa) | Lars Heuer, BSD-3-Clause, Python puro, sem dependências | Gera a matriz do QR Code no próprio add-on. Nenhum serviço externo de QR. |

Só nos testes: `zxing-cpp` e `Pillow` (leitura independente do QR) e `playwright` (teste no Chromium).

## Testes

| Arquivo | O que exercita | Tipo |
|---|---|---|
| `tests/test_support_core.py` | Porte de `tests/test_support_core.py` da referência: assinatura (ausente, trocada, de outra chave, revogada, um byte alterado, algoritmo diferente), JSON estrito, campo desconhecido, validade, rollback e replay, cache revalidado e descartado, redirecionamento, endereços proibidos, logs, recuo | Unitário, rede simulada, chaves descartáveis |
| `tests/test_support_pix.py` | Porte de `tests/test_support_pix.py` + vetores gerados pela referência + leitura do QR de volta | Unitário |
| `tests/test_support_app.py` | Âncora de confiança exata, nenhuma chave privada no repositório, dependências fixas, versão e User-Agent, rotas e cabeçalho, Ingress, tela só no painel ao vivo, textos, traduções, nenhuma função depende do apoio, falhas contidas | Unitário e integração (aiohttp real) |
| `tests/ui/test_ui_support.cjs` | Painel real no Chromium com configuração assinada por chave descartável: botão, nada consultado antes de abrir, Pix com os vetores da referência, QR lido do canvas, copiar, PNG, valores recusados, links exatos e adulterados, Esc e foco, celular e tema escuro, falha de rede, assinatura adulterada, inglês | Interface em navegador real |
| CI (`build`) | Imagem montada consulta o site real com a chave de produção e mostra os meios publicados | Ponta a ponta (não bloqueia o CI) |

```bash
pip install -r guardian/requirements.txt pytest zxing-cpp pillow
python -m pytest tests -v
npm install --no-save playwright && npx playwright install chromium
PYTHON=python3 node tests/ui/test_ui_support.cjs
```

## Riscos que continuam existindo

Iguais aos da referência (`THREAT_MODEL.md`). Os principais:

- Um add-on recém-instalado (ou com `/data` apagado) não tem histórico de versão e aceita qualquer
  configuração assinada e ainda válida, mesmo antiga.
- Relógio errado no Home Assistant muda o resultado da conferência de validade.
- Revogação de chave só chega com uma versão nova do add-on.
- O add-on é distribuído pelo repositório do GitHub e construído pelo Supervisor a partir do código-fonte,
  sem assinatura própria. Quem controlar o repositório (ou uma dependência baixada no build) pode
  distribuir um add-on adulterado, o que anula os controles deste módulo.
- A configuração publicada vence em **02/03/2027**. Sem renovação pelo mantenedor, a tela passa a mostrar
  "Contribuições temporariamente indisponíveis".
- A conferência do beneficiário no aplicativo do banco é a última barreira contra uma chave trocada e
  depende do usuário.
- No aplicativo Companion do HA (celular), abrir link em nova aba, copiar e baixar o PNG dependem do
  navegador embutido do aplicativo; isso não foi testado.
