"""Schalter zum Durchleiten von Sonnenstrom."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import SCHALTER
from .controller import FeedInConfigEntry
from .entity import FeedInEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: FeedInConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Schalter anlegen."""
    async_add_entities(FeedInSwitch(entry.runtime_data, "switch", key) for key in SCHALTER)


class FeedInSwitch(FeedInEntity, SwitchEntity):
    """Ein Schalter."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:solar-power"

    @property
    def is_on(self) -> bool:
        """Eingeschaltet."""
        return bool(self.controller.settings[self.key])

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Einschalten."""
        self.controller.async_set(**{self.key: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Ausschalten."""
        self.controller.async_set(**{self.key: False})
