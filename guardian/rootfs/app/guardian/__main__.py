"""Ponto de entrada do add-on: varredura agendada + painel via Ingress."""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from aiohttp import web

from .analyzer import Analyzer, Options
from . import i18n
from .i18n import tr
from .report import THEME_JS, build_document, render_html, render_markdown

_LOGGER = logging.getLogger("guardian")
INGRESS_PROXY_IP = "172.30.32.2"
HISTORY_KEEP = 10
SUPPORT_DIR = Path("/data/support")       # cache e estado do PT2VHF Support (pasta persistente do add-on)
SUPPORT_HEADER = "X-Guardian-Support"     # exigido nas rotas de apoio: só o script do painel envia

DEFAULTS: dict[str, Any] = {
    "scan_on_start": True, "scan_interval_hours": 24, "output_dir": "/share/guardian",
    "unused_automation_days": 90, "battery_threshold": 20, "backup_max_age_days": 7,
    "include_entity_list": True, "include_automation_details": True, "log_lines": 2000,
    "zip_include_secrets": False, "zip_include_storage": False, "language": "auto",
}


def load_options(path: str | None) -> dict[str, Any]:
    opts = dict(DEFAULTS)
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            opts.update(json.load(fh))
    return opts


def write_reports(snapshot: dict[str, Any], opts: dict[str, Any]) -> dict[str, Any]:
    lang = i18n.resolve(opts.get("language"), (snapshot.get("config") or {}).get("language"))
    i18n.set_lang(lang)
    from .checks2 import compare
    result = Analyzer(snapshot, Options.from_dict(opts)).run()
    out = Path(opts["output_dir"])
    previous = None
    try:
        previous = json.loads((out / "guardian-result.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    result["changes"] = compare(previous, result)
    result = i18n.translate_result(result, lang)
    doc = i18n.translate_doc(build_document(result, opts), lang)
    out.mkdir(parents=True, exist_ok=True)
    md = render_markdown(doc)
    (out / "guardian-report.md").write_text(md, encoding="utf-8")
    (out / "guardian-report.html").write_text(render_html(doc), encoding="utf-8")
    (out / "guardian-snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (out / "guardian-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    hist = out / "history"
    hist.mkdir(exist_ok=True)
    (hist / f"guardian-{datetime.now():%Y%m%d-%H%M}.md").write_text(md, encoding="utf-8")
    for old in sorted(hist.glob("guardian-*.md"))[:-HISTORY_KEEP]:
        old.unlink()
    _LOGGER.info("Relatório gravado em %s (nota %s/100, %s achados)", out, result["score"], len(result["findings"]))
    return {"result": result, "doc": doc}


class GuardianApp:
    def __init__(self, opts: dict[str, Any], support: Any = None) -> None:
        self.opts = opts
        self._support = support   # PT2VHF Support: criado só quando alguém abre a tela de apoio
        self.doc: dict[str, Any] | None = None
        self.actions: dict[str, dict[str, Any]] = {}
        self.last_error: str | None = None
        self.scanning = False
        self._lock = asyncio.Lock()

    async def scan(self) -> None:
        from .collector import Collector  # import tardio: modo --fixture não precisa de token

        async with self._lock:
            self.scanning = True
            try:
                _LOGGER.info("Iniciando varredura…")
                snapshot = await Collector(config_dir=os.environ.get("GUARDIAN_CONFIG_DIR", "/homeassistant"),
                                     log_lines=self.opts["log_lines"]).collect()
                out = await asyncio.to_thread(write_reports, snapshot, self.opts)
                self.doc = out["doc"]
                self.actions = {a["id"]: a for f in out["result"]["findings"] for a in f.get("actions") or []}
                self.last_error = None
            except Exception as err:  # noqa: BLE001
                self.last_error = str(err)
                _LOGGER.exception("Falha na varredura")
            finally:
                self.scanning = False

    async def scheduler(self) -> None:
        if self.opts["scan_on_start"]:
            await self.scan()
        hours = self.opts["scan_interval_hours"]
        while hours > 0:
            await asyncio.sleep(hours * 3600)
            await self.scan()

    # --- Web (Ingress) ---------------------------------------------------
    @web.middleware
    async def only_ingress(self, request: web.Request, handler):
        if request.remote not in (INGRESS_PROXY_IP, "127.0.0.1", "::1"):
            raise web.HTTPForbidden(text="Acesso permitido somente pelo Ingress do Home Assistant.")
        return await handler(request)

    def lang(self, request: web.Request | None = None) -> str:
        if self.doc and self.doc.get("lang"):
            return self.doc["lang"]
        return i18n.resolve(self.opts.get("language"), None,
                            request.headers.get("Accept-Language") if request is not None else None)

    async def index(self, request: web.Request) -> web.Response:
        i18n.set_lang(self.lang(request))
        actions = (f'<div class="actions"><button data-rescan>🔄 {tr("Processar novamente")}</button>'
                   f'<a href="download/md">{tr("Baixar Markdown")}</a><a href="download/html">{tr("Baixar HTML")}</a>'
                   f'<a href="download/json">{tr("Baixar dados (JSON)")}</a>'
                   f'<a href="download/zip">{tr("Baixar ZIP da configuração")}</a></div>')
        if self.scanning and self.doc is None:
            return web.Response(content_type="text/html", text=_simple_page(
                tr("Varredura em andamento… esta página atualiza sozinha."), refresh=True))
        if self.doc is None:
            msg = tr("Nenhum relatório ainda. {}".format(("Erro: " + self.last_error) if self.last_error else ""))
            return web.Response(content_type="text/html", text=_simple_page(msg, button=True))
        return web.Response(content_type="text/html", text=render_html(self.doc, actions, live=True))

    async def trigger_scan(self, request: web.Request) -> web.Response:
        if not self.scanning:
            self.scanning = True  # já aparece em /status antes de a tarefa começar
            self._task = asyncio.create_task(self.scan())
        i18n.set_lang(self.lang(request))
        return web.Response(content_type="text/html", text=_simple_page(
            tr("Varredura iniciada. Esta página volta ao relatório quando terminar."), refresh=True))

    async def download(self, request: web.Request) -> web.StreamResponse:
        files = {"md": "guardian-report.md", "html": "guardian-report.html", "json": "guardian-snapshot.json"}
        name = files.get(request.match_info["fmt"])
        path = Path(self.opts["output_dir"]) / (name or "")
        if not name or not path.is_file():
            raise web.HTTPNotFound()
        return web.FileResponse(path, headers={"Content-Disposition": f'attachment; filename="{name}"'})

    async def run_action(self, request: web.Request) -> web.Response:
        from .actions import execute
        from .collector import DEFAULT_SUPERVISOR_URL, find_token

        i18n.set_lang(self.lang(request))
        action = self.actions.get(request.match_info["id"])
        if action is None:
            return web.json_response({"ok": False, "message": tr("Ação desconhecida ou desatualizada. Clique em Processar novamente.")}, status=404)
        try:
            body = await request.json()
        except Exception:  # noqa: BLE001
            body = {}
        if action["destructive"] and body.get("confirm") is not True:
            return web.json_response({"ok": False, "message": tr("Ação destrutiva exige confirmação.")}, status=400)
        _LOGGER.info("Executando ação: %s", action["label"])
        try:
            res = await execute(action, find_token(), os.environ.get("GUARDIAN_SUPERVISOR_URL", DEFAULT_SUPERVISOR_URL))
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Ação falhou: %s", action["label"])
            return web.json_response({"ok": False, "message": str(err)}, status=500)
        _LOGGER.info("Ação %s: %s", action["label"], res["message"])
        return web.json_response({"ok": res["ok"], "message": f"{action['label']}: {tr(res['message'])}"},
                                 status=200 if res["ok"] else 502)

    async def download_zip(self, request: web.Request) -> web.Response:
        from .export import build_config_zip
        data, _ = await asyncio.to_thread(
            build_config_zip, os.environ.get("GUARDIAN_CONFIG_DIR", "/homeassistant"), self.opts["output_dir"],
            self.opts["zip_include_secrets"], self.opts["zip_include_storage"])
        name = f"guardian-config-{datetime.now():%Y%m%d-%H%M}.zip"
        return web.Response(body=data, content_type="application/zip",
                            headers={"Content-Disposition": f'attachment; filename="{name}"'})

    async def status(self, request: web.Request) -> web.Response:
        return web.json_response({"scanning": self.scanning, "has_report": self.doc is not None,
                                  "score": self.doc and self.doc["score"], "error": self.last_error})

    # --- Apoie o projeto (PT2VHF Support) --------------------------------
    # Nenhuma função do Guardian consulta estas rotas; uma falha aqui nunca afeta a varredura nem o painel.
    def support_api(self):
        if self._support is None:
            from .support import SupportService  # import tardio: nada é carregado antes de abrir a tela
            self._support = SupportService(SUPPORT_DIR)
        return self._support

    @staticmethod
    def _support_request_ok(request: web.Request) -> bool:
        # Cabeçalho próprio: um site de terceiros não consegue enviá-lo sem pré-verificação CORS.
        return request.headers.get(SUPPORT_HEADER) == "1"

    async def support_status(self, request: web.Request) -> web.Response:
        if not self._support_request_ok(request):
            raise web.HTTPForbidden()
        try:
            return web.json_response(await asyncio.to_thread(lambda: self.support_api().status()))
        except Exception as err:  # noqa: BLE001  falha segura: o painel segue normal
            _LOGGER.warning("PT2VHF Support indisponível (%s)", type(err).__name__)
            from .support_ui import MESSAGE_UNAVAILABLE
            return web.json_response({
                "success": True, "available": False, "state": "unavailable", "reason": "internal",
                "methods": {name: {"enabled": False} for name in ("pix", "buy_me_a_coffee", "github_sponsors")},
                "site": "https://www.pt2vhf.com", "message": MESSAGE_UNAVAILABLE})

    async def support_pix(self, request: web.Request) -> web.Response:
        # O valor escolhido fica no add-on: não vai ao site PT2VHF nem para o log.
        if not self._support_request_ok(request):
            raise web.HTTPForbidden()
        from .support_ui import MESSAGE_UNAVAILABLE
        i18n.set_lang(self.lang(request))
        try:
            payload = await request.json()
            if not isinstance(payload, dict):
                raise ValueError
        except ValueError:
            return web.json_response({"success": False, "error": tr("Valor inválido.")}, status=400)
        try:
            out = await asyncio.to_thread(lambda: self.support_api().pix(payload.get("amount")))
        except ValueError as err:
            known = str(err) if str(err) in ("Valor inválido.", "Valor fora da faixa permitida.",
                                              MESSAGE_UNAVAILABLE) else "Valor inválido."
            return web.json_response({"success": False, "error": tr(known)}, status=400)
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("PT2VHF Support: Pix não gerado (%s)", type(err).__name__)
            return web.json_response({"success": False, "error": tr(MESSAGE_UNAVAILABLE)}, status=400)
        return web.json_response(out)


def _simple_page(message: str, refresh: bool = False, button: bool = False) -> str:
    script = ("<script>setInterval(async()=>{const r=await fetch('status');const s=await r.json();"
              "if(!s.scanning)location.href='./'},3000)</script>") if refresh else ""
    btn = f'<form method="post" action="scan"><button type="submit">{tr("Processar agora")}</button></form>' if button else ""
    return (f'<!doctype html><html lang="{i18n.CURRENT}"><head><meta charset="utf-8"><title>Guardian</title>'
            f'<style>body{{font:16px system-ui;display:grid;place-items:center;min-height:90vh;background:var(--bg,#f6f7f9);color:var(--fg,#1c2330)}}'
            f'@media (prefers-color-scheme:dark){{body{{background:#11151b;color:#e6e9ee}}}}button{{font:inherit;padding:8px 16px}}</style>'
            f'<style>:root[data-theme=dark] body{{background:#11151b;color:#e6e9ee}}</style><script>{THEME_JS}</script>'
            f'</head><body><div><h1>🛡️ Guardian</h1><p>{message}</p>{btn}</div>{script}</body></html>')


def build_app(app_state: GuardianApp) -> web.Application:
    app = web.Application(middlewares=[app_state.only_ingress])
    app.add_routes([web.get("/", app_state.index), web.post("/scan", app_state.trigger_scan),
                    web.get("/status", app_state.status), web.get("/download/zip", app_state.download_zip),
                    web.get("/download/{fmt}", app_state.download), web.post("/action/{id}", app_state.run_action),
                    web.get("/support/status", app_state.support_status),
                    web.post("/support/pix", app_state.support_pix)])
    return app


async def serve(opts: dict[str, Any], port: int) -> None:
    app_state = GuardianApp(opts)
    app = build_app(app_state)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", port).start()
    _LOGGER.info("Painel disponível via Ingress (porta %s)", port)
    await app_state.scheduler()
    await asyncio.Event().wait()


def main() -> None:
    parser = argparse.ArgumentParser(description="Home Assistant Guardian")
    parser.add_argument("--options", default="/data/options.json")
    parser.add_argument("--fixture", help="Gera o relatório a partir de um snapshot JSON (sem conectar ao HA)")
    parser.add_argument("--output", help="Sobrescreve output_dir")
    parser.add_argument("--port", type=int, default=8099)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")

    opts = load_options(args.options)
    if args.output:
        opts["output_dir"] = args.output
    if args.fixture:
        with open(args.fixture, encoding="utf-8") as fh:
            snapshot = json.load(fh)
        if snapshot.get("_config_dir"):  # permite testar a leitura de YAML com uma pasta de exemplo
            from .yaml_config import read_config
            snapshot.setdefault("files", {})["yaml"] = read_config(
                os.path.join(os.path.dirname(os.path.abspath(args.fixture)), snapshot["_config_dir"]))
        write_reports(snapshot, opts)
        return
    asyncio.run(serve(opts, args.port))


if __name__ == "__main__":
    main()
