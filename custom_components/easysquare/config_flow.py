"""Config flow for the Easysquare integration."""

import logging
from typing import Any, Self
from urllib.parse import SplitResult, urlsplit

import probatio

from easysquare.client import (
    AuthenticationError,
    EasysquareClient,
    EasysquareConfig,
    EasysquareError,
)
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
LOGIN_URL_EXAMPLE = "https://portal1s.easysquare.com/xxxxx/index.html"


def _login_url_is_invalid(parsed_url: SplitResult) -> bool:
    """Return whether a parsed login URL is outside the supported format."""
    if parsed_url.scheme != "https":
        return True
    if not parsed_url.netloc:
        return True
    if parsed_url.username is not None:
        return True
    if parsed_url.password is not None:
        return True
    if parsed_url.query:
        return True
    return bool(parsed_url.fragment)


STEP_USER_DATA_SCHEMA = probatio.Schema(
    {
        probatio.Required(
            CONF_HOST,
            default=EasysquareConfig().login_url,
        ): probatio.All(
            str,
            probatio.Match(r"^https://"),
        ),
        probatio.Required(CONF_USERNAME): str,
        probatio.Required(CONF_PASSWORD): str,
    }
)


async def validate_input(
    hass: HomeAssistant, data: dict[str, str]
) -> dict[str, str]:
    """Validate user input by authenticating with the configured portal.

    The data contains the fields supplied in STEP_USER_DATA_SCHEMA.
    """
    login_url = data[CONF_HOST]
    try:
        parsed_url = urlsplit(login_url)
    except ValueError as err:
        raise CannotConnect("The login URL is invalid") from err

    if _login_url_is_invalid(parsed_url):
        raise CannotConnect(
            "The login URL must not contain credentials or query data"
        )

    client = EasysquareClient(
        EasysquareConfig(login_url=login_url),
        session=async_get_clientsession(hass),
    )
    try:
        await client.login(data[CONF_USERNAME], data[CONF_PASSWORD])
    except AuthenticationError as err:
        raise InvalidAuth from err
    except EasysquareError as err:
        raise CannotConnect from err
    finally:
        try:
            await client.close()
        except EasysquareError as err:
            _LOGGER.warning(
                "Could not log out from the Easysquare portal: %s", err
            )

    return {
        "title": f"Easysquare ({parsed_url.netloc})",
        CONF_HOST: login_url,
    }


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Easysquare."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            else:
                unique_id = (
                    f"{info[CONF_HOST]}::"
                    f"{user_input[CONF_USERNAME].casefold()}"
                )
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=info["title"],
                    data={**user_input, CONF_HOST: info[CONF_HOST]},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
            description_placeholders={"example": LOGIN_URL_EXAMPLE},
        )

    def is_matching(self, _other_flow: Self) -> bool:
        """Prevent concurrent account setup flows."""
        return True


class CannotConnect(Exception):
    """Error to indicate we cannot connect."""


class InvalidAuth(Exception):
    """Error to indicate there is invalid auth."""
