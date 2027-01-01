# Battery Feed-in Control – Speicher-Einspeisung für Home Assistant

[English](README.md) · **Deutsch**

**Version 0.2.1 (Beta)** · [Änderungen](CHANGELOG.md) · [MIT-Lizenz](LICENSE)

Steuert unabhängig vom Hersteller, wie viel Strom dein Batteriespeicher ins Haus
einspeist: als fester Wert, nach Zeitplan oder automatisch nach einem Smartmeter. Alle
Werte stellst du in der Oberfläche ein, auf Wunsch mit einer grafischen Karte.

**[▶ Demo ausprobieren](https://tortengraeber.github.io/battery-feed-in-control/demo/?lang=de)**
– bedienbar im Browser, mit erfundenen Messwerten.

> **Beta:** Bisher nur mit simulierten Geräten getestet. Bitte beobachte es am Anfang
> genau und [melde](../../issues/new/choose), wie es mit deinem Speicher läuft.

| Tag, Zeitplan | Abend, wartet auf Sonne | Nacht, dunkles Design |
|---|---|---|
| ![Karte am Tag mit Zeitplan](docs/images/de/day.png) | ![Karte am Abend](docs/images/de/evening.png) | ![Karte bei Nacht im dunklen Design](docs/images/de/night.png) |

![Karte auf einem breiten Bildschirm](docs/images/de/wide.png)

*Bilder mit erfundenen Messwerten. Die Szenen sind 3D-gerendert, keine Fotos.*

## Funktionen

- Fester Wert, Zeitplan mit vier Abschnitten oder Automatik nach Smartmeter
- Eigener Zielwert, Minimum und Maximum für jeden Automatik-Abschnitt
- PV-Mindestwert: Einspeisung nur bei genug Sonne
- Akkuschutz mit Untergrenze, auf Wunsch wird Sonnenstrom durchgeleitet
- Läuft auch ohne Smartmeter, ohne Solarsensor und ohne Schalter für die Abgabe
- Kleinste und größte Leistung, Schrittweite und Tempo passend zum Gerät einstellbar
- Karte mit Energiefluss, Tagesleiste und Auswahlrad, auf Deutsch und Englisch
- Kurze Erklärung zu jedem Punkt der Karte hinter einem i-Symbol

## Funktioniert das mit meinem Speicher?

Nötig sind diese Entitäten in Home Assistant, egal aus welcher Integration:

| Entität | Pflicht | Hinweis |
|---|---|---|
| Ausgangsleistung, `number` oder `input_number` in W | ja | der Speicher muss diesem Wert folgen |
| Ladestand in % | ja | |
| Schalter für die Abgabe, `switch` oder `input_boolean` | nein | ohne ihn muss die Ausgangsleistung 0 W zulassen |
| Solarleistung in W oder kW | nein | nötig für PV-Mindestwert und Durchleiten |
| Gesamte Netzleistung in W oder kW | nein | nötig für die Automatik |

**Schnelltest:** Ändere die Ausgangsleistung von Hand auf der Geräteseite in Home
Assistant. Folgt der Speicher, wird es sehr wahrscheinlich funktionieren.

Wichtig: Schalte die eigene Regelung des Speichers ab (Smartmeter-, Automatik- oder
KI-Modus) und wähle den manuellen Modus. Sonst arbeiten zwei Regelungen gegeneinander.

| Speicher | Stand |
|---|---|
| Anker Solarbank E1600 (1. Generation) | Ursprung ist die [eigene Version](https://github.com/tortengraeber/anker-e1600-home-assistant), sie ist dafür die bessere Wahl |
| Anker Solarbank 2 und 3, Zendure, Marstek, Hoymiles und andere | nicht getestet, hängt von den Entitäten oben ab |

**Keine passende `number`-Entität?** Lege einen Helfer vom Typ „Nummer“
(`input_number`) an, wähle ihn als Ausgangsleistung aus und gib seinen Wert mit einer
eigenen Automation an dein Gerät weiter, zum Beispiel über MQTT oder ein Skript:

```yaml
triggers:
  - trigger: state
    entity_id: input_number.speicher_ausgang
actions:
  - action: mqtt.publish
    data:
      topic: mein_speicher/set_output      # anpassen
      payload: "{{ states('input_number.speicher_ausgang') | int }}"
```

## Installation

**1. Backup erstellen**
Einstellungen > System > Backups.

**2. Dateien kopieren**
Oben über „Code“ > „Download ZIP“ laden und entpacken. Die Ordner `packages` und
`blueprints` **aus dem Ordner `de`** und den Ordner `www` nach `/config` kopieren.
Vorhandene Ordner zusammenführen, nicht ersetzen.

**3. Pakete aktivieren**
In der `configuration.yaml` muss stehen:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

Gibt es `homeassistant:` schon, nur die Zeile mit `packages` darunter einfügen.

**4. Prüfen und neu starten**
Entwicklerwerkzeuge > YAML > Konfiguration prüfen. Danach Home Assistant vollständig
neu starten. Die Startwerte werden einmalig gesetzt, die Betriebsart steht auf „Pause“.

**5. Automation anlegen**
Einstellungen > Automationen & Szenen > Blueprints > „Battery Feed-in Control“ >
Automation erstellen. Entitäten auswählen, optionale Felder bei Bedarf leer lassen,
speichern. Das Smartmeter muss bei Netzbezug **positive** Werte zeigen. Ist es
umgekehrt, „Smartmeter zählt umgekehrt“ einschalten.

**6. Dashboard-Karte einrichten**
1. Einstellungen > Dashboards > Drei-Punkte-Menü > Ressourcen > Ressource hinzufügen.
   URL: `/local/battery-feed-in-card.js?v=0.2.1`, Typ: JavaScript-Modul.
   Fehlt „Ressourcen“, im eigenen Profil den „Erweiterten Modus“ einschalten.
2. Browser oder App neu laden.
3. Dashboard > Bearbeiten > Karte hinzufügen > „Battery Feed-in Control“. Dieselben
   Entitäten wie in Schritt 5 auswählen.

Fehlt die Karte in der Auswahl, die Karte „Manuell“ wählen und den Inhalt von
`de/dashboard_card.yaml` einfügen. Am Computer gibt eine Ansicht vom Typ „Panel
(einzelne Karte)“ der Karte die volle Breite.

**7. Grenzen deines Geräts einstellen**
In der Karte unter „Speicher“: kleinste und größte Leistung und Schrittweite laut
Datenblatt. Beachte die Einspeisegrenze in deinem Land, der Startwert ist 800 W.

**8. Testen**
1. Andere Automationen ausschalten, die den Speicher steuern.
2. „Einspeisen erst ab“ auf 0 W stellen und die Betriebsart „Fester Wert“ mit 200 W
   wählen.
3. In der App des Herstellers prüfen, ob der Wert ankommt, und messen, wie lange es
   dauert.
4. Unter „Feineinstellung“ den „Abstand zwischen Änderungen“ länger als diese Zeit
   einstellen. Danach Zeitplan oder Automatik wählen.

## Betriebsarten

| Betriebsart | Wirkung |
|---|---|
| Pause | Automation greift nicht ein |
| Aus | Einspeisung wird ausgeschaltet |
| Fester Wert | speist den eingestellten Wert ein |
| Zeitplan | vier Abschnitte, je mit Beginn und Art (Fester Wert, Automatik, Aus) |
| Automatik | regelt nach dem Smartmeter auf den Zielwert Netzbezug |

Ein Abschnitt gilt, bis der nächste beginnt, auch über Mitternacht. Ein Abschnitt mit
Automatik hat eigene Werte für Zielwert, Minimum und Maximum. Toleranz, Erhöhung,
Abstand und Mittelung gelten für alle gemeinsam.

**Ohne Smartmeter** läuft alles außer der Automatik, sie speist dann nur ihr Minimum
ein. Abschnitt 2 im Zeitplan steht nach der Einrichtung auf Automatik, stell ihn in
diesem Fall auf „Fester Wert“ um.

## Einstellungen und Startwerte

| Einstellung | Startwert | Bedeutung |
|---|---|---|
| **Speicher** | | |
| Kleinste / größte Leistung | 50 / 800 W | was das Gerät kann, abgesehen von 0 W |
| Schrittweite | 10 W | Werte werden darauf gerundet |
| **Fester Wert** | 200 W | |
| **Zeitplan** | 06:00 200 W, 09:00 Automatik, 17:00 250 W, 22:00 100 W | |
| **Automatik** | | |
| Zielwert Netzbezug | 30 W | so viel soll aus dem Netz kommen |
| Minimum / Maximum | 0 / 800 W | bei Minimum 0 W darf sie ganz abschalten |
| Toleranz | 20 W | kleinere Abweichungen ändern nichts |
| Größte Erhöhung pro Schritt | 200 W | gesenkt wird sofort ganz |
| Abstand zwischen Änderungen | 60 s | mindestens so lang, wie das Gerät zum Reagieren braucht |
| Netzbezug mitteln über | 10 s | 0 = nur ein Messwert |
| **PV-Mindestwert** | | |
| Einspeisen erst ab | 150 W | 0 W schaltet die Prüfung aus |
| Wieder aus unter | 50 W | |
| Wartezeit | 1 min | |
| Gilt ab / bis | 08:00 / 19:00 | gleiche Zeiten: rund um die Uhr |
| **Akkuschutz** | | |
| Untergrenze | 15 % | darunter wird der Akku nicht entladen |
| Wieder freigeben nach + | 5 % | also wieder ab 20 % |
| Sonnenstrom durchleiten | an | gibt höchstens ab, was die Sonne liefert |
| Durchleiten ab | 150 W | |

**Übliches Tempo:** 10 bis 30 s bei lokal angebundenen Geräten, 60 bis 120 s bei
Steuerung über die Cloud des Herstellers. Pendelt der Wert, den Abstand erhöhen.

Das Skript „Einspeisung: Automatik-Werte in alle Abschnitte kopieren“ überträgt die
Werte der Betriebsart Automatik, „Einspeisung: Startwerte setzen“ setzt alles zurück.

## Fehlersuche

| Anzeige oder Problem | Ursache und Lösung |
|---|---|
| „Speicher nicht erreichbar, warte“ | Schalter oder Ausgangsleistung nicht verfügbar, Integration prüfen |
| „wartet auf … W Sonne“ | PV-Mindestwert nicht erreicht |
| „Akku … unter Untergrenze“ | Akku lädt erst bis zur Freigabe |
| „ohne Smartmeter“ | Automatik gewählt, aber kein Smartmeter eingetragen |
| „Smartmeter fehlt“ | keine Messwerte; Wert bleibt 5 Minuten stehen, dann gilt das Minimum |
| Status bleibt leer | Automation aus Schritt 5 fehlt oder ist deaktiviert |
| Wert wird gesetzt, aber nichts passiert | Speicher ist nicht im manuellen Modus oder regelt selbst |
| Wert pendelt | „Abstand zwischen Änderungen“ erhöhen, nach einer zweiten Steuerung suchen |
| Automatik regelt in die falsche Richtung | „Smartmeter zählt umgekehrt“ im Blueprint und in der Karte umstellen |
| Schaltet nicht ab | ohne Schalter muss die Ausgangsleistung 0 W zulassen |
| „Custom element doesn't exist“ | Ressource aus Schritt 6 prüfen, Cache leeren |

## Aktualisieren und deinstallieren

**Aktualisieren:** Alle Dateien ersetzen, in der Ressource die Version hinter `?v=`
anpassen und Home Assistant neu starten. Eigene Werte bleiben erhalten.

**Deinstallieren:** Automation, Karte und Ressource löschen, danach
`/config/packages/battery_feed_in.yaml`, `/config/blueprints/automation/battery_feed_in/`,
`/config/www/battery-feed-in-card.js` und `/config/www/battery-feed-in/`. Neu starten.

Die Anker-Version kann parallel installiert sein, aber nur eine darf den Speicher
steuern. Die andere auf „Pause“ stellen.

## Entwicklung

Die Dateien in `en` entstehen aus `de` mit `python tools/englisch.py`. Die Tests laden
alles mit simulierten Geräten in Home Assistant (Python 3.13):

```bash
pip install -r tests/requirements.txt
python tests/validate.py
python tests/validate.py en
```

## Hinweis

Nutzung auf eigene Gefahr, keine Verbindung zu Herstellern oder Home Assistant.
Lizenz: [MIT](LICENSE).
