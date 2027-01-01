"""Gemeinsame Basis aller Entitäten."""

from __future__ import annotations

import re

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.util import slugify

from .const import DOMAIN
from .controller import FeedInController


class FeedInEntity(Entity):
    """Zeigt einen Wert des Controllers."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, controller: FeedInController, plattform: str, key: str) -> None:
        """Name und IDs aus dem Schlüssel ableiten."""
        self.controller = controller
        self.key = key
        entry = controller.entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        # Gleiche IDs in jeder Sprache
        self.entity_id = f"{plattform}.{slugify(entry.title)}_{key}"
        if treffer := re.fullmatch(r"(\w+)_([1-4])", key):
            self._attr_translation_key = f"section_{treffer[1]}"
            self._attr_translation_placeholders = {"section": treffer[2]}
        else:
            self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="Battery Feed-in Control",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        """Bei Änderungen neu schreiben."""
        self.controller.async_register(self.key, self.entity_id)
        self.async_on_remove(self.controller.async_add_listener(self.async_write_ha_state))

    async def async_will_remove_from_hass(self) -> None:
        """Für die Karte abmelden."""
        self.controller.async_register(self.key, None)
