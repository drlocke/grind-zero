# Versions

**Short answer: build the flat version 2 (`flat2`) with board C and the latest firmware.** This combination is the newest and
the one that is built and tested. Everything else on this page is history, kept for reference and for ideas.

Every model and variant with its own picture: [MODELS.md](MODELS.md).

## Enclosures

| | **flat2 (current)** | flat1 | pod v24–v27 | pod v23 |
|---|---|---|---|---|
| Picture (same scale) | ![flat2](img/version_flat2.webp) | ![flat1](img/version_flat1.webp) | ![pod v27](img/version_pod_v27.webp) | ![pod v23](img/version_pod_v23.webp) |
| Idea | Everything under the plate, display strip in front of it | First flat design | Electronics in a housing ("pod") at the right of the plate | Same, first complete design |
| Size (W × D × H with feet) | 100.9 × 119.9 × 16.2 mm | 100.9 × 119.8 × 15.9 mm | 147.8 × 101.0 × 16 mm | 147.8 × 101.0 × about 16 mm |
| Board | C | C | C | ESP32-S3 SuperMini and modules, wired by hand |
| Battery | 803040 (about 1000 mAh) | 803040 | A: 803040 / 903040 in the pod, B: 803450 under the plate | 803040 or small pouch cell |
| Underside | One full plate, 16 countersunk M2 screws | Cover with a glued TPU seal | Base, lid screwed from below | Base, lid screwed from below |
| Sealing | Labyrinth: plate on a ledge, drip edge | TPU lip (did not work well) | v25/v26 silicone cord, v27 TPU lip ring | none |
| Touch keys | T (left), POWER under the bean (right) | same | On the pod | On the pod |
| USB-C, switch | Left | Right | Right | Right, switch below |
| Material | PLA, small PETG block and interfaces | same | v23–v26 PETG, v27 PLA with PETG block | PETG |
| Variants | [Bezel separate or printed in](MODELS.md#two-ways-to-get-the-bezel) | Flat or tilted display strip | Battery option A or B from v25 | – |
| Accessories | Sleeve, USB-C stopper, switch slider | Sleeve, port covers | USB-C cover, switch cap | USB-C cover |
| Print files | [cad/flat2/print](../cad/flat2/print) | [cad/flat1/print](../cad/flat1/print) | [Release "Older enclosures"](https://github.com/drlocke/grind-zero/releases/tag/enclosures-pod) | same release |
| Status | **Built and tested** | Replaced by flat2 | Checked in software only | Replaced |

### Why flat2 replaced flat1

- The TPU seal of flat1 did not close well. flat2 has one stiff bottom plate that rests on a ledge.
- The board is turned over: all solder pads, the battery plug and the board screws can be reached with the plate off.
- The bottom plate is screwed all around and in the middle, not only clamped.
- The display sits in a tray with a lid and has a window of exactly the picture size.
- Nothing inside needs print supports.

### Steps of the pod design

| Version | What was new |
|---|---|
| v23 | First complete enclosure: base, lid, load-cell seat, display window, two touch keys, USB-C dust cover |
| v24 | Posts, openings and light pipe for board C; trays for two battery types |
| v25 | Battery options A (in the pod) and B (under the plate), silicone seal in the pod seam, drip edge on the plate |
| v26 | Load-bearing walls at least 1.4 mm, stiffer joint between plate and pod, stops against tilting, lid fits over the soldered switch |
| v27 | PLA with a PETG block under the load cell, printed TPU lip ring instead of the cord, supports built into the print file, countersunk screws |

Details: [cad/pod/README.md](../cad/pod/README.md).

## Boards

| | **C (current)** | B | A |
|---|---|---|---|
| Idea | Everything on one cheap board | Carrier for a bought SuperMini board | Everything on one board, no compromise |
| Processor | ESP32-C3-WROOM-02-N4 | ESP32-S3 SuperMini, soldered by hand | ESP32-S3-MINI-1-N8 |
| Charging | BQ24073 with power path, 247 or 459 mA | Charger of the SuperMini (about 100 mA) | BQ24073 with power path, 247 or 494 mA |
| Battery level | MAX17048 fuel gauge | Voltage divider | MAX17048 fuel gauge |
| Protection | XB5353A, reverse polarity, ESD | XB5353A, reverse polarity | DW01A + FS8205A, reverse polarity, ESD |
| Load cell | HX711, 10 or 80 SPS | HX711 | HX711, rate by firmware |
| Layers, size | 2, 38.95 × 47.55 mm | 2 | 4, in a 70 × 70 mm frame |
| JLCPCB quote (5 boards assembled, without shipping, December 2026) | **88.25 USD** | 27.87 USD | 185.18 USD |
| Status | **Built and tested**, GaggiMate confirmed | Designed, not continued | Designed, not ordered |

Board B is cheap, but its radio is the SuperMini HW-747, and two of these could not reach a GaggiMate display
([details](../firmware/README.md#known-issue-gaggimate-does-not-find-the-scale-on-the-supermini-hw-747)). That is why board C has a certified
ESP32-C3 module.

## Firmware

| Version | Board C | SuperMini / XIAO ESP32-S3 | Notes |
|---|---|---|---|
| **1.2.1** | yes | yes | Like 1.2.0, also available with swapped touch keys. Tested on a PC, not yet on a real scale |
| 1.2.0 | yes | yes | Auto timer, summary, dose mode, two links, sleep with the machine, Bluetooth off. Tested on a PC, not yet on a real scale |
| 1.1.0 | yes | yes | Gaggiuino. Not released |
| 1.0.0 | yes, tested with GaggiMate | yes | First version. Not released |

Install any released version with the [web flasher](https://drlocke.github.io/grind-zero/). All changes: [CHANGELOG.md](../CHANGELOG.md).
