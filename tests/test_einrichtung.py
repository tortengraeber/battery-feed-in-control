"""Einrichtung, Neustart, Karte und Dateien."""

import json
import re
from pathlib import Path
from unittest.mock import patch

from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.battery_feed_in.const import DOMAIN, startwerte
from custom_components.battery_feed_in.diagnostics import async_get_config_entry_diagnostics

WURZEL = Path(__file__).resolve().parent.parent
ORDNER = WURZEL / "custom_components" / DOMAIN
W = {"unit_of_measurement": "W"}


async def test_einrichten(hass, hass_client_no_auth):
    hass.states.async_set("number.a", "100", {"min": 100, "max": 600, "step": 1, **W})
    hass.states.async_set("sensor.b", "50")
    hass.states.async_set("switch.s", "off")
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert r["type"] is FlowResultType.FORM and r["step_id"] == "user"
    eingabe = {"name": "Keller", "output": "number.a", "battery": "sensor.b", "grid_inverted": False}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], eingabe)
    assert r["errors"] == {"switch": "needs_switch"}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {**eingabe, "switch": "switch.s"})
    assert r["step_id"] == "device"
    grenzen = {str(k): v.config["min"] for k, v in r["data_schema"].schema.items()}
    assert grenzen == {"device_min": 100, "device_max": 100, "device_step": 10}
    vorschlag = {str(k): k.description["suggested_value"] for k in r["data_schema"].schema}
    assert vorschlag == {"device_min": 100, "device_max": 600, "device_step": 10}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {**vorschlag, "device_min": 700})
    assert r["errors"] == {"device_min": "min_above_max"}
    r = await hass.config_entries.flow.async_configure(r["flow_id"], vorschlag)
    assert r["type"] is FlowResultType.CREATE_ENTRY and r["title"] == "Keller"
    await hass.async_block_till_done()
    assert hass.states.get("sensor.keller_status").state == "paused"
    assert hass.states.get("number.keller_device_max").state == "600"
    assert len(hass.states.get("sensor.keller_status").attributes["entities"]) == len(startwerte()) + 4
    # Derselbe Speicher ein zweites Mal
    r = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    r = await hass.config_entries.flow.async_configure(r["flow_id"], {**eingabe, "switch": "switch.s"})
    assert r["type"] is FlowResultType.ABORT and r["reason"] == "already_configured"


async def test_entitaeten_aendern(haus):
    x = await haus.start()
    await x.setze("fixed", 333)
    r = await x.entry.start_reconfigure_flow(x.h)
    assert r["step_id"] == "reconfigure"
    r = await x.h.config_entries.flow.async_configure(
        r["flow_id"], {"output": "number.nu", "battery": "sensor.ak", "grid_inverted": True, "grid": "sensor.nz"})
    assert r["reason"] == "reconfigure_successful"
    await x.settle()
    assert "solar" not in x.status.attributes["sources"] and x.status.attributes["sources"]["grid_inverted"]
    assert float(x.wert("fixed")) == 333


async def test_ladeprioritaet(haus):
    """Freiwillige Angabe, die Karte stellt sie direkt am Speicher ein."""
    x = await haus.start()
    assert "charge_priority" not in x.status.attributes["entities"]
    x.st.async_set("number.prio", "80", {"min": 0, "max": 100, **W})
    r = await x.entry.start_reconfigure_flow(x.h)
    eingabe = {**x.entry.data, "charge_priority": "number.prio"}
    r = await x.h.config_entries.flow.async_configure(r["flow_id"], eingabe)
    assert r["errors"] == {"charge_priority": "needs_percent"}
    x.st.async_set("number.prio", "80", {"min": 0, "max": 100, "unit_of_measurement": "%"})
    r = await x.h.config_entries.flow.async_configure(r["flow_id"], eingabe)
    assert r["reason"] == "reconfigure_successful"
    await x.settle()
    assert x.id("charge_priority") == "number.prio"


async def test_neustart(haus):
    """Einstellungen, Akkusperre und der letzte Befehl bleiben erhalten."""
    x = await haus.start()
    await x.setze("pv_min", 0)
    await x.setze("start_1", "05:30:00")
    await x.setze("passthrough", False)
    await x.setze("mode", "fixed")
    await x.tick()
    x.world(0, 15, 0)
    await x.tick(400)
    assert x.watt == 0
    x.world(0, 18, 0)
    vorher = dict(x.entry.runtime_data.settings)
    assert await x.h.config_entries.async_reload(x.entry.entry_id)
    await x.settle()
    c = x.entry.runtime_data
    assert c.settings == vorher and c.memory.locked and c.memory.last_setpoint == 0
    assert x.wert("start_1") == "05:30:00" and x.wert("passthrough") == "off"
    assert x.status.state == "battery_locked"


async def test_entfernen(haus, hass_storage):
    x = await haus.start()
    await x.setze("fixed", 300)
    await x.h.config_entries.async_reload(x.entry.entry_id)
    key = f"{DOMAIN}.{x.entry.entry_id}"
    assert key in hass_storage
    assert await x.h.config_entries.async_remove(x.entry.entry_id)
    await x.settle()
    assert key not in hass_storage and x.status is None


async def test_zwei_speicher(haus):
    x = await haus.start()
    x.st.async_set("number.zwei", "0", {"min": 0, "max": 400})
    e = MockConfigEntry(domain=DOMAIN, title="Zwei", data={"output": "number.zwei", "battery": "sensor.ak"})
    e.add_to_hass(x.h)
    assert await x.h.config_entries.async_setup(e.entry_id)
    await x.settle()
    a, b = (x.st.get(f"sensor.{n}_status").attributes["entities"] for n in ("speicher", "zwei"))
    assert not set(a.values()) & set(b.values())


async def test_umbenannte_entitaet(haus):
    """Die Karte findet Entitäten auch nach dem Umbenennen."""
    from homeassistant.helpers import entity_registry as er

    x = await haus.start()
    er.async_get(x.h).async_update_entity(x.id("mode"), new_entity_id="select.meine_art")
    await x.settle()
    await x.setze("fixed", 210)
    assert x.id("mode") == "select.meine_art"


async def test_diagnose(haus):
    x = await haus.start()
    d = await async_get_config_entry_diagnostics(x.h, x.entry)
    json.dumps(d)
    assert d["sources"]["output"]["max"] == 800


async def test_karte_wird_geladen(haus, hass_client_no_auth):
    x = await haus.start()
    client = await hass_client_no_auth()
    for pfad in ("battery-feed-in-card.js", "images/house-day.webp"):
        assert (await client.get(f"/{DOMAIN}/{pfad}")).status == 200, pfad
    version = json.loads((ORDNER / "manifest.json").read_text())["version"]
    with patch("homeassistant.components.onboarding.async_is_onboarded", return_value=True):
        seite = await (await client.get("/")).text()
    assert f"/{DOMAIN}/battery-feed-in-card.js?v={version}" in seite
    assert x


def test_dateien():
    """Gleiche Version überall, Übersetzungen und Symbole vollständig."""
    def lies(f):
        return (WURZEL / f).read_text(encoding="utf-8")

    karte = lies(f"custom_components/{DOMAIN}/frontend/battery-feed-in-card.js")
    versionen = {
        json.loads((ORDNER / "manifest.json").read_text())["version"],
        re.search(r'VERSION = "([\d.]+)"', karte)[1],
        re.search(r"\*\*Version ([\d.]+)", lies("README.md"))[1],
        re.search(r"\*\*Version ([\d.]+)", lies("README.de.md"))[1],
        re.search(r"## ([\d.]+)", lies("CHANGELOG.md"))[1],
    }
    assert len(versionen) == 1, versionen
    demo = lies("demo/index.html")
    assert [i for i in set(re.findall(r"mdi:([a-z0-9-]+)", karte)) if f'"{i}":' not in demo] == []
    tabelle = re.search(r"const EN = \{\n(.*?)\n\};", karte, re.S)[1]
    kennt = set(re.findall(r'^  "([^"]+)": "', tabelle, re.M))
    assert set(re.findall(r'\b(?:t|T|_t)\(\s*"([^"]+)"', karte)) <= kennt

    def schluessel(d, pfad=""):
        return {p for k, v in d.items() for p in (schluessel(v, f"{pfad}.{k}") if isinstance(v, dict) else {f"{pfad}.{k}"})}

    de, en = (json.loads((ORDNER / f"translations/{s}.json").read_text()) for s in ("de", "en"))
    assert schluessel(de) == schluessel(en)
