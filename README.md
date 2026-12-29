# Grind Zero

**A flat DIY espresso scale that fits under the portafilter and talks to GaggiMate and Gaggiuino.**

[![Grind Zero, black with copper lettering](docs/img/title.webp)](https://drlocke.github.io/grind-zero/)

16 mm high, 0.01 g display, 90 measurements per second, Bluetooth, LiPo battery with USB-C charging.
Built around the plate and load cell of a cheap pocket scale, a 3D-printed enclosure and a small custom board.
Made for the Rancilio Silvia V6, usable under any machine with little space.

### ⚡ [Flash it in the browser: drlocke.github.io/grind-zero](https://drlocke.github.io/grind-zero/)

**[Build guide](docs/BUILD_GUIDE.md)** · **[Assembly in pictures (PDF)](cad/flat2/ASSEMBLY_GUIDE.pdf)** · **[All models and variants](docs/MODELS.md)** · **[Versions compared](docs/VERSIONS.md)**

[![Film: the scale starts, comes apart into its layers and weighs a shot](docs/img/film.webp)](https://drlocke.github.io/grind-zero/)

*21 seconds, computed from the CAD files with [a small C++ renderer](cad/tools/render.cpp); the display shows frames of the real firmware.
In full size on the [web page](https://drlocke.github.io/grind-zero/).*

## What it does

| | |
|---|---|
| Weighing | 0.01 g display below 100 g, tare without waiting, flow in g/s, up to 500 g |
| Shot timer | Starts by itself with the first drops and stops at the end of the shot (can be switched off) |
| Shot summary | Weight, time and mean flow of the finished shot for 8 s (can be switched off) |
| Dose and ratio | Weigh the beans, see the target and the ratio while the coffee runs (off by default) |
| Machines | GaggiMate and Gaggiuino (Gen3) over Bluetooth without a setting; [Beanconqueror](https://beanconqueror.com) at the same time |
| Battery | Deep sleep, sleeps with the machine, fuel gauge, charges over USB-C also when switched off |
| No Bluetooth wanted? | Switch it off in the menu: the radio stays silent and the chip sleeps between the measurements |

### On the display

Recorded from the running firmware, not drawn:

| | |
|---|---|
| ![Shot](docs/img/display/shot.gif) | ![Start](docs/img/display/boot.gif) |
| **Shot**, three times as fast: tare by the machine, timer from the first drops, summary | **Start** |
| ![Dose mode](docs/img/display/beans.gif) | ![Timer](docs/img/display/timer.gif) |
| **Dose mode**: weigh the beans, keep the dose, see the target | **Timer by hand**: tap the bean |
| ![Menu](docs/img/display/menu.gif) | ![Sleep](docs/img/display/sleep.gif) |
| **Menu**: hold both keys | **Sleep**: hold the bean |

## Flash the firmware in the browser

No toolchain, no command line: the **[Grind Zero web flasher](https://drlocke.github.io/grind-zero/)** installs and updates the firmware over USB-C
in about a minute.

[![The web flasher: choose board, touch keys and firmware version](docs/img/web_flasher.png)](https://drlocke.github.io/grind-zero/)

1. Open **<https://drlocke.github.io/grind-zero/>** in Chrome or Edge on a computer (Firefox, Safari and phones cannot reach the USB port).
2. Plug in the scale with a USB-C **data** cable. SuperMini: battery off first.
3. Choose board, keys and version, press **Connect and install** and pick *USB JTAG/serial debug unit*.

| You can choose | |
|---|---|
| Board | Board C (the current scale), SuperMini or XIAO ESP32S3 |
| Touch keys | **Standard** or **swapped**: if T and the bean do each other's job, install again with *Swapped*. No soldering needed |
| Firmware version | The latest one is preselected, older ones stay available |

Calibration and settings survive an update as long as you leave *Erase device* unticked. New scale? [Calibrate it](docs/BUILD_GUIDE.md#6-calibrate) once.
Prefer the command line? Every [release](https://github.com/drlocke/grind-zero/releases) has the files for `esptool`, and
[firmware/README.md](firmware/README.md#build-and-flash) shows how to build from source.

## Which version should I build?

**The flat version 2 with board C.** It is the newest version and the one that is built and tested.
The older ones are kept for reference: [docs/MODELS.md](docs/MODELS.md) shows every model and variant with a picture,
[docs/VERSIONS.md](docs/VERSIONS.md) compares the numbers.

| [**flat2**](docs/MODELS.md#flat2-the-current-scale) | [Bezel printed in](docs/MODELS.md#two-ways-to-get-the-bezel) | [Sleeve](docs/MODELS.md#sleeve) | [flat1](docs/MODELS.md#flat1-first-flat-design) | [Pod](docs/MODELS.md#pod-v23-to-v27) |
|---|---|---|---|---|
| ![flat2](docs/img/models/flat2.webp) | ![Multicolour variant](docs/img/models/flat2_bezel_multicolor.webp) | ![Sleeve](docs/img/models/flat2_sleeve.webp) | ![flat1](docs/img/models/flat1.webp) | ![Pod v27](docs/img/models/pod_v27.webp) |
| Current, tested | Same scale, one part less to glue | Protection | Replaced | Older line |

| | Build this | Folder |
|---|---|---|
| Enclosure | **flat2**: board, battery and display under and in front of the plate. Bezel separate, or [printed in on a multicolour printer](docs/MODELS.md#two-ways-to-get-the-bezel) | [cad/flat2](cad/flat2) |
| Board | **C**: ESP32-C3, charger with power path, fuel gauge, HX711 | [pcb](pcb/README.md) |
| Firmware | latest release, with the [web flasher](https://drlocke.github.io/grind-zero/) | [firmware](firmware/README.md) |

## Status

| | |
|---|---|
| Flat version 2, board C | built and tested |
| Multicolour print file with the bezel printed in | checked in software and sliced; **not printed yet** |
| GaggiMate | tested with the real machine (firmware 1.0.0) |
| Gaggiuino | tested on a PC with Gaggiuino's original scale driver; not yet with a real machine |
| Firmware 1.2 | tested on a PC (simulated scale, original drivers of both machines); **not yet run on a real scale** |
| Web flasher | page and firmware files checked; **not yet tried with a real board** |

## Repository

```
cad/        enclosures (OpenSCAD source, print files, checks): flat2 = current, flat1, pod
pcb/        boards (KiCad, fabrication data, generators, reports): C = current, A, B
firmware/   PlatformIO project, PC tests, screen previews
web/        web page and browser flasher (GitHub Pages)
docs/       build guide, models, versions, parts, design notes
```

## Safety

This is a hobby project without any warranty. You work with a lithium battery: use a cell with protection circuit from
a known source, check its polarity before connecting it, and do not charge it unattended. The scale is protected against
splashes, it is **not waterproof**.

## Credits and license

The firmware is based on **[WeighMyBru²](https://github.com/031devstudios/weighmybru2) by 031devstudios** and speaks its
Bluetooth protocol. Without that project there would be no Grind Zero. See [CREDITS.md](CREDITS.md) for everything used.

Everything here is licensed under **[CC BY-NC-SA 4.0](LICENSE)**, the license of WeighMyBru²: share and change it with
attribution, not commercially, under the same license.

Grind Zero is an independent project, not affiliated with GaggiMate, Gaggiuino, Rancilio or Beanconqueror.

*by DrLocke*
