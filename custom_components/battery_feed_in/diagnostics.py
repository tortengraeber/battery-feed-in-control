"""Diagnosedaten für Fehlermeldungen."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .const import SOURCES
from .controller import FeedInConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: FeedInConfigEntry
) -> dict[str, Any]:
    """Einstellungen, Zustand und Messwerte."""
    c = entry.runtime_data
    quellen = {}
    for k in SOURCES:
        if s := hass.states.get(entry.data.get(k) or ""):
            quellen[k] = {
                "entity_id": s.entity_id,
                "state": s.state,
                **{a: s.attributes.get(a) for a in ("min", "max", "step", "unit_of_measurement")},
            }
    return {
        "config": dict(entry.data),
        "settings": c.settings,
        "memory": asdict(c.memory),
        "decision": asdict(c.decision),
        "sources": quellen,
    }
