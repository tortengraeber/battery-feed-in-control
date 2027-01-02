# Battery Feed-in Control – Speicher-Einspeisung für Home Assistant

[English](README.md) · **Deutsch**

**Version 0.5.2 (Beta)** · [Änderungen](CHANGELOG.md) · [MIT-Lizenz](LICENSE)

Steuert unabhängig vom Hersteller, wie viel Strom dein Batteriespeicher ins Haus
einspeist: als fester Wert, nach Zeitplan oder automatisch nach einem Smartmeter. Alle
Werte stellst du in der Oberfläche ein, auf Wunsch mit einer grafischen Karte. Die
Integration wird über HACS installiert und ohne YAML eingerichtet.

**[▶ Demo ausprobieren](https://tortengraeber.github.io/battery-feed-in-control/demo/?lang=de)**
– bedienbar im Browser, mit erfundenen Messwerten.

> **Beta:** Bisher auf zwei Anlagen mit Anker E1600 im Einsatz, andere Speicher sind noch
> nicht getestet. Bitte beobachte es am Anfang genau und [melde](../../issues/new/choose), wie es mit deinem Speicher läuft.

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
- Karte mit Energiefluss, Tagesleiste, Energie im Speicher in kWh und Auswahlrad, auf Deutsch und Englisch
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
| Gemessene Einspeisung in W oder kW | nein | nur zur Anzeige |
| Ladeprioritätslimit in %, `number` oder `input_number` | nein | nur bei Speichern mit dieser Einstellung, z. B. Anker Solarbank |

**Schnelltest:** Ändere die Ausgangsleistung von Hand auf der Geräteseite in Home
Assistant. Folgt der Speicher, wird es sehr wahrscheinlich funktionieren.

Wichtig: Schalte die eigene Regelung des Speichers ab (Smartmeter-, Automatik- oder
KI-Modus) und wähle den manuellen Modus. Sonst arbeiten zwei Regelungen gegeneinander.

| Speicher | Stand |
|---|---|
| Anker Solarbank E1600 (1. Generation) | läuft auf zwei Anlagen mit Wechselrichter MI80, mit und ohne Smartmeter; Ursprung des Projekts ist die [Anker-Version](https://github.com/tortengraeber/anker-e1600-home-assistant) |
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

Nötig sind Home Assistant 2025.12 oder neuer und für den bequemen Weg
[HACS](https://hacs.xyz). Erstelle vorher ein Backup (Einstellungen > System > Backups).

**1. Installieren**

Mit HACS:
1. HACS öffnen, Drei-Punkte-Menü oben rechts > „Benutzerdefinierte Repositories“.
2. `https://github.com/tortengraeber/battery-feed-in-control` eintragen, Typ
   „Integration“, hinzufügen. Oder direkt:
   [In HACS öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=tortengraeber&repository=battery-feed-in-control&category=integration).
3. „Battery Feed-in Control“ suchen und herunterladen.
4. Home Assistant neu starten.

Ohne HACS: oben über „Code“ > „Download ZIP“ laden, den Ordner
`custom_components/battery_feed_in` nach `/config/custom_components/` kopieren und neu
starten.

**2. Einrichten**
Einstellungen > Geräte & Dienste > Integration hinzufügen > „Battery Feed-in Control“.
Entitäten auswählen, optionale Felder bei Bedarf leer lassen. Im zweiten Schritt die
kleinste und größte Leistung laut Datenblatt eintragen. Beachte die Einspeisegrenze in
deinem Land, der Startwert ist 800 W. Die Steuerung steht danach auf „Pause“.

Das Smartmeter muss bei Netzbezug **positive** Werte zeigen. Ist es umgekehrt,
„Smartmeter zeigt Einspeisung positiv“ einschalten.

**3. Karte hinzufügen**
Browser oder App neu laden. Dashboard > Bearbeiten > Karte hinzufügen > „Battery Feed-in
Control“. Eine Ressource ist nicht nötig, die Karte findet alle Entitäten selbst. Zur
Auswahl stehen nur noch Bild und Sprache. Am Computer gibt eine Ansicht vom Typ „Panel
(einzelne Karte)“ der Karte die volle Breite.

**4. Testen**
1. Andere Automationen ausschalten, die den Speicher steuern.
2. „Einspeisen erst ab“ auf 0 W stellen und die Betriebsart „Fester Wert“ mit 200 W
   wählen.
3. In der App des Herstellers prüfen, ob der Wert ankommt, und messen, wie lange es
   dauert.
4. Unter „Feineinstellung“ den „Abstand zwischen Änderungen“ länger als diese Zeit
   einstellen. Danach Zeitplan oder Automatik wählen.

**Mehrere Speicher:** Die Integration für jeden Speicher einmal hinzufügen und in der
Karte den passenden Status auswählen. Regle nur einen davon mit der Automatik, sonst
arbeiten sie am selben Smartmeter gegeneinander.

**Entitäten später ändern:** Einstellungen > Geräte & Dienste > Battery Feed-in
Control > Drei-Punkte-Menü > „Neu konfigurieren“. Alle Werte bleiben erhalten.

### Umstieg von Version 0.2

Bis 0.2 bestand das Projekt aus Paket, Blueprint und Karte zum Kopieren. Die Werte
werden nicht übernommen, notiere sie vorher.

1. Alte Automation löschen, damit nicht zwei Steuerungen laufen.
2. Karte aus dem Dashboard und die Ressource `/local/battery-feed-in-card.js` löschen.
3. Diese Dateien löschen: `/config/packages/battery_feed_in.yaml`,
   `/config/blueprints/automation/battery_feed_in/`,
   `/config/www/battery-feed-in-card.js` und `/config/www/battery-feed-in/`.
4. Weiter mit Schritt 1 der Installation.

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
| Kleinste / größte Leistung | 50 / 800 W | was das Gerät kann, abgesehen von 0 W; die Auswahl beginnt bei der Grenze, die es selbst meldet |
| Schrittweite | 10 W | Werte werden darauf gerundet |
| Batteriekapazität | 0 Wh | nur zur Anzeige: Reserve, nutzbare Energie und Restzeit; 0 blendet sie aus |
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
| Ladeprioritätslimit (optional) | Wert des Speichers | wird direkt am Speicher eingestellt, der es selbst auswertet; darunter kann er weniger abgeben |

**Übliches Tempo:** 10 bis 30 s bei lokal angebundenen Geräten, 60 bis 120 s bei
Steuerung über die Cloud des Herstellers. Pendelt der Wert, den Abstand erhöhen.

Jeder Wert ist eine eigene Entität und lässt sich auch in Automationen verwenden. Die
Taste „Automatik-Werte in alle Abschnitte kopieren“ überträgt die Werte der Betriebsart
Automatik, „Auf Startwerte zurücksetzen“ setzt alles außer den Grenzen des Speichers
zurück und pausiert die Steuerung. Beide stehen auf der Geräteseite.

## Fehlersuche

| Anzeige oder Problem | Ursache und Lösung |
|---|---|
| „Speicher ist nicht erreichbar“ | Schalter oder Ausgangsleistung nicht verfügbar, Integration prüfen |
| „Wartet auf … W Sonne“ | PV-Mindestwert nicht erreicht |
| „Akku lädt erst bis … %“ | Untergrenze erreicht, erst danach wird wieder eingespeist |
| „Automatik braucht ein Smartmeter“ | Automatik gewählt, aber kein Smartmeter eingetragen |
| „Smartmeter liefert keine Werte“ | keine Messwerte; Wert bleibt 5 Minuten stehen, dann gilt das Minimum |
| Karte meldet „noch nicht eingerichtet“ | Schritt 2 fehlt, oder die Integration startet gerade |
| Wert wird gesetzt, aber nichts passiert | Speicher ist nicht im manuellen Modus oder regelt selbst |
| Wert pendelt | „Abstand zwischen Änderungen“ erhöhen, nach einer zweiten Steuerung suchen |
| Automatik regelt in die falsche Richtung | Entitäten neu konfigurieren und „Smartmeter zeigt Einspeisung positiv“ umstellen |
| Schaltet nicht ab | ohne Schalter muss die Ausgangsleistung 0 W zulassen |
| „Custom element doesn't exist“ | Browser-Cache leeren, prüfen, ob die Integration installiert ist |
| Problem melden | Auf der Seite der Integration über das Drei-Punkte-Menü die Diagnose herunterladen und dem [Issue](../../issues/new/choose) beilegen |

## Aktualisieren und deinstallieren

**Aktualisieren:** HACS zeigt neue Versionen an. Herunterladen und Home Assistant neu
starten, eigene Werte bleiben erhalten.

**Deinstallieren:** Karte aus dem Dashboard löschen, den Eintrag unter Geräte & Dienste
löschen, danach die Integration in HACS entfernen und neu starten. Der Speicher behält
seine letzte Einstellung.

Die Anker-Version kann parallel installiert sein, aber nur eine darf den Speicher
steuern. Die andere auf „Pause“ stellen.

## Entwicklung

Die Regeln stehen in `custom_components/battery_feed_in/control.py`. Die Tests starten
Home Assistant mit simulierten Geräten:

```bash
sh tests/install.sh
pytest
```

## Hinweis

Nutzung auf eigene Gefahr, keine Verbindung zu Herstellern oder Home Assistant.
Lizenz: [MIT](LICENSE).
