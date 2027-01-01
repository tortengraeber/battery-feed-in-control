"""Status für die Karte und Vorgabe an den Speicher."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_CHARGE_PRIORITY, CONF_GRID_INVERTED, SOURCES, STATES
from .controller import FeedInConfigEntry, FeedInController
from .entity import FeedInEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: FeedInConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Sensoren anlegen."""
    async_add_entities([FeedInStatus(entry.runtime_data), FeedInSetpoint(entry.runtime_data)])


class FeedInStatus(FeedInEntity, SensorEntity):
    """Was die Steuerung gerade tut. Die Karte liest hier alles Weitere."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATES
    _attr_icon = "mdi:information-outline"
    _unrecorded_attributes = frozenset({"entities", "sources"})

    def __init__(self, controller: FeedInController) -> None:
        """Anlegen."""
        super().__init__(controller, "sensor", "status")

    @property
    def native_value(self) -> str:
        """Zustand."""
        return self.controller.decision.state

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Einzelheiten."""
        c, e = self.controller, self.controller.decision
        data = c.entry.data
        return {
            "type": e.kind,
            "section": e.section,
            "power": e.power,
            "pending": e.pending,
            "solar_only": e.solar_only,
            "smart_meter": e.meter,
            "battery_locked": c.memory.locked,
            "solar_ok": c.memory.solar_ok,
            "sources": {
                **{k: data[k] for k in SOURCES if data.get(k)},
                CONF_GRID_INVERTED: bool(data.get(CONF_GRID_INVERTED)),
            },
            # Das Limit gehört dem Speicher, die Karte stellt es dort direkt ein
            "entities": dict(sorted(c.entities.items()))
            | ({CONF_CHARGE_PRIORITY: p} if (p := data.get(CONF_CHARGE_PRIORITY)) else {}),
        }


class FeedInSetpoint(FeedInEntity, SensorEntity):
    """Vorgabe in Watt, für Verlauf und Statistik."""

    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT

    def __init__(self, controller: FeedInController) -> None:
        """Anlegen."""
        super().__init__(controller, "sensor", "setpoint")

    @property
    def native_value(self) -> int | None:
        """Aktuelle Vorgabe, in der Pause unbekannt."""
        e = self.controller.decision
        return None if e.state in ("paused", "unavailable_source") else e.power
