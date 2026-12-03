"""PT2VHF Support no Guardian: painel (Ingress), rotas, textos, traduções e âncoras de confiança.

As chaves são DESCARTÁVEIS (geradas em memória a cada execução, nunca gravadas), a "rede" é
simulada e nenhum pagamento é feito.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import html
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "guardian" / "rootfs" / "app" / "guardian"
sys.path.insert(0, str(PKG.parent))

from aiohttp import web  # noqa: E402
from aiohttp.test_utils import TestClient, TestServer, make_mocked_request  # noqa: E402

from guardian import __main__ as main  # noqa: E402
from guardian import i18n, support_ui  # noqa: E402
from guardian.report import render_html  # noqa: E402
from guardian.support import SupportService, client, crypto, schema, trust  # noqa: E402

WARNING = "Antes de confirmar o Pix, confira o nome e os dados do beneficiário apresentados pelo seu banco."
NOW = 1_800_000_000  # 2027-01-15T08:00:00Z
PRODUCTION_KEY_ID = "c166fd0e203c8a4c"
PRODUCTION_PUBLIC_KEY = "wq5Jb4iLSJ4G1O1eb8aH+rUFa2HTVQFMLYbb8PUE9GQ="
HEADER = {"X-Guardian-Support": "1"}
DOC = {"sections": [], "score": 80, "title": "Teste", "generated_at": "2027-01-15T08:00:00", "lang": "pt-BR"}


def signed_service(directory, calls=None, **pix):
    """Serviço com chave de teste descartável e configuração assinada servida por uma rede simulada."""
    private = Ed25519PrivateKey.generate()  # TEST-ONLY: não é chave de produção
    public = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    key_id = crypto.key_id(public)
    document = {"schema_version": 1, "config_version": 1, "issued_at": "2027-01-15T07:00:00Z",
                "expires_at": "2027-02-15T07:00:00Z", "enabled": True,
                "pix": dict({"enabled": True, "key": "teste-nao-usar@example.invalid",
                             "merchant_name": "TESTE NAO USAR", "merchant_city": "BRASILIA", "currency": "BRL",
                             "suggested_amounts": [10, 25, 50, 100]}, **pix),
                "buy_me_a_coffee": {"enabled": True, "url": "https://buymeacoffee.com/pt2vhf"},
                "github_sponsors": {"enabled": True, "url": "https://github.com/sponsors/alexpmr"}}
    raw = json.dumps(document).encode()
    files = {trust.CONFIG_URL: raw, trust.SIGNATURE_URL: crypto.build_signature_file(key_id, private.sign(raw))}

    def fetch(url, limit):
        if calls is not None:
            calls.append(url)
        return files[url]
    return SupportService(directory, fetch=fetch, now=lambda: NOW, spawn=lambda fn: fn(),
                          trusted={key_id: base64.b64encode(public).decode()}, revoked=frozenset())


def live_page(lang="pt-BR"):
    i18n.set_lang(lang)
    try:
        return render_html(dict(DOC, lang=lang), live=True)
    finally:
        i18n.set_lang("pt-BR")


def support_script(page):
    start = page.index("// PT2VHF Support: contribuições voluntárias")
    return page[start:page.index("</script>", start)]


class TrustAnchors(unittest.TestCase):
    def test_trusted_keys_are_exactly_the_production_public_key(self):
        self.assertEqual(trust.TRUSTED_KEYS, {PRODUCTION_KEY_ID: PRODUCTION_PUBLIC_KEY})
        self.assertEqual(trust.REVOKED_KEY_IDS, frozenset())
        raw = base64.b64decode(PRODUCTION_PUBLIC_KEY, validate=True)
        self.assertEqual(len(raw), 32)
        self.assertEqual(hashlib.sha256(raw).hexdigest()[:16], PRODUCTION_KEY_ID)   # key_id recalculado
        self.assertEqual(trust.CONFIG_URL, "https://www.pt2vhf.com/api/support.json")
        self.assertEqual(trust.SIGNATURE_URL, "https://www.pt2vhf.com/api/support.json.sig")
        self.assertEqual(trust.GITHUB_SPONSORS_URL, "https://github.com/sponsors/alexpmr")
        self.assertEqual(trust.BUYMEACOFFEE_URL, "https://buymeacoffee.com/pt2vhf")
        self.assertEqual(trust.SITE_URL, "https://www.pt2vhf.com")

    def test_no_private_key_in_the_repository(self):
        markers = ("PRIVATE KEY-----", "BEGIN OPENSSH PRIVATE", "private_bytes(")
        for path in ROOT.rglob("*"):
            if ".git" in path.parts or not path.is_file() or path.suffix in (".png", ".zip", ".pyc"):
                continue
            if path.resolve() == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for marker in markers:
                self.assertFalse(marker in text, "%s: %s" % (path.relative_to(ROOT), marker))

    def test_no_switch_to_disable_verification(self):
        sources = "\n".join(p.read_text(encoding="utf-8") for p in (PKG / "support").glob("*.py"))
        for forbidden in ("os.environ", "getenv", "DEBUG", "skip_verify", "verify=False", "CERT_NONE",
                          "_create_unverified_context", "check_hostname = False", "check_hostname=False"):
            self.assertNotIn(forbidden, sources)


class Packaging(unittest.TestCase):
    def test_dependencies_are_pinned(self):
        requirements = (ROOT / "guardian" / "requirements.txt").read_text(encoding="utf-8")
        self.assertRegex(requirements, r"(?m)^cryptography==\d+\.\d+\.\d+$")
        self.assertRegex(requirements, r"(?m)^segno==\d+\.\d+\.\d+$")

    def test_version_and_user_agent(self):
        import guardian
        config = (ROOT / "guardian" / "config.yaml").read_text(encoding="utf-8")
        version = re.search(r'(?m)^version: "([^"]+)"$', config).group(1)
        self.assertEqual(guardian.__version__, version)
        self.assertEqual(version, "0.7.0")
        self.assertEqual(client.USER_AGENT, "PT2VHF-Home-Assistant-Guardian/" + version)

    def test_published_example_and_schema_match_the_application(self):
        folder = ROOT / "docs" / "support"
        example = schema.validate_config(schema.parse_strict((folder / "support.example.json").read_bytes(),
                                                             trust.MAX_CONFIG_BYTES))
        self.assertTrue(all(not method["enabled"] for method in example["methods"].values()),
                        "o exemplo não habilita nenhum meio nem traz dado financeiro")
        described = json.loads((folder / "support.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(tuple(described["required"]), schema._ROOT)
        for name, keys in schema._METHODS.items():
            self.assertEqual(tuple(described["properties"][name]["required"]), keys)
        self.assertEqual(described["properties"]["pix"]["properties"]["suggested_amounts"]["maxItems"],
                         schema.pix.MAX_PRESETS)
        self.assertTrue((folder / "README.md").is_file())


class Wiring(unittest.TestCase):
    def test_no_feature_depends_on_contributions(self):
        # O pacote de apoio só é usado pelas rotas de apoio: nenhuma função do add-on consulta contribuições.
        users = sorted(p.name for p in PKG.glob("*.py")
                       if re.search(r"(?m)^\s*(?:from \.support\b|from guardian\.support\b|import guardian\.support\b)",
                                    p.read_text(encoding="utf-8")))
        self.assertEqual(users, ["__main__.py"])
        source = (PKG / "__main__.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("self.support_api()"), 2)                    # só as duas rotas
        self.assertNotIn("support_api()", source[source.index("async def scan"):source.index("async def index")])

    def test_routes(self):
        app = main.build_app(main.GuardianApp(dict(main.DEFAULTS)))
        routes = {(r.method, r.resource.canonical) for r in app.router.routes()}
        self.assertIn(("GET", "/support/status"), routes)
        self.assertIn(("POST", "/support/pix"), routes)
        self.assertFalse(any("open" in path for _, path in routes if path.startswith("/support")))

    def test_support_routes_only_through_ingress(self):
        state = main.GuardianApp(dict(main.DEFAULTS))
        app = main.build_app(state)
        self.assertIn(state.only_ingress, app.middlewares)
        for path in ("/support/status", "/support/pix"):
            request = make_mocked_request("GET", path, headers=HEADER,
                                          transport=mock.Mock(get_extra_info=lambda *_: ("192.168.1.50", 1234)))
            with self.assertRaises(web.HTTPForbidden):
                asyncio.run(state.only_ingress(request, mock.AsyncMock()))
        config = (ROOT / "guardian" / "config.yaml").read_text(encoding="utf-8")
        self.assertNotRegex(config, r"(?m)^ports:")                    # nenhuma porta aberta fora do Ingress

    def test_button_only_in_the_live_panel(self):
        page = live_page()
        nav = page[page.index("<nav>"):page.index("</nav>")]
        self.assertIn('id="supportButton"', nav)
        self.assertIn('<span class="supportLabel">Apoie o projeto</span>', nav)
        self.assertIn('id="supportDialog"', page)
        # Os relatórios gravados em arquivo não têm tela, rotas nem script de apoio.
        exported = render_html(DOC, live=False)
        for text in ("supportButton", "supportDialog", "support/status", "Apoie o projeto", "PT2VHF"):
            self.assertNotIn(text, exported)

    def test_dialog_texts(self):
        page = live_page()
        dialog = page[page.index('<div id="supportDialog"'):page.index("<!-- /supportDialog -->")]
        self.assertIn('role="dialog" aria-modal="true" aria-labelledby="supportTitle"', dialog)
        self.assertIn(">PT2VHF Support</span></h2>", dialog)
        self.assertIn("Todos os aplicativos PT2VHF são 100% gratuitos, sem publicidade, assinaturas obrigatórias "
                      "ou limitações de funcionalidades. Sua contribuição voluntária ajuda a manter a "
                      "infraestrutura, os equipamentos de teste e o desenvolvimento de novas funcionalidades.", dialog)
        self.assertIn('<p class="supportWarning"><b>' + WARNING + "</b></p>", dialog)
        self.assertIn("Obrigado pelo apoio! 73 de PT2VHF", dialog)
        self.assertIn('href="https://www.pt2vhf.com" target="_blank" rel="noopener noreferrer"', dialog)
        self.assertIn('id="supportClose">Fechar</button>', dialog)
        for forbidden in ("senha do banco", 'type="password"', "cartão de crédito:", "<iframe", "<form"):
            self.assertNotIn(forbidden, dialog)
        # Os links de pagamento nascem sem endereço: quem libera é a configuração validada.
        self.assertNotIn("buymeacoffee.com", dialog)
        self.assertNotIn("github.com", dialog)

    def test_english_panel(self):
        page = live_page("en")
        self.assertIn('<span class="supportLabel">Support the project</span>', page)
        self.assertTrue("Before confirming the Pix, check the recipient's name and details shown by your bank."
                        in html.unescape(page))
        self.assertNotIn("Apoie o projeto", page)
        self.assertNotIn(WARNING, page)

    def test_translations_cover_every_supported_language(self):
        self.assertEqual(i18n.SUPPORTED, ("pt-BR", "en"))
        for text in support_ui.PHRASES:
            self.assertNotEqual(i18n.tr(text, "en"), text, text)
            self.assertTrue(i18n.tr(text, "en").strip(), text)
        self.assertEqual(i18n.tr("Apoie o projeto", "en"), "Support the project")

    def test_script_safety(self):
        script = support_script(live_page())
        for forbidden in ("qrserver", "chart.googleapis", "analytics", "gtag(", "localStorage", "document.cookie",
                          "innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "document.write"):
            self.assertNotIn(forbidden, script)
        # A interface confere de novo cada link pela comparação exata com os endereços embutidos.
        fixed = json.loads(re.search(r"const SUPPORT_URLS=(\{[^}]*\});", script).group(1))
        self.assertEqual(fixed, {"github_sponsors": trust.GITHUB_SPONSORS_URL,
                                 "buy_me_a_coffee": trust.BUYMEACOFFEE_URL})
        self.assertIn("support/status", script)
        self.assertIn("'X-Guardian-Support':'1'", script)

    def test_never_opens_by_itself(self):
        script = support_script(live_page())
        self.assertEqual(len(re.findall(r"\bopenSupport\b", script)), 2)          # definição + clique do botão
        self.assertEqual(script.count("openSupport()"), 1)                         # só a definição
        self.assertNotRegex(script, r"set(?:Timeout|Interval)\(\s*openSupport")


class Http(unittest.TestCase):
    """Rotas reais do painel (aiohttp), com o serviço de apoio trocado por um de teste."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.calls = []

    def run_client(self, state, scenario):
        async def go():
            async with TestClient(TestServer(main.build_app(state))) as client_:
                return await scenario(client_)
        return asyncio.run(go())

    def state(self, service=None):
        opts = dict(main.DEFAULTS, output_dir=self.tmp.name, scan_on_start=False)
        return main.GuardianApp(opts, support=service)

    def test_status_and_pix(self):
        state = self.state(signed_service(Path(self.tmp.name) / "support", self.calls))
        self.assertEqual(self.calls, [])                                     # nada antes de abrir a tela

        async def scenario(c):
            r = await c.get("/support/status", headers=HEADER)
            self.assertEqual(r.status, 200)
            body = await r.json()
            self.assertTrue(body["available"])
            self.assertEqual(body["methods"]["github_sponsors"]["url"], "https://github.com/sponsors/alexpmr")
            self.assertEqual(body["methods"]["buy_me_a_coffee"]["url"], "https://buymeacoffee.com/pt2vhf")
            self.assertNotIn("teste-nao-usar@example.invalid", json.dumps(body))   # a chave Pix não vai à tela
            r = await c.post("/support/pix", json={"amount": "25,00"}, headers=HEADER)
            body = await r.json()
            self.assertEqual((r.status, body["amount"]), (200, "25.00"))
            self.assertIn("540525.00", body["payload"])
            self.assertEqual(body["merchant_name"], "TESTE NAO USAR")
            r = await c.post("/support/pix", json={"amount": None}, headers=HEADER)
            self.assertEqual((r.status, (await r.json())["amount"]), (200, None))
            for amount in ("0", "abc", "99999999", 25, "25.001", "0,99", "10000,01", ["10"]):
                r = await c.post("/support/pix", json={"amount": amount}, headers=HEADER)
                self.assertEqual(r.status, 400, amount)
                self.assertFalse((await r.json())["success"])
            r = await c.post("/support/pix", data=b"not json", headers=HEADER)
            self.assertEqual(r.status, 400)
        self.run_client(state, scenario)
        self.assertEqual(self.calls, [trust.CONFIG_URL, trust.SIGNATURE_URL])

    def test_requests_need_the_panel_header(self):
        state = self.state(signed_service(Path(self.tmp.name) / "support", self.calls))

        async def scenario(c):
            self.assertEqual((await c.get("/support/status")).status, 403)
            self.assertEqual((await c.post("/support/pix", json={"amount": "10"})).status, 403)
            self.assertEqual((await c.get("/support/status", headers={"X-Guardian-Support": "0"})).status, 403)
        self.run_client(state, scenario)
        self.assertEqual(self.calls, [])

    def test_nothing_is_fetched_until_the_screen_is_opened(self):
        with mock.patch("guardian.support.client.fetch") as fetch:
            state = self.state()

            async def scenario(c):
                await c.get("/status")
                await c.get("/")
            self.run_client(state, scenario)
            fetch.assert_not_called()
        self.assertIsNone(state._support)

    def test_support_failure_never_breaks_the_panel(self):
        broken = mock.Mock()
        broken.status.side_effect = RuntimeError("boom")
        broken.pix.side_effect = RuntimeError("boom")
        state = self.state(broken)

        async def scenario(c):
            r = await c.get("/support/status", headers=HEADER)
            body = await r.json()
            self.assertEqual(r.status, 200)
            self.assertFalse(body["available"])
            self.assertEqual(body["message"], "Contribuições temporariamente indisponíveis. "
                                              "As demais funcionalidades permanecem operacionais.")
            r = await c.post("/support/pix", json={"amount": "10"}, headers=HEADER)
            self.assertEqual(r.status, 400)
            self.assertNotIn("boom", await r.text())
            self.assertEqual((await c.get("/status")).status, 200)
        self.run_client(state, scenario)

    def test_import_failure_of_the_module_is_contained(self):
        state = self.state()
        with mock.patch.dict(sys.modules, {"guardian.support": None}):
            async def scenario(c):
                r = await c.get("/support/status", headers=HEADER)
                self.assertEqual(r.status, 200)
                self.assertFalse((await r.json())["available"])
            self.run_client(state, scenario)

    def test_english_errors(self):
        state = self.state(signed_service(Path(self.tmp.name) / "support"))
        state.opts["language"] = "en"

        async def scenario(c):
            r = await c.post("/support/pix", json={"amount": "abc"}, headers=HEADER)
            self.assertEqual((await r.json())["error"], "Invalid amount.")
        self.run_client(state, scenario)


if __name__ == "__main__":
    unittest.main()
