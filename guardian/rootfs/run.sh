#!/usr/bin/with-contenv sh
# with-contenv carrega as variáveis do container (incluindo SUPERVISOR_TOKEN),
# que o s6-overlay da imagem base não repassa diretamente ao CMD.
set -e
echo "[Guardian] Iniciando..."
cd /app
exec python3 -u -m guardian --options /data/options.json
