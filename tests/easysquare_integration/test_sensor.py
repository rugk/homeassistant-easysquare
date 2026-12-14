"""Test Easysquare monthly consumption sensors."""

from unittest.mock import AsyncMock, patch

import pytest

from easysquare.client import EasysquareConfig
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.easysquare.const import DOMAIN

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")


async def test_latest_monthly_values_are_exposed(
    hass: HomeAssistant,
) -> None:
    """Expose the latest monthly values and source metadata."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Easysquare (portal.example.test)",
        unique_id="https://portal.example.test/meinelwb/index.html::tenant",
        data={
            CONF_HOST: "https://portal.example.test/meinelwb/index.html",
            CONF_USERNAME: "tenant",
            CONF_PASSWORD: "test-password",
        },
    )
    entry.add_to_hass(hass)
    entries = [
        {
            "category": "heating",
            "period": "2025-11",
            "ids": [],
            "date": None,
            "consumption_kwh": 80.0,
            "comparisons": {},
        },
        {
            "category": "heating",
            "period": "2025-12",
            "ids": [],
            "date": "2026-01-03T12:00:00Z",
            "consumption_kwh": 95.25,
            "comparisons": {},
        },
        {
            "category": "hot_water",
            "period": "2025-12",
            "ids": [],
            "date": "2026-01-03T12:00:00Z",
            "consumption_kwh": 47.8,
            "comparisons": {},
        },
    ]

    with patch(
        "custom_components.easysquare.EasysquareClient"
    ) as client_class:
        client = client_class.return_value
        client.login = AsyncMock()
        client.get_consumption_entries = AsyncMock(return_value=entries)
        client.close = AsyncMock()

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert client_class.call_args.args[0] == EasysquareConfig(
        login_url="https://portal.example.test/meinelwb/index.html"
    )

    entity_registry = er.async_get(hass)
    heating_entity = entity_registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_heating"
    )
    hot_water_entity = entity_registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_hot_water"
    )
    assert heating_entity is not None
    assert hot_water_entity is not None

    heating_state = hass.states.get(heating_entity)
    assert heating_state is not None
    assert heating_state.state == "95.25"
    assert heating_state.attributes["unit_of_measurement"] == "kWh"
    assert heating_state.attributes["device_class"] == "energy"
    assert "state_class" not in heating_state.attributes
    assert heating_state.attributes["period"] == "2025-12"
    assert heating_state.attributes["portal_date"] == "2026-01-03T12:00:00Z"

    hot_water_state = hass.states.get(hot_water_entity)
    assert hot_water_state is not None
    assert hot_water_state.state == "47.8"
    assert hot_water_state.attributes["period"] == "2025-12"
    assert hot_water_state.attributes["portal_date"] == "2026-01-03T12:00:00Z"

    entry.runtime_data.async_set_updated_data(
        [entries[0], entries[1], {**entries[2], "consumption_kwh": None}]
    )
    await hass.async_block_till_done()
    hot_water_state = hass.states.get(hot_water_entity)
    assert hot_water_state is not None
    assert hot_water_state.state == "unavailable"
    assert entry.runtime_data.update_interval.total_seconds() == 24 * 60 * 60
    client.login.assert_awaited_once_with("tenant", "test-password")
    client.get_consumption_entries.assert_awaited_once()
    client.close.assert_awaited_once()

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert client.close.await_count == 2
