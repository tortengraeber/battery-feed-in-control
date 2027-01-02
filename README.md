# Battery Feed-in Control for Home Assistant

**English** · [Deutsch](README.de.md)

**Version 0.5.2 (beta)** · [Changes](CHANGELOG.md) · [MIT licence](LICENSE)

Controls how much power your battery system feeds into the house, independent of the
manufacturer: as a fixed value, by schedule, or automatically based on a smart meter.
You set all values in the user interface, with a graphical dashboard card if you like.
The integration is installed via HACS and set up without YAML.

**[▶ Try the demo](https://tortengraeber.github.io/battery-feed-in-control/demo/?lang=en)**
– usable in the browser, with invented readings.

> **Beta:** So far in use on two systems with an Anker E1600, other battery systems are not
> tested yet. Please watch it closely at first and [report](../../issues/new/choose) how it works with your battery system.

| Day, schedule | Evening, waiting for sun | Night, dark theme |
|---|---|---|
| ![Card during the day with schedule](docs/images/en/day.png) | ![Card in the evening](docs/images/en/evening.png) | ![Card at night with dark theme](docs/images/en/night.png) |

![Card on a wide screen](docs/images/en/wide.png)

*Images with invented readings. The scenes are 3D renderings, not photos.*

## Features

- Fixed value, schedule with four sections, or automatic mode based on a smart meter
- Separate target, minimum and maximum for every automatic section
- Solar minimum: feed in only when there is enough sun
- Battery protection with a lower limit, optionally passing solar power through
- Works without a smart meter, without a solar sensor and without an output switch
- Minimum power, maximum power, step size and speed adjustable to the device
- Card with energy flow, day timeline, energy in the battery in kWh, wheel for all values, English and German
- Short explanation of every item in the card behind an i symbol

## Does it work with my battery system?

It needs these entities in Home Assistant, no matter which integration provides them:

| Entity | Required | Notes |
|---|---|---|
| Output power, `number` or `input_number` in W | yes | the system must follow this value |
| State of charge in % | yes | |
| Output switch, `switch` or `input_boolean` | no | without it, the output power must accept 0 W |
| Solar power in W or kW | no | needed for solar minimum and pass-through |
| Total grid power in W or kW | no | needed for automatic mode |
| Measured feed-in in W or kW | no | only for display |
| Charge priority limit in %, `number` or `input_number` | no | only for systems with this setting, e.g. Anker Solarbank |

**Quick check:** Change the output power by hand on the device page in Home Assistant. If the battery system follows, it will most likely work.

Important: Switch off the system's own regulation (smart meter mode, automatic or
AI mode) and choose the manual mode. Otherwise two controllers work against each other.

| Battery system | Status |
|---|---|
| Anker Solarbank E1600 (1st generation) | running on two systems with an MI80 inverter, with and without a smart meter; the project is derived from the [Anker version](https://github.com/tortengraeber/anker-e1600-home-assistant) |
| Anker Solarbank 2 and 3, Zendure, Marstek, Hoymiles and others | not tested, depends on the entities above |

**No suitable `number` entity?** Create a helper of the type “Number” (`input_number`),
select it as the output power and pass its value on to your device with your own
automation, for example via MQTT or a script:

```yaml
triggers:
  - trigger: state
    entity_id: input_number.battery_output
actions:
  - action: mqtt.publish
    data:
      topic: my_battery/set_output        # change
      payload: "{{ states('input_number.battery_output') | int }}"
```

## Installation

You need Home Assistant 2025.12 or newer and, for the easy way,
[HACS](https://hacs.xyz). Create a backup first (Settings > System > Backups).

**1. Install**

With HACS:
1. Open HACS, three-dot menu at the top right > “Custom repositories”.
2. Enter `https://github.com/tortengraeber/battery-feed-in-control`, type
   “Integration”, and add it. Or directly:
   [Open in HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=tortengraeber&repository=battery-feed-in-control&category=integration).
3. Search for “Battery Feed-in Control” and download it.
4. Restart Home Assistant.

Without HACS: download via “Code” > “Download ZIP” at the top, copy the folder
`custom_components/battery_feed_in` to `/config/custom_components/` and restart.

**2. Set up**
Settings > Devices & services > Add integration > “Battery Feed-in Control”. Select your
entities, leave optional ones empty if you do not have them. In the second step, enter
the minimum and maximum power from the data sheet. Observe the feed-in limit that
applies in your country, the default is 800 W. Afterwards the mode is “Pause”.

The smart meter must show **positive** values for grid import. If it is the other way
round, turn on “Smart meter shows feed-in as positive”.

**3. Add the card**
Reload the browser or app. Dashboard > Edit > Add card > “Battery Feed-in Control”. No
resource is needed, and the card finds all entities by itself. Only the image and the
language are left to choose. On a computer, a view of the type “Panel (single card)”
gives the card the full width.

**4. Test**
1. Switch off other automations that control the battery system.
2. Set “Start feed-in at” to 0 W and choose the mode “Fixed value” with 200 W.
3. Check in the manufacturer's app whether the value arrives, and measure how long it
   takes.
4. Under “Fine tuning”, set “Time between changes” longer than this time. Then choose
   Schedule or Automatic.

**Several battery systems:** Add the integration once for each system and select the
matching status in the card. Use the automatic mode for only one of them, otherwise they
work against each other on the same smart meter.

**Changing entities later:** Settings > Devices & services > Battery Feed-in Control >
three-dot menu > “Reconfigure”. All values are kept.

### Moving from version 0.2

Up to 0.2 the project consisted of a package, a blueprint and a card to copy. Your
values are not transferred, so write them down first.

1. Delete the old automation, so that two controllers do not run at once.
2. Delete the card from the dashboard and the resource `/local/battery-feed-in-card.js`.
3. Delete these files: `/config/packages/battery_feed_in.yaml`,
   `/config/blueprints/automation/battery_feed_in/`,
   `/config/www/battery-feed-in-card.js` and `/config/www/battery-feed-in/`.
4. Continue with step 1 of the installation.

## Modes

| Mode | Effect |
|---|---|
| Pause | the automation does not interfere |
| Off | feed-in is switched off |
| Fixed value | feeds in the configured value |
| Schedule | four sections, each with start and type (Fixed value, Automatic, Off) |
| Automatic | regulates to the target grid import based on the smart meter |

A section applies until the next one starts, also past midnight. An automatic section
has its own target, minimum and maximum. Tolerance, increase, interval and averaging
apply to all of them.

**Without a smart meter** everything works except Automatic, which then only feeds in
its minimum. Section 2 of the schedule is set to Automatic after the setup, change it
to “Fixed value” in this case.

## Settings and default values

| Setting | Default | Meaning |
|---|---|---|
| **Battery system** | | |
| Minimum / maximum power | 50 / 800 W | what the device can do, apart from 0 W; the selection starts at the limit the device reports |
| Step size | 10 W | values are rounded to it |
| Battery capacity | 0 Wh | display only: reserve, usable energy and remaining time; 0 hides it |
| **Fixed value** | 200 W | |
| **Schedule** | 06:00 200 W, 09:00 Automatic, 17:00 250 W, 22:00 100 W | |
| **Automatic** | | |
| Target grid import | 30 W | how much should come from the grid |
| Minimum / maximum | 0 / 800 W | with minimum 0 W it may switch off completely |
| Tolerance | 20 W | smaller deviations change nothing |
| Largest increase per step | 200 W | decreases are applied in full at once |
| Time between changes | 60 s | at least as long as the device needs to react |
| Average grid import over | 10 s | 0 = only one reading |
| **Solar minimum** | | |
| Start feed-in at | 150 W | 0 W turns the check off |
| Stop below | 50 W | |
| Delay | 1 min | |
| Active from / until | 08:00 / 19:00 | same times: around the clock |
| **Battery protection** | | |
| Lower limit | 15 % | the battery is not discharged below this |
| Release after + | 5 % | so again from 20 % |
| Pass solar power through | on | delivers at most what the sun supplies |
| Pass through from | 150 W | |
| Charge priority limit (optional) | value of the system | set directly on the battery system, which evaluates it itself; below it, it may deliver less |

**Typical speeds:** 10 to 30 s for devices connected locally, 60 to 120 s for control
via a manufacturer's cloud. If the value swings back and forth, increase the interval.

Every value is an entity of its own and can also be used in automations. The button
“Copy automatic values to all sections” copies the values of the Automatic mode, “Reset
to default values” resets everything except the limits of the battery system and pauses
the control. Both are on the device page.

## Troubleshooting

| Message or problem | Cause and solution |
|---|---|
| “Battery system is not reachable” | switch or output power is unavailable, check the integration |
| “Waiting for … W of sun” | solar minimum not reached |
| “Battery charges to … % first” | lower limit reached, feed-in resumes after that |
| “Automatic needs a smart meter” | Automatic is selected, but no smart meter is set |
| “The smart meter provides no values” | no readings; the value is kept for 5 minutes, then the minimum applies |
| The card says “not set up yet” | step 2 is missing, or the integration is just starting |
| The value is set, but nothing happens | the system is not in manual mode, or its own regulation is active |
| The value swings back and forth | increase “Time between changes”, check for a second controller |
| Automatic regulates in the wrong direction | reconfigure the entities and change “Smart meter shows feed-in as positive” |
| It does not switch off | without a switch, the output power must accept 0 W |
| “Custom element doesn't exist” | clear the browser cache, check that the integration is installed |
| Reporting a problem | on the integration page, download the diagnostics via the three-dot menu and attach them to the [issue](../../issues/new/choose) |

## Updating and uninstalling

**Updating:** HACS shows new versions. Download them and restart Home Assistant, your
values are kept.

**Uninstalling:** Delete the card from the dashboard and the entry under Devices &
services, then remove the integration in HACS and restart. The battery system keeps its
last setting.

It can be installed alongside the Anker version, but only one of them may control the
battery system. Set the other one to “Pause”.

## Development

The rules are in `custom_components/battery_feed_in/control.py` (comments in German).
The tests run Home Assistant with simulated devices:

```bash
sh tests/install.sh
pytest
```

## Note

Use at your own risk, no affiliation with any manufacturer or Home Assistant.
Licence: [MIT](LICENSE).
