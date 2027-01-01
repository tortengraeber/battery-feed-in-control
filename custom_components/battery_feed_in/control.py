"""Die Regeln der Einspeisung, ohne Bezug zu Home Assistant.

`decide` bekommt Einstellungen, Merker und Messwerte und sagt, was eingespeist
werden soll und ob jetzt ein Befehl nötig ist.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from math import floor

Einstellungen = dict[str, float | str | bool]
# So oft wird gemessen und entschieden, in Sekunden
TAKT = 5


@dataclass(slots=True)
class Merker:
    """Zustand, der über Durchgänge und Neustarts erhalten bleibt."""

    locked: bool = False
    solar_ok: bool = False
    solar_since: float = 0
    last_command: float = 0
    last_setpoint: int = -1


@dataclass(slots=True)
class Messung:
    """Was die Geräte gerade melden. None heißt: kein Wert."""

    now: datetime
    ready: bool
    output: float | None
    output_min: float
    output_max: float
    # None: Der Speicher hat keinen Schalter
    switch: bool | None
    soc: float | None
    has_solar: bool
    solar: float | None
    has_grid: bool
    grid_ok: bool
    # Länger als 5 Minuten keine Werte
    grid_lost: bool
    # (Zeitstempel, Netzbezug in W)
    grid: list[tuple[float, float]] = field(default_factory=list)


@dataclass(slots=True)
class Entscheidung:
    """Ergebnis eines Durchgangs."""

    state: str
    kind: str = "pause"
    section: int | None = None
    setpoint: int = 0
    # Was nach diesem Durchgang gilt und was später noch kommt
    power: int = 0
    pending: int | None = None
    send: bool = False
    off_value: float = 0
    solar_only: bool = False
    meter: str = "ok"


def _sekunden(zeit: str) -> int:
    h, m, s = (*str(zeit).split(":"), "0", "0")[:3]
    return int(h) * 3600 + int(m) * 60 + int(float(s))


def _klemme(unten: float, oben: float, wert: float) -> float:
    return max(unten, min(oben, wert))


def _runde(wert: float, raster: float) -> float:
    return floor(wert / raster + 0.5) * raster


def abschnitt(e: Einstellungen, jetzt: int) -> int:
    """Abschnitt mit dem spätesten Beginn vor jetzt, sonst der letzte von gestern."""
    starts = [(_sekunden(e[f"start_{i}"]), -i) for i in (1, 2, 3, 4)]
    vorher = [s for s in starts if s[0] <= jetzt]
    return -max(vorher or starts)[1]


def decide(
    e: Einstellungen, z: Merker, m: Messung, manual: frozenset[str] = frozenset()
) -> Entscheidung:
    """Berechnet den Sollwert. Die Merker für Akku und Sonne werden fortgeschrieben."""
    ts = m.now.timestamp()
    jetzt = m.now.hour * 3600 + m.now.minute * 60 + m.now.second
    plan = e["mode"] == "schedule"
    nr = abschnitt(e, jetzt) if plan else None
    art = e[f"type_{nr}"] if plan else e["mode"]
    zusatz = f"_{nr}" if plan else ""
    netz = "ok" if m.grid_ok else "missing" if m.has_grid else "none"

    if art == "pause":
        return Entscheidung("paused", art, nr, meter=netz)
    if not m.ready:
        return Entscheidung("unavailable_source", art, nr, meter=netz)

    # Akkusperre mit Hysterese. Ohne Ladestand bleibt der letzte Zustand.
    if m.soc is not None:
        if m.soc <= e["battery_min"]:
            z.locked = True
        elif m.soc >= min(100, e["battery_min"] + e["battery_release"]):
            z.locked = False

    # PV-Mindestwert: schaltet erst um, wenn die Wartezeit lang Ruhe ist
    ein_ab = e["pv_min"] if m.has_solar else 0
    aus_unter = min(ein_ab, e["pv_off"])
    if m.solar is None:
        z.solar_since = 0
    elif manual & {"pv_min", "pv_off"}:
        z.solar_ok, z.solar_since = m.solar >= ein_ab, 0
    elif m.solar < aus_unter if z.solar_ok else m.solar >= ein_ab:
        z.solar_since = z.solar_since or ts
        if ts - z.solar_since >= e["pv_delay"] * 60:
            z.solar_ok, z.solar_since = not z.solar_ok, 0
    else:
        z.solar_since = 0
    a, b = _sekunden(e["pv_from"]), _sekunden(e["pv_until"])
    fenster = a == b or (a <= jetzt < b if a < b else jetzt >= a or jetzt < b)
    keine_sonne = ein_ab > 0 and fenster and not z.solar_ok

    # Ist-Wert und Grenzen. Die Geräte-Entität hat Vorrang vor eigenen Werten.
    aus_wert = max(0, m.output_min)
    ein = m.switch if m.switch is not None else (m.output or 0) > aus_wert
    ist = (m.output or 0) if ein else 0
    raster = max(1, e["device_step"])
    unten = max(1, e["device_min"], m.output_min)
    oben = max(unten, min(e["device_max"], m.output_max))
    reicht = (
        m.solar is not None
        and bool(e["passthrough"])
        and m.solar >= max(unten, e["passthrough_min"] - (50 if ein else 0))
    )
    seit = abs(ts - z.last_command)
    abstand = e["interval"]

    # Wunsch der Betriebsart
    if art == "off":
        wunsch = 0.0
    elif art == "fixed":
        watt = e[f"power_{nr}" if plan else "fixed"]
        wunsch = _klemme(unten, oben, _runde(watt, raster)) if watt > 0 else 0
    else:
        hoechstens = _klemme(unten, oben, e[f"max{zusatz}"])
        minimum = e[f"min{zusatz}"]
        # Minimum 0 W: Die Automatik darf ganz abschalten
        mindestens = _klemme(unten, hoechstens, minimum) if minimum > 0 else 0
        # Erst warten, bis das Gerät reagiert hat, dann mitteln
        ab = max(ts - e["average"], z.last_command + abstand if seit == ts - z.last_command else 0)
        werte = [w for t, w in m.grid if t >= ab - 0.5]
        if not e["average"]:
            werte = werte[-1:]
        # Nach einem Neustart oder Ausfall erst genug Werte sammeln
        voll = bool(werte) and len(werte) * TAKT >= e["average"]
        faellig = seit >= abstand + e["average"] - 1
        if m.grid_lost:
            wunsch = mindestens
        elif not (voll and m.grid_ok and (faellig or manual)):
            wunsch = _klemme(mindestens, hoechstens, ist)
        else:
            abweichung = sum(werte) / len(werte) - e[f"target{zusatz}"]
            neu = ist
            if abs(abweichung) > e["tolerance"]:
                neu = _runde(ist + min(e["step"], abweichung), raster)
            neu = min(hoechstens, neu)
            if neu >= unten or mindestens > 0:
                wunsch = max(mindestens, neu)
            else:
                wunsch = unten if neu * 2 >= unten else 0

    # Bei Akkusperre höchstens so viel abgeben, wie die Sonne liefert
    if keine_sonne:
        soll = 0
    elif not z.locked or wunsch == 0:
        soll = int(wunsch)
    elif reicht:
        soll = int(max(unten, min(wunsch, floor(m.solar / raster) * raster)))
    else:
        soll = 0

    if soll == 0:
        noetig = ein
    else:
        noetig = not ein or (m.output is not None and m.output != soll)

    # Mindestabstände in Sekunden, schont Akku und Cloud
    if manual:
        warten = min(40, abstand) if soll > ist else 0
    elif soll == z.last_setpoint:
        # Das Gerät hat den Wert nicht übernommen
        warten = min(600, max(60, abstand * 5))
    elif z.locked and (soll == 0) == ein:
        warten = max(300, abstand)
    elif art == "automatic" or z.locked:
        warten = abstand
    else:
        warten = min(40, abstand)
    senden = noetig and seit >= warten - 1

    if art == "off":
        state = "off"
    elif keine_sonne and wunsch > 0:
        state = "waiting_for_sun"
    elif z.locked and soll == 0 and wunsch > 0:
        state = "battery_locked"
    elif soll == 0:
        state = "idle"
    else:
        state = "solar_only" if z.locked else "feeding"
    return Entscheidung(
        state,
        art,
        nr,
        setpoint=soll,
        power=int(soll if senden or not noetig else ist),
        pending=soll if noetig and not senden else None,
        send=senden,
        off_value=aus_wert,
        solar_only=z.locked and soll > 0,
        meter=netz,
    )
