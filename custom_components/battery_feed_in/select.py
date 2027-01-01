"""Betriebsart und Art der Abschnitte."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import AUSWAHL
from .controller import FeedInConfigEntry, FeedInController
from .entity import FeedInEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: FeedInConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Alle Auswahlen anlegen."""
    async_add_entities(FeedInSelect(entry.runtime_data, key) for key in AUSWAHL)


class FeedInSelect(FeedInEntity, SelectEntity):
    """Eine Auswahl."""

    def __init__(self, controller: FeedInController, key: str) -> None:
        """Möglichkeiten übernehmen."""
        super().__init__(controller, "select", key)
        self._attr_options = AUSWAHL[key][1]
        if key == "mode":
            self._attr_icon = "mdi:solar-power-variant"
        else:
            self._attr_icon = "mdi:format-list-bulleted"
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def current_option(self) -> str:
        """Gewählter Wert."""
        return self.controller.settings[self.key]

    async def async_select_option(self, option: str) -> None:
        """Auswahl übernehmen."""
        self.controller.async_set(**{self.key: option})
