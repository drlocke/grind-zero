# Grind Zero

**A flat DIY espresso scale that fits under the portafilter and talks to GaggiMate and Gaggiuino.**

![Grind Zero, flat version 2](cad/flat2/img/flat2_title.png)

16 mm high, 0.01 g display, 90 measurements per second, Bluetooth, LiPo battery with USB-C charging.
Built around the plate and load cell of a cheap pocket scale, a 3D-printed enclosure and a small custom board.
Made for the Rancilio Silvia V6, usable under any machine with little space.

**[Build guide](docs/BUILD_GUIDE.md)** · **[Flash the firmware in the browser](https://drlocke.github.io/grind-zero/)** ·
**[All versions compared](docs/VERSIONS.md)** · **[Assembly in pictures (PDF)](cad/flat2/ASSEMBLY_GUIDE.pdf)**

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

![Screens](firmware/img/new_screens_1.2.png)

## Which version should I build?

**The flat version 2 with board C.** It is the newest version and the one that is built and tested.
The older ones are kept for reference; [docs/VERSIONS.md](docs/VERSIONS.md) shows the differences.

| | Build this | Folder |
|---|---|---|
| Enclosure | **flat2**: board, battery and display under and in front of the plate | [cad/flat2](cad/flat2) |
| Board | **C**: ESP32-C3, charger with power path, fuel gauge, HX711 | [pcb](pcb/README.md) |
| Firmware | latest release | [firmware](firmware/README.md) |

## Status

| | |
|---|---|
| Flat version 2, board C | built and tested |
| GaggiMate | tested with the real machine (firmware 1.0.0) |
| Gaggiuino | tested on a PC with Gaggiuino's original scale driver; not yet with a real machine |
| Firmware 1.2.0 | tested on a PC (simulated scale, original drivers of both machines); **not yet run on a real scale** |

## Repository

```
cad/        enclosures (OpenSCAD source, print files, checks): flat2 = current, flat1, pod
pcb/        boards (KiCad, fabrication data, generators, reports): C = current, A, B
firmware/   PlatformIO project, PC tests, screen previews
web/        browser flasher (GitHub Pages)
docs/       build guide, versions, parts, design notes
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
