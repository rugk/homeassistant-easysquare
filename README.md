# Home Assistant Easysquare

This repository contains an early-stage Home Assistant custom integration for [Easysquare](https://www.easysquare.de/) based on [the `easysquare.client` library](https://github.com/rugk/easysquare-client/). Integration code is in `custom_components/easysquare/`.

## Development

Install the project and its test dependencies, then run the test suite:

```sh
python -m pip install ".[test]"
pytest -q
```

The integration is still a scaffold; some config-flow and platform code is placeholder behavior and is not ready for production use.

## Home Assistant development environment

The devcontainer installs Home Assistant and the development dependencies with `uv`. Run the local instance with:

```sh
script/develop.sh
```

The script links `custom_components/easysquare/` into the ignored `config/custom_components/` directory and starts Home Assistant on port 8123. Its minimal config omits `default_config`. Home Assistant 2026.8 and later manage HTTP server settings in the UI; on an existing config, set **Trust X-Forwarded-For** and add `::1` under **Trusted proxies** in **Settings → System → Network** for forwarded development ports.
