"""Konstanten und alle Einstellungen mit Startwert und Grenzen."""

from __future__ import annotations

from typing import Final, NamedTuple

from homeassistant.const import Platform

DOMAIN: Final = "battery_feed_in"
PLATFORMS: Final = [
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TIME,
]

# Gewählte Entitäten (Konfiguration)
CONF_OUTPUT: Final = "output"
CONF_BATTERY: Final = "battery"
CONF_SWITCH: Final = "switch"
CONF_SOLAR: Final = "solar"
CONF_GRID: Final = "grid"
CONF_GRID_INVERTED: Final = "grid_inverted"
CONF_MEASUREMENT: Final = "measurement"
CONF_CHARGE_PRIORITY: Final = "charge_priority"
SOURCES: Final = (
    CONF_OUTPUT,
    CONF_BATTERY,
    CONF_SWITCH,
    CONF_SOLAR,
    CONF_GRID,
    CONF_MEASUREMENT,
    CONF_CHARGE_PRIORITY,
)

MODES: Final = ["pause", "off", "fixed", "schedule", "automatic"]
TYPES: Final = ["fixed", "automatic", "off"]
SECTIONS: Final = (1, 2, 3, 4)
STATES: Final = [
    "paused",
    "unavailable_source",
    "off",
    "waiting_for_sun",
    "battery_locked",
    "idle",
    "solar_only",
    "feeding",
]


class Zahl(NamedTuple):
    """Eine Zahl, die der Benutzer einstellen kann."""

    start: float
    min: float
    max: float
    step: float
    unit: str
    icon: str


_W = ("W", "mdi:flash")
ZAHLEN: Final[dict[str, Zahl]] = {
    # Was der Speicher kann
    "device_min": Zahl(50, 0, 1000, 10, "W", "mdi:arrow-collapse-down"),
    "device_max": Zahl(800, 100, 5000, 50, "W", "mdi:arrow-collapse-up"),
    "device_step": Zahl(10, 10, 100, 10, "W", "mdi:stairs"),
    # Nur zur Anzeige in der Karte, 0 heißt: nicht angegeben
    "device_capacity": Zahl(0, 0, 30000, 1, "Wh", "mdi:battery-high"),
    "fixed": Zahl(200, 0, 5000, 1, *_W),
    "power_1": Zahl(200, 0, 5000, 1, *_W),
    "power_2": Zahl(150, 0, 5000, 1, *_W),
    "power_3": Zahl(250, 0, 5000, 1, *_W),
    "power_4": Zahl(100, 0, 5000, 1, *_W),
    # Automatik: ohne Nummer für die Betriebsart, mit Nummer je Abschnitt
    **{
        f"{key}{zusatz}": zahl
        for zusatz in ("", "_1", "_2", "_3", "_4")
        for key, zahl in {
            "target": Zahl(30, 0, 500, 10, "W", "mdi:target"),
            "min": Zahl(0, 0, 5000, 1, "W", "mdi:arrow-collapse-down"),
            "max": Zahl(800, 0, 5000, 1, "W", "mdi:arrow-collapse-up"),
        }.items()
    },
    "tolerance": Zahl(20, 0, 200, 5, "W", "mdi:plus-minus"),
    "step": Zahl(200, 10, 5000, 10, "W", "mdi:stairs-up"),
    "interval": Zahl(60, 10, 600, 10, "s", "mdi:timer-outline"),
    "average": Zahl(10, 0, 30, 5, "s", "mdi:chart-bell-curve"),
    # Akkuschutz
    "battery_min": Zahl(15, 0, 95, 1, "%", "mdi:battery-20"),
    "battery_release": Zahl(5, 1, 50, 1, "%", "mdi:battery-arrow-up"),
    "passthrough_min": Zahl(150, 0, 5000, 10, "W", "mdi:solar-power"),
    # PV-Mindestwert
    "pv_min": Zahl(150, 0, 5000, 10, "W", "mdi:weather-sunny"),
    "pv_off": Zahl(50, 0, 5000, 10, "W", "mdi:weather-cloudy"),
    "pv_delay": Zahl(1, 0, 30, 1, "min", "mdi:timer-sand"),
}
AUSWAHL: Final[dict[str, tuple[str, list[str]]]] = {
    "mode": ("pause", MODES),
    "type_1": ("fixed", TYPES),
    "type_2": ("automatic", TYPES),
    "type_3": ("fixed", TYPES),
    "type_4": ("fixed", TYPES),
}
ZEITEN: Final[dict[str, str]] = {
    "start_1": "06:00:00",
    "start_2": "09:00:00",
    "start_3": "17:00:00",
    "start_4": "22:00:00",
    "pv_from": "08:00:00",
    "pv_until": "19:00:00",
}
SCHALTER: Final[dict[str, bool]] = {"passthrough": True}


def startwerte() -> dict[str, float | str | bool]:
    """Alle Einstellungen mit ihren Startwerten."""
    return {
        **{k: z.start for k, z in ZAHLEN.items()},
        **{k: a[0] for k, a in AUSWAHL.items()},
        **ZEITEN,
        **SCHALTER,
    }
