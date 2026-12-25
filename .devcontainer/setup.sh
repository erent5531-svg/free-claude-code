#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v npm >/dev/null 2>&1; then
  echo "Node.js/npm is missing. Rebuild the Codespace with the configured Node feature." >&2
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$PATH"

uv python install 3.14.10
uv sync --locked --no-dev --python 3.14.10
npm install --global @openai/codex

echo
echo "FCC setup is complete."
echo "Start the server with: bash .devcontainer/start.sh"
echo "No API provider has been connected and no paid service was enabled."
