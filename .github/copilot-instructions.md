# Copilot instructions

## Project shape

This repository is a Home Assistant custom integration for Easysquare. The integration lives in `custom_components/easysquare/`; `manifest.json` declares the `easysquare-client` dependency, config-flow support, cloud-polling behavior, and the intended light platform.

The config-entry lifecycle starts in `config_flow.py`: the user flow collects connection details, `validate_input` checks them, and a successful flow stores its data in a Home Assistant config entry. `__init__.py` is responsible for setting up and unloading that entry and forwarding it to supported platforms. Keep client connection and authentication validation in the flow, and make the entry setup provide the shared client/runtime data to platforms rather than creating separate connections in each platform.

This is an early scaffold: `PlaceholderHub`, the sample entry title, and the `MyApi`/platform setup TODOs are placeholders, not intended integration behavior. Use the actual `easysquare-client` API when replacing them, and keep client exceptions mapped to the config-flow errors (`CannotConnect` and `InvalidAuth`).

## Tests and tooling

Tests use pytest and Home Assistant's custom-component test fixtures. With the project test dependencies available in the environment, run the config-flow suite with:

```sh
pytest -q tests/easysquare/test_config_flow.py
```

Run one test by selecting its node ID, for example:

```sh
pytest -q tests/easysquare/test_config_flow.py::test_form
```

There is no repository-defined build or lint command, dependency lockfile, or test configuration at present. The test commands therefore assume a compatible Home Assistant custom-component pytest environment is already installed.

## Conventions in this integration

- Use Home Assistant's async config-entry lifecycle and `DOMAIN` from `const.py`; keep config-entry data keys consistent with the Home Assistant constants already used for host, username, and password.
- Localize config-flow fields and errors in `strings.json` and keep the English translation in `translations/en.json` consistent with it.
- Test config flows through Home Assistant's flow manager. Patch the client/authentication boundary (currently `PlaceholderHub.authenticate`) so tests cover success and the `cannot_connect`/`invalid_auth` recovery paths without making network calls.
- Keep supported platforms and their forwarding/unloading behavior aligned in `__init__.py`; the current light platform entry is scaffold configuration and should reflect the platforms actually implemented.
