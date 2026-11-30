#!/usr/bin/env sh
set -e
echo "[Guardian] Iniciando..."
cd /app
exec python3 -u -m guardian --options /data/options.json
