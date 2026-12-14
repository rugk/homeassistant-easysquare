#!/usr/bin/env bash
#
# Start Home Assistant with Easysquare loaded from this checkout.

set -o errexit
set -o nounset
set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname "$0")" >/dev/null 2>&1 && pwd -P)"
cd "$SCRIPT_DIR/.."

CONFIG_DIR="config"

mkdir -p "$CONFIG_DIR/custom_components"
ln -sfn ../../custom_components/easysquare "$CONFIG_DIR/custom_components/easysquare"

if [ ! -f "$CONFIG_DIR/configuration.yaml" ]; then
  cat >"$CONFIG_DIR/configuration.yaml" <<'YAML'
http:
  use_x_forwarded_for: true
  trusted_proxies:
    - ::1

logger:
  default: info
  logs:
    custom_components.easysquare: debug
YAML
fi

echo "Starting Home Assistant on http://localhost:8123"
exec uv run hass --config "$CONFIG_DIR" --debug
