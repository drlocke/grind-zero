# Models and variants

Everything there is to print, build and choose, each with a picture. Numbers side by side: [VERSIONS.md](VERSIONS.md). How to build the
scale: [BUILD_GUIDE.md](BUILD_GUIDE.md).

| You want | Take |
|---|---|
| **A new scale** | [flat2](#flat2-the-current-scale), [board C](#boards), the latest [firmware](#firmware) |
| … and your printer changes colours by itself | flat2 [with the bezel printed in](#two-ways-to-get-the-bezel): one part less to glue |
| To see whether your parts fit | the [test piece](#test-piece) |
| Protection in the drawer | the [sleeve](#sleeve) |
| Something older, or ideas | [flat1](#flat1-first-flat-design), [pod v23 to v27](#pod-v23-to-v27) |

The pictures are computed from the CAD files, not photographs. Black and copper is only the colour scheme of the pictures; parts drawn in cream show the
shape better.

## flat2: the current scale

<img src="img/models/flat2.webp" width="640" alt="flat2: weighing plate with a display strip in front of it">

Board, battery, load cell and display sit under and in front of the weighing plate: 100.9 × 119.9 × 16.2 mm. **Built and tested** (with the
glued bezel). Files and details: [cad/flat2](../cad/flat2/README.md).

### Two ways to get the bezel

The bezel is the strip round the display with T, lettering and bean. It is always a part of its own in the print file, so body, bezel and lettering can
each have their own colour. The two files differ only in how the bezel gets to its place:

| **Printed separately** | **Printed in (multicolour)** |
|---|---|
| ![Bezel above the body](img/models/flat2_bezel_separate.webp) | ![Bezel in the body](img/models/flat2_bezel_multicolor.webp) |
| `flat2_full.3mf` | `flat2_full_multicolor.3mf` |
| 1.0 mm bezel, held in a recess with thin double-sided tape | 1.2 mm bezel, printed as one piece with the body, flush and without a gap |
| Any printer; print the bezel in another colour, change it later | Needs a printer that changes filament by itself (AMS, tool changer) |
| | Nothing to glue in step 16 of the assembly guide; more of the body stands on the bed (1522 instead of 242 mm²) |
| Slicer: 2 h 10 min, 75 g | Slicer: 2 h 06 min, 73 g, without the time and waste of the colour changes |
| **Built and tested** | Checked in software and sliced; **not printed yet** |

The colours change only in the first six layers (1.2 mm), the lettering only in the first two. Body and bezel in the same filament,
as in the black and copper pictures? Then only the two layers with the lettering need a second colour.

### Colours

![Six colour schemes](img/models/colour_schemes.webp)

Ideas, nothing more: assign the filament per part in the slicer. The [web page](https://drlocke.github.io/grind-zero/) lets you switch between them.

### Lettering

| **`layout = "right"`** (default) | **`layout = "split"`** |
|---|---|
| ![Lettering beside the display](img/models/flat2.webp) | ![Lettering on both sides of the display](img/models/flat2_lettering_split.webp) |
| T, display, GRIND ZERO, bean. In all print files | T, GRIND, display, ZERO, bean. Set it in [`flat2.scad`](../cad/flat2/flat2.scad) and export |

### Test piece

<img src="img/models/flat2_test.webp" width="480" alt="Test piece and its small parts">

The front left corner with display tray, USB-C hole, switch and two of the three board screws. Print it first (about 42 min, 19 g) and try your display,
your USB plug and the switch.

- `flat2_test.3mf`: recess for the separate bezel
- `flat2_test_multicolor.3mf`: with the bezel printed in; also shows how clean your printer changes colours. Not printed yet

### TPU parts

<img src="img/models/flat2_tpu.webp" width="480" alt="USB-C stoppers and switch sliders">

`flat2_tpu_set.3mf`: **USB-C stopper** (needed as splash protection; plug 2.4, 2.5 or 2.6 mm) and **switch slider** (optional; hole 1.7, 1.8 or 1.9 mm). Take
the size that holds and still goes on easily.

### Sleeve

| **Sleeve** | **Fit test** |
|---|---|
| ![Sleeve with the scale half way in](img/models/flat2_sleeve.webp) | ![Mouth of the sleeve](img/models/flat2_sleeve_fit_test.webp) |
| `flat2_sleeve.3mf`, PETG, 3 h 10 min, 110 g. Rails carry the body, nothing touches the plate; a tongue clicks in front of the scale | `flat2_sleeve_fit_test.3mf`, 1 h 10 min, 37 g. The mouth with the catch, to try the fit first |

## flat1: first flat design

| **flat** | **angled** |
|---|---|
| ![flat1](img/models/flat1.webp) | ![flat1 with a tilted display strip](img/models/flat1_angled.webp) |
| `flat1_flat.3mf`. Same idea as flat2, but USB-C and switch on the right and a glued TPU seal, which did not close well | `flat1_angled.3mf`, test piece `flat1_angled_test.3mf`. Display strip tilted towards you; not continued |

**Replaced by flat2.** Files, its own sleeve and what was learned: [cad/flat1](../cad/flat1/README.md).

## Pod: v23 to v27

The older line: the electronics sit in a housing at the right of the plate, 147.8 × 101.0 mm. Print files: release
["Older enclosures"](https://github.com/drlocke/grind-zero/releases/tag/enclosures-pod) (all but v24); sources: [cad/pod](../cad/pod/README.md).
The lids are lifted in the pictures.

| | | |
|---|---|---|
| ![v23](img/models/pod_v23.webp) | ![v24](img/models/pod_v24.webp) | ![v25](img/models/pod_v25.webp) |
| **v23.** ESP32-S3 SuperMini and an HX711 module, wired by hand. First complete enclosure | **v24.** For board C: posts, openings, light pipe for the charge LED | **v25.** Two places for the battery, silicone cord in the seam, drip edge on the plate |
| ![v26](img/models/pod_v26.webp) | ![v27](img/models/pod_v27.webp) | ![Battery option B](img/models/pod_battery_b.webp) |
| **v26.** Load-bearing walls at least 1.4 mm, stiffer joint, stops against tilting | **v27.** PLA with a PETG block, printed TPU lip instead of the cord, supports in the file | **Battery option B** (v25 to v27), seen from below: 803450 under the plate behind its own cover. Option A: cell in the pod |

### Port covers

<img src="img/models/port_cover.webp" width="420" alt="USB-C stopper and switch cap with size marks">

First TPU covers, marked with dots for the size: [cad/port_cover](../cad/port_cover/README.md). flat2 uses the stopper without dots and its own slider.

## Boards

| **C (current)** | **B** | **A** |
|---|---|---|
| ![Board C](img/models/board_c.webp) | ![Board B](img/models/board_b.webp) | ![Board A](img/models/board_a.webp) |
| ESP32-C3 module, charger with power path, fuel gauge, HX711, all on one board. **Built and tested** | Carrier for a bought ESP32-S3 SuperMini, which is soldered on the yellow pads. Designed, not continued | ESP32-S3 module, four layers, two buttons. Designed, not ordered |

Prices and parts: [VERSIONS.md](VERSIONS.md#boards). Files: [pcb](../pcb/README.md).

## Firmware

One firmware for all, with a build per board and key wiring. The [web flasher](https://drlocke.github.io/grind-zero/) picks the right file.

| Board | Keys standard | Keys swapped |
|---|---|---|
| Board C | `board_c` | `board_c_swapped` |
| ESP32-S3 SuperMini | `supermini` | `supermini_swapped` |
| XIAO ESP32S3 | `xiao` | `xiao_swapped` |

### What the display shows

Recorded from the real firmware, which runs on a PC with a simulated load cell ([how](../firmware/host/record.cpp)).

| | |
|---|---|
| ![Start](img/display/boot.gif) | ![Shot](img/display/shot.gif) |
| **Start.** The bean rolls the name onto the display; the scale is ready right after | **Shot** (three times as fast). Cup on, the machine tares, the timer starts with the first drops, then the summary |
| ![Beans](img/display/beans.gif) | ![Timer](img/display/timer.gif) |
| **Dose mode.** Weigh the beans, lift them off: dose kept, target shown | **Timer by hand.** Tap the bean: start, stop |
| ![Menu](img/display/menu.gif) | ![Sleep](img/display/sleep.gif) |
| **Menu.** Hold both keys. T goes on, the bean changes | **Sleep.** Hold the bean: the picture collapses like on an old television |

## Make the pictures yourself

```
python3 cad/tools/render_models.py <work dir>          # all pictures of this page, or name some of them
sh firmware/host/record.sh                             # the display animations
python3 cad/tools/film.py <work dir>                   # the film (about 25 minutes)
```

The renderer is a small path tracer in C++ ([`cad/tools/render.cpp`](../cad/tools/render.cpp)), without any library.
