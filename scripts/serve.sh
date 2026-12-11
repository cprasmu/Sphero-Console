#!/usr/bin/env bash
# Serves the app on http://localhost:8137 (this computer only) so Chrome allows Bluetooth,
# and so Claude in Chrome can control it. Ctrl+C to stop.   Usage: scripts/serve.sh [port]
cd "$(dirname "$0")/.."
PORT="${1:-8137}"
echo "Sphero Console: http://localhost:$PORT/"
exec python3 -m http.server "$PORT" --bind 127.0.0.1
