# Copilot instructions

## Project shape

This repository is a Home Assistant custom integration for Easysquare. Integration code is in `custom_components/easysquare/`; `manifest.json` declares the `easysquare-client` runtime dependency, config-flow support, cloud polling, and the light platform.

This is an early scaffold, not a finished integration. `PlaceholderHub`, the sample config-entry title, and the `MyApi` type in `__init__.py` are placeholders; the light platform is currently declared but not implemented. Do not treat scaffold behavior or TODO comments as intended product behavior. Before integrating with Easysquare, inspect the installed `easysquare-client` API and use its actual interfaces rather than inventing methods or duplicating client functionality.

The config flow in `config_flow.py` collects credentials and validates them before creating an entry. Preserve Home Assistant's async config-entry lifecycle and map connection and authentication failures to `CannotConnect` and `InvalidAuth`. `__init__.py` owns entry setup, platform forwarding, and unloading; keep the platforms it forwards consistent with implemented platform modules. Share entry-scoped client/runtime state with platforms instead of opening independent client connections in each platform.

## Tests and tooling

Use pytest and Home Assistant's custom-component fixtures. Install the project and its test dependencies with a regular (non-editable) installation; Home Assistant discovers integration code from `custom_components/`:

```sh
python -m pip install ".[test]"
```

Run the complete suite or the focused config-flow suite with:

```sh
pytest -q
pytest -q tests/easysquare/test_config_flow.py
```

Select one config-flow test by node ID, for example:

```sh
pytest -q tests/easysquare/test_config_flow.py::test_form
```

GitHub Actions runs pytest and Flake8 in `.github/workflows/python-app.yml`; Pylint is configured separately in `.github/workflows/pylint.yml`. Keep those checks and the VS Code test-discovery settings aligned with the project's pytest setup.

The devcontainer provisions Home Assistant and development tools with `uv`. Use `script/develop.sh` to run a local Home Assistant instance with the integration linked from `custom_components/easysquare/`.

## Integration conventions

- Use `DOMAIN` from `const.py` and Home Assistant's `CONF_HOST`, `CONF_USERNAME`, and `CONF_PASSWORD` constants for config-entry keys.
- Keep `strings.json` and `translations/en.json` aligned when changing config-flow fields or errors.
- Test custom integration code through `custom_components.easysquare`, and request `enable_custom_integrations` for tests that load the integration through Home Assistant's flow manager. Do not import this custom integration from `homeassistant.components`.
- Mock the external client/authentication boundary so tests do not make network calls; cover success and recovery from `cannot_connect` and `invalid_auth`.
- Keep platform declarations, setup, and unloading consistent with modules that actually exist. Do not add a platform solely because it appears in the current scaffold.
- Add focused tests for new behavior and run the narrowest relevant pytest selection, then broader checks when needed.
