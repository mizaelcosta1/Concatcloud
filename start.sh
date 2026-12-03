#!/usr/bin/env bash
set -euo pipefail
: "${MCP_API_KEY:?Configure MCP_API_KEY as a secret (at least 32 characters)}"
[[ ${#MCP_API_KEY} -ge 32 ]] || { echo 'MCP_API_KEY too short' >&2; exit 1; }
export PORT=${PORT:-8080} DATA_ROOT=${DATA_ROOT:-/data}
mkdir -p "$DATA_ROOT"/{home,media,exports,projects,runtime}
chown studio:studio "$DATA_ROOT" "$DATA_ROOT"/{home,media,exports,projects,runtime}
chmod 700 "$DATA_ROOT/runtime"
export HOME="$DATA_ROOT/home" XDG_RUNTIME_DIR="$DATA_ROOT/runtime" CONCAT_MCP_ROOTS="$DATA_ROOT/media:$DATA_ROOT/projects:$DATA_ROOT/exports" LIBGL_ALWAYS_SOFTWARE=1
export SUPERGATEWAY_API_KEY="$MCP_API_KEY"
# The public edge terminates HTTPS; neither inner service listens externally.
runuser -p -u studio -- python3 /app/media.py & media=$!
runuser -p -u studio -- supergateway --stdio 'xvfb-run -a /usr/bin/concat --mcp headless' --outputTransport streamableHttp --stateful --sessionTimeout 3600000 --host 127.0.0.1 --port 8001 & gateway=$!
runuser -p -u studio -- caddy run --config /app/Caddyfile --adapter caddyfile & proxy=$!
trap 'kill "$media" "$gateway" "$proxy" 2>/dev/null || true; wait || true' EXIT
wait -n "$media" "$gateway" "$proxy"
exit 1
