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

if curl --silent --fail http://127.0.0.1:8082/admin >/dev/null; then
  echo "FCC is already running. Open the forwarded port 8082 in the Ports tab."
  exit 0
fi

if ! command -v codex >/dev/null 2>&1; then
  echo "Codex CLI is missing. Run: npm install --global @openai/codex" >&2
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  export PATH="$HOME/.local/bin:$PATH"
fi

if [[ ! -x "$ROOT/.venv/bin/python" ]]; then
  echo "Python environment is missing. Run: bash .devcontainer/setup.sh" >&2
  exit 1
fi

echo "Starting Free Claude Code on private Codespaces port 8082..."
echo "Keep this terminal running while using the browser UI."
exec uv run --locked --no-dev --python 3.14.10 fcc-server
