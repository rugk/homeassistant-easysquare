# Copilot instructions

## Project shape

This repository is a Home Assistant custom integration for Easysquare. Integration code is in `custom_components/easysquare/`; `manifest.json` declares the `easysquare-client` runtime dependency, config-flow support, cloud polling.

The integration exposes the latest monthly room-heating (`heating`) and hot-water (`hot_water`) consumption as two kWh sensors. It polls daily and includes the source month and portal timestamp as sensor attributes. These are monthly amounts, not cumulative meter readings, so do not model them as Energy Dashboard totals or cumulative statistics. The renter supplies the landlord's full HTTPS login-page URL and account credentials during setup; other portal protocol defaults come from `easysquare-client` and may need upstream library configuration for some landlords.

The config flow in `config_flow.py` collects the portal URL and renter credentials, validates them with `easysquare-client`, and maps authentication and connectivity failures to `InvalidAuth` and `CannotConnect`. The client API is exported from `easysquare.client`; use its real interfaces and error types rather than inventing methods or duplicating its HTTP/parser functionality. Preserve Home Assistant's async config-entry lifecycle. `__init__.py` owns entry setup, platform forwarding, and unloading; it currently forwards only the implemented sensor platform. Share the entry-scoped client/coordinator runtime state with entities and use Home Assistant's shared aiohttp session.

## Tests and tooling

Use pytest and the `pytest-homeassistant` fixtures. Keep its exact version aligned with the Home Assistant version used by the test environment. Install the project and its test dependencies with a regular (non-editable) installation; Home Assistant discovers integration code from `custom_components/`:

```sh
python -m pip install ".[test]"
```

Run the complete suite or focused integration tests with:

```sh
pytest -q
pytest -q tests/easysquare_integration
```

Select one test by node ID, for example:

```sh
pytest -q tests/easysquare_integration/test_config_flow.py::test_form
```

GitHub Actions runs pytest and Flake8 in `.github/workflows/python-app.yml`; Pylint is configured separately in `.github/workflows/pylint.yml`. Keep those checks and the VS Code test-discovery settings aligned with the project's pytest setup.

The devcontainer provisions Home Assistant and development tools with `uv`. Use `script/develop.sh` to run a local Home Assistant instance with the integration linked from `custom_components/easysquare/`.

## Integration conventions

- Use `DOMAIN` from `const.py` and Home Assistant's `CONF_HOST`, `CONF_USERNAME`, and `CONF_PASSWORD` constants for config-entry keys.
- Keep `strings.json` and `translations/en.json` aligned when changing config-flow fields or errors.
- Test custom integration code through `custom_components.easysquare`, and request `enable_custom_integrations` for tests that load the integration through Home Assistant's flow manager. Do not import this custom integration from `homeassistant.components`.
- Mock the external client/authentication boundary so tests do not make network calls; cover config success and recovery from `cannot_connect` and `invalid_auth`, plus latest-period sensor values and missing data.
- Keep platform declarations, setup, and unloading consistent with modules that actually exist. The supported platform is `sensor`; do not add unrelated platforms.
- Add focused tests for new behavior and run the narrowest relevant pytest selection, then broader checks when needed.
