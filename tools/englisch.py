"""Erzeugt den Ordner en/ aus den deutschen Dateien in de/.

    python tools/englisch.py          schreibt en/
    python tools/englisch.py --pruefe meldet veraltete oder unübersetzte Dateien
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BP = "blueprints/automation/battery_feed_in/battery_feed_in.yaml"
DATEIEN = {
    f"de/{d}": f"en/{d}"
    for d in ("packages/battery_feed_in.yaml", BP, "dashboard_card.yaml")
}

# Ganze Zeilen (ohne Einrückung)
ZEILEN = {
    "# Hier muss NICHTS angepasst werden. Alle Werte stellst du in der": "# NOTHING needs to be changed here. You set all values in the",
    "# Oberfläche ein, die Geräte wählst du im Blueprint aus.": "# user interface and select the devices in the blueprint.",
    "# Ein Abschnitt gilt, bis der nächste beginnt (auch über Mitternacht)": "# A section applies until the next one starts (also past midnight)",
    "# In diesem Zeitraum gilt der PV-Mindestwert. Beginn = Ende: ganztägig.": "# The solar minimum applies in this period. Start = end: all day.",
    "# Intern, nicht verändern": "# Internal, do not change",
    "# Automatik im Zeitplan: eigene Werte je Abschnitt": "# Automatic mode in the schedule: separate values per section",
    "# Automatik": "# Automatic mode",
    "# Akku": "# Battery",
    "# Mindest-PV: Einspeisung erst ab dieser Sonnenleistung (0 = nicht prüfen)": "# Solar minimum: feed in only from this solar power (0 = no check)",
    "# Intern: merkt sich, dass die Startwerte schon gesetzt wurden": "# Internal: remembers that the default values were already set",
    "# Startwerte: werden beim ersten Start automatisch einmal gesetzt.": "# Default values: set automatically once on the first start.",
    "# Von Hand gestartet setzt das Skript alles wieder darauf zurück.": "# Run manually, the script resets everything to them.",
    "# Übernimmt die Werte der Betriebsart Automatik in alle vier Abschnitte": "# Copies the values of the automatic mode to all four sections",
    "Oberfläche eingestellt. Hier nur die Geräte-Entitäten auswählen.": "user interface. Only select the device entities here.",
    "Nur für die Automatik nötig. Ohne Smartmeter leer lassen.": "Only needed for the automatic mode. Leave empty without a smart meter.",
    "# Ohne Smartmeter gilt in der Automatik das Minimum": "# Without a smart meter the minimum applies in automatic mode",
    "description: Akkustand in Prozent.": "description: Battery level in percent.",
    "# Neue Eingabe in der Oberfläche bricht einen laufenden Durchgang ab": "# A new input in the user interface cancels the current run",
    "# 1) BETRIEBSART BESTIMMEN": "# 1) DETERMINE THE MODE",
    "# Abschnitt mit dem spätesten Beginn vor jetzt. Gibt es heute noch": "# Section with the latest start before now. If there is none yet",
    "# keinen, läuft der letzte von gestern weiter.": "# today, yesterday's last one continues.",
    "# Automatik im Zeitplan nutzt die Werte ihres Abschnitts": "# Automatic mode in the schedule uses the values of its section",
    "# 3) AKKUSPERRE MIT HYSTERESE": "# 3) BATTERY LOCK WITH HYSTERESIS",
    "# Fehlt der Ladestand, bleibt der letzte Zustand.": "# Without a state of charge the last state is kept.",
    "# Umgeschaltet wird erst, wenn die PV-Leistung die Wartezeit lang": "# Switches only after the solar power has been above or below the",
    "# über bzw. unter der Schwelle liegt. Fehlt sie, bleibt der Zustand.": "# threshold for the whole delay. Without a value the state is kept.",
    "# Sonnenstrom reicht zum Durchleiten? Läuft die Abgabe schon,": "# Enough solar power to pass through? If output is already on,",
    "# gilt eine um 50 W niedrigere Schwelle.": "# the threshold is 50 W lower.",
    "# Nur wenn wieder eine Änderung erlaubt ist.": "# Only if a change is allowed again.",
    "# Bei Akkusperre höchstens so viel abgeben, wie die Sonne liefert": "# While the battery is locked, deliver at most what the sun supplies",
    "# Erst zum Schluss merken: Wird der Durchgang vorher abgebrochen,": "# Remember only at the end: if the run is cancelled before,",
    "# gilt der Befehl als nicht gesendet und wird bald wiederholt.": "# the command counts as not sent and is repeated soon.",
    "# Battery Feed-in Control - Helfer": "# Battery Feed-in Control - helpers",
    "# Ablage: /config/packages/battery_feed_in.yaml": "# Location: /config/packages/battery_feed_in.yaml",
    "# Was der Speicher kann. Die Karte bietet nur Werte in diesen Grenzen an.": "# What the battery system can do. The card only offers values within these limits.",
    "name: \"Battery Feed-in Control (Fest / Zeitplan / Automatik)\"": "name: \"Battery Feed-in Control (fixed / schedule / automatic)\"",
    "Steuert die Einspeisung eines Batteriespeichers, unabhängig vom Hersteller.": "Controls the feed-in of a battery system, independent of the manufacturer.",
    "Alle Werte kommen aus dem Paket \"battery_feed_in.yaml\" und werden in der": "All values come from the package \"battery_feed_in.yaml\" and are set in the",
    "source_url: https://github.com/tortengraeber/battery-feed-in-control/blob/main/de/blueprints/automation/battery_feed_in/battery_feed_in.yaml": "source_url: https://github.com/tortengraeber/battery-feed-in-control/blob/main/en/blueprints/automation/battery_feed_in/battery_feed_in.yaml",
    "name: Ausgangsleistung des Speichers": "name: Output power of the battery system",
    "description: Zahlen-Entität in W, mit der die Einspeiseleistung eingestellt wird.": "description: Number entity in W that sets the feed-in power.",
    "name: Ladestand des Speichers": "name: State of charge",
    "name: Schalter für die Abgabe (optional)": "name: Output switch (optional)",
    "Ein = Speicher gibt Leistung ab. Ohne Schalter wird zum Ausschalten": "On = the battery system delivers power. Without a switch, 0 W is sent",
    "0 W gesendet, das muss die Ausgangsleistung dann zulassen.": "to turn it off, so the output power must accept that.",
    "name: Solarleistung (optional)": "name: Solar power (optional)",
    "Aktuelle PV-Leistung in W oder kW. Ohne Sensor entfallen der": "Current solar power in W or kW. Without a sensor, the solar minimum and",
    "PV-Mindestwert und das Durchleiten von Sonnenstrom.": "passing solar power through are not available.",
    "name: Smartmeter (optional)": "name: Smart meter (optional)",
    "Gesamte Netzleistung in W oder kW, bei drei Phasen die Summe.": "Total grid power in W or kW, the sum if there are three phases.",
    "name: Smartmeter zählt umgekehrt": "name: Smart meter has inverted sign",
    "Einschalten, wenn der Zähler Netzbezug negativ und Einspeisung positiv": "Turn on if the meter shows grid import as negative and feed-in as",
    "anzeigt.": "positive.",
    "# Der Takt unterbricht keinen Durchgang, der gerade misst": "# The timer does not interrupt a run that is still measuring",
    "# 2) PAUSE ODER SPEICHER NICHT ERREICHBAR": "# 2) PAUSED OR BATTERY SYSTEM NOT REACHABLE",
    "# 4) PV-MINDESTWERT": "# 4) SOLAR MINIMUM",
    "# 5) IST-WERTE, GRENZEN UND WARTEZEIT": "# 5) CURRENT VALUES, LIMITS AND DELAY",
    "# Ohne Schalter heißt aus: kleinster Wert der Ausgangsleistung, also 0 W": "# Without a switch, off means the smallest output power, i.e. 0 W",
    "# Grenzen der Geräte-Entität haben Vorrang vor den eigenen Werten": "# Limits of the device entity take precedence over your own values",
    "# Minimum 0 W: Die Automatik darf ganz abschalten": "# Minimum 0 W: automatic mode may switch off completely",
    "# 6) AUTOMATIK: NETZBEZUG MITTELN (alle 5 s ein Wert)": "# 6) AUTOMATIC: AVERAGE THE GRID IMPORT (one value every 5 s)",
    "# 7) SOLLWERT BERECHNEN (0 = Einspeisung aus)": "# 7) CALCULATE THE SETPOINT (0 = feed-in off)",
    "# Mindestabstände in Sekunden, schont Akku und Cloud": "# Minimum intervals in seconds, protects battery and cloud",
    "# 8) STATUS ANZEIGEN": "# 8) SHOW THE STATUS",
    "# 9) BEFEHL SENDEN": "# 9) SEND THE COMMAND",
    "# Hier trägst du deine Entitäten ein, wenn du die Karte nicht über die Oberfläche hinzufügst.": "# Enter your entities here if you do not add the card in the user interface.",
}

# Textstellen innerhalb von Zeilen, längste zuerst
STELLEN = {
    "\"Fester Wert\"": "\"Fixed value\"",
    "'Fester Wert'": "'Fixed value'",
    "\"Zeitplan\"": "\"Schedule\"",
    "'Zeitplan'": "'Schedule'",
    "'Zeitplan '": "'Schedule '",
    "\"Automatik\"": "\"Automatic\"",
    "'Automatik'": "'Automatic'",
    "\"Aus\"": "\"Off\"",
    "'Aus'": "'Off'",
    "# Automation greift nicht ein": "# automation does not interfere",
    "# immer der feste Wert": "# always the fixed value",
    "# vier Abschnitte, siehe unten": "# four sections, see below",
    "Betriebsart": "Mode",
    "\"Abschnitt ": "\"Section ",
    ": Art\"": ": type\"",
    ": Beginn\"": ": start\"",
    ": Leistung\"": ": power\"",
    ": Zielwert Netzbezug\"": ": target grid import\"",
    ": Minimum\"": ": minimum\"",
    ": Maximum\"": ": maximum\"",
    "\"PV-Mindestwert gilt ab\"": "\"Solar minimum active from\"",
    "\"PV-Mindestwert gilt bis\"": "\"Solar minimum active until\"",
    "\"Zielwert Netzbezug\"": "\"Target grid import\"",
    "\"Toleranz\"": "\"Tolerance\"",
    "\"Größte Erhöhung pro Schritt\"": "\"Largest increase per step\"",
    "\"Abstand zwischen Änderungen\"": "\"Time between changes\"",
    "\"Akku-Untergrenze\"": "\"Battery lower limit\"",
    "\"Wieder freigeben nach + Prozent\"": "\"Release after + percent\"",
    "\"Sonnenstrom durchleiten ab\"": "\"Pass solar power through from\"",
    "\"Einspeisen erst ab PV-Leistung\"": "\"Start feed-in at solar power\"",
    "\"Wieder aus unter PV-Leistung\"": "\"Stop below solar power\"",
    "\"Wartezeit vor dem Umschalten\"": "\"Delay before switching\"",
    "\"Letzter Sollwert\"": "\"Last setpoint\"",
    "\"Bei Akkusperre Sonnenstrom durchleiten\"": "\"Pass solar power through while battery is locked\"",
    "\"Akkusperre aktiv\"": "\"Battery lock active\"",
    "\"PV-Leistung reicht\"": "\"Solar power sufficient\"",
    "\"Einspeisung eingerichtet\"": "\"Feed-in set up\"",
    "\"Einspeisung: Startwerte setzen\"": "\"Feed-in: set default values\"",
    "\"Einspeisung: Automatik-Werte in alle Abschnitte kopieren\"": "\"Feed-in: copy automatic values to all sections\"",
    "\"Einspeisung: Startwerte beim ersten Start\"": "\"Feed-in: default values on first start\"",
    "'Pause: Automation greift nicht ein'": "'Paused: automation does not interfere'",
    "\"Nichts zu tun\"": "\"Nothing to do\"",
    ": aus, wartet auf {{ pv_min | int }} W Sonne": ": off, waiting for {{ pv_min | int }} W of sun",
    ": aus, Akku{{": ": off, battery{{",
    "}} unter Untergrenze": "}} below lower limit",
    "%}, danach {{": "%}, then {{",
    "%}, nur Sonnenstrom{%": "%}, solar only{%",
    "'ohne Smartmeter'": "'no smart meter'",
    "# de oder en, sonst wie Home Assistant": "# de or en, otherwise as in Home Assistant",
    "# Einspeisung wird ausgeschaltet": "# feed-in is switched off",
    "# Regelung nach Smartmeter": "# regulation based on the smart meter",
    "\"Letzter Befehl an den Speicher\"": "\"Last command to the battery system\"",
    "\"Speicher: kleinste Leistung\"": "\"Battery system: minimum power\"",
    "\"Speicher: größte Leistung\"": "\"Battery system: maximum power\"",
    "\"Speicher: Schrittweite\"": "\"Battery system: step size\"",
    "\"Netzbezug mitteln über\"": "\"Average grid import over\"",
    "\"PV-Schwelle erreicht seit\"": "\"Solar threshold reached since\"",
    "'Speicher nicht erreichbar, warte'": "'Battery system not reachable, waiting'",
    "'Smartmeter fehlt'": "'smart meter missing'",
    "# Ausgangsleistung des Speichers": "# output power of the battery system",
    "# Ladestand": "# state of charge",
    "# Solarleistung, ohne Sensor weglassen": "# solar power, omit without a sensor",
    "# Netzleistung, ohne Smartmeter weglassen": "# grid power, omit without a smart meter",
    "# Schalter für die Abgabe, ohne Schalter weglassen": "# output switch, omit if there is none",
    "# nur wenn der Zähler Einspeisung positiv anzeigt": "# only if the meter shows feed-in as positive",
    "# optional: gemessene Einspeisung": "# optional: measured feed-in",
    "# house, city, bungalow, drawn oder own": "# house, city, bungalow, drawn or own",
    "# nur bei image: own": "# only with image: own",
}
MUSTER = re.compile("|".join(re.escape(k) for k in sorted(STELLEN, key=len, reverse=True)))

# Was übrig bleibt, wenn IDs und Variablen weg sind, darf nicht deutsch sein
DEUTSCH = re.compile(
    r"[äöüßÄÖÜ]|\b(der|die|das|und|oder|nicht|wird|werden|beim|für|mit|nach|von|nur|ein(e|er|en)?|"
    r"Einspeisung|Speicher|Abschnitt|Leistung|Zeitplan|Automatik|Fester|Sonne|Startwerte|Wert|Werte|Akku|Netzbezug)\b"
)


def uebersetze(text: str) -> str:
    aus = []
    for z in text.split("\n"):
        rand, inhalt = re.match(r"(\s*)(.*)", z).groups()
        aus.append(rand + (ZEILEN.get(inhalt) or MUSTER.sub(lambda m: STELLEN[m[0]], inhalt)))
    return "\n".join(aus)


def reste(text: str) -> list[str]:
    """Kommentare, Namen, Beschreibungen und Texte ohne Übersetzung."""
    funde = []
    for nr, z in enumerate(text.split("\n"), 1):
        teile = re.findall(r"#.*$|(?:name|alias|title|label|description|option):\s*(.*)$|\"([^\"{}]*)\"|'([^'{}]*)'", z)
        ganze = [m[0] for m in re.finditer(r"#.*$|(?:alias|title|label|description):.*$|\"[^\"{}]*\"|'[^'{}]*'", z)]
        if teile and any(DEUTSCH.search(re.sub(r"\w*_\w*|\w+\.\w+", "", g)) for g in ganze):
            funde.append(f"{nr}: {z.strip()}")
    return funde


def pruefe() -> int:
    fehler = 0
    for quelle, ziel in DATEIEN.items():
        neu = uebersetze((ROOT / quelle).read_text(encoding="utf-8"))
        alt = ROOT / ziel
        if not alt.exists() or alt.read_text(encoding="utf-8") != neu:
            print(f"FEHLER {ziel} ist veraltet, bitte python tools/englisch.py ausführen")
            fehler += 1
        for r in reste(neu):
            print(f"FEHLER {ziel} nicht übersetzt, Zeile {r}")
            fehler += 1
    return fehler


if __name__ == "__main__":
    if "--pruefe" not in sys.argv:
        for quelle, ziel in DATEIEN.items():
            (ROOT / ziel).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / ziel).write_text(uebersetze((ROOT / quelle).read_text(encoding="utf-8")), encoding="utf-8")
    sys.exit(pruefe() > 0)
