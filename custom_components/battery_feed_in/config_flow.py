"""Einrichtung in der Oberfläche."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT, CONF_NAME, PERCENTAGE, UnitOfPower
from homeassistant.helpers import selector

from .const import (
    CONF_BATTERY,
    CONF_CHARGE_PRIORITY,
    CONF_GRID,
    CONF_GRID_INVERTED,
    CONF_MEASUREMENT,
    CONF_OUTPUT,
    CONF_SOLAR,
    CONF_SWITCH,
    DOMAIN,
    ZAHLEN,
)

GERAET = ("device_min", "device_max", "device_step")


def _entitaet(domain: str | list[str], klasse: str | None = None) -> selector.EntitySelector:
    filter_ = selector.EntityFilterSelectorConfig(domain=domain)
    if klasse:
        filter_["device_class"] = klasse
    return selector.EntitySelector(selector.EntitySelectorConfig(filter=filter_))


QUELLEN = {
    vol.Required(CONF_OUTPUT): _entitaet(["number", "input_number"]),
    vol.Required(CONF_BATTERY): _entitaet("sensor", "battery"),
    vol.Optional(CONF_SWITCH): _entitaet(["switch", "input_boolean"]),
    vol.Optional(CONF_SOLAR): _entitaet("sensor", "power"),
    vol.Optional(CONF_GRID): _entitaet("sensor", "power"),
    vol.Optional(CONF_GRID_INVERTED, default=False): selector.BooleanSelector(),
    vol.Optional(CONF_MEASUREMENT): _entitaet("sensor", "power"),
    vol.Optional(CONF_CHARGE_PRIORITY): _entitaet(["number", "input_number"]),
}


class FeedInConfigFlow(ConfigFlow, domain=DOMAIN):
    """Erst die Entitäten, dann die Grenzen des Geräts."""

    VERSION = 1

    def __init__(self) -> None:
        """Zwischenspeicher für den ersten Schritt."""
        self._name = ""
        self._daten: dict[str, Any] = {}

    def _pruefe(self, daten: dict[str, Any]) -> dict[str, str]:
        s = self.hass.states.get(daten[CONF_OUTPUT])
        if s and s.attributes.get(ATTR_UNIT_OF_MEASUREMENT) == UnitOfPower.KILO_WATT:
            return {CONF_OUTPUT: "needs_watt"}
        if s and not daten.get(CONF_SWITCH) and float(s.attributes.get("min") or 0) > 0:
            return {CONF_SWITCH: "needs_switch"}
        p = self.hass.states.get(daten.get(CONF_CHARGE_PRIORITY) or "")
        if p and p.attributes.get(ATTR_UNIT_OF_MEASUREMENT, PERCENTAGE) != PERCENTAGE:
            return {CONF_CHARGE_PRIORITY: "needs_percent"}
        return {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Entitäten auswählen."""
        fehler: dict[str, str] = {}
        if user_input is not None:
            daten = {k: v for k, v in user_input.items() if k != CONF_NAME}
            self._async_abort_entries_match({CONF_OUTPUT: daten[CONF_OUTPUT]})
            if not (fehler := self._pruefe(daten)):
                self._name, self._daten = user_input[CONF_NAME], daten
                return await self.async_step_device()
        schema = vol.Schema(
            {vol.Required(CONF_NAME, default="Battery Feed-in"): selector.TextSelector(), **QUELLEN}
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=fehler,
        )

    async def async_step_device(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Was der Speicher leisten kann. Später auch in der Karte änderbar."""
        fehler: dict[str, str] = {}
        if user_input is not None:
            if user_input["device_min"] <= user_input["device_max"]:
                return self.async_create_entry(
                    title=self._name,
                    data=self._daten,
                    options={k: int(v) for k, v in user_input.items()},
                )
            fehler = {"device_min": "min_above_max"}
        s = self.hass.states.get(self._daten[CONF_OUTPUT])
        attr = s.attributes if s else {}
        vorschlag = {k: ZAHLEN[k].start for k in GERAET}
        if (lo := float(attr.get("min") or 0)) > 0:
            vorschlag["device_min"] = lo
        if hi := float(attr.get("max") or 0):
            vorschlag["device_max"] = max(100, min(vorschlag["device_max"], hi))
        vorschlag["device_step"] = max(10, min(100, float(attr.get("step") or 1)))
        schema = vol.Schema(
            {
                vol.Required(k): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        # Weniger als die Entität zulässt, ist nicht möglich
                        min=ZAHLEN[k].min if k == "device_step" else max(ZAHLEN[k].min, lo),
                        max=ZAHLEN[k].max,
                        step=1,
                        unit_of_measurement="W",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                )
                for k in GERAET
            }
        )
        return self.async_show_form(
            step_id="device",
            data_schema=self.add_suggested_values_to_schema(schema, user_input or vorschlag),
            errors=fehler,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Andere Entitäten wählen, alle Einstellungen bleiben."""
        entry = self._get_reconfigure_entry()
        fehler: dict[str, str] = {}
        if user_input is not None:
            for anderer in self._async_current_entries():
                if (
                    anderer.entry_id != entry.entry_id
                    and anderer.data[CONF_OUTPUT] == user_input[CONF_OUTPUT]
                ):
                    return self.async_abort(reason="already_configured")
            if not (fehler := self._pruefe(user_input)):
                return self.async_update_reload_and_abort(entry, data=user_input)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(QUELLEN), user_input or entry.data
            ),
            errors=fehler,
        )
