"""Data update coordinator for Easysquare."""

from datetime import timedelta
import logging

from easysquare.client import (
    AuthenticationError,
    ConsumptionEntry,
    EasysquareClient,
    EasysquareError,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class EasysquareDataUpdateCoordinator(
    DataUpdateCoordinator[list[ConsumptionEntry]]
):
    """Fetch monthly Easysquare consumption entries."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: EasysquareClient,
        username: str,
        password: str,
    ) -> None:
        """Initialize the coordinator."""
        self.client = client
        self.username = username
        self.password = password
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(days=1),
        )

    async def _async_update_data(self) -> list[ConsumptionEntry]:
        """Authenticate and retrieve the latest monthly entries."""
        try:
            await self.client.login(self.username, self.password)
            return await self.client.get_consumption_entries()
        except AuthenticationError as err:
            raise UpdateFailed("Easysquare authentication failed") from err
        except EasysquareError as err:
            raise UpdateFailed(
                f"Unable to fetch Easysquare data: {err}"
            ) from err
        finally:
            try:
                await self.client.close()
            except EasysquareError as err:
                _LOGGER.warning(
                    "Could not log out from the Easysquare portal: %s", err
                )

    async def async_close(self) -> None:
        """Close the client without closing Home Assistant's shared session."""
        try:
            await self.client.close()
        except EasysquareError as err:
            _LOGGER.warning(
                "Could not log out from the Easysquare portal: %s", err
            )
