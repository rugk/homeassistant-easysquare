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

_ENTRY_DATA = {
    CONF_HOST: "https://portal.example.test/xxxxx/index.html",
    CONF_USERNAME: "tenant",
    CONF_PASSWORD: "test-password",
}

_ENTRIES = [
    {
        "category": "heating",
        "period": "2025-11",
        "ids": [],
        "date": None,
        "consumption_kwh": 80.0,
        "comparisons": {
            "average_user_deviation_pct": -10.0,
            "month_over_month_pct": 5.0,
            "year_over_year_pct": None,
            "building_average_deviation_pct": 3.0,
        },
    },
    {
        "category": "heating",
        "period": "2025-12",
        "ids": [],
        "date": "2026-01-03T12:00:00Z",
        "consumption_kwh": 95.25,
        "comparisons": {
            "average_user_deviation_pct": -12.5,
            "month_over_month_pct": 19.06,
            "year_over_year_pct": 2.5,
            "building_average_deviation_pct": 4.0,
        },
    },
    {
        "category": "hot_water",
        "period": "2025-12",
        "ids": [],
        "date": "2026-01-03T12:00:00Z",
        "consumption_kwh": 47.8,
        "comparisons": {
            "average_user_deviation_pct": -20.0,
            "month_over_month_pct": None,
            "year_over_year_pct": 7.5,
            "building_average_deviation_pct": 6.0,
        },
    },
]


async def _setup_sensor_entry(hass: HomeAssistant):
    """Set up a sensor entry with mocked consumption data."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Easysquare (portal.example.test)",
        unique_id="https://portal.example.test/xxxxx/index.html::tenant",
        data=_ENTRY_DATA,
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.easysquare.EasysquareClient"
    ) as client_class:
        client = client_class.return_value
        client.login = AsyncMock()
        client.get_consumption_entries = AsyncMock(return_value=_ENTRIES)
        client.close = AsyncMock()

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    return entry, client, client_class


def _entity_state(hass: HomeAssistant, entity_id: str | None):
    """Return the state for an entity ID, asserting it exists."""
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    return state


async def test_latest_monthly_values_are_exposed(
    hass: HomeAssistant,
) -> None:
    """Expose the latest monthly values and source metadata."""
    entry, _, client_class = await _setup_sensor_entry(hass)

    assert client_class.call_args.args[0] == EasysquareConfig(
        login_url="https://portal.example.test/xxxxx/index.html"
    )

    entity_registry = er.async_get(hass)
    heating_entity = entity_registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_heating"
    )
    hot_water_entity = entity_registry.async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_hot_water"
    )
    heating_state = _entity_state(hass, heating_entity)
    hot_water_state = _entity_state(hass, hot_water_entity)

    assert heating_state.state == "95.25"
    assert heating_state.attributes["unit_of_measurement"] == "kWh"
    assert heating_state.attributes["device_class"] == "energy"
    assert "state_class" not in heating_state.attributes
    assert heating_state.attributes["period"] == "2025-12"
    assert (
        heating_state.attributes["portal_date"] == "2026-01-03T12:00:00Z"
    )
    assert (
        heating_state.attributes["average_user_deviation_percent"] == -12.5
    )
    assert heating_state.attributes["month_over_month_percent"] == 19.06
    assert heating_state.attributes["year_over_year_percent"] == 2.5
    assert (
        heating_state.attributes["building_average_deviation_percent"] == 4.0
    )
    assert (
        heating_state.attributes["building_average_deviation_data_quality"]
        == "unverified; not shown in the observed portal UI"
    )

    assert hot_water_state.state == "47.8"
    assert hot_water_state.attributes["period"] == "2025-12"
    assert hot_water_state.attributes["portal_date"] == "2026-01-03T12:00:00Z"
    assert (
        hot_water_state.attributes["average_user_deviation_percent"] == -20.0
    )
    assert hot_water_state.attributes["month_over_month_percent"] is None
    assert hot_water_state.attributes["year_over_year_percent"] == 7.5
    assert (
        hot_water_state.attributes["building_average_deviation_percent"] == 6.0
    )


async def test_comparison_sensors_are_exposed(
    hass: HomeAssistant,
) -> None:
    """Expose portal comparison values and quality metadata."""
    entry, _, _ = await _setup_sensor_entry(hass)
    entity_registry = er.async_get(hass)

    comparison_values = {
        ("heating", "average_user_deviation_pct"): -12.5,
        ("heating", "month_over_month_pct"): 19.06,
        ("heating", "year_over_year_pct"): 2.5,
        ("heating", "building_average_deviation_pct"): 4.0,
        ("hot_water", "average_user_deviation_pct"): -20.0,
        ("hot_water", "month_over_month_pct"): None,
        ("hot_water", "year_over_year_pct"): 7.5,
        ("hot_water", "building_average_deviation_pct"): 6.0,
    }
    for (category, metric), expected_value in comparison_values.items():
        unique_id = f"{entry.entry_id}_{category}_{metric}"
        comparison_entity = entity_registry.async_get_entity_id(
            "sensor", DOMAIN, unique_id
        )
        comparison_state = _entity_state(hass, comparison_entity)
        if expected_value is None:
            assert comparison_state.state == "unavailable"
        else:
            assert float(comparison_state.state) == expected_value
            assert comparison_state.attributes["unit_of_measurement"] == "%"
        if metric == "building_average_deviation_pct":
            assert comparison_state.attributes["data_quality"] == (
                "unverified; not shown in the observed portal UI"
            )


async def test_missing_consumption_and_cleanup(
    hass: HomeAssistant,
) -> None:
    """Mark missing consumption unavailable and close the client."""
    entry, client, _ = await _setup_sensor_entry(hass)
    hot_water_entity = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{entry.entry_id}_hot_water"
    )

    entry.runtime_data.async_set_updated_data(
        [_ENTRIES[0], _ENTRIES[1], {**_ENTRIES[2], "consumption_kwh": None}]
    )
    await hass.async_block_till_done()
    hot_water_state = _entity_state(hass, hot_water_entity)

    assert hot_water_state.state == "unavailable"
    assert entry.runtime_data.update_interval.total_seconds() == 24 * 60 * 60
    client.login.assert_awaited_once_with("tenant", "test-password")
    client.get_consumption_entries.assert_awaited_once()
    client.close.assert_awaited_once()

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert client.close.await_count == 2
