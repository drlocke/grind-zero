# Pod enclosures, v23 to v27

![v27](../../docs/img/version_pod_v27.webp)

The older line: a housing for the electronics at the right of the weighing plate, 147.8 × 101.0 mm. **For a new scale use [flat2](../flat2/README.md)**;
it is smaller, and it is the version that is built and tested. Print files: [release "Older enclosures"](https://github.com/drlocke/grind-zero/releases/tag/enclosures-pod).

| Version | Board | What is new |
|---|---|---|
| v23 | SuperMini + HX711 module | First complete enclosure |
| v24 | C | Posts for the board, openings for USB-C and switch, light pipe for the charge LED, trays for 803040, 903040 and a small pouch cell |
| v25 | C | Two battery options, silicone cord in the pod seam, TPU cable grommet, drip edge glued to the plate |
| v26 | C | Load-bearing walls at least 1.4 mm, base 4.6 mm thick at the joint between plate and pod, two stops against tilting, switch opening open at the bottom so that the lid fits over the soldered switch |
| v27 | C | PLA instead of PETG with a PETG block under the load cell, printed TPU lip ring instead of the cord, no drip edge, supports built into the file, countersunk screws, domed feet |

**Battery options from v25:** A = cell in the pod behind the board (803040 or 903040). B = 803450 (about 1500 mAh) under the weighing plate, behind its own cover.

## Files

| | |
|---|---|
| `grindzero_v27.scad` | Geometry; open `grindzero_v27_battery_pod.scad` (A) or `grindzero_v27_battery_plate.scad` (B) |
| `release_v27/` | Print, parts and assembly notes for A and B |
| `tools/` | Checks and package builder of v27: `sh tools/build_release_v27.sh <dir>` |
| `img/` | Pictures of v25 to v27 |

v24 to v27 were checked in software (collisions, walls, overhangs, assembly); not all of them were printed. Their notes say so where it matters.
