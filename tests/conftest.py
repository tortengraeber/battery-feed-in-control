"""Ein Haus mit simuliertem Speicher, Smartmeter und Solarsensor."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.battery_feed_in.const import DOMAIN

GRENZEN = {"device_min": 50, "device_max": 800, "device_step": 10}


@pytest.fixture(autouse=True)
def _eigene_integration(enable_custom_integrations):
    with patch("custom_components.battery_feed_in.controller.NACH_EINSCHALTEN", 0):
        yield


class Haus:
    """Geräte simulieren und die Uhr vorstellen."""

    def __init__(self, hass, freezer):
        self.h, self.fz, self.st = hass, freezer, hass.states
        self.calls, self.taub, self.fehler = [], False, False

    async def start(self, nummer="number.nu", lo=0, hi=800, schalter=False, solar=True, netz=True,
                    umgekehrt=False, einheit="W", grenzen=None):
        await self.h.config.async_set_time_zone("Europe/Vienna")
        self.fz.move_to(datetime(2026, 12, 28, 11, 0, tzinfo=UTC))
        self.nummer, self.lo, self.hi = nummer, lo, hi
        self.schalter, self.umgekehrt, self.einheit = schalter, umgekehrt, einheit
        self.h.services.async_register(nummer.split(".")[0], "set_value", self._setn)
        for s in ("turn_on", "turn_off"):
            self.h.services.async_register("switch", s, self._sw)
        self.zahl(lo)
        if schalter:
            self.st.async_set("switch.sw", "off")
        self.world(0, 50, 0)
        daten = {"output": nummer, "battery": "sensor.ak", "grid_inverted": umgekehrt}
        if schalter:
            daten["switch"] = "switch.sw"
        if solar:
            daten["solar"] = "sensor.pv"
        if netz:
            daten["grid"] = "sensor.nz"
        self.entry = MockConfigEntry(
            domain=DOMAIN, title="Speicher", data=daten, options={**GRENZEN, **(grenzen or {})})
        self.entry.add_to_hass(self.h)
        assert await self.h.config_entries.async_setup(self.entry.entry_id)
        await self.settle()
        # Integration registriert eigene number- und switch-Dienste: unsere Geräte einhängen
        for d, dienst, ziel in (("number", "set_value", self._setn), ("switch", "turn_on", self._sw),
                                ("switch", "turn_off", self._sw)):
            self._weiche(d, dienst, ziel)
        return self

    def _weiche(self, d, dienst, ziel):
        """Aufrufe für simulierte Geräte abzweigen, der Rest geht an Home Assistant."""
        original = self.h.services._services[d][dienst]
        original_ziel = original.job.target

        async def weiche(call):
            ids = call.data.get("entity_id")
            ids = [ids] if isinstance(ids, str) else ids
            if ids in ([self.nummer], ["switch.sw"]):
                await ziel(call)
            else:
                e = self.h.data["entity_components"][d].get_entity(ids[0])
                if d == "number":
                    await e.async_set_native_value(call.data["value"])
                else:
                    await getattr(e, f"async_{dienst}")()

        assert original_ziel
        self.h.services.async_register(d, dienst, weiche)

    def zahl(self, v):
        self.st.async_set(self.nummer, str(v), {"min": self.lo, "max": self.hi})

    async def _setn(self, c):
        self.calls.append(c.data["value"])
        assert self.lo <= c.data["value"] <= self.hi
        if self.fehler:
            raise HomeAssistantError("keine Verbindung")
        if not self.taub:
            self.zahl(c.data["value"])

    async def _sw(self, c):
        self.calls.append("ein" if c.service == "turn_on" else "aus")
        self.st.async_set("switch.sw", c.service[5:])

    def world(self, nz=None, ak=None, pv=None):
        """Netzbezug in W, unabhängig davon, wie der Zähler ihn meldet."""
        kw = 1000 if self.einheit == "kW" else 1
        a = {"unit_of_measurement": self.einheit}
        if nz is not None:
            self.st.async_set("sensor.nz", str(nz * (-1 if self.umgekehrt else 1) / kw), a)
        if ak is not None:
            self.st.async_set("sensor.ak", str(ak))
        if pv is not None:
            self.st.async_set("sensor.pv", str(pv / kw), a)

    async def settle(self):
        await self.h.async_block_till_done(wait_background_tasks=True)

    async def tick(self, sek=60):
        """Zeit in echten 5-Sekunden-Schritten vergehen lassen."""
        for _ in range(max(1, sek // 5)):
            self.fz.tick(timedelta(seconds=5))
            async_fire_time_changed(self.h)
            await self.settle()

    async def until(self, hh, mm=0):
        jetzt = dt_util.now()
        t = jetzt.replace(hour=hh, minute=mm, second=0, microsecond=0)
        self.fz.move_to((t + timedelta(days=t <= jetzt)).astimezone(UTC))
        async_fire_time_changed(self.h)
        await self.settle()

    def id(self, k):
        return self.status.attributes["entities"][k]

    async def setze(self, k, v):
        """Wie in der Oberfläche: über den passenden Dienst der Entität."""
        d = self.id(k).split(".")[0]
        dienst, daten = {"number": ("set_value", {"value": v}), "select": ("select_option", {"option": v}),
                         "time": ("set_value", {"time": v}), "button": ("press", {}),
                         "switch": ("turn_on" if v else "turn_off", {})}[d]
        await self.h.services.async_call(d, dienst, {"entity_id": self.id(k), **daten}, blocking=True)
        await self.settle()

    def wert(self, k):
        return self.st.get(self.id(k)).state

    @property
    def status(self):
        return self.st.get("sensor.speicher_status")

    @property
    def watt(self):
        if self.schalter and self.st.get("switch.sw").state != "on":
            return 0
        return int(float(self.st.get(self.nummer).state))

    def gerufen(self):
        c, self.calls = self.calls, []
        return c


@pytest.fixture
def haus(hass, freezer, hass_client_no_auth):
    return Haus(hass, freezer)
