"""Liest die Geräte, wendet die Regeln an und sendet die Befehle."""

from __future__ import annotations

import asyncio
import logging
import math
from collections import deque
from dataclasses import asdict
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_OFF,
    STATE_ON,
    UnitOfPower,
)
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BATTERY,
    CONF_GRID,
    CONF_GRID_INVERTED,
    CONF_OUTPUT,
    CONF_SOLAR,
    CONF_SWITCH,
    DOMAIN,
    SECTIONS,
    startwerte,
)
from .control import TAKT, Entscheidung, Merker, Messung, decide

_LOGGER = logging.getLogger(__name__)
# So lange braucht ein Speicher nach dem Einschalten, bis er eine Vorgabe annimmt
NACH_EINSCHALTEN = 5
ZEITLIMIT = 30
NETZ_WEG_NACH = 300

type FeedInConfigEntry = ConfigEntry[FeedInController]


def speicher(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    """Ablage für Einstellungen und Merker."""
    return Store(hass, 1, f"{DOMAIN}.{entry_id}")


class FeedInController:
    """Steuert einen Speicher."""

    def __init__(self, hass: HomeAssistant, entry: FeedInConfigEntry) -> None:
        """Merkt sich den Konfigurationseintrag."""
        self.hass = hass
        self.entry = entry
        self.settings = startwerte()
        self.memory = Merker()
        self.decision = Entscheidung("paused")
        self.entities: dict[str, str] = {}
        self._store = speicher(hass, entry.entry_id)
        self._listeners: list[CALLBACK_TYPE] = []
        self._grid: deque[tuple[float, float]] = deque(maxlen=12)
        self._grid_ts = 0.0
        self._task: asyncio.Task[None] | None = None
        self._nachholen: set[str] = set()
        self._stop: CALLBACK_TYPE | None = None

    # ---------- Ablauf ----------

    async def async_load(self, erste_werte: dict[str, float]) -> None:
        """Lädt gespeicherte Werte, beim ersten Mal die aus der Einrichtung."""
        daten = await self._store.async_load()
        if daten is None:
            self.settings.update(erste_werte)
            self._save()
            return
        alt = daten.get("settings", {})
        self.settings.update({k: v for k, v in alt.items() if k in self.settings})
        merker = daten.get("memory", {})
        self.memory = Merker(**{k: v for k, v in merker.items() if k in asdict(Merker())})

    @callback
    def async_start(self) -> None:
        """Startet den Takt."""
        self._grid_ts = dt_util.utcnow().timestamp()
        self._stop = async_track_time_interval(
            self.hass, self._tick, timedelta(seconds=TAKT), name=f"{DOMAIN} {self.entry.title}"
        )
        self._tick()
        # Ab hier kennt der Status alle Entitäten
        self._melden()

    async def async_stop(self) -> None:
        """Hält an und sichert alle Werte."""
        if self._stop:
            self._stop()
            self._stop = None
        if self._task and not self._task.done():
            self._task.cancel()
            await asyncio.gather(self._task, return_exceptions=True)
        await self._store.async_save(self._daten())

    def _daten(self) -> dict[str, Any]:
        return {"settings": dict(self.settings), "memory": asdict(self.memory)}

    def _save(self) -> None:
        self._store.async_delay_save(self._daten, 5)

    @callback
    def async_add_listener(self, ruf: CALLBACK_TYPE) -> CALLBACK_TYPE:
        """Meldet Änderungen an die Entitäten."""
        self._listeners.append(ruf)
        return lambda: self._listeners.remove(ruf)

    @callback
    def async_register(self, key: str, entity_id: str | None) -> None:
        """Merkt sich, wie die Entität heißt, auch nach dem Umbenennen."""
        if entity_id:
            self.entities[key] = entity_id
        else:
            self.entities.pop(key, None)
        if self._stop:
            self._melden()

    @callback
    def _melden(self) -> None:
        for ruf in list(self._listeners):
            ruf()

    # ---------- Einstellungen ----------

    @callback
    def async_set(self, **werte: float | str | bool) -> None:
        """Übernimmt Eingaben und wendet sie sofort an."""
        neu = {k: v for k, v in werte.items() if self.settings[k] != v}
        if not neu:
            return
        self.settings.update(neu)
        self._save()
        self._melden()
        self._auswerten(frozenset(neu))

    @callback
    def async_reset(self) -> None:
        """Startwerte setzen. Die Grenzen des Geräts bleiben, die Betriebsart pausiert."""
        geraet = {k: v for k, v in self.settings.items() if k.startswith("device_")}
        self.async_set(**{**startwerte(), **geraet})

    @callback
    def async_copy_automatic(self) -> None:
        """Werte der Betriebsart Automatik in alle Abschnitte kopieren."""
        self.async_set(
            **{f"{k}_{i}": self.settings[k] for k in ("target", "min", "max") for i in SECTIONS}
        )

    # ---------- Messwerte ----------

    def _zahl(self, entity_id: str | None) -> float | None:
        zustand = self.hass.states.get(entity_id) if entity_id else None
        try:
            wert = float(zustand.state) if zustand else math.nan
        except ValueError:
            return None
        return wert if math.isfinite(wert) else None

    def _watt(self, entity_id: str | None) -> float | None:
        wert = self._zahl(entity_id)
        if wert is None:
            return None
        einheit = self.hass.states.get(entity_id).attributes.get(ATTR_UNIT_OF_MEASUREMENT)
        return wert * 1000 if einheit == UnitOfPower.KILO_WATT else wert

    def _messen(self) -> Messung:
        quelle = self.entry.data
        ausgang = self.hass.states.get(quelle[CONF_OUTPUT])
        wert = self._zahl(quelle[CONF_OUTPUT])
        attr = ausgang.attributes if ausgang else {}
        schalter = None
        bereit = wert is not None
        if schalter_id := quelle.get(CONF_SWITCH):
            zustand = self.hass.states.get(schalter_id)
            bereit = zustand is not None and zustand.state in (STATE_ON, STATE_OFF)
            schalter = bereit and zustand.state == STATE_ON
        netz = self._watt(quelle.get(CONF_GRID))
        return Messung(
            now=dt_util.now(),
            ready=bereit,
            output=wert,
            output_min=float(attr.get("min") or 0),
            output_max=float(attr.get("max") or 800),
            switch=schalter,
            soc=self._zahl(quelle.get(CONF_BATTERY)),
            has_solar=bool(quelle.get(CONF_SOLAR)),
            solar=self._watt(quelle.get(CONF_SOLAR)),
            has_grid=bool(quelle.get(CONF_GRID)),
            grid_ok=netz is not None,
            grid_lost=not quelle.get(CONF_GRID)
            or dt_util.utcnow().timestamp() - self._grid_ts > NETZ_WEG_NACH,
            grid=list(self._grid),
        )

    # ---------- Regeln anwenden ----------

    @callback
    def _tick(self, _now: Any = None) -> None:
        netz = self._watt(self.entry.data.get(CONF_GRID))
        if netz is not None:
            ts = dt_util.utcnow().timestamp()
            self._grid.append((ts, -netz if self.entry.data.get(CONF_GRID_INVERTED) else netz))
            self._grid_ts = ts
        self._auswerten(frozenset())

    @callback
    def _auswerten(self, manual: frozenset[str]) -> None:
        if self._task and not self._task.done():
            # Während ein Befehl läuft, gilt die neue Eingabe gleich danach
            self._nachholen |= manual
            return
        vorher = (self.memory.locked, self.memory.solar_ok)
        neu = decide(self.settings, self.memory, self._messen(), manual)
        if (self.memory.locked, self.memory.solar_ok) != vorher:
            self._save()
        geaendert = neu != self.decision or vorher != (self.memory.locked, self.memory.solar_ok)
        self.decision = neu
        if geaendert:
            self._melden()
        if neu.send:
            self._task = self.entry.async_create_background_task(
                self.hass, self._senden(neu), f"{DOMAIN} Befehl"
            )

    async def _rufen(self, entity_id: str, dienst: str, **daten: Any) -> None:
        async with asyncio.timeout(ZEITLIMIT):
            await self.hass.services.async_call(
                entity_id.split(".")[0], dienst, {ATTR_ENTITY_ID: entity_id, **daten}, blocking=True
            )

    async def _senden(self, e: Entscheidung) -> None:
        ausgang, schalter = self.entry.data[CONF_OUTPUT], self.entry.data.get(CONF_SWITCH)
        self.memory.last_command = dt_util.utcnow().timestamp()
        try:
            if schalter and e.setpoint == 0:
                await self._rufen(schalter, "turn_off")
            else:
                if schalter and not self.hass.states.is_state(schalter, STATE_ON):
                    await self._rufen(schalter, "turn_on")
                    await asyncio.sleep(NACH_EINSCHALTEN)
                ziel = e.setpoint or e.off_value
                if self._zahl(ausgang) != ziel:
                    await self._rufen(ausgang, "set_value", value=ziel)
        except asyncio.CancelledError:
            raise
        except TimeoutError:
            _LOGGER.warning("%s: Keine Antwort auf %s W", self.entry.title, e.setpoint)
        except Exception as err:  # noqa: BLE001  fremde Integrationen melden alles Mögliche
            _LOGGER.warning("%s: %s W nicht gesetzt: %s", self.entry.title, e.setpoint, err)
        # Erst zum Schluss merken: Ein abgebrochener Befehl gilt als nicht gesendet
        self.memory.last_setpoint = e.setpoint
        self._save()
        self._task = None
        if self._nachholen:
            manual, self._nachholen = frozenset(self._nachholen), set()
            self._auswerten(manual)


