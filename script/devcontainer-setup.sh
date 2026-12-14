#!/usr/bin/env bash
#
# Provision the devcontainer and install the project dependencies.

set -o errexit
set -o nounset
set -o pipefail

echo "CD..."
SCRIPT_DIR="$(cd -- "$(dirname "$0")" >/dev/null 2>&1 && pwd -P)"
cd "$SCRIPT_DIR/.."

if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

echo "Installing Home Assistant and development dependencies..."
uv sync --locked --extra test --group dev

echo
echo "Ready. Run 'script/develop.sh' to start Home Assistant with Easysquare loaded."
