# Home Assistant Easysquare

This custom integration uses [`easysquare-client`](https://github.com/rugk/easysquare-client/) to retrieve consumption data from an [Easysquare](https://www.easysquare.com/) portal provided by a landlord. 

The integration creates two sensors:

- **Room heating consumption** (`heating` in kWh)
- **Hot water consumption** (`hot_water` in kWh)
- respective comparison data (to last year, month, other user) as a percentage

## What is Easysquare?
[Easysquare](https://www.easysquare.com/) is a portal provided by [PROMOS](https://www.openpromos.de/) e.g. for client-landlord services such as providing the mentioned heating data etc. It seems to be especially popular in Germany.

Many companies use it, such as:
* [berlinovo](https://www.berlinovo.de/de), Berlin ([portal](https://portal1s.easysquare.com/berlinovo-kunden/))
* [Kowo](https://kowo.de/), Erfurt ([portal](https://portal1s.easysquare.com/kowoerfurt/))
* [ProPotsdam](https://www.propotsdam.de/), Potsdam ([portal](https://propotsdam-kundenportal.easysquare.com/propotsdam-kundenportal/))
* [Dogewo21](https://www.dogewo21.de/), Dortmund ([portal](https://portal1s.easysquare.com/dogewo-mieterapp/index.html))
* [HWS Berlin](https://hws-berlin.de/), Berlin ([portal](https://portal1s.easysquare.com/hws-berlin/))
* [Ambelin](https://www.ambelin.de/), Berlin ([portal](https://portal1s.easysquare.com/ambelin-kunden/index.html))
* [Wohnbau eG](https://www.wohnbau-eg.de/), Essen ([portal](https://portal1s.easysquare.com/wohnbau-eg-kunden/))
* [Leipziger Wohnungs- und Baugesellschaft mbH – LWB](https://lwb.de/), Leipzig ([portal](https://portal1s.easysquare.com/meinelwb/index.html))
* [HOWOGE](https://www.howoge.de/), Berlin ([portal](https://www.howoge.de/)
* ...

And many more! If you know more, feel **free to edit this, and add it here**.

## Sensors

Each sensor reports the latest published monthly consumption in kWh. The source usually publishes data monthly, so values may not change between updates. The `period` and `portal_date` attributes identify the month and timestamp reported by the portal. These are monthly amounts, not cumulative meter readings; the sensors do not create long-term energy statistics or Energy Dashboard totals.

The client library currently supplies the portal application and SAP client defaults observed from one example portal. If a landlord's portal needs different protocol identifiers, the client library will need an explicit configuration option before this integration can support it.

## Installation

Install **Easysquare** from HACS. If it is not yet available in the default HACS store, add `https://github.com/rugk/homeassistant-easysquare` as a custom repository with the **Integration** category. Install the integration, restart Home Assistant, then add Easysquare from **Settings → Devices & services**.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=rugk&repository=homeassistant-easysquare&category=integration)

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=easysquare)

During setup, enter the full HTTPS login-page URL and the renter account credentials. The URL defaults to the example portal used by the client library; replace it with the login URL supplied for your property.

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
