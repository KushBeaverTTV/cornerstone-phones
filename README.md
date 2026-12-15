# Cornerstone Phones

![Cornerstone Phones](assets/banner.png)

Headphone battery levels and noise control in the Omarchy bar. One icon per connected set, filling with its battery.

<!-- Screenshot pending: assets/panel.png (the open popup, from a live desktop). Add it here once it exists. -->

## What it does

- **One icon per set.** The icon fills with the battery. For earbuds the left half is the left bud and the right half is
  the right bud. A headset shows one level.
- **Click it** for the left, right and case levels, and for Off, ANC or Ambient on the headphones that have them. Some
  models also get their extra controls: an Ambient level, an ANC strength, low latency and more modes.
- **Follows the headphones.** When you change a mode on the headphones themselves, the icon follows. It warns when a
  battery gets low (20% by default). It pauses media when the headphones disconnect, and on models with a wear sensor
  also when they come off your ears.

## Requirements

- Omarchy, with Bluetooth through BlueZ.
- Python 3 with two modules. On Arch they come from the packages `python-dbus` and `python-gobject`.
- `bluetoothctl`, from the package `bluez-utils`.

To check the Python part:

```
~/.config/omarchy/plugins/cornerstone.phones/bridges/cornerstone-bridge doctor
```

It prints `ok` or `missing` for each module, with its package, and exits with 1 if any are missing.

## Install

```
git clone https://github.com/KushBeaverTTV/cornerstone-phones ~/.config/omarchy/plugins/cornerstone.phones
```

The service part starts on its own. To show the icon on the bar, add this entry to the bar in
`~/.config/omarchy/shell.json`, where you want it:

```json
{ "id": "cornerstone.phones" }
```

Pair the headphones with Bluetooth as usual. The icon appears when a supported set is connected.

## Support

Each brand has its own protocol, spoken over the headphones' own Bluetooth channel by a small module in
`bridges/brands/`. The "Evidence" column says what the support rests on:

- **Capture:** a file in `docs/captures/` records that model's own output.
- **Notes:** `PROTOCOL.md` records a model confirmed on hardware, with no capture file in this repo.
- **Partial:** only some parts were tried. The notes say which.

| Brand | Models with evidence | Evidence | Battery | Modes |
|:--|:--|:--|:--|:--|
| Motorola | Moto Buds+ (XT2441-1) | Capture | left, right, case | Off, ANC, Ambient |
| Sony | WH-1000XM4 | Capture | BlueZ or Fast Pair | Off, ANC, Ambient, Ambient level, focus on voice |
| Sony | WH-CH720N | Capture | BlueZ or Fast Pair | Listening mode |
| Sony | WH-CH520 | Capture | battery only | none |
| Sony | WH-1000XM5, WH-1000XM6 | Notes | BlueZ or Fast Pair | Off, ANC, Ambient, wear sensor where the model has it |
| Samsung | Galaxy Buds2 | Notes | left, right, case | Off, ANC, Ambient |
| Nothing and CMF | CMF Buds 2, Headphone (1) Pro | Capture | left, right, case | Off, ANC grades, Transparency, low latency |
| Soundcore | Life Q30 (capture); Space 2 (probe notes) | Capture and notes | Fast Pair | Off, ANC, Ambient, level, wind noise reduction |
| Xiaomi | Buds 5 Pro | Notes | Fast Pair | Off, ANC, Ambient |
| Redmi | Buds 5, Buds 3 Pro | Capture | left, right, case | Off, ANC, Transparency |
| OPPO | Enco Air3 Pro | Notes | left, right, case | Off, ANC, Transparency |
| Bose | QC45, QC35 | Capture | headset | Modes the model has, on the channel that answered. Other channels are untried. |
| TOZO | NC9 Pro | Capture | left, right, case | Six modes |
| HUAWEI | FreeBuds SE 2 | Capture | left, right, case | none (battery only) |
| EarFun | Air Pro 4 | Capture and notes | Fast Pair | Off, ANC, Transparency |
| JBL | Tour Pro 3 (over Airoha RACE) | Capture | Fast Pair | Off, ANC, Ambient, TalkThru, levels, wear |
| JBL | TUNE230NC TWS, Wave Buds 2 | Capture | Fast Pair | Off, ANC, Ambient Aware, TalkThru |

Anything else with Google Fast Pair gets left, right and case, and anything with a BlueZ battery figure gets that one
number. Those cases are not tested on the specific model.

Models not in the table have not been tried.

## For scripts

```
omarchy-shell cornerstone-phones status
omarchy-shell cornerstone-phones modeFor moto
omarchy-shell cornerstone-phones setModeFor anc moto
```

Every question has a plain form, which means the first icon, and a `...For` form that takes part of a name, an address
or a brand. `Service.qml` lists them.

## Troubleshooting

- **The bridge reports a missing Python module.** Run the `doctor` command above and install the package it names.
- **No icon appears.** Check the entry in `shell.json`, and that the headphones are connected through Bluetooth.
- **A new model shows nothing useful.** `tools/trace` runs a bridge by hand and prints every frame. Protocol notes are
  in `PROTOCOL.md`, and `BRIDGE.md` explains how a brand module is written.

## Layout

| Path | What it is |
|:--|:--|
| `Service.qml` | The one copy of the service for the session: headsets, the Fast Pair reader, caches, notifications, IPC. |
| `Headset.qml` | One followed device: its bridge, its battery, its warning. |
| `Panel.qml`, `parts/` | The bar icons and the popup. |
| `lib/` | Pure JavaScript: device picking, the brand table, battery logic, text. |
| `bridges/` | The bridge core, one module per brand, and the Fast Pair reader. See `BRIDGE.md`. |
| `tests/` | Python tests, with frozen sessions per model in `tests/pins`. JavaScript tests are in `tests/js`. |
| `tools/check` | Every test and check in one command. |
| `tools/trace` | Runs a bridge by hand with every frame shown, for a new device. |
| `tools/live-check` | Exercises a connected headset's modes through the running bar. |

Protocol notes for each brand are in `PROTOCOL.md`, and the raw captures are in `docs/captures`.

## Where this came from and why

This started as a fork of Omaphones by Jacek Becela (MIT; see `LICENSE`). Omaphones showed how to read these headphones
over Bluetooth. This project keeps its protocol knowledge, its captures and its frozen test sessions. The code was then
rewritten as its own: a shared bridge core, one small module per brand, and a panel that can follow several sets at
once. The protocol knowledge and the captures come from that project and from the owners who recorded their
headphones for it.

## Not finished

- Most brands have been tried on one model only. Other models in the same family may behave differently.
- The Bose bridge tries channels 8, then 2 and 9. Only channel 8 has been confirmed, on a QC45 and a QC35.
- Some modes are labelled from the protocol notes and not from a capture. `PROTOCOL.md` marks those.
- The panel runs inside Omarchy's shell, so the QML is not run by the tests. `tools/check` covers the Python, the
  JavaScript and the manifest.

## Licence

MIT. See `LICENSE`. It carries two copyright lines: Jacek Becela (Omaphones) and Kush Beaver Productionz (this version).
