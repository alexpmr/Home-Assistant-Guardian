"""Exportação em ZIP dos arquivos de configuração do Home Assistant + relatórios do Guardian."""
from __future__ import annotations

import io
import os
import zipfile
from datetime import datetime
from pathlib import Path

CONFIG_EXT = {".yaml", ".yml", ".json", ".jinja", ".j2", ".txt", ".md", ".conf", ".js", ".css"}
SKIP_DIRS = {".git", "__pycache__", "deps", "tts", "backups", ".cloud", "www", "image", "custom_components",
             "node_modules", ".venv", "media", "share"}
SKIP_FILES = {"home-assistant_v2.db", "home-assistant_v2.db-shm", "home-assistant_v2.db-wal",
              "home-assistant.log", "home-assistant.log.1", "home-assistant.log.fault", "ip_bans.yaml"}
# .storage com credenciais de login: nunca exportados
STORAGE_NEVER = {"auth", "auth_provider.homeassistant", "onboarding", "cloud", "http.auth", "core.uuid",
                 "application_credentials", "hacs.critical"}
MAX_FILE = 20 * 1024 * 1024
REPORT_FILES = ("guardian-report.md", "guardian-report.html", "guardian-result.json")


def build_config_zip(config_dir: str, output_dir: str, include_secrets: bool = False,
                     include_storage: bool = False) -> tuple[bytes, list[str]]:
    """Retorna (bytes do zip, lista de avisos)."""
    root = Path(config_dir)
    notes: list[str] = []
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        if root.is_dir():
            for dirpath, dirnames, filenames in os.walk(root):
                rel_dir = Path(dirpath).relative_to(root)
                is_storage = rel_dir.parts[:1] == (".storage",)
                dirnames[:] = sorted(d for d in dirnames
                                     if d not in SKIP_DIRS and (not d.startswith(".") or (d == ".storage" and include_storage)))
                for fn in sorted(filenames):
                    path = Path(dirpath) / fn
                    rel = path.relative_to(root)
                    if fn in SKIP_FILES or fn.endswith((".db", ".log", ".pyc", ".tar")):
                        continue
                    if fn == "secrets.yaml" and not include_secrets:
                        notes.append("secrets.yaml não incluído (ative zip_include_secrets para incluir)")
                        continue
                    if is_storage:
                        if fn in STORAGE_NEVER or fn.startswith("auth"):
                            continue
                    elif path.suffix.lower() not in CONFIG_EXT:
                        continue
                    try:
                        if path.stat().st_size > MAX_FILE:
                            notes.append(f"{rel} ignorado (maior que 20 MB)")
                            continue
                        zf.write(path, f"config/{rel.as_posix()}")
                    except OSError as err:
                        notes.append(f"{rel}: {err}")
        else:
            notes.append(f"Pasta de configuração {config_dir} indisponível")
        for name in REPORT_FILES:
            p = Path(output_dir) / name
            if p.is_file():
                zf.write(p, f"guardian/{name}")
        readme = [
            "Exportação do Home Assistant Guardian",
            f"Gerada em {datetime.now():%d/%m/%Y %H:%M}",
            "",
            "config/   arquivos de configuração (YAML, blueprints, temas, packages...)",
            "guardian/ relatório de documentação e diagnóstico",
            "",
            "Não inclui: banco de dados, logs, custom_components, mídia, backups e credenciais de login.",
            ".storage incluído: " + ("sim (contém credenciais de integrações, guarde com cuidado)" if include_storage else "não"),
            "secrets.yaml incluído: " + ("sim (guarde com cuidado)" if include_secrets else "não"),
            *sorted(set(notes)),
        ]
        zf.writestr("LEIA-ME.txt", "\n".join(readme))
    return buf.getvalue(), notes
