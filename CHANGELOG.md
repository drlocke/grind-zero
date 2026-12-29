# Changelog

Firmware versions. The versions of enclosure and board are in [docs/VERSIONS.md](docs/VERSIONS.md).

## 1.2.1 – 2026-12-29

Works like 1.2.0. Not yet run on a real scale.

- **Swapped touch keys:** every board also gets a firmware with T and the bean exchanged. Choose it in the web flasher under *Touch keys*
  (packages `…_swapped.zip`).
- `info` on the serial console shows the pins of both keys.

## 1.2.0 – 2026-12-29

Tested on a PC with a simulated scale and with the original drivers of GaggiMate and Gaggiuino. Not yet run on a real scale.

- **Automatic shot timer:** starts with the first drops, stops when the coffee stops (menu, on by default).
- **Shot summary:** weight, time and mean flow for 8 s after the shot (menu, on by default).
- **Dose mode:** weigh the beans, then target weight, ratio and progress during the shot (menu, off by default).
- **Two Bluetooth links:** machine and phone at the same time (menu: 2 devices, 1 device, off).
- **Sleep with the machine:** two minutes after the machine was switched off, if nobody uses the scale (menu, on by default).
- **Bluetooth off:** the radio is not started at all. Board C then also sleeps between the measurements on battery.
- A tare of the machine resets the timer, unless it was started by hand.
- Fix: the zero at switch-on also waits for a steady load when the start takes longer than a second (load cells at 10 SPS).
- New serial commands for the settings, loop times in `info`.

## 1.1.0 – 2026-12-28

Not released.

- Gaggiuino (Gen3) works next to GaggiMate, without a setting.
- During a tare the scale reports 0.00 instead of the old weight; it closes the Bluetooth link before it goes to sleep.
- 20 weights per second to the machine (before: 16.6).
- Removed messages that never reached the machine and could overwrite a command.

## 1.0.0 – 2026-12-23

First version on board C, tested with GaggiMate. Not released.

- Everything from the WeighMyBru² base that was changed: see [firmware/README.md](firmware/README.md).
