"""Uhrzeiten."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import ZEITEN
from .controller import FeedInConfigEntry, FeedInController
from .entity import FeedInEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: FeedInConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Alle Uhrzeiten anlegen."""
    async_add_entities(FeedInTime(entry.runtime_data, key) for key in ZEITEN)


class FeedInTime(FeedInEntity, TimeEntity):
    """Eine Uhrzeit."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller: FeedInController, key: str) -> None:
        """Symbol wählen."""
        super().__init__(controller, "time", key)
        self._attr_icon = "mdi:clock-end" if key == "pv_until" else "mdi:clock-start"

    @property
    def native_value(self) -> time:
        """Eingestellte Uhrzeit."""
        return time.fromisoformat(self.controller.settings[self.key])

    async def async_set_value(self, value: time) -> None:
        """Uhrzeit übernehmen."""
        self.controller.async_set(**{self.key: value.strftime("%H:%M:%S")})
