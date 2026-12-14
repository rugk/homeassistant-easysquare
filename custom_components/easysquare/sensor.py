"""Sensors for Easysquare monthly consumption."""

from typing import Literal

from easysquare.client import ConsumptionEntry
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
)
from homeassistant.const import PERCENTAGE, UnitOfEnergy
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
ComparisonMetric = Literal[
    "average_user_deviation_pct",
    "month_over_month_pct",
    "year_over_year_pct",
    "building_average_deviation_pct",
]

CONSUMPTION_CATEGORIES: tuple[ConsumptionCategory, ...] = (
    "heating",
    "hot_water",
)
COMPARISON_METRICS: tuple[ComparisonMetric, ...] = (
    "average_user_deviation_pct",
    "month_over_month_pct",
    "year_over_year_pct",
    "building_average_deviation_pct",
)


async def async_setup_entry(
    _hass: HomeAssistant,
    entry: EasysquareConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up monthly consumption and comparison sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            EasysquareConsumptionSensor(entry, coordinator, category)
            for category in CONSUMPTION_CATEGORIES
        ]
        + [
            EasysquareComparisonSensor(
                entry,
                coordinator,
                category,
                metric,
            )
            for category in CONSUMPTION_CATEGORIES
            for metric in COMPARISON_METRICS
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
    def extra_state_attributes(self) -> dict[str, str | float | None]:
        """Expose source metadata and portal comparison values."""
        latest_entry = self._latest_entry
        if latest_entry is None:
            return {}
        comparisons = latest_entry["comparisons"]
        return {
            "period": latest_entry["period"],
            "portal_date": latest_entry["date"],
            "average_user_deviation_percent": comparisons[
                "average_user_deviation_pct"
            ],
            "month_over_month_percent": comparisons["month_over_month_pct"],
            "year_over_year_percent": comparisons["year_over_year_pct"],
            "building_average_deviation_percent": comparisons[
                "building_average_deviation_pct"
            ],
            "building_average_deviation_data_quality": (
                "unverified; not shown in the observed portal UI"
            ),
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


class EasysquareComparisonSensor(
    CoordinatorEntity[EasysquareDataUpdateCoordinator],
    SensorEntity,
):
    """Expose one portal-reported percentage comparison."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(
        self,
        entry: EasysquareConfigEntry,
        coordinator: EasysquareDataUpdateCoordinator,
        category: ConsumptionCategory,
        metric: ComparisonMetric,
    ) -> None:
        """Initialize a comparison sensor."""
        super().__init__(coordinator)
        self._category = category
        self._metric = metric
        self._attr_translation_key = (
            f"{category}_{metric.removesuffix('_pct')}"
        )
        self._attr_unique_id = (
            f"{entry.entry_id}_{category}_{metric}"
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
        )

    @property
    def available(self) -> bool:
        """Return whether a value for this comparison is available."""
        latest_entry = self._latest_entry
        return (
            super().available
            and latest_entry is not None
            and latest_entry["comparisons"][self._metric] is not None
        )

    @property
    def native_value(self) -> float | None:
        """Return the latest percentage comparison."""
        latest_entry = self._latest_entry
        return (
            latest_entry["comparisons"][self._metric]
            if latest_entry is not None
            else None
        )

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Expose the period and confidence note for the provisional metric."""
        latest_entry = self._latest_entry
        if latest_entry is None:
            return {}
        attributes: dict[str, str | None] = {
            "period": latest_entry["period"],
            "portal_date": latest_entry["date"],
        }
        if self._metric == "building_average_deviation_pct":
            attributes["data_quality"] = (
                "unverified; not shown in the observed portal UI"
            )
        return attributes

    @property
    def _latest_entry(self) -> ConsumptionEntry | None:
        """Return the newest entry for this sensor's category."""
        entries = [
            entry
            for entry in self.coordinator.data
            if entry["category"] == self._category
        ]
        return max(entries, key=lambda entry: entry["period"], default=None)
