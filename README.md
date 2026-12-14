# Home Assistant Easysquare

This custom integration uses [`easysquare-client`](https://github.com/rugk/easysquare-client/) to retrieve consumption data from an [Easysquare](https://www.easysquare.com/) portal provided by a landlord. During setup, enter the full HTTPS login-page URL and the renter account credentials. The URL defaults to the example portal used by the client library; replace it with the login URL supplied for your property.

The integration creates two sensors:

- **Room heating consumption** (`heating`)
- **Hot water consumption** (`hot_water`)
- respective comparison data (to last year, month, other user)

Each sensor reports the latest published monthly consumption in kWh. The source usually publishes data monthly, so values may not change between updates. The `period` and `portal_date` attributes identify the month and timestamp reported by the portal. These are monthly amounts, not cumulative meter readings; the sensors do not create long-term energy statistics or Energy Dashboard totals.

The client library currently supplies the portal application and SAP client defaults observed from one example portal. If a landlord's portal needs different protocol identifiers, the client library will need an explicit configuration option before this integration can support it.

## Installation

Install **Easysquare** from HACS. If it is not yet available in the default HACS store, add `https://github.com/rugk/homeassistant-easysquare` as a custom repository with the **Integration** category. Install the integration, restart Home Assistant, then add Easysquare from **Settings → Devices & services**.

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=easysquare)

## Development

Install the project and its test dependencies, then run the test suite:

```sh
python -m pip install ".[test]"
pytest -q
```

## Home Assistant development environment

The devcontainer installs Home Assistant and the development dependencies with `uv`. Run the local instance with:

```sh
script/develop.sh
```

The script links `custom_components/easysquare/` into the ignored `config/custom_components/` directory and starts Home Assistant on port 8123. Its minimal config omits `default_config`. Home Assistant 2026.8 and later manage HTTP server settings in the UI; on an existing config, set **Trust X-Forwarded-For** and add `::1` under **Trusted proxies** in **Settings → System → Network** for forwarded development ports.
