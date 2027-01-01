"""Zahlenwerte."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import ZAHLEN
from .controller import FeedInConfigEntry, FeedInController
from .entity import FeedInEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: FeedInConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Alle Zahlen anlegen."""
    async_add_entities(FeedInNumber(entry.runtime_data, key) for key in ZAHLEN)


class FeedInNumber(FeedInEntity, NumberEntity):
    """Eine Zahl."""

    _attr_mode = NumberMode.BOX
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller: FeedInController, key: str) -> None:
        """Grenzen übernehmen."""
        super().__init__(controller, "number", key)
        z = ZAHLEN[key]
        self._attr_native_min_value = z.min
        self._attr_native_max_value = z.max
        self._attr_native_step = z.step
        self._attr_native_unit_of_measurement = z.unit
        self._attr_icon = z.icon

    @property
    def native_value(self) -> float:
        """Eingestellter Wert."""
        return self.controller.settings[self.key]

    async def async_set_native_value(self, value: float) -> None:
        """Wert übernehmen."""
        self.controller.async_set(**{self.key: int(value) if value == int(value) else value})
