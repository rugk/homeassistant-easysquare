"""Sensors for Easysquare monthly consumption."""

from typing import Literal

from easysquare.client import ConsumptionEntry
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import (
    AddConfigEntryEntitiesCallback,
)
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
)

from . import EasysquareConfigEntry
from .const import DOMAIN
from .coordinator import EasysquareDataUpdateCoordinator

ConsumptionCategory = Literal["heating", "hot_water"]


async def async_setup_entry(
    _hass: HomeAssistant,
    entry: EasysquareConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the two monthly consumption sensors."""
    async_add_entities(
        [
            EasysquareConsumptionSensor(entry, entry.runtime_data, "heating"),
            EasysquareConsumptionSensor(
                entry, entry.runtime_data, "hot_water"
            ),
        ]
    )


class EasysquareConsumptionSensor(
    CoordinatorEntity[EasysquareDataUpdateCoordinator],
    SensorEntity,
):
    """Expose the latest monthly consumption for one category."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR

    def __init__(
        self,
        entry: EasysquareConfigEntry,
        coordinator: EasysquareDataUpdateCoordinator,
        category: ConsumptionCategory,
    ) -> None:
        """Initialize a category sensor."""
        super().__init__(coordinator)
        self._category = category
        self._attr_translation_key = category
        self._attr_unique_id = f"{entry.entry_id}_{category}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
        )

    @property
    def available(self) -> bool:
        """Return whether a value for the category is available."""
        latest_entry = self._latest_entry
        return (
            super().available
            and latest_entry is not None
            and latest_entry["consumption_kwh"] is not None
        )

    @property
    def native_value(self) -> float | None:
        """Return the latest published monthly consumption in kWh."""
        latest_entry = self._latest_entry
        return (
            latest_entry["consumption_kwh"]
            if latest_entry is not None
            else None
        )

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Expose the source period and portal timestamp."""
        latest_entry = self._latest_entry
        if latest_entry is None:
            return {}
        return {
            "period": latest_entry["period"],
            "portal_date": latest_entry["date"],
        }

    @property
    def _latest_entry(self) -> ConsumptionEntry | None:
        """Return the newest entry for this sensor's category."""
        entries = [
            entry
            for entry in self.coordinator.data
            if entry["category"] == self._category
        ]
        return max(entries, key=lambda entry: entry["period"], default=None)
