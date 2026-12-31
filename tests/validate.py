"""Lädt Paket und Blueprint in Home Assistant und prüft die Regelung.

Geräte sind simuliert, die Uhr wird mit freezegun vorgestellt.
Mit dem Argument "en" wird die englische Fassung geprüft.
"""

import asyncio
import datetime as D
import random
import re
import shutil
import sys
import tempfile
from pathlib import Path

import aiohasupervisor  # noqa: F401  vor freezegun laden
import freezegun
import homeassistant.util.dt as dt
from homeassistant import config as ha_config, loader
from homeassistant.config_entries import ConfigEntries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    area_registry,
    category_registry,
    condition,
    device_registry,
    entity,
    entity_registry,
    floor_registry,
    issue_registry,
    label_registry,
    restore_state,
    trigger,
)
from homeassistant.setup import async_setup_component

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import englisch  # noqa: E402

EN = "en" in sys.argv[1:]
BASIS = ROOT / ("en" if EN else "de")
WAHL = {"Aus": "Off", "Fester Wert": "Fixed value", "Zeitplan": "Schedule", "Automatik": "Automatic"}
KARTE = "www/battery-feed-in-card.js"
P = "bfc_"
bad = 0


def ck(name, soll, ist, zusatz=""):
    global bad
    ok = ist == soll
    bad += not ok
    print("OK    " if ok else "FEHLER", name, ist, "" if ok else f"erwartet {soll}", "|", zusatz)


def dateien():
    """Gleiche Versionsnummer überall, Symbole und Übersetzungen vollständig."""
    global bad
    muster = {
        KARTE: r'VERSION = "([\d.]+)"',
        "de/packages/battery_feed_in.yaml": r"# Version ([\d.]+)",
        "de/" + englisch.BP: r"Version ([\d.]+)",
        "README.md": r"\*\*Version ([\d.]+)",
        "README.de.md": r"\*\*Version ([\d.]+)",
        "CHANGELOG.md": r"## ([\d.]+)",
    }
    lies = lambda f: (ROOT / f).read_text(encoding="utf-8")
    v = {f: re.search(m, lies(f)).group(1) for f, m in muster.items()}
    ck("Versionen gleich", 1, len(set(v.values())), v)
    karte, demo = lies(KARTE), lies("demo/index.html")
    ck("Demo kennt alle Symbole", [], [i for i in set(re.findall(r"mdi:([a-z0-9-]+)", karte)) if f'"{i}":' not in demo])
    tabelle = re.search(r"const EN = \{\n(.*?)\n\};", karte, re.S).group(1)
    kennt = set(re.findall(r'^  "([^"]+)": "', tabelle, re.M))
    ck("Karte vollständig übersetzt", set(), set(re.findall(r'\b(?:t|T|_t)\(\s*"([^"]+)"', karte)) - kennt)
    ck("en/ aktuell und übersetzt", 0, englisch.pruefe())


async def start(config_dir: str) -> HomeAssistant:
    hass = HomeAssistant(config_dir)
    loader.async_setup(hass)
    entity.async_setup(hass)
    hass.config_entries = ConfigEntries(hass, {})
    for registry in (
        area_registry,
        category_registry,
        device_registry,
        entity_registry,
        floor_registry,
        issue_registry,
        label_registry,
        restore_state,
    ):
        await registry.async_load(hass)
    await trigger.async_setup(hass)
    await condition.async_setup(hass)
    config = await ha_config.async_hass_config_yaml(hass)
    for domain in (
        "homeassistant",
        "input_number",
        "input_datetime",
        "input_select",
        "input_boolean",
        "input_text",
        "script",
        "automation",
    ):
        if not await async_setup_component(hass, domain, config):
            raise RuntimeError(f"{domain} konnte nicht geladen werden")
    await hass.async_block_till_done()
    return hass


class Haus:
    """Home Assistant mit einem simulierten Speicher."""

    def __init__(self, fz, nummer="number.nu", lo=0, hi=800, schalter=False, solar=True,
                 netz=True, umgekehrt=False, einheit="W", schnell=True, erweitert=""):
        self.__dict__.update(locals())
        self.calls, self.taub = [], False

    async def __aenter__(self):
        tmp = Path(tempfile.mkdtemp())
        for f in ("packages", "blueprints"):
            shutil.copytree(BASIS / f, tmp / f)
        if self.schnell:
            b = tmp / englisch.BP
            b.write_text(b.read_text().replace("seconds: 5\n", "milliseconds: 1\n"))
        if self.erweitert:
            (tmp / "packages/eigene.yaml").write_text(self.erweitert)
        felder = {"output_number": self.nummer, "battery_sensor": "sensor.ak"}
        if self.schalter:
            felder["output_switch"] = "switch.sw"
        if self.solar:
            felder["solar_sensor"] = "sensor.pv"
        if self.netz:
            felder["grid_sensor"] = "sensor.nz"
        if self.umgekehrt:
            felder["grid_inverted"] = "true"
        (tmp / "configuration.yaml").write_text(
            "homeassistant:\n  time_zone: Europe/Vienna\n  packages: !include_dir_named packages\n"
            + "automation t:\n  - id: t\n    alias: E\n    use_blueprint:\n"
            "      path: battery_feed_in/battery_feed_in.yaml\n      input: {"
            + ", ".join(f"{k}: {v}" for k, v in felder.items())
            + "}\n"
        )
        self.h = h = await start(str(tmp))
        self.st = h.states
        if self.nummer.startswith("number."):
            h.services.async_register("number", "set_value", self._setn)
            self.zahl(self.lo)

        async def sw(c):
            self.calls.append("ein" if c.service == "turn_on" else "aus")
            self.st.async_set("switch.sw", c.service[5:])

        for s in ("turn_on", "turn_off"):
            h.services.async_register("switch", s, sw)
        self.st.async_set("switch.sw", "off")
        self.world(0, 50, 0)
        await h.async_start()
        await h.async_block_till_done()
        return self

    async def __aexit__(self, *_):
        await self.h.async_stop(force=True)

    def zahl(self, v):
        self.st.async_set(self.nummer, str(v), {"min": self.lo, "max": self.hi})

    async def _setn(self, c):
        self.calls.append(c.data["value"])
        assert self.lo <= c.data["value"] <= self.hi, c.data
        if not self.taub:
            self.zahl(c.data["value"])

    def world(self, nz=None, ak=None, pv=None):
        """Netzbezug in W, unabhängig davon, wie der Zähler ihn meldet."""
        f = (-1 if self.umgekehrt else 1) / (1000 if self.einheit == "kW" else 1)
        a = {"unit_of_measurement": self.einheit}
        if nz is not None:
            self.st.async_set("sensor.nz", str(nz * f), a)
        if ak is not None:
            self.st.async_set("sensor.ak", str(ak))
        if pv is not None:
            self.st.async_set("sensor.pv", str(pv / (1000 if self.einheit == "kW" else 1)), a)

    async def settle(self):
        for _ in range(6):
            await asyncio.sleep(0.004)
            await self.h.async_block_till_done()

    async def tick(self, sek=60, n=1):
        for _ in range(n):
            self.fz.tick(D.timedelta(seconds=sek))
            await self.h.services.async_call("automation", "trigger", {"entity_id": "automation.e"}, blocking=True)
            await self.settle()

    async def num(self, k, v):
        await self.h.services.async_call(
            "input_number", "set_value", {"entity_id": f"input_number.{P}{k}", "value": v}, blocking=True)
        await self.settle()

    async def sel(self, k, v):
        await self.h.services.async_call(
            "input_select", "select_option",
            {"entity_id": f"input_select.{P}{k}", "option": WAHL.get(v, v) if EN else v}, blocking=True)
        await self.settle()

    async def until(self, hh, mm=0):
        jetzt = dt.now()
        t = jetzt.replace(hour=hh, minute=mm, second=0)
        t += D.timedelta(days=t <= jetzt)
        self.fz.move_to(t.astimezone(D.timezone.utc))
        for x in ("sensor.nz", "sensor.ak", "sensor.pv"):
            s = self.st.get(x)
            self.st.async_set(x, s.state, s.attributes, force_update=True)

    @property
    def watt(self):
        if self.schalter and self.st.get("switch.sw").state != "on":
            return 0
        return int(float(self.st.get(self.nummer).state))

    @property
    def status(self):
        return self.st.get(f"input_text.{P}status").state

    def wert(self, k):
        return float(self.st.get(f"input_number.{P}{k}").state)

    def ck(self, name, soll, ist=None):
        ck(name, soll, self.watt if ist is None else ist, self.status)

    def ckc(self, name, soll):
        ck(name, soll, list(self.calls), self.status)
        self.calls.clear()


async def mit_schalter(fz):
    """Speicher wie die Anker E1600: Schalter, mindestens 100 W, träge."""
    print("\n== Speicher mit Schalter, 100 bis 800 W")
    async with Haus(fz, lo=100, schalter=True) as x:
        await x.num("interval", 120)
        ck("Startwerte", [50, 800, 10, 30, 0, 800, 150, 50], [x.wert(k) for k in (
            "device_min", "device_max", "device_step", "target_4", "min_4", "max_4", "pv_min", "pv_off")])
        await x.num("device_min", 100)
        await x.num("pv_min", 0)
        await x.tick()
        x.ckc("Pause greift nicht ein", [])
        await x.sel("mode", "Fester Wert")
        await x.tick()
        x.ckc("Fester Wert 200", ["ein", 200])
        await x.tick(n=15)
        x.ckc("kein erneutes Senden", [])
        await x.num("fixed", 150)
        x.ckc("Senken sofort", [150])
        await x.num("fixed", 300)
        x.ckc("Erhöhen wartet", [])
        await x.tick()
        x.ckc("Erhöhen nach 1 min", [300])
        await x.num("fixed", 50)
        x.ckc("unter Geräteminimum wird angehoben", [100])
        await x.num("fixed", 0)
        x.ckc("0 W schaltet aus", ["aus"])
        await x.num("fixed", 200)
        await x.tick()
        x.calls.clear()
        x.taub = True
        await x.num("fixed", 250)
        await x.tick(n=25)
        x.ckc("Gerät übernimmt Wert nicht: alle 10 min", [250] * 3)
        x.taub = False
        await x.num("fixed", 200)
        await x.tick()
        x.calls.clear()
        # Akkuschutz
        x.world(0, 15, 0)
        await x.tick(300)
        x.ckc("Akkusperre", ["aus"])
        x.world(0, 18, 0)
        await x.tick(600)
        x.ckc("Hysterese hält", [])
        x.world(0, 18, 220)
        await x.tick(600)
        x.ckc("Durchleiten 200", ["ein"])
        x.world(0, 18, 137)
        await x.tick(300)
        x.ckc("Durchleiten folgt der Sonne", [130])
        x.world(0, 18, 60)
        await x.tick(300)
        x.ckc("Sonne weg", ["aus"])
        x.world(0, 20, 60)
        await x.tick(300)
        x.ckc("Freigabe bei 20 %", ["ein", 200])
        x.st.async_set("sensor.ak", "unavailable")
        await x.tick(300)
        x.ckc("Ladestand fehlt", [])
        x.world(0, 50, 0)
        # Zeitplan
        await x.sel("mode", "Zeitplan")
        await x.sel("type_2", "Aus")
        for (hh, mm), n in {(6, 0): 200, (8, 55): 200, (9, 0): 0, (17, 0): 250, (22, 0): 100, (3, 0): 100}.items():
            await x.until(hh, mm)
            await x.tick(1)
            await x.tick(59)
            x.ck(f"Zeitplan {hh}:{mm:02}", n)
        # PV-Mindestwert
        await x.sel("mode", "Fester Wert")
        await x.num("fixed", 200)
        await x.until(12)
        x.world(0, 60, 0)
        await x.tick()
        await x.num("pv_min", 150)
        x.ck("PV 0: sofort aus", 0)

        async def folge(pv, n):
            x.world(pv=pv)
            r = []
            for _ in range(n):
                await x.tick()
                r.append(x.watt)
            return r

        ck("1 min: PV 160 ein", [0, 200, 200], await folge(160, 3))
        ck("1 min: PV 20 aus", [200, 0, 0], await folge(20, 3))
        await x.num("pv_delay", 3)
        ck("PV 160: ein nach 3 min", [0, 0, 0, 200, 200], await folge(160, 5))
        ck("PV 90: bleibt ein", {200}, set(await folge(90, 8)))
        await folge(20, 2)
        await folge(90, 1)
        ck("kurze Wolken: bleibt ein", [200, 200], await folge(20, 2))
        ck("PV 20: aus nach 3 min", 0, (await folge(20, 3))[-1])
        ck("PV 100: bleibt aus", {0}, set(await folge(100, 8)))
        await x.until(19)
        x.world(pv=0)
        await x.tick(1)
        await x.tick()
        x.ck("19 Uhr: Akku speist ein", 200)
        await x.until(8)
        await x.tick(1)
        await x.tick()
        x.ck("8 Uhr ohne Sonne: aus", 0)
        x.st.async_set("sensor.pv", "unavailable")
        await x.tick()
        x.ck("PV fehlt: Zustand bleibt", 0)
        await x.sel("mode", "Automatik")
        x.world(400, 60, 0)
        await x.tick(300)
        x.ck("gilt auch in Automatik", 0)
        await x.num("pv_min", 0)
        # Automatik
        await x.num("min", 100)
        x.zahl(200)
        x.st.async_set("switch.sw", "on")
        for name, g, e in (("Bezug 330, höchstens +200", 330, 400), ("Einspeisung -200", -200, 170), ("Toleranz", 45, 170), ("-500: Minimum", -500, 100)):
            x.world(g)
            await x.tick(300)
            x.ck("Automatik " + name, e)
        x.calls.clear()
        x.world(200)
        await x.tick(300)
        x.world(300)
        await x.tick(60)
        x.ckc("Abstand 2 min eingehalten", [270])
        x.zahl(780)
        x.world(500)
        await x.tick(300)
        x.ckc("Maximum", [800])
        x.st.async_set("sensor.nz", "unavailable", timestamp=dt.now().timestamp())
        await x.tick(130)
        x.ckc("Smartmeter kurz weg: halten", [])
        await x.tick(400)
        x.ckc("Smartmeter lange weg: Minimum", [100])
        x.st.async_set("switch.sw", "unavailable")
        await x.tick(300)
        x.ckc("Gerät offline", [])
        x.st.async_set("switch.sw", "on")
        await x.sel("mode", "Aus")
        x.ckc("Aus", ["aus"])


async def ohne_schalter(fz):
    """Speicher, der auf 0 W gestellt werden kann, z. B. mit einem Ausgangslimit."""
    print("\n== Speicher ohne Schalter, 0 bis 1200 W")
    async with Haus(fz, hi=1200) as x:
        await x.num("pv_min", 0)
        await x.num("interval", 10)
        await x.sel("mode", "Fester Wert")
        await x.tick()
        x.ckc("Fester Wert 200, ohne Schalter", [200])
        await x.num("fixed", 1000)
        await x.tick()
        x.ckc("auf größte Leistung begrenzt", [800])
        await x.num("device_max", 1200)
        await x.tick()
        x.ckc("größte Leistung angehoben", [1000])
        await x.num("device_max", 5000)
        await x.num("fixed", 3000)
        await x.tick()
        x.ckc("Grenze der Entität gilt immer", [1200])
        await x.num("device_step", 50)
        await x.num("fixed", 130)
        x.ckc("Schrittweite 50", [150])
        await x.num("device_step", 10)
        x.ckc("Schrittweite 10", [130])
        await x.num("fixed", 0)
        x.ckc("0 W statt Schalter", [0])
        await x.sel("mode", "Aus")
        await x.tick(n=3)
        x.ckc("Aus: nichts mehr zu tun", [])
        # Automatik mit Minimum 0
        await x.sel("mode", "Automatik")
        x.world(530, 60, 300)
        await x.num("step", 5000)
        await x.tick()
        x.ck("Automatik in einem Schritt", 500)
        x.world(-480)
        await x.tick()
        x.ck("kaum Verbrauch: ganz aus", 0)
        x.world(60)
        await x.tick()
        x.ck("30 W nötig, Gerät kann ab 50", 50)
        x.world(10)
        await x.tick()
        x.ck("bleibt bei 50", 50)
        x.st.async_set("number.nu", "unavailable")
        x.calls.clear()
        await x.tick(n=3)
        x.ckc("Gerät offline", [])


async def besondere(fz):
    print("\n== Zähler in kW mit umgekehrtem Vorzeichen, ohne Solarsensor")
    async with Haus(fz, umgekehrt=True, einheit="kW", solar=False) as x:
        await x.sel("mode", "Automatik")
        x.world(230, 60)
        await x.tick(300)
        x.ck("Bezug 230 W richtig gelesen", 200)
        x.world(-120)
        await x.tick(300)
        x.ck("Einspeisung 120 W richtig gelesen", 50)
        x.world(400, 15)
        await x.tick(600)
        x.ck("Akkuschutz ohne Solarsensor", 0)
    print("\n== Ohne Smartmeter, PV in kW")
    async with Haus(fz, netz=False, einheit="kW") as x:
        x.world(0, 60, 400)
        await x.sel("mode", "Fester Wert")
        await x.until(12)
        await x.tick(n=3)
        x.ck("PV-Mindestwert mit kW", 200)
        await x.sel("mode", "Automatik")
        await x.tick(300)
        x.ck("Automatik gibt Minimum 0", 0)
        ck("Status nennt den Grund", True, x.status.endswith("no smart meter" if EN else "ohne Smartmeter"), x.status)
        await x.num("min", 120)
        await x.tick(300)
        x.ck("Automatik gibt Minimum 120", 120)
    print("\n== Ausgang über input_number")
    ext = "input_number:\n  speicher:\n    min: 0\n    max: 800\n    step: 1\n"
    async with Haus(fz, nummer="input_number.speicher", erweitert=ext) as x:
        await x.num("pv_min", 0)
        await x.sel("mode", "Fester Wert")
        await x.tick()
        x.ck("Fester Wert", 200)
        await x.sel("mode", "Aus")
        x.ck("Aus", 0)


async def abschnitte(fz):
    print("\n== Automatik je Abschnitt")
    async with Haus(fz) as x:
        await x.num("pv_min", 0)
        await x.num("step", 5000)
        await x.num("target", 40)
        await x.num("max", 700)
        await x.h.services.async_call("script", "bfc_copy_automatic", blocking=True)
        await x.settle()
        ck("Werte kopiert", [40, 0, 700] * 4, [x.wert(f"{k}_{i}") for i in range(1, 5) for k in ("target", "min", "max")])
        for i, (ziel, hi) in enumerate(((0, 300), (100, 800)), 2):
            await x.num(f"target_{i}", ziel)
            await x.num(f"max_{i}", hi)
            await x.sel(f"type_{i}", "Automatik")
        await x.sel("mode", "Zeitplan")
        for stunde, soll in ((10, 300), (18, 700)):
            await x.until(stunde)
            x.zahl(400)
            x.world(400, 60, 300)
            await x.tick(300)
            x.ck(f"Abschnitt {stunde} Uhr", soll)


async def tag(fz):
    """Halber Tag mit wechselnder Last, Gerät reagiert innerhalb von 10 s."""
    print("\n== 12 h Automatik")
    for abstand, takt in ((20, 10), (120, 60)):
        async with Haus(fz) as x:
            await x.num("pv_min", 0)
            await x.num("step", 5000)
            await x.num("interval", abstand)
            await x.sel("mode", "Automatik")
            random.seed(1)
            bezug = ein = n = last_summe = 0
            for m in range(12 * 3600 // takt if takt == 60 else 3 * 3600 // takt):
                t = m * takt // 60
                last = 180 + (120 if (t // 17) % 2 else 0) + (900 if t % 97 < 4 else 0) + random.randint(-15, 15)
                g = last - x.watt
                bezug += max(g, 0) * takt / 3600
                ein += max(-g, 0) * takt / 3600
                last_summe += last * takt / 3600
                x.world(g, 60, 300)
                x.calls.clear()
                await x.tick(takt)
                n += len(x.calls)
            print(f"Abstand {abstand} s: Last {last_summe:.0f} Wh, Bezug {bezug:.0f} Wh, eingespeist {ein:.0f} Wh, Befehle {n}")
            ck("Last wird überwiegend gedeckt", True, bezug < last_summe * 0.5)


async def echtzeit():
    """Ohne vorgestellte Uhr: Der 10-s-Takt darf die Messung nicht abbrechen."""
    print("\n== Echtzeit, 40 s")
    async with Haus(None, schnell=False) as x:
        await x.num("pv_min", 0)
        await x.num("interval", 10)
        await x.num("average", 20)
        x.world(330, 60, 300)
        await x.sel("mode", "Automatik")
        await asyncio.sleep(40)
        ck("Messung über 20 s läuft durch", True, bool(x.calls), x.calls)


async def alle(fz):
    for f in (mit_schalter, ohne_schalter, besondere, abschnitte, tag):
        await f(fz)


if __name__ == "__main__":
    if "--nur-regelung" not in sys.argv:
        dateien()
    asyncio.run(echtzeit())
    with freezegun.freeze_time("2026-12-28 11:00:00", ignore=["asyncio"]) as fz:
        asyncio.run(alle(fz))
    print("\nFehler:", bad)
    sys.exit(bad > 0)
