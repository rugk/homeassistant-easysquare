"""The Easysquare integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_USERNAME,
    Platform,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from easysquare.client import EasysquareClient, EasysquareConfig

from .coordinator import EasysquareDataUpdateCoordinator

_PLATFORMS: list[Platform] = [Platform.SENSOR]


type EasysquareConfigEntry = ConfigEntry[EasysquareDataUpdateCoordinator]


async def async_setup_entry(
    hass: HomeAssistant, entry: EasysquareConfigEntry
) -> bool:
    """Set up Easysquare from a config entry."""
    client = EasysquareClient(
        EasysquareConfig(login_url=entry.data[CONF_HOST]),
        session=async_get_clientsession(hass),
    )
    coordinator = EasysquareDataUpdateCoordinator(
        hass,
        entry,
        client,
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, _PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: EasysquareConfigEntry
) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(
        entry, _PLATFORMS
    )
    if unload_ok:
        await entry.runtime_data.async_close()
    return unload_ok
