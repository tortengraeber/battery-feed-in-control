"""Tasten zum Kopieren und Zurücksetzen."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .controller import FeedInConfigEntry, FeedInController
from .entity import FeedInEntity

PARALLEL_UPDATES = 0
TASTEN = {"copy_automatic": "mdi:content-copy", "reset": "mdi:restore"}


async def async_setup_entry(
    hass: HomeAssistant, entry: FeedInConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Tasten anlegen."""
    async_add_entities(FeedInButton(entry.runtime_data, key) for key in TASTEN)


class FeedInButton(FeedInEntity, ButtonEntity):
    """Eine Taste."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller: FeedInController, key: str) -> None:
        """Symbol wählen."""
        super().__init__(controller, "button", key)
        self._attr_icon = TASTEN[key]

    async def async_press(self) -> None:
        """Ausführen."""
        if self.key == "reset":
            self.controller.async_reset()
        else:
            self.controller.async_copy_automatic()
