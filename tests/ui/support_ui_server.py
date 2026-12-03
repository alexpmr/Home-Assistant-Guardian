"""Painel real do Guardian para o teste de interface do PT2VHF Support (tests/ui/test_ui_support.cjs).

Sobe o aiohttp do add-on (as mesmas rotas e o mesmo HTML do Ingress) com o serviço de apoio real,
mas com uma chave Ed25519 DESCARTÁVEL (gerada em memória, nunca gravada, não produtiva) e uma
"rede" simulada que entrega a configuração assinada por ela. Nenhum acesso ao site PT2VHF,
nenhuma chave real e nenhum pagamento.

    python tests/ui/support_ui_server.py --port 8871 --mode ok --lang pt-BR

Modos: ok (configuração válida), offline (falha de rede) e tampered (assinatura não confere).
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from aiohttp import web
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "guardian" / "rootfs" / "app"))

from guardian import __main__ as main  # noqa: E402
from guardian.support import SupportService, TransportError, crypto, trust  # noqa: E402

ISO = lambda ts: datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731


def build_service(directory: Path, mode: str, calls: list) -> SupportService:
    private = Ed25519PrivateKey.generate()  # TEST-ONLY: chave descartável, não produtiva
    public = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    key_id = crypto.key_id(public)
    now = int(time.time())
    document = {"schema_version": 1, "config_version": 1, "issued_at": ISO(now - 3600),
                "expires_at": ISO(now + 30 * 86400), "enabled": True,
                "pix": {"enabled": True, "key": "teste-nao-usar@example.invalid", "merchant_name": "TESTE NAO USAR",
                        "merchant_city": "BRASILIA", "currency": "BRL", "suggested_amounts": [10, 25, 50, 100]},
                "buy_me_a_coffee": {"enabled": True, "url": "https://buymeacoffee.com/pt2vhf"},
                "github_sponsors": {"enabled": True, "url": "https://github.com/sponsors/alexpmr"}}
    raw = json.dumps(document, indent=1).encode()
    signed = raw if mode != "tampered" else raw.replace(b"TESTE NAO USAR", b"OUTRA PESSOA  ")
    files = {trust.CONFIG_URL: raw, trust.SIGNATURE_URL: crypto.build_signature_file(key_id, private.sign(signed))}

    def fetch(url, max_bytes):
        calls.append(url)
        time.sleep(0.3)  # a busca real roda em segundo plano: a tela passa por "verificando"
        if mode == "offline":
            raise TransportError("network")
        return files[url]
    return SupportService(directory, fetch=fetch, trusted={key_id: base64.b64encode(public).decode()},
                          revoked=frozenset())


async def run(port: int, mode: str, lang: str) -> None:
    calls: list = []
    folder = Path(tempfile.mkdtemp(prefix="guardian-ui-"))
    opts = dict(main.DEFAULTS, output_dir=str(folder / "out"), scan_on_start=False, language=lang)
    state = main.GuardianApp(opts, support=build_service(folder / "support", mode, calls))
    state.doc = {"sections": [("resumo", "Resumo executivo" if lang == "pt-BR" else "Executive summary", [])],
                 "score": 80, "title": "Teste de interface", "generated_at": datetime.now().isoformat(), "lang": lang}
    app = main.build_app(state)

    async def test_calls(_request):  # só neste servidor de teste: quantas vezes a "rede" foi usada
        return web.json_response(calls)
    app.router.add_get("/__test__/calls", test_calls)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    print("ready", flush=True)
    await asyncio.Event().wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--mode", choices=("ok", "offline", "tampered"), default="ok")
    parser.add_argument("--lang", choices=("pt-BR", "en"), default="pt-BR")
    args = parser.parse_args()
    asyncio.run(run(args.port, args.mode, args.lang))
