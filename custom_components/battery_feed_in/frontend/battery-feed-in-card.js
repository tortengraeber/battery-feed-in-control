/*
 * Battery Feed-in Control: Karte für Home Assistant
 * Die Integration "battery_feed_in" lädt diese Datei selbst,
 * eine Ressource im Dashboard ist nicht nötig.
 * https://github.com/tortengraeber/battery-feed-in-control (MIT)
 */
const VERSION = "0.5.2";
const BILDPFAD = "/battery_feed_in/images/";
// Interne Namen. Die echten Entitäten nennt der Statussensor, siehe _id().
const P = "bfc_";
const NUM = (k) => `input_number.${P}${k}`;
const TIME = (k) => `input_datetime.${P}${k}`;
const SEL = (k) => `input_select.${P}${k}`;
const MODUS = SEL("mode");
const DURCH = `input_boolean.${P}passthrough`;
const PRIO = NUM("charge_priority");
const KAPA = NUM("device_capacity");
const NRS = [1, 2, 3, 4];

const MODI = [
  ["Pause", "Pause", "mdi:pause"],
  ["Aus", "Aus", "mdi:power"],
  ["Fester Wert", "Fest", "mdi:flash"],
  ["Zeitplan", "Plan", "mdi:calendar-clock"],
  ["Automatik", "Auto", "mdi:auto-mode"],
];

// Der deutsche Text ist der Schlüssel, {…} sind Platzhalter
const EN = {
  "Energiefluss zwischen Sonne, Akku, Haus und Netz": "Energy flow between sun, battery, house and grid",
  "Sonne": "Solar",
  "Akku": "Battery",
  "Haus": "House",
  "Netzbezug": "Grid import",
  "Ins Netz": "To grid",
  "Betriebsart": "Mode",
  "Kurz erklärt": "At a glance",
  "Schließen": "Close",
  "Pause": "Pause",
  "Aus": "Off",
  "Fest": "Fixed",
  "Plan": "Plan",
  "Auto": "Auto",
  "Fester Wert": "Fixed value",
  "Zeitplan": "Schedule",
  "Automatik": "Automatic",
  "Die Automation greift nicht ein. Der Speicher behält seine letzte Einstellung.": "The automation does not interfere. The battery system keeps its last setting.",
  "Die Abgabe ist ausgeschaltet. Sonnenstrom lädt den Akku.": "Output is switched off. Solar power charges the battery.",
  "Fester Wert in Watt": "Fixed value in watts",
  "24 Uhr": "24 h",
  "Einspeisung nur mit genug Sonne": "Feed-in only with enough sun",
  "Abschnitt wählen": "Choose section",
  "Art": "Type",
  "Beginn": "Start",
  "Leistung": "Power",
  "Zielwert Netzbezug": "Target grid import",
  "Mindestens einspeisen": "Minimum feed-in",
  "Höchstens einspeisen": "Maximum feed-in",
  "Feineinstellung": "Fine tuning",
  "für alle Abschnitte": "for all sections",
  "Toleranz": "Tolerance",
  "Größte Erhöhung pro Schritt": "Largest increase per step",
  "Abstand zwischen Änderungen": "Time between changes",
  "PV-Mindestwert": "Solar minimum",
  "Wieder aus unter": "Stop below",
  "Einspeisen erst ab": "Start feed-in at",
  "Anpassen": "Adjust",
  "Wartezeit": "Delay",
  "Gilt ab": "Active from",
  "Gilt bis": "Active until",
  "Akkuschutz": "Battery protection",
  "Akku-Untergrenze": "Battery lower limit",
  "Untergrenze": "Lower limit",
  "Wieder freigeben nach +": "Release after +",
  "Kleinste Leistung": "Minimum power",
  "Größte Leistung": "Maximum power",
  "Schrittweite": "Step size",
  "{a} bis {b} W": "{a} to {b} W",
  "Batteriekapazität": "Battery capacity",
  "Reserve": "Reserve",
  "Nutzbar": "Usable",
  "Frei": "Empty",
  "Reicht bei {w} W noch etwa {t}": "Lasts about {t} at {w} W",
  "Energie im Speicher": "Energy in the battery",
  "Netzbezug mitteln über": "Average grid import over",
  "Speicher": "Battery system",
  "Unter der Grenze Sonnenstrom durchleiten": "Pass solar power through below the limit",
  "Ladeprioritätslimit": "Charge priority limit",
  "Durchleiten ab": "Pass through from",
  "Abbrechen": "Cancel",
  "Fertig": "Done",
  "Bestätigen": "Confirm",
  "Betriebsart ändern?": "Change mode?",
  "Abschnitt ab {ab} Uhr ändern?": "Change the section starting at {ab}?",
  "Von „{alt}“ zu „{neu}“ wechseln.": "Switch from “{alt}” to “{neu}”.",
  "Durchleiten einschalten?": "Turn on pass-through?",
  "Durchleiten ausschalten?": "Turn off pass-through?",
  "Unter der Akku-Untergrenze geht Sonnenstrom weiter ins Haus.": "Below the battery limit, solar power still goes to the house.",
  "Unter der Akku-Untergrenze lädt der Sonnenstrom nur den Akku.": "Below the battery limit, solar power only charges the battery.",
  "„{name}“ ändern?": "Change “{name}”?",
  "Von {alt} auf {neu}.": "From {alt} to {neu}.",
  "Damit ist die Prüfung aus.": "This turns the check off.",
  "{name}: {wert}, ändern": "{name}: {wert}, change",
  "Battery Feed-in Control ist noch nicht eingerichtet oder gerade nicht erreichbar. Einrichten: Einstellungen > Geräte & Dienste > Integration hinzufügen.": "Battery Feed-in Control is not set up yet or currently unavailable. To set it up: Settings > Devices & services > Add integration.",
  "werden eingespeist": "being fed in",
  "Keine Einspeisung": "No feed-in",
  "Speicher ist nicht erreichbar": "Battery system is not reachable",
  "Pause, die Automation greift nicht ein": "Paused, the automation does not interfere",
  "Wird ausgeschaltet": "Switching off",
  "Abgabe ist ausgeschaltet": "Output is switched off",
  "Wartet auf {w} W Sonne": "Waiting for {w} W of sun",
  "Akku lädt erst bis {p} %": "Battery charges to {p} % first",
  "werden eingespeist, gleich {w} W": "being fed in, soon {w} W",
  "Noch keine Einspeisung gemessen": "No feed-in measured yet",
  "nur Sonnenstrom, der Akku wird geschont": "solar only, the battery is spared",
  "Smartmeter liefert keine Werte": "The smart meter provides no values",
  "Messung fehlt, gezeigt wird die Vorgabe": "No measurement, showing the setpoint",
  "Vorgabe {w} W": "Setpoint {w} W",
  "Vorgabe aus": "Setpoint off",
  "gleich {w} W": "soon {w} W",
  "Abschnitt {n} ab {ab}": "Section {n} from {ab}",
  "läuft gerade": "running now",
  "ein ab {w} W": "on from {w} W",
  "ohne Mindestwert": "no minimum",
  "aus unter {w} W": "off below {w} W",
  "Prüfung aus": "check off",
  "gilt erst ab {ab}": "active from {ab}",
  "genug Sonne": "enough sun",
  "zu wenig Sonne": "not enough sun",
  "nicht unter {p} %": "not below {p} %",
  "gesperrt bis {p} %": "locked until {p} %",
  "Akku frei": "battery released",
  "Einfamilienhaus": "Detached house",
  "Stadtwohnung": "City apartment",
  "Bungalow": "Bungalow",
  "Gezeichnet": "Drawn",
  "Eigenes Foto": "Own photo",
  "Automatik braucht ein Smartmeter, eingespeist wird das Minimum": "Automatic needs a smart meter, the minimum is fed in",
  "Status des Speichers": "Status of the battery system",
  "Bild": "Image",
  "Eigenes Foto: Adresse, z. B. /local/balkon.jpg": "Own photo: address, e.g. /local/balcony.jpg",
  "Sprache": "Language",
  "Automatisch": "Automatic (Home Assistant)",
  "Battery Feed-in Control": "Battery Feed-in Control",
  "Energiefluss, Betriebsart, Zeitplan und Akkuschutz": "Energy flow, mode, schedule and battery protection",
};
const text = (spr, s, v) => {
  const t = spr === "de" ? s : EN[s] ?? s;
  return v ? t.replace(/\{(\w+)\}/g, (_, k) => v[k]) : t;
};
const deutsch = (l) => /^(de|gsw)\b/i.test(l || "");
// Sprache der Oberfläche, solange die Karte noch keine Daten hat
const seite = () => {
  const h = document.querySelector("home-assistant");
  return deutsch((h && h.hass && h.hass.language) || document.documentElement.lang || navigator.language) ? "de" : "en";
};
// Auswahlwerte der Integration und ihre Namen in der Karte
const WAHL = { pause: "Pause", off: "Aus", fixed: "Fester Wert", schedule: "Zeitplan", automatic: "Automatik" };
// Statussensor der Integration
const istStatus = (s) => !!(s && s.attributes.sources && s.attributes.entities && s.attributes.entities.mode);

// Szenen: Leitungen und Akkupegel in Bildkoordinaten (1800 x 600)
const BILDER = [
  ["house", "Einfamilienhaus"],
  ["city", "Stadtwohnung"],
  ["bungalow", "Bungalow"],
  ["drawn", "Gezeichnet"],
  ["own", "Eigenes Foto"],
];
const SZENEN = {
  house: {
    pv: [[982, 324], [976, 349], [939, 361], [939, 456]],
    haus: [[963, 504], [1006, 503], [1031, 503]],
    netz: [[359, 165], [412, 188], [465, 207], [520, 220], [576, 228], [632, 231], [690, 229], [750, 220], [790, 212]],
    akku: [[934, 533], [953, 533], [953, 507], [934, 507]],
  },
  city: {
    pv: [[1048, 293], [1026, 302], [936, 301], [933, 277]],
    haus: [[894, 245], [874, 247], [822, 247]],
    netz: [[409, 569], [442, 596], [713, 591], [778, 579], [781, 457], [781, 247], [815, 247]],
    akku: [[893, 290], [916, 290], [916, 264], [893, 264]],
  },
  bungalow: {
    pv: [[557, 483], [566, 521], [701, 517], [842, 515], [886, 510], [897, 500]],
    haus: [[958, 462], [992, 461], [1029, 461]],
    netz: [[310, 149], [352, 171], [396, 190], [445, 206], [497, 218], [554, 226], [615, 229], [682, 226], [730, 221]],
    akku: [[922, 506], [942, 506], [942, 470], [922, 470]],
  },
};
const ZEITEN = ["day", "evening", "night"];

const clamp = (a, b, x) => Math.max(a, Math.min(b, x));
const pad = (n) => String(n).padStart(2, "0");
const minuten = (t) => {
  const [h, m] = String(t || "0:0").split(":");
  return (+h || 0) * 60 + (+m || 0);
};
// Leistungen: nur 0 oder zwischen kleinster und größter Leistung des Speichers
const istWatt = (e) => /^input_number\.bfc_(fixed|power_\d|min(_\d)?|max(_\d)?)$/.test(e);
const istMax = (e) => /^input_number\.bfc_max(_\d)?$/.test(e);

const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
const HIMMEL = [
  [-12, [22, 32, 58]],
  [-5, [70, 74, 128]],
  [-1, [214, 142, 146]],
  [2, [250, 190, 140]],
  [5, [206, 212, 214]],
  [8, [168, 207, 230]],
];
const himmel = (el) => {
  if (el <= HIMMEL[0][0]) return HIMMEL[0][1];
  for (let i = 1; i < HIMMEL.length; i++) {
    const [e1, c1] = HIMMEL[i];
    const [e0, c0] = HIMMEL[i - 1];
    if (el <= e1) return mix(c0, c1, (el - e0) / (e1 - e0));
  }
  return HIMMEL[HIMMEL.length - 1][1];
};

// Kurze Erklärungen hinter den i-Symbolen: [deutsch, englisch]
const INFO = {
  mode: [
    "Große Zahl: so viel wird gerade eingespeist. „Vorgabe“ ist der Wert, der zuletzt an den Speicher ging. „Haus“ ist Netzbezug plus Einspeisung.\n\nPause: Die Automation greift nicht ein.\nAus: Die Einspeisung ist ausgeschaltet.\nFest: Es gilt immer derselbe Wert.\nPlan: Vier Zeitabschnitte mit eigenen Werten.\nAuto: Regelt nach dem Smartmeter.\n\nPV-Mindestwert und Akkuschutz gelten bei Fest, Plan und Auto.",
    "Large number: what is being fed in right now. “Setpoint” is the value last sent to the battery system. “House” is grid import plus feed-in.\n\nPause: The automation does not interfere.\nOff: Feed-in is switched off.\nFixed: Always the same value.\nPlan: Four time sections with their own values.\nAuto: Regulates based on the smart meter.\n\nSolar minimum and battery protection apply to Fixed, Plan and Auto.",
  ],
  start: [
    "Ab dann gilt dieser Abschnitt, bis der nächste beginnt, auch über Mitternacht.",
    "This section applies from then until the next one starts, also past midnight.",
  ],
  power: [
    "So viel wird in diesem Abschnitt eingespeist, in den Grenzen, die unter „Speicher“ eingestellt sind.",
    "This much is fed in during this section, within the limits set under “Battery system”.",
  ],
  target: [
    "So viel Strom soll weiter aus dem Netz kommen. Die Automatik passt die Einspeisung darauf an. Ein kleiner Wert wie 30 W verhindert, dass Strom ins Netz verschenkt wird.",
    "How much power should still come from the grid. Automatic mode adjusts the feed-in to this. A small value such as 30 W avoids giving power away to the grid.",
  ],
  min: [
    "Weniger speist die Automatik nicht ein, auch wenn das Haus weniger braucht. Bei 0 W darf sie ganz abschalten.",
    "Automatic mode never feeds in less, even if the house needs less. At 0 W it may switch off completely.",
  ],
  max: [
    "Mehr speist die Automatik nicht ein, auch wenn das Haus mehr braucht.",
    "Automatic mode never feeds in more, even if the house needs more.",
  ],
  tolerance: [
    "So weit darf der Netzbezug vom Zielwert abweichen, ohne dass nachgeregelt wird. Kleiner ist genauer, größer ist ruhiger.",
    "How far grid import may differ from the target before anything is adjusted. Smaller is more precise, larger is calmer.",
  ],
  step: [
    "Um höchstens so viel steigt die Einspeisung auf einmal. Gesenkt wird immer sofort ganz.",
    "The feed-in rises by at most this much at a time. Decreases are always applied in full at once.",
  ],
  interval: [
    "So lange wartet die Automatik zwischen zwei Änderungen. Stell mehr ein, als dein Speicher zum Reagieren braucht, sonst pendelt der Wert. Üblich sind 10 bis 30 s bei lokalen Geräten und 60 bis 120 s über eine Cloud.",
    "How long automatic mode waits between two changes. Set more than your battery system needs to react, otherwise the value swings. Typical are 10 to 30 s for local devices and 60 to 120 s via a cloud.",
  ],
  average: [
    "Über diese Zeit wird der Netzbezug gemittelt, bevor die Automatik reagiert. So zählen kurze Spitzen weniger. 0 s nimmt nur einen Messwert.",
    "Grid import is averaged over this time before automatic mode reacts, so short peaks count less. 0 s uses a single reading.",
  ],
  pv: [
    "Eingespeist wird nur, wenn genug Sonne scheint. So lädt der Akku morgens zuerst. Die Prüfung gilt nur im eingestellten Zeitraum, danach speist der Akku auch ohne Sonne ein.\n\nLinker Strich: wieder aus. Rechter Strich: ein ab. Beide lassen sich verschieben.",
    "Power is only fed in when there is enough sun, so the battery charges first in the morning. The check only applies in the configured period, after that the battery feeds in even without sun.\n\nLeft line: off below. Right line: on from. Both can be moved.",
  ],
  pv_min: [
    "Ab dieser Solarleistung beginnt die Einspeisung. 0 W schaltet die Prüfung aus.",
    "Feed-in starts from this solar power. 0 W turns the check off.",
  ],
  pv_off: [
    "Sinkt die Solarleistung darunter, stoppt die Einspeisung. Der Abstand zu „Einspeisen erst ab“ verhindert ständiges Umschalten bei Wolken.",
    "If solar power drops below this, feed-in stops. The gap to “Start feed-in at” avoids constant switching when it is cloudy.",
  ],
  pv_delay: [
    "So lange muss die Solarleistung über oder unter der Grenze liegen, bevor umgeschaltet wird.",
    "How long solar power must stay above or below the limit before switching.",
  ],
  pv_from: [
    "Ab dieser Uhrzeit wird der PV-Mindestwert geprüft. Sind Beginn und Ende gleich, gilt er rund um die Uhr.",
    "The solar minimum is checked from this time. If start and end are the same, it applies around the clock.",
  ],
  pv_until: [
    "Ab dieser Uhrzeit wird nicht mehr geprüft, der Akku speist dann auch ohne Sonne ein.",
    "From this time there is no check any more, the battery then feeds in even without sun.",
  ],
  battery: [
    "Fällt der Akku auf die Untergrenze, wird er gesperrt und nicht weiter entladen. Erst wenn er etwas darüber ist, wird er wieder freigegeben.\n\nDer Strich auf dem Balken ist die Untergrenze und lässt sich verschieben.\n\nFarbe des Akkus im Bild: grün = frei, orange = gesperrt, rot = 10 % oder weniger.",
    "When the battery drops to the lower limit, it is locked and not discharged further. It is released again only once it is somewhat above.\n\nThe line on the bar is the lower limit and can be moved.\n\nBattery colour in the image: green = released, orange = locked, red = 10 % or less.",
  ],
  battery_min: [
    "Bei diesem Ladestand wird der Akku gesperrt und nicht weiter entladen.",
    "At this level the battery is locked and not discharged further.",
  ],
  battery_release: [
    "So viele Prozentpunkte über der Untergrenze wird der Akku wieder freigegeben. Beispiel: 15 % und + 5 % ergibt Freigabe bei 20 %.",
    "The battery is released this many percentage points above the lower limit. Example: 15 % and + 5 % means release at 20 %.",
  ],
  passthrough: [
    "Wirkt nur, solange der Akku gesperrt ist.\n\nAn: Es wird höchstens so viel eingespeist, wie die Sonne gerade liefert. Der Akku wird geschont, lädt aber langsamer.\nAus: Es wird nichts eingespeist, der ganze Sonnenstrom lädt den Akku.",
    "Only has an effect while the battery is locked.\n\nOn: At most as much is fed in as the sun currently supplies. The battery is spared but charges more slowly.\nOff: Nothing is fed in, all solar power charges the battery.",
  ],
  charge_priority: [
    "Eine Einstellung des Speichers selbst: Bis zu diesem Ladestand hat Laden Vorrang. Darunter kann er weniger abgeben, als vorgegeben ist.\n\nDie Karte stellt den Wert direkt am Speicher ein. Bis er bestätigt ist, kann es etwas dauern.",
    "A setting of the battery system itself: charging has priority up to this level. Below it, the system may deliver less than the setpoint.\n\nThe card sets the value directly on the battery system. It can take a moment until it is confirmed.",
  ],
  passthrough_min: [
    "Erst ab dieser Solarleistung wird bei gesperrtem Akku durchgeleitet. Aufgehört wird 50 W darunter, damit es bei Wolken nicht ständig umschaltet.",
    "While the battery is locked, solar power is passed through only from this level. It stops 50 W lower, so that clouds do not cause constant switching.",
  ],
  device: [
    "Was dein Speicher leisten kann. Die Karte bietet nur Werte in diesen Grenzen an, und die Steuerung hält sie immer ein.",
    "What your battery system can do. The card only offers values within these limits, and the control always respects them.",
  ],
  device_min: [
    "Die kleinste Leistung, die dein Speicher abgeben kann, abgesehen von 0 W. Steht im Datenblatt. Kleinere Werte werden angehoben oder auf 0 W gesetzt.",
    "The smallest power your battery system can deliver, apart from 0 W. See the data sheet. Smaller values are raised or set to 0 W.",
  ],
  device_max: [
    "Mehr wird nie eingespeist. Beachte die Grenze, die in deinem Land gilt.",
    "More than this is never fed in. Observe the limit that applies in your country.",
  ],
  device_capacity: [
    "Die Größe deines Akkus laut Datenblatt, mit allen Zusatzakkus. Damit zeigt die Karte die Energie in kWh.\n\nReserve: bleibt unter der Akku-Untergrenze stehen.\nNutzbar: kann noch eingespeist werden.\nFrei: Platz zum Laden.\n\nDie Restzeit ist ein Schätzwert ohne Verluste. 0 Wh blendet die Anzeige aus. Die Steuerung ändert sich dadurch nicht.",
    "The size of your battery according to the data sheet, including expansion batteries. The card uses it to show the energy in kWh.\n\nReserve: stays in the battery below the lower limit.\nUsable: can still be fed in.\nEmpty: room for charging.\n\nThe remaining time is an estimate without losses. 0 Wh hides the display. It does not affect the control.",
  ],
  device_step: [
    "Auf Vielfache davon werden alle Leistungen gerundet. 10 W passt meistens.",
    "All power values are rounded to multiples of this. 10 W fits most devices.",
  ],
};
const info = (key, label) => (INFO[key]
  ? `<button type="button" class="ib" data-info="${key}" data-lbl="${label}" aria-label="Info: ${label}" aria-haspopup="dialog"><ha-icon icon="mdi:information-outline"></ha-icon></button>` : "");
// input_number.bfc_target_2 -> target
const infoZu = (entity, label) => info(entity.split(".")[1].slice(P.length).replace(/_\d$/, ""), label);
const step = (entity, label, unit) => `
  <div class="row">
    <div class="lw"><span class="lbl">${label}</span>${infoZu(entity, label)}</div>
    <button type="button" class="zahl" data-num="${entity}" data-lbl="${label}" data-unit="${unit}" aria-haspopup="dialog"></button>
  </div>`;
const zeit = (entity, label) => `
  <div class="row"><div class="lw"><span class="lbl">${label}</span>${infoZu(entity, label)}</div>
    <input class="time" type="time" data-time="${entity}" aria-label="${label}"></div>`;
const mehr = (titel, inhalt) => `
  <details><summary>${titel}<ha-icon icon="mdi:chevron-down"></ha-icon></summary>${inhalt}</details>`;

const CSS = `
:host{display:block;
  --sonne:var(--energy-solar-color,#ff9800);
  --akku:var(--energy-battery-out-color,#4db6ac);
  --netz:var(--energy-grid-consumption-color,#488fc2);
  --rueck:var(--energy-grid-return-color,#8353d1);
  --akz:var(--primary-color,#03a9f4);
  --txt:var(--primary-text-color,#212121);
  --leise:var(--secondary-text-color,#6b6b6b);
  --linie:var(--divider-color,rgba(0,0,0,.12));
  --flaeche:color-mix(in srgb,var(--txt) 6%,transparent)}
*{box-sizing:border-box}
[hidden]{display:none!important}
ha-card{display:block;overflow:hidden;overflow:clip;container-type:inline-size;color:var(--txt)}
button,input{font:inherit;color:inherit}
button{cursor:pointer;background:none;border:0;padding:0;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
:focus-visible{outline:2px solid var(--akz);outline-offset:2px}
.szene{display:block;width:100%;height:auto;overflow:visible}
.szene .fluss{fill:none;stroke-width:4.5;stroke-linecap:round;stroke-dasharray:0 11;animation:f var(--t,1.2s) linear infinite}
.szene .fluss.rw{animation-direction:reverse}
.szene .fluss.aus{display:none}
@keyframes f{to{stroke-dashoffset:-11}}
.wolke,.sonne,.stern{transition:opacity 1s,transform 1s}
@media (prefers-reduced-motion:reduce){.szene .fluss,.foto .fluss{animation:none}.foto img{transition:none}.wolke,.sonne,.stern{transition:none}}
.foto{position:relative;aspect-ratio:2.05;overflow:hidden;background:#1b2436}
.foto img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1.5s,filter 1.5s}
.foto img.an{opacity:1}
.foto.trueb img{filter:saturate(.62) brightness(.86)}
.foto svg{position:absolute;inset:0;width:100%;height:100%}
.foto path{fill:none;vector-effect:non-scaling-stroke;stroke-linecap:round;stroke-linejoin:round}
.foto .bahn{stroke:#fff;stroke-opacity:.55;stroke-width:2}
.foto .fluss{stroke-width:5.5;stroke-dasharray:0 11;animation:f var(--t,1.2s) linear infinite}
.foto .fluss.rw{animation-direction:reverse}
.foto .aus{display:none}
.innen{padding:16px}
.kopf{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.gross{font-size:46px;line-height:1;font-weight:500;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.gross small{font-size:22px;font-weight:400;margin-left:4px;letter-spacing:0}
.grund{font-size:15px;line-height:1.35;color:var(--txt);flex:1;min-width:150px}
.soll{color:var(--leise)}
.werte{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:18px 0 0}
.wert{padding:0 0 0 10px;border-left:3px solid var(--c)}
.wert b{display:block;font-size:17px;font-weight:500;font-variant-numeric:tabular-nums;white-space:nowrap}
.wert span{font-size:12px;color:var(--leise)}
.modi{display:grid;grid-template-columns:repeat(var(--n,5),minmax(0,1fr));gap:4px;margin:20px 0 0;padding:4px;border-radius:16px;background:var(--flaeche)}
.modi button{display:flex;flex-direction:column;align-items:center;gap:3px;padding:9px 0 8px;border-radius:12px;font-size:13px;color:var(--leise)}
.modi button[aria-pressed=true]{background:var(--akz);color:var(--text-primary-color,#fff);font-weight:500}
.modi ha-icon{--mdc-icon-size:22px}
.panel{margin-top:16px}
.hinweis{margin:0;font-size:14px;line-height:1.45;color:var(--leise)}
.row{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:52px}
.lw{display:flex;align-items:center;min-width:0}
.ib{flex:none;display:grid;place-items:center;width:36px;height:36px;margin:-7px 0;color:var(--leise);--mdc-icon-size:18px;opacity:.75}
.ib:active{color:var(--akz);opacity:1}
.kopf .ib{align-self:flex-start;margin:-4px -9px 0 0}
.rkopf .ib{margin:-7px 0 -7px -8px}
.rkopf .ib ha-icon{--mdc-icon-size:18px;color:inherit}
.rad.info{text-align:left}
.rad.info p{white-space:pre-line;max-height:60vh;overflow-y:auto;overscroll-behavior:contain;color:var(--txt)}
.rad.info .radf{grid-template-columns:1fr}
.lbl{font-size:15px;line-height:1.3;min-width:0}
.zahl{flex:none;height:42px;min-width:92px;padding:0 14px;border-radius:12px;background:var(--flaeche);font-size:16px;font-weight:500;text-align:center;white-space:nowrap;font-variant-numeric:tabular-nums}
.zahl:active,.zahl.offen{color:var(--akz)}
.rad{position:fixed;margin:0;width:236px;padding:0;border:0;border-radius:18px;overflow:hidden;color:var(--txt);background:var(--ha-card-background,var(--card-background-color,#fff));box-shadow:0 10px 40px rgba(0,0,0,.35),0 0 0 1px var(--linie);user-select:none;-webkit-user-select:none}
.rad::backdrop{background:rgba(0,0,0,.18)}
.rad h3{margin:0;padding:14px 14px 4px;font-size:14px;line-height:1.3;font-weight:400;color:var(--leise);text-align:center}
.radw{position:relative;height:200px}
.radw::before{content:"";position:absolute;left:12px;right:12px;top:80px;height:40px;border-radius:10px;background:var(--flaeche)}
.radw>i{position:absolute;left:calc(50% + 34px);top:80px;line-height:40px;font-style:normal;font-size:16px;color:var(--leise);pointer-events:none}
.rolle{position:absolute;inset:0;overflow-y:scroll;overscroll-behavior:contain;scroll-snap-type:y mandatory;scrollbar-width:none;outline:0;cursor:grab;-webkit-mask-image:linear-gradient(transparent,#000 38%,#000 62%,transparent);mask-image:linear-gradient(transparent,#000 38%,#000 62%,transparent)}
.rolle::-webkit-scrollbar{display:none}
.rolle.zieht{scroll-snap-type:none;cursor:grabbing}
.rolle::before,.rolle::after{content:"";display:block;height:80px}
.rolle div{height:40px;scroll-snap-align:center;perspective:300px;perspective-origin:calc(50% + 14px) 50%;padding-right:calc(50% - 26px);text-align:right}
.rolle span{display:block;transform-origin:100% 50%;line-height:40px;font-size:21px;font-variant-numeric:tabular-nums}
.frage{inset:0;margin:auto;width:min(300px,calc(100vw - 32px));height:fit-content;text-align:center}
.frage>b{display:block;padding:20px 18px 0;font-size:17px;font-weight:500}
.frage p{margin:6px 0 0;padding:0 18px 20px;font-size:15px;line-height:1.4;color:var(--leise)}
.radf{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--linie)}
.radf button{height:46px;font-size:15px;color:var(--akz)}
.radf button+button{border-left:1px solid var(--linie);font-weight:500}
.time{height:42px;border:0;border-radius:12px;background:var(--flaeche);padding:0 12px;font-size:16px;font-weight:500;color-scheme:light dark}
.regler{display:flex;align-items:center;gap:14px}
input[type=range]{-webkit-appearance:none;appearance:none;flex:1;min-width:0;height:44px;margin:0;background:none;cursor:pointer}
input[type=range]::-webkit-slider-runnable-track{height:14px;border-radius:7px;background:linear-gradient(to right,var(--akz) var(--v,0%),var(--flaeche) var(--v,0%))}
input[type=range]::-moz-range-track{height:14px;border-radius:7px;background:linear-gradient(to right,var(--akz) var(--v,0%),var(--flaeche) var(--v,0%))}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:28px;height:28px;margin-top:-7px;border-radius:50%;background:#fff;border:3px solid var(--akz)}
input[type=range]::-moz-range-thumb{width:22px;height:22px;border-radius:50%;background:#fff;border:3px solid var(--akz)}
.tag{position:relative;height:104px;border-bottom:1px solid var(--linie)}
.block{position:absolute;bottom:0;display:flex;align-items:flex-start;justify-content:flex-start;padding:6px 0 0 7px;border-radius:8px 8px 0 0;border-right:2px solid var(--ha-card-background,var(--card-background-color,#fff));font-size:12px;font-weight:500;overflow:hidden;white-space:nowrap;background:color-mix(in srgb,var(--akz) 28%,transparent)}
.block.auto{background:repeating-linear-gradient(135deg,color-mix(in srgb,var(--akku) 42%,transparent) 0 6px,color-mix(in srgb,var(--akku) 24%,transparent) 6px 12px)}
.block.off{background:var(--flaeche);color:var(--leise)}
.block.gew{box-shadow:inset 0 3px var(--akz)}
.block.auto.gew{box-shadow:inset 0 3px var(--akku)}
.jetzt{position:absolute;top:0;bottom:-5px;width:2px;margin-left:-1px;background:var(--txt);pointer-events:none}
.jetzt::before{content:"";position:absolute;top:-3px;left:-3px;width:8px;height:8px;border-radius:50%;background:var(--txt)}
.pvzeit{position:relative;height:5px;margin-top:4px}
.pvzeit i{position:absolute;top:0;bottom:0;border-radius:3px;background:var(--sonne)}
.std{display:flex;justify-content:space-between;font-size:12px;color:var(--leise);margin-top:3px;font-variant-numeric:tabular-nums}
.legende{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--leise);margin:4px 0 0}
.legende i{width:14px;height:5px;border-radius:3px;background:var(--sonne)}
.tabs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:14px 0 6px}
.tabs button{height:42px;border-radius:12px;background:var(--flaeche);font-size:15px;font-variant-numeric:tabular-nums}
.tabs button[aria-pressed=true]{box-shadow:inset 0 0 0 2px var(--akz);font-weight:500}
.tabs button.lauf{color:var(--akz)}
.art{display:grid;grid-template-columns:repeat(var(--n,3),minmax(0,1fr));gap:4px;padding:4px;border-radius:14px;background:var(--flaeche);margin:4px 0}
.art button{height:38px;border-radius:10px;font-size:14px;color:var(--leise)}
.art button[aria-pressed=true]{background:var(--ha-card-background,var(--card-background-color,#fff));color:var(--txt);font-weight:500}
.regeln{margin-top:20px;border-top:1px solid var(--linie)}
.regel{padding:16px 0 6px}
.regel+.regel{border-top:1px solid var(--linie)}
.rkopf{display:flex;align-items:center;gap:8px;font-size:15px}
.rkopf ha-icon{--mdc-icon-size:22px;color:var(--c)}
.rkopf b{font-weight:500}
.rkopf span{margin-left:auto;font-size:14px;color:var(--leise);text-align:right}
.balken{position:relative;height:14px;border-radius:7px;background:var(--flaeche);margin:12px 0 0}
.balken .voll{position:absolute;inset:0 auto 0 0;border-radius:7px;background:var(--c);transition:width .5s}
.griff{position:absolute;top:50%;width:44px;height:44px;margin:-22px 0 0 -22px;cursor:ew-resize;touch-action:pan-y;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;outline:0}
.griff::before{content:"";position:absolute;left:21px;top:11px;width:2px;height:22px;border-radius:2px;background:var(--txt);transition:transform .15s}
.griff.zieht{z-index:1}
.griff.zieht::before{transform:scale(2,1.25)}
.griff:focus-visible::before{outline:2px solid var(--akz);outline-offset:3px}
.energie{display:flex;gap:2px;height:22px;margin-top:12px;border-radius:7px;overflow:hidden}
.energie i{display:block;background:var(--flaeche);transition:width .5s}
.energie .voll{background:var(--akku)}
.energie .res,.ezahl .res::before{background:repeating-linear-gradient(135deg,var(--akku) 0 3px,color-mix(in srgb,var(--akku) 35%,transparent) 3px 6px)}
.ezahl{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px;font-size:13px;color:var(--leise);font-variant-numeric:tabular-nums}
.ezahl span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;background:var(--flaeche);box-shadow:inset 0 0 0 1px var(--linie)}
.ezahl .voll::before{background:var(--akku);box-shadow:none}
.ezahl .res::before{box-shadow:none}
.ezahl b{display:block;font-size:15px;font-weight:500;color:var(--txt);margin-top:2px}
.erest{margin-top:8px;font-size:13px;color:var(--leise)}
.enden{display:flex;justify-content:space-between;gap:12px;min-height:20px;margin-top:5px;font-size:12px;color:var(--leise);font-variant-numeric:tabular-nums}
.enden .zieht,.marken .zieht{color:var(--txt);font-weight:500}
.marken{position:relative;height:20px;font-size:12px;color:var(--leise);margin-top:5px}
.marken span{position:absolute;white-space:nowrap}
.marken .li{transform:translateX(-100%);padding-right:0}
details{border:0}
summary{display:flex;align-items:center;justify-content:space-between;min-height:44px;font-size:14px;color:var(--akz);cursor:pointer;list-style:none}
summary::-webkit-details-marker{display:none}
summary span{margin-right:auto}
summary ha-icon{--mdc-icon-size:20px;transition:transform .2s}
details[open] summary ha-icon{transform:rotate(180deg)}
.schalter{position:relative;width:50px;height:30px;border-radius:15px;background:color-mix(in srgb,var(--txt) 26%,transparent);flex:none;transition:background .2s}
.schalter::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;transition:transform .2s}
.schalter[aria-checked=true]{background:var(--akz)}
.schalter[aria-checked=true]::after{transform:translateX(20px)}
.ver{padding:0 16px 12px;font-size:12px;color:var(--leise);text-align:right}
.fehlt{padding:20px 16px;font-size:15px;line-height:1.5}
@container (min-width:640px){
  .innen{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);column-gap:32px;padding:22px 24px}
  .regeln{margin-top:0;border-top:0}
  .regel:first-child{padding-top:0}
  .szene{height:240px}
  .foto{aspect-ratio:3;max-height:520px}
}
`;

const szene = (t) => `
<svg class="szene" viewBox="0 0 360 172" preserveAspectRatio="xMidYMax meet" role="img" aria-label="${t("Energiefluss zwischen Sonne, Akku, Haus und Netz")}">
  <rect id="sky" x="-700" y="-60" width="1760" height="232"/>
  <g class="stern" id="sterne" fill="#fff"><circle cx="28" cy="24" r="1.2"/><circle cx="84" cy="40" r="1"/><circle cx="118" cy="18" r="1.4"/><circle cx="172" cy="34" r="1"/><circle cx="200" cy="14" r="1.2"/><circle cx="346" cy="22" r="1.2"/><circle cx="60" cy="62" r=".9"/></g>
  <g class="sonne" id="sonne"><circle r="24" fill="#fff" opacity=".22"/><circle r="15" id="scheibe" fill="#ffc53d"/></g>
  <g class="wolke" id="wolke" fill="#fff"><path d="M-26 9a9 9 0 0 1 3-17 13 13 0 0 1 24-4 11 11 0 0 1 18 7 7.500 7.500 0 0 1 0 14z" opacity=".93"/></g>
  <path d="M-700 172V130Q-560 112-400 134T-160 130T0 140Q70 116 150 136T360 128Q470 112 600 134T1060 126V172Z" id="huegel"/>
  <rect x="-700" y="154" width="1760" height="18" id="boden"/>
  <g fill="none" stroke="#5d6673" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M36 156 46 66 56 156M39 130 54 118M53 130 38 118M41 108 51 96M51 108 42 96M30 82H62M34 72H58"/></g>
  <path d="M62 82Q150 112 236 50" fill="none" stroke="#5d6673" stroke-width="1.500"/>
  <g><path d="M112 156v-20" stroke="#7a5c43" stroke-width="4"/><circle cx="112" cy="126" r="15" id="baum"/></g>
  <path d="M212 64 276 24 340 64Z" fill="#a9553f"/>
  <rect x="222" y="62" width="108" height="94" fill="#f3ece0"/>
  <rect x="222" y="62" width="108" height="5" fill="#d9cfbf"/>
  <g id="fenster"><rect x="292" y="76" width="24" height="22" rx="1.500"/><rect x="292" y="116" width="24" height="24" rx="1.500"/></g>
  <path d="M304 76v22M292 87h24M304 116v24M292 128h24" stroke="#f3ece0" stroke-width="1.500"/>
  <rect x="234" y="70" width="40" height="28" fill="#c8d5dd"/>
  <path d="M196 72H278V102H196Z" fill="none" stroke="#6b7480" stroke-width="2"/>
  <rect x="192" y="101" width="90" height="5" fill="#8b94a0"/>
  <path d="M202 73H274L268 100H194Z" fill="#1d3557"/>
  <path d="M220 73 213 100M238 73 232 100M256 73 250 100M200 82H272M197 91H270" stroke="#5f83b5" stroke-width="1"/>
  <rect x="208" y="120" width="32" height="36" rx="4" fill="#e6eaee" stroke="#8b94a0" stroke-width="1.500"/>
  <rect x="213" y="125" width="22" height="26" rx="2" fill="#39424e"/>
  <rect id="pegel" x="214.500" width="19" rx="1"/>
  <path d="M224 106V120M240 142H292" fill="none" stroke="#39424e" stroke-width="1.500"/>
  <path class="fluss" id="f_pv" d="M224 100V122" stroke="var(--sonne)"/>
  <path class="fluss" id="f_haus" d="M241 142H292" stroke="var(--akku)"/>
  <path class="fluss" id="f_netz" d="M62 82Q150 112 236 50" stroke="var(--netz)"/>
</svg>`;

class BatteryFeedInCard extends HTMLElement {
  static getStubConfig(hass) {
    const z = Object.values((hass && hass.states) || {}).find(istStatus);
    return z ? { entity: z.entity_id } : {};
  }

  static getConfigForm() {
    const t = (s) => text(seite(), s);
    const L = {
      entity: "Status des Speichers",
      image: "Bild",
      own_image: "Eigenes Foto: Adresse, z. B. /local/balkon.jpg",
      language: "Sprache",
    };
    return {
      schema: [
        { name: "entity", selector: { entity: { filter: { integration: "battery_feed_in", domain: "sensor", device_class: "enum" } } } },
        {
          name: "image",
          selector: { select: { mode: "dropdown", options: BILDER.map(([value, label]) => ({ value, label: t(label) })) } },
        },
        { name: "own_image", selector: { text: {} } },
        {
          name: "language",
          selector: { select: { mode: "dropdown", options: [
            { value: "auto", label: t("Automatisch") }, { value: "de", label: "Deutsch" }, { value: "en", label: "English" }] } },
        },
      ],
      computeLabel: (s) => (L[s.name] ? t(L[s.name]) : s.name),
    };
  }

  setConfig(config) {
    this._config = config || {};
    this._bildFehler = false;
    if (this._hass) this._sync();
  }

  getCardSize() {
    return 12;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: "auto" };
  }

  set hass(h) {
    this._hass = h;
    this._sync();
  }

  connectedCallback() {
    this._uhr = setInterval(() => this._hass && this._sync(), 30000);
  }

  disconnectedCallback() {
    clearInterval(this._uhr);
    if (this._rad) this._radEnde(false);
    if (this._neu) this._antwort(false);
  }

  // ---------- Zustände ----------

  // Statussensor aus der Konfiguration, sonst der erste gefundene
  _quelle() {
    const st = this._hass.states;
    const id = this._config.entity || this._gefunden;
    let s = st[id];
    if (!this._config.entity && !istStatus(s)) {
      s = Object.values(st).find(istStatus);
      if (s) this._gefunden = s.entity_id;
    }
    this._status = istStatus(s) ? s : null;
    this._q = this._status ? this._status.attributes.sources : {};
  }

  // Interner Name -> echte Entität, auch wenn sie umbenannt wurde
  _id(id) {
    const m = /^input_\w+\.bfc_(\w+)$/.exec(id);
    return m && this._status ? this._status.attributes.entities[m[1]] : id;
  }

  _st(id) {
    return id ? this._hass.states[this._id(id)] : undefined;
  }

  // Zusatzangabe des Statussensors
  _merk(k) {
    return this._status ? this._status.attributes[k] : undefined;
  }

  // Auswahlwerte immer mit den internen Namen
  _wert(id, s) {
    return id.startsWith("input_select.") ? WAHL[s.state] || s.state : s.state;
  }

  _zahl(id) {
    const s = this._st(id);
    const v = s ? parseFloat(s.state) : NaN;
    return Number.isFinite(v) ? v : null;
  }

  // Leistung in W, auch wenn der Sensor kW liefert
  _watt(id) {
    const v = this._zahl(id);
    return v === null ? null : v * (this._st(id).attributes.unit_of_measurement === "kW" ? 1000 : 1);
  }

  // Eigene Eingabe sofort zeigen, bis Home Assistant sie bestätigt
  _val(id) {
    const o = this._offen && this._offen[id];
    const s = this._st(id);
    if (o) {
      const gleich = s && (typeof o.v === "number" ? parseFloat(s.state) === o.v : this._wert(id, s) === o.v);
      if (o.gesendet && (gleich || Date.now() - o.gesendet > (id === PRIO ? 90000 : 5000))) delete this._offen[id];
      else return o.v;
    }
    if (!s) return null;
    if (id.startsWith("input_number.")) return parseFloat(s.state) || 0;
    return this._wert(id, s);
  }

  // „Wieder aus unter“ wirkt höchstens bis „Einspeisen erst ab“, der gespeicherte Wert bleibt
  _wirksamRoh(id) {
    const v = this._val(id) || 0;
    const ein = this._val(NUM("pv_min"));
    return id === NUM("pv_off") && ein > 0 ? Math.min(v, ein) : v;
  }

  // Grenzen des Speichers gelten auch dann, wenn etwas anderes eingestellt ist
  _wirksam(id) {
    const v = this._wirksamRoh(id);
    if (id !== NUM("device_min") && id !== NUM("device_max")) return v;
    const k = this._kann();
    return Math.min(k.max, Math.max(k.min, v));
  }

  _setze(id, v, warte = 0) {
    this._offen = this._offen || {};
    const alt = this._offen[id];
    if (alt) clearTimeout(alt.timer);
    const o = { v, gesendet: 0 };
    this._offen[id] = o;
    o.timer = setTimeout(() => {
      o.gesendet = Date.now();
      const [d, dienst, daten] = {
        input_number: ["number", "set_value", { value: v }],
        input_select: ["select", "select_option", { option: this._option(id, v) }],
        input_datetime: ["time", "set_value", { time: v }],
        input_boolean: ["switch", v === "on" ? "turn_on" : "turn_off", {}],
      }[id.split(".")[0]];
      Promise.resolve(this._hass.callService(id === PRIO ? this._id(id).split(".")[0] : d, dienst, { entity_id: this._id(id), ...daten })).catch(() => {
        delete this._offen[id];
        this._sync();
      });
      setTimeout(() => this._sync(), 5200);
    }, warte);
    this._sync();
  }

  // Name in der Karte -> Auswahlwert der Integration
  _option(id, v) {
    const o = ((this._st(id) || {}).attributes || {}).options || [];
    return o.includes(v) ? v : o.find((x) => WAHL[x] === v) || v;
  }

  _grenzen(id) {
    const a = (this._st(id) || {}).attributes || {};
    const g = { min: a.min ?? 0, max: a.max ?? 800, step: a.step ?? 1 };
    if (istWatt(id)) {
      const d = this._geraet();
      g.max = d.max;
      g.step = d.step;
    } else if (id === NUM("device_min") || id === NUM("device_max")) {
      const k = this._kann();
      g.min = Math.max(id === NUM("device_min") ? 10 : g.min, k.min);
      g.max = Math.max(g.min, Math.min(g.max, k.max));
    } else if (/_pv_(min|off)$/.test(id)) g.max = Math.max(1000, this._geraet().max);
    else if (/_passthrough_min$/.test(id)) g.max = this._geraet().max;
    return g;
  }

  // Was die Ausgangsleistung des Speichers laut Home Assistant zulässt
  _kann() {
    const a = (this._st(this._q.output) || {}).attributes || {};
    return { min: +a.min || 0, max: +a.max || Infinity };
  }

  // Was der Speicher kann, eingestellt unter „Speicher“
  _geraet() {
    const k = this._kann();
    const max = Math.max(k.min, Math.min(k.max, this._val(NUM("device_max")) || 800));
    return { min: Math.min(max, Math.max(1, k.min, this._val(NUM("device_min")) || 0)), max, step: this._val(NUM("device_step")) || 10 };
  }

  // 0 oder in den Grenzen und im Raster des Speichers
  _leistung(v) {
    const d = this._geraet();
    if (v <= 0) return 0;
    if (v < d.min) return v * 2 < d.min ? 0 : d.min;
    return Math.min(d.max, Math.max(d.min, Math.round(v / d.step) * d.step));
  }

  // ---------- Rückfrage gegen versehentliches Umschalten ----------

  _frage(id, neu, titel, text) {
    const alt = this._val(id);
    if (neu === alt) return;
    this._frageAuf({ id, v: neu }, titel, text || this._t("Von „{alt}“ zu „{neu}“ wechseln.", { alt: this._t(alt), neu: this._t(neu) }));
  }

  _frageAuf(neu, titel, text) {
    this._neu = neu;
    this._seit = Date.now();
    this.$("frage_t").textContent = titel;
    this.$("frage_x").textContent = text;
    this.$("frage").showModal();
  }

  _antwort(ja) {
    const n = this._neu;
    this._neu = null;
    this.$("frage").close();
    if (!n) return;
    if (n.vorschau) delete this._offen[n.id];
    if (ja) this._setze(n.id, n.v);
    else this._sync();
  }

  // ---------- Verschiebbare Striche auf den Balken ----------

  // Feste Skala, damit sich die Striche nicht mit der Sonne verschieben
  _skala() {
    const max = this._geraet().max;
    return this._val(NUM("pv_min")) > max ? this._grenzen(NUM("pv_min")).max : max;
  }

  _griffBau() {
    this._griffe(this.$("pvbalken"), { m_ein: NUM("pv_min"), m_aus: NUM("pv_off") }, { m_ein: "t_ein", m_aus: "t_aus" }, () => this._skala());
    this._griffe(this.$("akkubalken"), { m_min: NUM("battery_min") }, { m_min: "t_min" }, () => 100);
  }

  _griffe(balken, E, T, skala) {
    let z = null;
    const mark = (k, an) => [k, T[k]].forEach((e) => this.$(e).classList.toggle("zieht", an));
    const rund = (k, v) => {
      const g = this._grenzen(E[k]);
      const oben = k === "m_aus" ? this._val(E.m_ein) : z ? z.max : g.max;
      return clamp(g.min, Math.min(g.max, oben), Math.round(v / g.step) * g.step);
    };
    const ende = (nehmen) => {
      if (!z) return;
      const { k, v, alt } = z;
      z = null;
      if (!k || !this._offen) return;
      mark(k, false);
      if (nehmen && v !== alt) {
        // Der Strich bleibt bis zur Antwort an der neuen Stelle
        const e = k === "m_min" ? "%" : "W";
        this._frageAuf({ id: E[k], v, vorschau: true }, this._t("„{name}“ ändern?", { name: this.$(k).getAttribute("aria-label") }),
          this._t("Von {alt} auf {neu}.", { alt: `${alt} ${e}`, neu: `${v} ${e}` }) + (k === "m_ein" && !v ? " " + this._t("Damit ist die Prüfung aus.") : ""));
        return;
      }
      delete this._offen[E[k]];
      this._sync();
    };
    balken.addEventListener("pointerdown", (ev) => {
      if (z || ev.button || !ev.target.closest(".griff")) return;
      const r = balken.getBoundingClientRect();
      const max = skala();
      let wahl = "m_min";
      if (E.m_ein) {
        const ein = this._wirksam(E.m_ein);
        const aus = this._wirksam(E.m_aus);
        const wo = (v) => r.left + (v / max) * r.width;
        // Liegen beide Striche übereinander, entscheidet die Zugrichtung
        if (ein > 0 && wo(ein) - wo(aus) < 10) wahl = null;
        else wahl = ein <= 0 || Math.abs(ev.clientX - wo(ein)) <= Math.abs(ev.clientX - wo(aus)) ? "m_ein" : "m_aus";
      }
      z = { x: ev.clientX, id: ev.pointerId, breite: r.width, max, wahl };
      balken.setPointerCapture(ev.pointerId);
    });
    balken.addEventListener("pointermove", (ev) => {
      if (!z || ev.pointerId !== z.id) return;
      const dx = ev.clientX - z.x;
      if (!z.k) {
        // Bloßes Antippen ändert nichts
        if (Math.abs(dx) < 5) return;
        z.k = z.wahl || (dx < 0 && this._wirksam(E.m_aus) > 0 ? "m_aus" : "m_ein");
        z.alt = z.v = this._wirksam(E[z.k]);
        z.x = ev.clientX;
        mark(z.k, true);
        return;
      }
      z.v = rund(z.k, z.alt + (dx / z.breite) * z.max);
      this._offen = this._offen || {};
      const o = this._offen[E[z.k]];
      if (o) clearTimeout(o.timer);
      this._offen[E[z.k]] = { v: z.v, gesendet: 0 };
      this._sync();
    });
    balken.addEventListener("pointerup", () => ende(true));
    balken.addEventListener("pointercancel", () => ende(false));
    balken.addEventListener("keydown", (ev) => {
      const k = ev.target.id;
      const n = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 }[ev.key];
      if (!E[k] || !n) return;
      ev.preventDefault();
      ev.stopPropagation();
      this._setze(E[k], rund(k, this._wirksam(E[k]) + n * this._grenzen(E[k]).step), 600);
    });
  }

  // ---------- Auswahlrad ----------

  _radAuf(b) {
    const id = b.dataset.num;
    const g = this._grenzen(id);
    const werte = [];
    if (istWatt(id)) {
      const d = this._geraet();
      if (!istMax(id)) werte.push(0);
      werte.push(d.min);
      for (let v = Math.floor(d.min / d.step) * d.step + d.step; v < d.max; v += d.step) werte.push(v);
      if (d.max > d.min) werte.push(d.max);
    } else if (id === KAPA) {
      for (let v = 0; v <= g.max; v += 100) werte.push(v);
      // Krumme Werte bleiben wählbar
      const jetzt = this._wirksam(id);
      if (!werte.includes(jetzt)) werte.push(jetzt), werte.sort((a, b) => a - b);
    } else if (id === NUM("device_min") || id === NUM("device_max")) {
      // Erst die Grenze selbst, dann glatte Werte
      for (let v = g.min; v < g.max; v = (Math.floor(v / g.step) + 1) * g.step) werte.push(v);
      werte.push(g.max);
    } else for (let i = 0, n = Math.round((g.max - g.min) / g.step); i <= n; i++) werte.push(g.min + i * g.step);
    const ein = this._val(NUM("pv_min"));
    if (id === NUM("pv_off") && ein > 0) while (werte.length > 1 && werte[werte.length - 1] > ein) werte.pop();
    const ist = this._wirksam(id);
    const start = werte.reduce((k, v, i) => (Math.abs(v - ist) < Math.abs(werte[k] - ist) ? i : k), 0);
    const w = this.$("rolle");
    const d = this.$("rad");
    this._rad = { id, b, werte, start, i: -1 };
    this.$("rad_t").textContent = b.dataset.lbl;
    this.$("rad_u").textContent = b.dataset.unit;
    w.innerHTML = werte.map((v) => `<div><span>${v}</span></div>`).join("");
    w.setAttribute("aria-valuemin", werte[0]);
    w.setAttribute("aria-valuemax", werte[werte.length - 1]);
    b.classList.add("offen");
    d.showModal();
    // Beim Feld öffnen, aber immer ganz im Bild
    const r = b.getBoundingClientRect();
    const h = d.offsetHeight;
    const oben = r.bottom + 6 + h <= innerHeight - 8 ? r.bottom + 6 : r.top - 6 - h;
    d.style.top = `${clamp(8, Math.max(8, innerHeight - h - 8), oben)}px`;
    d.style.left = `${clamp(8, Math.max(8, innerWidth - d.offsetWidth - 8), r.right - d.offsetWidth)}px`;
    w.scrollTop = start * 40;
    this._radDreh();
    w.focus({ preventScroll: true });
  }

  // Zeilen wie auf einer Walze neigen und die mittlere merken
  _radDreh() {
    const o = this._rad;
    if (!o) return;
    const w = this.$("rolle");
    const pos = w.scrollTop / 40;
    const i = clamp(0, o.werte.length - 1, Math.round(pos));
    for (let k = Math.max(0, i - 4); k <= Math.min(o.werte.length - 1, i + 4); k++) {
      const x = clamp(-3, 3, k - pos);
      const e = w.children[k].firstChild;
      e.style.transform = `rotateX(${-x * 24}deg) scale(${1 - Math.abs(x) * 0.06})`;
      e.style.fontWeight = k === i ? 500 : 400;
    }
    if (i === o.i) return;
    o.i = i;
    w.setAttribute("aria-valuenow", o.werte[i]);
    w.setAttribute("aria-valuetext", `${o.werte[i]} ${o.b.dataset.unit}`);
  }

  _radZu(i) {
    const o = this._rad;
    o.ziel = clamp(0, o.werte.length - 1, i);
    clearTimeout(o.t);
    o.t = setTimeout(() => (o.ziel = null), 400);
    // Weite Sprünge ohne Animation, sonst zählt ein Zwischenwert
    const weit = Math.abs(o.ziel - o.i) > 15;
    this.$("rolle").scrollTo({ top: o.ziel * 40, behavior: weit || matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth" });
  }

  _radSchritt(n) {
    const o = this._rad;
    this._radZu((o.ziel ?? o.i) + n);
  }

  _radEnde(nehmen) {
    const o = this._rad;
    if (!o) return;
    this._rad = null;
    clearTimeout(o.t);
    o.b.classList.remove("offen");
    const i = o.ziel ?? o.i;
    this.$("rad").close();
    if (nehmen && i !== o.start) this._setze(o.id, o.werte[i]);
  }

  _radBau() {
    const d = this.$("rad");
    const w = this.$("rolle");
    let zug = null;
    let rest = 0;
    let gezogen = false;
    w.addEventListener("scroll", () => this._radDreh(), { passive: true });
    // Mausrad: eine Raste ist ein Schritt
    w.addEventListener("wheel", (ev) => {
      ev.preventDefault();
      if (!this._rad) return;
      const y = ev.deltaY;
      rest += ev.deltaMode || Math.abs(y) >= 50 ? Math.sign(y) * 40 : y;
      const n = Math.trunc(rest / 40);
      rest -= n * 40;
      if (n) this._radSchritt(n);
    }, { passive: false });
    // Mit der Maus ziehen, Finger scrollen von selbst
    w.addEventListener("pointerdown", (ev) => {
      gezogen = false;
      if (this._rad) this._rad.ziel = null;
      if (ev.pointerType === "mouse" && ev.button === 0) zug = { y: ev.clientY, top: w.scrollTop };
    });
    w.addEventListener("pointermove", (ev) => {
      if (!zug) return;
      const y = zug.y - ev.clientY;
      if (!gezogen && Math.abs(y) < 4) return;
      if (!gezogen) {
        gezogen = true;
        w.classList.add("zieht");
        w.setPointerCapture(ev.pointerId);
      }
      w.scrollTop = zug.top + y;
    });
    ["pointerup", "pointercancel"].forEach((t) => w.addEventListener(t, () => {
      if (zug && gezogen) {
        w.classList.remove("zieht");
        if (this._rad) this._radZu(Math.round(w.scrollTop / 40));
      }
      zug = null;
    }));
    w.addEventListener("click", (ev) => {
      const e = ev.target.closest(".rolle > div");
      if (e && !gezogen && this._rad) this._radZu([...w.children].indexOf(e));
    });
    d.addEventListener("keydown", (ev) => {
      ev.stopPropagation();
      if (!this._rad || ev.target !== w) return;
      const n = { ArrowUp: -1, ArrowDown: 1, PageUp: -5, PageDown: 5, Home: -1e4, End: 1e4 }[ev.key];
      if (n) this._radSchritt(n);
      else if (ev.key === "Enter") this._radEnde(true);
      else return;
      ev.preventDefault();
    });
    // Daneben tippen übernimmt wie beim Uhrzeit-Rad, Escape verwirft
    d.addEventListener("click", (ev) => {
      if (ev.target !== d) return;
      const r = d.getBoundingClientRect();
      if (ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom) this._radEnde(true);
    });
    d.addEventListener("close", () => this._radEnde(false));
  }

  // ---------- Aufbau (einmalig) ----------

  _bau() {
    const t = (x) => this._t(x);
    // Bei Sprachwechsel wird neu aufgebaut
    this._alt = {};
    this._bild = undefined;
    this._rad = this._neu = null;
    const r = this.shadowRoot || this.attachShadow({ mode: "open" });
    r.innerHTML = `<style>${CSS}</style><ha-card>
      <div class="fehlt" id="fehlt" hidden></div>
      <div id="alles">
      <div class="foto" id="foto" hidden role="img" aria-label="${t("Energiefluss zwischen Sonne, Akku, Haus und Netz")}">
        ${ZEITEN.map((z) => `<img id="i_${z}" alt="">`).join("")}
        <svg viewBox="0 0 1800 600" preserveAspectRatio="xMidYMid slice" id="leitung" aria-hidden="true">
          ${["pv", "haus", "netz"].map((k) => `<path class="bahn" id="b_${k}l"/><path class="fluss" id="g_${k}"/>`).join("")}
          <polygon id="g_akku"/>
        </svg>
      </div>${szene(t)}<div class="innen">
        <div>
          <div class="kopf"><div class="gross"><span id="watt">–</span><small>W</small></div><div class="grund"><div id="grund" aria-live="polite"></div><div class="soll" id="soll" hidden></div></div>${info("mode", t("Kurz erklärt"))}</div>
          <div class="werte">
            <div class="wert" id="wk_pv" style="--c:var(--sonne)"><b id="w_pv">–</b><span>${t("Sonne")}</span></div>
            <div class="wert" style="--c:var(--akku)"><b id="w_akku">–</b><span>${t("Akku")}</span></div>
            <div class="wert" id="wk_haus" style="--c:var(--leise)"><b id="w_haus">–</b><span>${t("Haus")}</span></div>
            <div class="wert" id="wk_netz" style="--c:var(--netz)"><b id="w_netz">–</b><span id="l_netz">${t("Netzbezug")}</span></div>
          </div>
          <div class="modi" role="group" aria-label="${t("Betriebsart")}">${MODI.map(
            ([v, l, i]) => `<button type="button" data-modus="${v}" aria-label="${t(v)}"><ha-icon icon="${i}"></ha-icon>${t(l)}</button>`
          ).join("")}</div>

          <div class="panel" data-panel="Pause"><p class="hinweis">${t("Die Automation greift nicht ein. Der Speicher behält seine letzte Einstellung.")}</p></div>
          <div class="panel" data-panel="Aus"><p class="hinweis">${t("Die Abgabe ist ausgeschaltet. Sonnenstrom lädt den Akku.")}</p></div>

          <div class="panel" data-panel="Fester Wert">
            <div class="regler"><input type="range" id="fest" min="0" max="800" step="1" aria-label="${t("Fester Wert in Watt")}"><button type="button" class="zahl" data-num="${NUM("fixed")}" data-lbl="${t("Fester Wert")}" data-unit="W" aria-haspopup="dialog"></button></div>
          </div>

          <div class="panel" data-panel="Zeitplan">
            <div class="tag" id="tag"></div>
            <div class="pvzeit" id="pvzeit"></div>
            <div class="std"><span>0</span><span>6</span><span>12</span><span>18</span><span>${t("24 Uhr")}</span></div>
            <div class="legende" id="leg"><i></i>${t("Einspeisung nur mit genug Sonne")}</div>
            <div class="tabs" role="group" aria-label="${t("Abschnitt wählen")}">${NRS.map((n) => `<button type="button" data-tab="${n}"></button>`).join("")}</div>
            ${NRS.map(
              (n) => `<div data-abschnitt="${n}">
                <div class="art" role="group" aria-label="${t("Art")}">${["Fester Wert", "Automatik", "Aus"]
                  .map((a) => `<button type="button" data-art="${n}" data-v="${a}">${t(a)}</button>`).join("")}</div>
                ${zeit(TIME("start_" + n), t("Beginn"))}
                <div data-nurfest="${n}">${step(NUM("power_" + n), t("Leistung"), "W")}</div>
                <div data-nurauto="${n}">${step(NUM("target_" + n), t("Zielwert Netzbezug"), "W")}${step(NUM("min_" + n), t("Mindestens einspeisen"), "W")}${step(NUM("max_" + n), t("Höchstens einspeisen"), "W")}</div>
              </div>`
            ).join("")}
          </div>

          <div class="panel" id="p_auto">
            <div id="autowerte">
              ${step(NUM("target"), t("Zielwert Netzbezug"), "W")}
              ${step(NUM("min"), t("Mindestens einspeisen"), "W")}
              ${step(NUM("max"), t("Höchstens einspeisen"), "W")}
            </div>
            <div>
              ${mehr(`${t("Feineinstellung")}<span id="f_alle">&nbsp;${t("für alle Abschnitte")}</span>`, step(NUM("tolerance"), t("Toleranz"), "W") + step(NUM("step"), t("Größte Erhöhung pro Schritt"), "W") + step(NUM("interval"), t("Abstand zwischen Änderungen"), "s") + step(NUM("average"), t("Netzbezug mitteln über"), "s"))}
            </div>
          </div>
        </div>

        <div class="regeln">
          <div class="regel" id="pvregel" style="--c:var(--sonne)">
            <div class="rkopf"><ha-icon icon="mdi:weather-sunny"></ha-icon><b>${t("PV-Mindestwert")}</b>${info("pv", t("PV-Mindestwert"))}<span id="r_pv"></span></div>
            <div class="balken" id="pvbalken"><div class="voll" id="b_pv"></div>
              <div class="griff" id="m_aus" role="slider" tabindex="0" aria-label="${t("Wieder aus unter")}"></div><div class="griff" id="m_ein" role="slider" tabindex="0" aria-label="${t("Einspeisen erst ab")}"></div></div>
            <div class="enden"><span id="t_aus"></span><span id="t_ein"></span></div>
            ${mehr(t("Anpassen"), step(NUM("pv_min"), t("Einspeisen erst ab"), "W") + step(NUM("pv_off"), t("Wieder aus unter"), "W") + step(NUM("pv_delay"), t("Wartezeit"), "min") + zeit(TIME("pv_from"), t("Gilt ab")) + zeit(TIME("pv_until"), t("Gilt bis")))}
          </div>
          <div class="regel" style="--c:var(--akku)">
            <div class="rkopf"><ha-icon icon="mdi:battery-heart-variant"></ha-icon><b>${t("Akkuschutz")}</b>${info("battery", t("Akkuschutz"))}<span id="r_akku"></span></div>
            <div class="balken" id="akkubalken"><div class="voll" id="b_akku"></div><div class="griff" id="m_min" role="slider" tabindex="0" aria-label="${t("Akku-Untergrenze")}"></div></div>
            <div class="marken"><span id="t_min"></span></div>
            ${mehr(t("Anpassen"), step(NUM("battery_min"), t("Untergrenze"), "%") + step(NUM("battery_release"), t("Wieder freigeben nach +"), "%") +
              `<div id="durch">` +
              `<div class="row"><div class="lw"><span class="lbl" id="dl_l">${t("Unter der Grenze Sonnenstrom durchleiten")}</span>${info("passthrough", t("Unter der Grenze Sonnenstrom durchleiten"))}</div><button type="button" class="schalter" role="switch" id="dl" aria-labelledby="dl_l"></button></div>` +
              step(NUM("passthrough_min"), t("Durchleiten ab"), "W") + `</div><div id="lp">${step(PRIO, t("Ladeprioritätslimit"), "%")}</div>`)}
          </div>
          <div class="regel">
            <div class="rkopf"><ha-icon icon="mdi:tune-variant"></ha-icon><b>${t("Speicher")}</b>${info("device", t("Speicher"))}<span id="r_geraet"></span></div>
            <div id="energie" hidden>
              <div class="energie" id="e_balken" role="img"><i class="res" id="e_res"></i><i class="voll" id="e_voll"></i><i id="e_frei"></i></div>
              <div class="ezahl"><span class="res">${t("Reserve")}<b id="z_res"></b></span><span class="voll">${t("Nutzbar")}<b id="z_voll"></b></span><span>${t("Frei")}<b id="z_frei"></b></span></div>
              <div class="erest" id="e_rest"></div>
            </div>
            ${mehr(t("Anpassen"), step(KAPA, t("Batteriekapazität"), "Wh") + step(NUM("device_min"), t("Kleinste Leistung"), "W") + step(NUM("device_max"), t("Größte Leistung"), "W") + step(NUM("device_step"), t("Schrittweite"), "W"))}
          </div>
        </div>
      </div><div class="ver">Version ${VERSION}</div></div></ha-card>
      <dialog class="rad" id="rad" aria-labelledby="rad_t"><h3 id="rad_t"></h3>
        <div class="radw"><i id="rad_u"></i><div class="rolle" id="rolle" tabindex="0" role="spinbutton" aria-labelledby="rad_t"></div></div>
        <div class="radf"><button type="button" data-rad="ab">${t("Abbrechen")}</button><button type="button" data-rad="ok">${t("Fertig")}</button></div></dialog>
      <dialog class="rad frage" id="frage" role="alertdialog" aria-labelledby="frage_t" aria-describedby="frage_x"><b id="frage_t"></b><p id="frage_x"></p>
        <div class="radf"><button type="button" data-frage="nein">${t("Abbrechen")}</button><button type="button" data-frage="ja">${t("Bestätigen")}</button></div></dialog>
      <dialog class="rad frage info" id="info" aria-labelledby="info_t"><b id="info_t"></b><p id="info_x" tabindex="0"></p>
        <div class="radf"><button type="button" data-zu>${t("Schließen")}</button></div></dialog>`;

    this.$ = (id) => r.getElementById(id);
    this.$$ = (q) => [...r.querySelectorAll(q)];
    ZEITEN.forEach((z) => this.$("i_" + z).addEventListener("error", () => {
      this._bildFehler = true;
      this._sync();
    }));

    if (!this._klick) r.addEventListener("click", (this._klick = (ev) => {
      const b = ev.target.closest("button");
      if (!b) return;
      const d = b.dataset;
      if (d.modus) this._frage(MODUS, d.modus, this._t("Betriebsart ändern?"));
      else if (d.frage) this._antwort(d.frage === "ja");
      else if (d.tab) { this._tab = +d.tab; this._sync(); }
      else if (d.art) {
        const ab = String(this._val(TIME("start_" + d.art)) || "").slice(0, 5);
        this._frage(SEL("type_" + d.art), d.v, this._t("Abschnitt ab {ab} Uhr ändern?", { ab }));
      }
      else if (b.id === "dl") {
        const an = this._val(DURCH) !== "on";
        this._frage(DURCH, an ? "on" : "off", this._t(an ? "Durchleiten einschalten?" : "Durchleiten ausschalten?"), this._t(an
          ? "Unter der Akku-Untergrenze geht Sonnenstrom weiter ins Haus."
          : "Unter der Akku-Untergrenze lädt der Sonnenstrom nur den Akku."));
      }
      else if (d.num) this._radAuf(b);
      else if (d.info) {
        this.$("info_t").textContent = d.lbl;
        this.$("info_x").textContent = INFO[d.info][this._spr === "de" ? 0 : 1];
        this.$("info").showModal();
        this.$("info_x").scrollTop = 0;
      } else if ("zu" in d) this.$("info").close();
      else if (d.rad) this._radEnde(d.rad === "ok");
    }));
    this._radBau();
    const inf = this.$("info");
    inf.addEventListener("keydown", (ev) => ev.stopPropagation());
    inf.addEventListener("click", (ev) => {
      if (ev.target !== inf) return;
      const k = inf.getBoundingClientRect();
      if (ev.clientX < k.left || ev.clientX > k.right || ev.clientY < k.top || ev.clientY > k.bottom) inf.close();
    });
    const q = this.$("frage");
    q.addEventListener("keydown", (ev) => ev.stopPropagation());
    q.addEventListener("close", () => this._neu && this._antwort(false));
    q.addEventListener("click", (ev) => {
      // Das Loslassen nach dem Ziehen darf die Rückfrage nicht gleich schließen
      if (ev.target !== q || (this._neu && this._neu.vorschau && Date.now() - this._seit < 350)) return;
      const k = q.getBoundingClientRect();
      if (ev.clientX < k.left || ev.clientX > k.right || ev.clientY < k.top || ev.clientY > k.bottom) this._antwort(false);
    });
    this.$$("[data-time]").forEach((i) =>
      i.addEventListener("change", () => i.value && this._setze(i.dataset.time, i.value.slice(0, 5) + ":00", 400))
    );
    this._griffBau();
    const f = this.$("fest");
    f.addEventListener("input", () => {
      this._setze(NUM("fixed"), this._leistung(+f.value), 600);
    });
  }

  _t(s, v) {
    return text(this._spr, s, v);
  }

  // Nur schreiben, wenn sich etwas ändert: unnötige DOM-Ersetzungen lassen die Seite auf dem iPhone/iPad springen
  _txt(id, v) {
    const e = this.$(id), t = String(v);
    if (e.textContent !== t) e.textContent = t;
  }

  _html(id, h) {
    this._alt = this._alt || {};
    if (this._alt[id] !== h) {
      this.$(id).innerHTML = h;
      this._alt[id] = h;
    }
  }

  // ---------- Anzeige aktualisieren ----------

  _sync() {
    if (!this._hass || !this._config) return;
    this._quelle();
    const w0 = this._config.language;
    const spr = w0 === "de" || w0 === "en" ? w0 : deutsch((this._hass.locale || {}).language || this._hass.language || navigator.language) ? "de" : "en";
    if (!this.$ || spr !== this._spr) {
      this._spr = spr;
      this._bau();
    }
    const T = (x, v) => this._t(x, v);
    const fehlt = !this._status || !this._st(MODUS) || !this._st(NUM("device_max"));
    this.$("fehlt").hidden = !fehlt;
    this.$("alles").hidden = fehlt;
    if (fehlt) {
      this.$("fehlt").textContent =
        T("Battery Feed-in Control ist noch nicht eingerichtet oder gerade nicht erreichbar. Einrichten: Einstellungen > Geräte & Dienste > Integration hinzufügen.");
      return;
    }
    const jetzt = this._jetzt ? this._jetzt() : new Date();
    const m = jetzt.getHours() * 60 + jetzt.getMinutes();
    const akt = this.shadowRoot.activeElement;
    const modus = this._val(MODUS);

    const pv = this._watt(this._q.solar);
    const akku = this._zahl(this._q.battery);
    const nz = this._watt(this._q.grid);
    const netz = nz !== null && this._q.grid_inverted ? -nz : nz;
    const status = this._status.state;
    const gleich = this._merk("pending") > 0 ? this._merk("pending") : 0;
    const meter = this._merk("type") === "automatic" ? this._merk("smart_meter") : "ok";
    let ab = this._zahl(this._q.output);
    const sch = this._st(this._q.switch);
    if (sch && sch.state === "off") ab = 0;
    if (ab === null && !["paused", "unavailable_source"].includes(status)) ab = this._merk("power");

    // Gemessene Einspeisung hat Vorrang vor der Vorgabe. Das Vorzeichen hängt
    // vom Anschluss ab, unter 5 W ist es nur der Eigenverbrauch des Wechselrichters.
    const soll = ab;
    let mess = this._watt(this._q.measurement);
    if (mess !== null) {
      mess = Math.abs(mess) < 5 ? 0 : Math.abs(mess);
      ab = mess;
    }

    // Kopf
    const w = (x) => (x === null ? "–" : `${Math.round(x)} W`);
    this._txt("watt", ab === null ? "–" : Math.round(ab));
    const frei = Math.min(100, this._val(NUM("battery_min")) + this._val(NUM("battery_release")));
    let g = T(ab > 0 ? "werden eingespeist" : "Keine Einspeisung");
    if (status === "unavailable_source") g = T("Speicher ist nicht erreichbar");
    else if (modus === "Pause") g = T("Pause, die Automation greift nicht ein");
    else if (modus === "Aus") g = T(ab > 0 ? "Wird ausgeschaltet" : "Abgabe ist ausgeschaltet");
    else if (status === "waiting_for_sun") g = T("Wartet auf {w} W Sonne", { w: this._val(NUM("pv_min")) });
    else if (status === "battery_locked") g = T("Akku lädt erst bis {p} %", { p: frei });
    else if (mess === null && gleich) g = T("werden eingespeist, gleich {w} W", { w: gleich });
    else if (mess === 0 && soll > 0) g = T("Noch keine Einspeisung gemessen");
    else if (status === "solar_only") g = T("nur Sonnenstrom, der Akku wird geschont");
    else if (meter === "none") g = T("Automatik braucht ein Smartmeter, eingespeist wird das Minimum");
    if (meter === "missing") g += ". " + T("Smartmeter liefert keine Werte");
    const sz = this.$("soll");
    sz.hidden = !this._q.measurement;
    const szText = mess === null ? T("Messung fehlt, gezeigt wird die Vorgabe")
      : soll === null ? "" : (soll > 0 ? T("Vorgabe {w} W", { w: Math.round(soll) }) : T("Vorgabe aus")) + (gleich ? ", " + T("gleich {w} W", { w: gleich }) : "");
    this._txt("soll", szText);
    if (this.$("grund").textContent !== g) this._txt("grund", g);

    this._txt("w_pv", w(pv));
    this._txt("w_akku", akku === null ? "–" : `${Math.round(akku)} %`);
    this._txt("w_haus", netz === null || ab === null ? "–" : w(Math.max(0, netz + ab)));
    this._txt("w_netz", netz === null ? "–" : w(Math.abs(netz)));
    const rueck = netz !== null && netz < 0;
    this._txt("l_netz", T(rueck ? "Ins Netz" : "Netzbezug"));
    this.$("wk_netz").style.setProperty("--c", rueck ? "var(--rueck)" : "var(--netz)");

    this._szene(jetzt, pv, akku, netz, ab);

    // Betriebsart
    this.$$("[data-modus]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.modus === modus));
    this.$$("[data-panel]").forEach((p) => (p.hidden = p.dataset.panel !== modus));
    const artVon = (n) => this._val(SEL("type_" + n));
    // Ohne Smartmeter entfällt alles, was den Netzbezug braucht. Eine schon
    // gewählte Automatik bleibt sichtbar, damit man sie umstellen kann.
    const ohne = !this._q.grid;
    // Ohne Solarsensor entfällt der PV-Mindestwert
    this.$("wk_pv").hidden = this.$("pvregel").hidden = this.$("pvzeit").hidden = !this._q.solar;
    this.$("wk_haus").hidden = this.$("wk_netz").hidden = ohne;
    this.$$('[data-modus="Automatik"]').forEach((b) => (b.hidden = ohne && modus !== "Automatik"));
    this.$$('[data-v="Automatik"]').forEach((b) => (b.hidden = ohne && artVon(b.dataset.art) !== "Automatik"));
    this.$$(".modi,.art").forEach((g) => g.style.setProperty("--n", [...g.children].filter((b) => !b.hidden).length));
    this.$("p_auto").hidden = !(modus === "Automatik" || (modus === "Zeitplan" && artVon(this._aktTab(m)) === "Automatik"));

    this.$("autowerte").hidden = modus !== "Automatik";
    this.$("f_alle").hidden = modus !== "Zeitplan";

    // Felder
    this.$$("[data-num]").forEach((b) => {
      const t = `${Math.round(this._wirksam(b.dataset.num))} ${b.dataset.unit}`;
      if (b.textContent === t) return;
      b.textContent = t;
      b.setAttribute("aria-label", T("{name}: {wert}, ändern", { name: b.dataset.lbl, wert: t }));
    });
    this.$$("[data-time]").forEach((i) => {
      if (i !== akt) i.value = String(this._val(i.dataset.time) || "").slice(0, 5);
    });
    this.$("dl").setAttribute("aria-checked", this._val(DURCH) === "on");
    const fest = this._val(NUM("fixed"));
    const dmax = this._geraet().max;
    if (this.$("fest").max !== String(dmax)) this.$("fest").max = dmax;
    this.$("fest").value = fest;
    this.$("fest").style.setProperty("--v", `${clamp(0, 100, (fest / dmax) * 100)}%`);

    if (modus === "Zeitplan") this._plan(m);
    this._regeln(m, pv, akku);
    this._energie(pv, akku, ab);
  }

  _starts() {
    return NRS.map((n) => ({ n, t: minuten(this._val(TIME("start_" + n))) })).sort((a, b) => a.t - b.t || a.n - b.n);
  }

  _laufend(m) {
    const s = this._starts();
    // Bei gleicher Startzeit gilt wie in der Automation der erste Abschnitt
    const vor = s.filter((a) => a.t <= m);
    const t = (vor.length ? vor[vor.length - 1] : s[s.length - 1]).t;
    return s.find((a) => a.t === t).n;
  }

  _aktTab(m) {
    return this._tab || this._laufend(m);
  }

  _plan(m) {
    const s = this._starts().filter((a, i, l) => l.findIndex((b) => b.t === a.t) === i);
    const lauf = this._laufend(m);
    const tab = this._aktTab(m);
    const teile = [];
    s.forEach((a, i) => {
      const e = i + 1 < s.length ? s[i + 1].t : 1440;
      teile.push([a.n, a.t, e]);
    });
    if (s[0].t > 0) teile.unshift([s[s.length - 1].n, 0, s[0].t]);
    const tagHtml =
      teile.map(([n, a, e]) => {
        const art = this._val(SEL("type_" + n));
        const watt = this._val(NUM("power_" + n));
        const aus = art === "Aus" || (art === "Fester Wert" && !watt);
        const h = aus ? 24 : art === "Automatik" ? 78 : 26 + clamp(0, 1, watt / this._geraet().max) * 72;
        const b = ((e - a) / 1440) * 100;
        const text = b < 9 ? "" : aus ? this._t("Aus") : art === "Automatik" ? this._t("Auto") : b < 13 ? watt : `${watt} W`;
        return `<button type="button" tabindex="-1" aria-hidden="true" data-tab="${n}" class="block${aus ? " off" : art === "Automatik" ? " auto" : ""}${n === tab ? " gew" : ""}" style="left:${(a / 1440) * 100}%;width:${b}%;height:${h}px">${text}</button>`;
      }).join("") + `<div class="jetzt" style="left:${(m / 1440) * 100}%"></div>`;
    this._html("tag", tagHtml);

    const von = minuten(this._val(TIME("pv_from")));
    const bis = minuten(this._val(TIME("pv_until")));
    const aktiv = !!this._q.solar && this._val(NUM("pv_min")) > 0;
    const st = !aktiv ? [] : von === bis ? [[0, 1440]] : von < bis ? [[von, bis]] : [[0, bis], [von, 1440]];
    this._html("pvzeit", st.map(([a, b]) => `<i style="left:${(a / 1440) * 100}%;width:${((b - a) / 1440) * 100}%"></i>`).join(""));
    this.$("leg").hidden = !aktiv;

    this.$$(".tabs button").forEach((b) => {
      const n = +b.dataset.tab;
      const t = String(this._val(TIME("start_" + n)) || "").slice(0, 5);
      if (b.textContent !== t) b.textContent = t;
      b.setAttribute("aria-label", this._t("Abschnitt {n} ab {ab}", { n, ab: t }) + (n === lauf ? ", " + this._t("läuft gerade") : ""));
      b.setAttribute("aria-pressed", n === tab);
      b.classList.toggle("lauf", n === lauf);
    });
    this.$$("[data-abschnitt]").forEach((d) => (d.hidden = +d.dataset.abschnitt !== tab));
    this.$$("[data-art]").forEach((b) => b.setAttribute("aria-pressed", this._val(SEL("type_" + b.dataset.art)) === b.dataset.v));
    this.$$("[data-nurfest]").forEach((d) => (d.hidden = this._val(SEL("type_" + d.dataset.nurfest)) !== "Fester Wert"));
    this.$$("[data-nurauto]").forEach((d) => (d.hidden = this._val(SEL("type_" + d.dataset.nurauto)) !== "Automatik"));
  }

  _regeln(m, pv, akku) {
    const ein = this._val(NUM("pv_min"));
    const aus = Math.min(ein, this._val(NUM("pv_off")));
    const von = minuten(this._val(TIME("pv_from")));
    const bis = minuten(this._val(TIME("pv_until")));
    const gilt = von === bis || (von < bis ? m >= von && m < bis : m >= von || m < bis);
    const frei = this._merk("solar_ok");
    const max = this._skala();
    const pz = (v) => `${clamp(0, 100, (v / max) * 100)}%`;
    this.$("b_pv").style.width = pz(pv || 0);
    this.$("m_aus").hidden = this.$("t_aus").hidden = ein <= 0;
    [["m_ein", ein], ["m_aus", aus]].forEach(([k, v]) => {
      const e = this.$(k);
      e.style.left = pz(v);
      e.setAttribute("aria-valuemin", 0);
      e.setAttribute("aria-valuemax", k === "m_aus" ? ein : max);
      e.setAttribute("aria-valuenow", v);
      e.setAttribute("aria-valuetext", `${v} W`);
    });
    this._txt("t_ein", ein > 0 ? this._t("ein ab {w} W", { w: ein }) : this._t("ohne Mindestwert"));
    this._txt("t_aus", this._t("aus unter {w} W", { w: aus }));
    this._txt("r_pv", ein <= 0 ? this._t("Prüfung aus")
      : !gilt ? this._t("gilt erst ab {ab}", { ab: `${pad(Math.floor(von / 60))}:${pad(von % 60)}` })
      : this._t(frei ? "genug Sonne" : "zu wenig Sonne"));

    const min = this._val(NUM("battery_min"));
    const gesperrt = this._merk("battery_locked");
    this.$("b_akku").style.width = `${clamp(0, 100, akku || 0)}%`;
    const mg = this.$("m_min");
    mg.style.left = `${min}%`;
    mg.setAttribute("aria-valuemin", 0);
    mg.setAttribute("aria-valuemax", this._grenzen(NUM("battery_min")).max);
    mg.setAttribute("aria-valuenow", min);
    mg.setAttribute("aria-valuetext", `${min} %`);
    const t = this.$("t_min");
    this._txt("t_min", this._t("nicht unter {p} %", { p: min }));
    t.classList.toggle("li", min > 60);
    t.style.left = `${min}%`;
    this.$("durch").hidden = !this._q.solar;
    this.$("lp").hidden = this._zahl(PRIO) === null;
    const d = this._geraet();
    this._txt("r_geraet", this._t("{a} bis {b} W", { a: d.min, b: d.max }));
    this._txt("r_akku", gesperrt ? this._t("gesperrt bis {p} %", { p: Math.min(100, min + this._val(NUM("battery_release"))) }) : this._t("Akku frei"));
  }

  // Energie in kWh: Reserve unter der Untergrenze, nutzbar, frei
  _energie(pv, akku, ab) {
    const kap = this._zahl(KAPA) === null ? 0 : this._wirksam(KAPA);
    const aus = !(kap > 0) || akku === null;
    this.$("energie").hidden = aus;
    if (aus) return;
    const soc = clamp(0, 100, akku);
    const res = Math.min(soc, this._val(NUM("battery_min")));
    const teile = { res, voll: soc - res, frei: 100 - soc };
    const z = (v) => v.toLocaleString(this._spr, { maximumFractionDigits: 2, minimumFractionDigits: 1 });
    const kwh = (p) => `${z((kap * p) / 1e5)} kWh`;
    for (const [k, p] of Object.entries(teile)) {
      this.$("e_" + k).style.width = `${p}%`;
      this._txt("z_" + k, kwh(p));
    }
    const text = `${this._t("Energie im Speicher")}: ${this._t("Reserve")} ${kwh(res)}, ${this._t("Nutzbar")} ${kwh(teile.voll)}, ${this._t("Frei")} ${kwh(teile.frei)}`;
    if (this.$("e_balken").getAttribute("aria-label") !== text) this.$("e_balken").setAttribute("aria-label", text);
    // Der Akku liefert nur, was die Sonne nicht deckt
    const last = ab === null || (this._q.solar && pv === null) ? 0 : ab - (pv || 0);
    const h = last > 10 ? (kap * teile.voll) / 100 / last : 0;
    const zeit = h >= 10 ? `${Math.round(h)} h` : h >= 1 ? `${h.toLocaleString(this._spr, { maximumFractionDigits: 1 })} h` : `${Math.max(5, Math.round(h * 12) * 5)} min`;
    this.$("e_rest").hidden = !(h > 0);
    this._txt("e_rest", h > 0 ? this._t("Reicht bei {w} W noch etwa {t}", { w: Math.round(ab), t: zeit }) : "");
  }

  // Gewähltes Bild; fehlt eine Datei, erscheint die gezeichnete Szene
  _bildWahl() {
    const b = this._config.image || "house";
    if (this._bildFehler) return "drawn";
    if (b === "own") return this._config.own_image ? b : "drawn";
    return SZENEN[b] ? b : "drawn";
  }

  // Rot: fast leer. Orange: gesperrt, lädt erst bis zur Freigabe. Grün: frei.
  _akkuFarbe(akku, frei, gesperrt, leer) {
    if (akku === null) return frei;
    if (akku <= 10) return leer;
    const zu = this._merk("battery_locked");
    return zu || akku <= this._val(NUM("battery_min")) ? gesperrt : frei;
  }

  _foto(wahl, el, trueb, akku) {
    const eigen = wahl === "own";
    const pfad = this._config.image_path || BILDPFAD;
    const key = eigen ? this._config.own_image : pfad + wahl;
    const sz = SZENEN[wahl];
    if (this._bild !== key) {
      this._bild = key;
      ZEITEN.forEach((z) => {
        const i = this.$("i_" + z);
        if (!eigen) i.src = `${pfad}${wahl}-${z}.webp?v=${VERSION}`;
        else if (z === "day") i.src = key;
        else i.removeAttribute("src");
      });
      this.$("leitung").style.display = eigen ? "none" : "";
      if (sz) ["pv", "haus", "netz"].forEach((k) => {
        const d = "M" + sz[k].map((p) => p.join(" ")).join("L");
        this.$(`b_${k}l`).setAttribute("d", d);
        this.$("g_" + k).setAttribute("d", d);
      });
    }
    const zeit = el > 4 ? "day" : el > -6 ? "evening" : "night";
    ZEITEN.forEach((z) => this.$("i_" + z).classList.toggle("an", z === (eigen ? "day" : zeit)));
    this.$("i_day").style.filter = eigen && zeit !== "day" ? `brightness(${zeit === "evening" ? 0.75 : 0.45})` : "";
    this.$("foto").classList.toggle("trueb", trueb && zeit === "day");
    if (sz) {
      const [a, b, c, d] = sz.akku;
      const t = clamp(0, 1, (akku || 0) / 100);
      const q = (u, v) => u.map((x, i) => (x + (v[i] - x) * t).toFixed(1)).join(",");
      this.$("g_akku").setAttribute("points", `${a} ${b} ${q(b, c)} ${q(a, d)}`);
      this.$("g_akku").setAttribute("fill", this._akkuFarbe(akku, "#3fe0b8", "#ffb03a", "#ff6a4d"));
    }
  }

  _szene(jetzt, pv, akku, netz, ab) {
    const h = jetzt.getHours() + jetzt.getMinutes() / 60;
    const sonne = this._st("sun.sun");
    let el = Math.sin(((h - 6) / 12) * Math.PI) * 30;
    if (sonne && Number.isFinite(sonne.attributes.elevation)) el = sonne.attributes.elevation;
    const tag = clamp(0, 1, (el + 6) / 12);
    const rgb = (c) => `rgb(${c.join(",")})`;
    this.$("sky").setAttribute("fill", rgb(himmel(el)));
    this.$("huegel").setAttribute("fill", rgb(mix([38, 54, 66], [150, 187, 140], tag)));
    this.$("boden").setAttribute("fill", rgb(mix([28, 42, 50], [112, 155, 104], tag)));
    this.$("baum").setAttribute("fill", rgb(mix([34, 60, 58], [84, 135, 88], tag)));
    this.$("fenster").setAttribute("fill", el < 3 ? "#ffd479" : "#9fc0d3");
    this.$("sterne").style.opacity = clamp(0, 0.9, -el / 8);
    const nacht = el < -3;
    const sx = nacht ? 150 : 82 + clamp(0, 1, (h - 7) / 11) * 104;
    const sy = nacht ? 34 : clamp(28, 128, 112 - el * 3.4);
    this.$("sonne").style.transform = `translate(${sx}px,${sy}px)`;
    this.$("scheibe").setAttribute("fill", nacht ? "#e8ecf4" : "#ffc53d");
    const trueb = !nacht && el > 0 && pv !== null && pv < Math.max(80, this._val(NUM("pv_min")));
    this.$("wolke").style.transform = `translate(${sx + 8}px,${sy + 8}px)`;
    this.$("wolke").style.opacity = trueb ? 1 : 0;

    const wahl = this._bildWahl();
    this.$("foto").hidden = wahl === "drawn";
    this.$$(".szene").forEach((x) => x.toggleAttribute("hidden", wahl !== "drawn"));
    if (wahl !== "drawn") this._foto(wahl, el, trueb, akku);

    const ph = 24 * clamp(0, 1, (akku || 0) / 100);
    const peg = this.$("pegel");
    peg.setAttribute("height", ph);
    peg.setAttribute("y", 150 - ph);
    peg.setAttribute("fill", this._akkuFarbe(akku, "#4fc3a8", "#f0a33a", "#e5735c"));

    const fl = (k, p, farbe, rw) => {
      const v = Math.abs(p || 0);
      this.$(`b_${k}l`).classList.toggle("aus", v < 5);
      ["f_", "g_"].forEach((x) => {
        const e = this.$(x + k);
        e.classList.toggle("aus", v < 5);
        e.classList.toggle("rw", !!rw);
        e.style.setProperty("--t", `${clamp(0.3, 1.6, 1.7 - v / 420).toFixed(1)}s`);
        e.style.stroke = farbe;
      });
    };
    fl("pv", pv, "var(--sonne)");
    fl("haus", ab, "var(--akku)");
    fl("netz", netz, netz < 0 ? "var(--rueck)" : "var(--netz)", netz < 0);
  }
}

if (!customElements.get("battery-feed-in-card")) {
  customElements.define("battery-feed-in-card", BatteryFeedInCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "battery-feed-in-card",
    name: text(seite(), "Battery Feed-in Control"),
    description: text(seite(), "Energiefluss, Betriebsart, Zeitplan und Akkuschutz"),
    preview: true,
  });
  console.info(`battery-feed-in-card ${VERSION}`);
}
