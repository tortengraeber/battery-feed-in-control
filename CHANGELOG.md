# Changelog

## 0.5.2 – 2027-01-02 (beta)

- Minimum and maximum power can only be set within the limits the battery system itself
  reports, for example from 100 W with the Anker E1600

---

- Kleinste und größte Leistung lassen sich nur noch in den Grenzen einstellen, die der
  Speicher selbst meldet, bei der Anker E1600 zum Beispiel ab 100 W

## 0.5.1 – 2027-01-02 (beta)

- Larger steps in the card: battery capacity 100 Wh, minimum power 10 W, step size 10 W

---

- Größere Schritte in der Karte: Batteriekapazität 100 Wh, kleinste Leistung 10 W,
  Schrittweite 10 W

## 0.5.0 – 2027-01-02 (beta)

- Battery capacity can be set under "Battery system". The card then shows reserve, usable
  energy and empty space in kWh, and roughly how long the battery lasts

---

- Unter „Speicher“ lässt sich die Batteriekapazität angeben. Die Karte zeigt dann Reserve,
  nutzbare Energie und freien Platz in kWh und wie lange der Akku ungefähr reicht

## 0.4.0 – 2027-01-01 (beta)

- Optional charge priority limit, for example for the Anker Solarbank: select the entity
  during setup or via "Reconfigure", then it can be set in the card under battery protection

---

- Optionales Ladeprioritätslimit, zum Beispiel für die Anker Solarbank: Entität bei der
  Einrichtung oder über „Neu konfigurieren“ auswählen, dann ist es in der Karte unter
  „Akkuschutz“ einstellbar

## 0.3.0 – 2027-01-01 (beta)

- Now a real integration: installed via HACS, set up under Devices & services, no YAML
- The card is loaded automatically and finds all entities by itself
- The control rules are the same as in 0.2, checked against the old blueprint
- Several battery systems possible, entities can be changed later, diagnostics available
- After a restart, automatic mode first collects enough smart meter readings
- Breaking: package and blueprint are gone, see “Moving from version 0.2” in the readme

---

- Jetzt eine echte Integration: Installation über HACS, Einrichtung unter Geräte &
  Dienste, ohne YAML
- Die Karte wird automatisch geladen und findet alle Entitäten selbst
- Die Regeln der Steuerung sind dieselben wie in 0.2, geprüft gegen den alten Blueprint
- Mehrere Speicher möglich, Entitäten später änderbar, Diagnose zum Herunterladen
- Nach einem Neustart sammelt die Automatik erst genug Messwerte des Smartmeters
- Achtung: Paket und Blueprint entfallen, siehe „Umstieg von Version 0.2“ in der Anleitung

## 0.2.2 – 2027-01-01 (beta)

- Card: the status now has the same colour as the large number, the setpoint is grey
- Package and blueprint are unchanged except for the version number.

---

- Karte: Der Status hat jetzt dieselbe Farbe wie die große Zahl, die Vorgabe ist grau
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 0.2.1 – 2027-01-01 (beta)

- Card: the battery in the image is now orange while it is locked and only red at 10 %
  or less
- Package and blueprint are unchanged except for the version number.

---

- Karte: Der Akku im Bild ist jetzt orange, solange er gesperrt ist, und nur noch bei
  10 % oder weniger rot
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 0.2.0 – 2027-01-01 (beta)

- Card: small i symbol next to every item, a tap shows a short explanation
- Package and blueprint are unchanged except for the version number.

---

- Karte: kleines i-Symbol neben jedem Punkt, ein Tipp darauf zeigt eine kurze Erklärung
- Paket und Blueprint sind bis auf die Versionsnummer unverändert.

## 0.1.0 – 2026-12-31 (beta)

First version, based on
[anker-e1600-home-assistant](https://github.com/tortengraeber/anker-e1600-home-assistant) 2.7.0.

- Independent of the manufacturer: any battery system whose output power can be set
  in Home Assistant
- Output switch, smart meter and solar sensor are optional
- Minimum and maximum power and step size of the device can be set
- Time between changes from 10 seconds, averaging of the smart meter from 0 to 30 seconds
- Smart meters with inverted sign and sensors in kW
- Automatic mode can go down to 0 W
- Package, blueprint, card, instructions and demo in English and German

---

Erste Version, auf Grundlage von
[anker-e1600-home-assistant](https://github.com/tortengraeber/anker-e1600-home-assistant) 2.7.0.

- Unabhängig vom Hersteller: jeder Speicher, dessen Ausgangsleistung sich in Home
  Assistant einstellen lässt
- Schalter, Smartmeter und Solarsensor sind optional
- Kleinste und größte Leistung und Schrittweite des Geräts einstellbar
- Abstand zwischen Änderungen ab 10 Sekunden, Smartmeter über 0 bis 30 Sekunden gemittelt
- Zähler mit umgekehrtem Vorzeichen und Sensoren in kW
- Automatik kann bis auf 0 W herunterregeln
- Paket, Blueprint, Karte, Anleitung und Demo auf Englisch und Deutsch
