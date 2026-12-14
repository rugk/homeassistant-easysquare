# Home Assistant Easysquare

This repository contains an early-stage Home Assistant custom integration for [Easysquare](https://www.easysquare.de/) based on [the `easysquare.client` library](https://github.com/rugk/easysquare-client/). Integration code is in `custom_components/easysquare/`.

## Development

Install the package and its test dependencies, then run the test suite:

```sh
python -m pip install -e ".[test]"
pytest -q
```

The integration is still a scaffold; some config-flow and platform code is placeholder behavior and is not ready for production use.
