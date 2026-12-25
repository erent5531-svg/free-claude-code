#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ "${CODESPACES:-}" != "true" ]]; then
  echo "This startup helper is intended for GitHub Codespaces." >&2
  exit 1
fi

export FCC_ALLOW_CODESPACES_ADMIN=true
export GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
export FCC_OPEN_BROWSER=false
export HOST=0.0.0.0
export PORT=8082
export PATH="$HOME/.local/bin:$PATH"

if curl --silent --fail http://127.0.0.1:8082/admin >/dev/null; then
  exit 0
fi

if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  echo "FCC environment is not installed; run .devcontainer/setup.sh" >&2
  exit 1
fi

nohup uv run --locked --no-dev --python 3.14.10 fcc-server \
  > /tmp/fcc-server.log 2>&1 < /dev/null &

for attempt in $(seq 1 30); do
  if curl --silent --fail http://127.0.0.1:8082/admin >/dev/null; then
    echo "Free Claude Code is ready on private port 8082."
    exit 0
  fi
  sleep 2
done

echo "FCC did not become ready. Recent server log:"
tail -n 80 /tmp/fcc-server.log || true
exit 1
