# Battery Feed-in Control for Home Assistant

**English** · [Deutsch](README.de.md)

**Version 0.2.0 (beta)** · [Changes](CHANGELOG.md) · [MIT licence](LICENSE)

Controls how much power your battery system feeds into the house, independent of the
manufacturer: as a fixed value, by schedule, or automatically based on a smart meter.
You set all values in the user interface, with a graphical dashboard card if you like.

**[▶ Try the demo](https://tortengraeber.github.io/battery-feed-in-control/demo/?lang=en)**
– usable in the browser, with invented readings.

> **Beta:** So far only tested with simulated devices. Please watch it closely at
> first and [report](../../issues/new/choose) how it works with your battery system.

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
- Card with energy flow, day timeline, wheel for all values, English and German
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

**Quick check:** Change the output power by hand under Developer tools > States or on
the device page. If the battery system follows, it will most likely work.

Important: Switch off the system's own regulation (smart meter mode, automatic or
AI mode) and choose the manual mode. Otherwise two controllers work against each other.

| Battery system | Status |
|---|---|
| Anker Solarbank E1600 (1st generation) | derived from the [special version](https://github.com/tortengraeber/anker-e1600-home-assistant), which is the better choice for it |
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

**1. Create a backup**
Settings > System > Backups.

**2. Copy the files**
Download via “Code” > “Download ZIP” at the top and unpack. Copy the folders
`packages` and `blueprints` **from the `en` folder** and the folder `www` to
`/config`. Merge existing folders, do not replace them.

**3. Enable packages**
Your `configuration.yaml` must contain:

```yaml
homeassistant:
  packages: !include_dir_named packages
```

If `homeassistant:` already exists, only add the `packages` line below it.

**4. Check and restart**
Developer tools > YAML > Check configuration. Then restart Home Assistant completely.
The default values are set once, and the mode is “Pause”.

**5. Create the automation**
Settings > Automations & scenes > Blueprints > “Battery Feed-in Control” > Create
automation. Select your entities, leave optional ones empty if you do not have them,
and save. The smart meter must show **positive** values for grid import. If it is the
other way round, turn on “Smart meter has inverted sign”.

**6. Set up the dashboard card**
1. Settings > Dashboards > three-dot menu > Resources > Add resource.
   URL: `/local/battery-feed-in-card.js?v=0.2.0`, type: JavaScript module.
   If “Resources” is missing, turn on “Advanced mode” in your profile.
2. Reload the browser or app.
3. Dashboard > Edit > Add card > “Battery Feed-in Control”. Select the same entities
   as in step 5.

If the card is missing from the list, choose the “Manual” card and paste the contents
of `en/dashboard_card.yaml`. On a computer, a view of the type “Panel (single card)”
gives the card the full width.

**7. Set the limits of your device**
In the card under “Battery system”: minimum power, maximum power and step size
according to the data sheet. Observe the feed-in limit that applies in your country,
the default is 800 W.

**8. Test**
1. Switch off other automations that control the battery system.
2. Set “Start feed-in at” to 0 W and choose the mode “Fixed value” with 200 W.
3. Check in the manufacturer's app whether the value arrives, and measure how long it
   takes.
4. Under “Fine tuning”, set “Time between changes” longer than this time. Then choose
   Schedule or Automatic.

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
| Minimum / maximum power | 50 / 800 W | what the device can do, apart from 0 W |
| Step size | 10 W | values are rounded to it |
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

**Typical speeds:** 10 to 30 s for devices connected locally, 60 to 120 s for control
via a manufacturer's cloud. If the value swings back and forth, increase the interval.

The script “Feed-in: copy automatic values to all sections” copies the values of the
Automatic mode to all sections, “Feed-in: set default values” resets everything.

## Troubleshooting

| Message or problem | Cause and solution |
|---|---|
| “Battery system not reachable, waiting” | switch or output power is unavailable, check the integration |
| “waiting for … W of sun” | solar minimum not reached |
| “battery … below lower limit” | the battery charges up to the release level first |
| “no smart meter” | Automatic is selected, but no smart meter is set |
| “smart meter missing” | no readings; the value is kept for 5 minutes, then the minimum applies |
| Status stays empty | the automation from step 5 is missing or disabled |
| The value is set, but nothing happens | the system is not in manual mode, or its own regulation is active |
| The value swings back and forth | increase “Time between changes”, check for a second controller |
| Automatic regulates in the wrong direction | change “Smart meter has inverted sign” in the blueprint and the card |
| It does not switch off | without a switch, the output power must accept 0 W |
| “Custom element doesn't exist” | check the resource from step 6, clear the cache |

## Updating and uninstalling

**Updating:** Replace all files, adjust the version after `?v=` in the resource and
restart Home Assistant. Your values are kept.

**Uninstalling:** Delete the automation, card and resource, then
`/config/packages/battery_feed_in.yaml`, `/config/blueprints/automation/battery_feed_in/`,
`/config/www/battery-feed-in-card.js` and `/config/www/battery-feed-in/`. Restart.

It can be installed alongside the Anker version, but only one of them may control the
battery system. Set the other one to “Pause”.

## Development

The files in `en` are generated from `de` with `python tools/englisch.py`. The tests
load everything into Home Assistant with simulated devices (Python 3.13):

```bash
pip install -r tests/requirements.txt
python tests/validate.py
python tests/validate.py en
```

## Note

Use at your own risk, no affiliation with any manufacturer or Home Assistant.
Licence: [MIT](LICENSE).
