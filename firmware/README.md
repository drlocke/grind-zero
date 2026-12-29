# Grind Zero firmware

Firmware for the Grind Zero espresso scale (board C with ESP32-C3, or ESP32-S3 SuperMini / XIAO; HX711, SSD1306 128x32).

**Just want to flash it? Use the [web flasher](https://drlocke.github.io/grind-zero/).** Versions: [CHANGELOG.md](../CHANGELOG.md).

> **Status of 1.2.0 (2026-12-29):** tested on a PC only, with a simulated scale and with the original drivers of both
> machines. It has not run on a real scale yet. 1.0.0 ran on three boards C and was tested with a real GaggiMate.

Based on **WeighMyBru²** 2.2.1 by 031devstudios
(<https://github.com/031devstudios/weighmybru2>), licensed under
**CC BY-NC-SA 4.0** (see `LICENSE`). This is a modified version: non-commercial use only,
changes are shared under the same license.

## Changes compared to WeighMyBru² 2.2.1

- **Bluetooth only.** WiFi, web interface, LittleFS, mDNS and ESP-NOW (StopMyBru) were
  removed. Calibration moved to the on-device menu and the serial console.
- **GaggiMate and Gaggiuino, without a setting.** Both machines use the same driver ("weighmybru") for this
  kind of scale, so the scale does not need to know which one is there. Service/characteristic UUIDs, message
  formats and the 50 ms weight interval of WeighMyBru² are unchanged. The advertised name is
  `WeighMyBru GRIND ZERO`: both machines only accept names that *start with* `WeighMyBru`. It sits in the first
  advertising packet, because Gaggiuino's scanner ignores a device it first saw without a name.
  Gaggiuino needs a Gen3 build from 2025-10-03 (`dev-3cbd0ab`) or later; enable Bluetooth scales in its settings.
- **During a tare the scale reports 0.00**, not the old weight, until the load is steady (at most 1 s). Before deep
  sleep it closes the Bluetooth link, so the machine does not go on with the last weight until its timeout.
- **Shot timer that starts by itself.** After a tare the timer waits for the first drops, starts (back-dated to the first
  drop) and stops at the end of the flow, without the dripping. Putting a cup on does not start it. Lifting the cup, a
  tare or a key press ends the watch. In 720 simulated shots the start was at most 1.8 s and the duration at most
  1.1 s off. Grinding or pouring straight onto the scale after a tare looks like a shot to it: switch the function off for that.
- **Shot summary:** weight, time and mean flow for 8 s after a shot of at least 10 s and 8 g.
- **Dose mode** (off by default): weigh the beans, lift them off (or tare): the dose is taken and the target follows from the
  chosen ratio (1:1.5 to 1:3). During the shot the ratio and the progress to the target are shown. It only displays; the
  machine decides when to stop.
- **Machine and phone at the same time:** up to two Bluetooth links, both get 20 weights per second.
- **Sleeps with the machine:** when the machine was connected for at least 30 s and is gone for 2 minutes, and nobody uses the
  scale, it goes to sleep.
- **Bluetooth can be switched off completely.** The radio is then not started at all. On battery, board C also sleeps
  between two measurements of the HX711 (light sleep). Weighing is as fast as before. How much current this saves has not
  been measured yet. The SuperMini and XIAO builds only save the radio.
- **Fast start:** all fixed delays of the original start-up (about 7 s) were removed;
  BLE starts in a separate task on core 0 while the HX711 settles on core 1. Measured
  on the SuperMini with a 10 SPS HX711: setup done after ~0.21 s, BLE advertising after
  ~0.28 s, first valid weight after ~0.65 s (~1.0 s after a deep-sleep wake, the load
  cell needs to settle after being unpowered).
- **Fast tare:** no 1.5 s delay, no blocking 20-sample average, no "Taring"/"Tared"
  texts. Tare uses the already averaged steady window and completes with the next
  conversion.
- **New filter** (`WeightFilter`): adaptive line-fit window. Steady load → long window,
  low noise; step → instant restart; flowing espresso → line end point (no lag).
  Flow (g/s) is a least-squares slope over 1 s. Auto zero tracking within ±0.05 g; up to 1.2 s of averaging on a steady load.
- **0.01 g resolution** below 100 g (0.1 g above, or set 0.1 g in the menu). A changing weight is
  updated about 8 times per second, steps above 1 g at once. After 1.5 s of steady load the
  number locks and then only moves for a real change of at least 0.05 g (`ShownWeight.h`).
- **Noise:** at 80 SPS the HX711 does not reject 50 Hz mains hum (72 % of the noise on board C); a
  1-2-1 average removes it. The remaining noise is measured continuously, small steps are detected
  from the smoothed deviation, knocks are clipped, a steady load is averaged over a few seconds.
  Repeatability on the first board C (2026-12-23, the same 172 g object put on 8 times,
  uncalibrated): shown values within 0.07 g, standard deviation 0.023 g. The donor scale was
  rated for 0.05 g, so the second decimal varies a little from one placement to the next.
- **Only POWER wakes the scale**, from deep sleep and from the dark display. TARE does nothing then.
- **Display rotated 180°** in the controller (`GZ_DISPLAY_FLIP`), own SSD1306 driver,
  frames are only sent when they change. I2C runs at 800 kHz (above the SSD1306 rating
  of 400 kHz) to halve the frame time and with it visible tearing.
- **Battery:** percentage from a LiPo voltage curve (eFuse-calibrated ADC), alarms at
  15 % and 5 %, protective switch-off at 3.30 V, runtime forecast learned from the
  drain rate. USB power is detected and shown.
- **Power:** 80 MHz CPU, no WiFi, display dims after 20 s and switches off after 60 s
  (menu: 30 s / 1 / 2 / 5 min / never; weight change, key, command of the machine or a running timer
  switch it back on, the waking key itself does nothing else), BLE advertising fast for 30 s
  after start/disconnect, then every 200–250 ms, auto sleep (default 15 min),
  deep sleep with HX711 powered down and OLED off, wake-up with the POWER key,
  SuperMini RGB LED switched off.
- **GRIND ZERO branding:** start animation: the bean of the enclosure logo rolls through
  and leaves "GRIND ZERO" behind; the main screen follows once the first weight is valid.
  Pixel font in the style of the enclosure lettering.

## Keys

| Key | Tap | Hold |
|---|---|---|
| TARE | tare (also resets the timer) | 0.7 s: info page (battery, forecast, link, sensor) |
| POWER | timer: start → stop → reset | 0.75 s: sleep (progress bar while held) |
| both | | 1.2 s: settings menu |

Settings menu (TARE = next item, POWER = change):

| Item | Choices | Default |
|---|---|---|
| AUTO SLEEP | 5, 10, 15, 20, 30, 60 min, off | 15 min |
| SCREEN OFF | 30 s, 1, 2, 5 min, never | 1 min |
| RESOLUTION | 0.01 g, 0.1 g | 0.01 g |
| BRIGHTNESS | 3 steps | |
| AUTO TIMER | on, off | on |
| SHOT SUMMARY | on, off | on |
| DOSE MODE | off, 1:1.5, 1:2, 1:2.5, 1:3 | off |
| BLUETOOTH | 2 devices, 1 device, off | 2 devices |
| SLEEP WITH MACHINE | on, off | on |
| CALIBRATE | | |
| DONE | | |

Switching Bluetooth on or off restarts the scale (about half a second); the calibration is kept.

Calibrate: empty plate → POWER, put a known weight (TARE cycles 50/100/200/250/500 g)
→ POWER. The factor is stored under the WeighMyBru² key (`scale`/`calib`).

## Display

Main screen: tall battery gauge on the left edge (bolt on USB power), weight in the
centre with a fixed decimal point, Bluetooth link at the top right, bottom row: remaining time when the
battery is low, timer in seconds (stopwatch icon) and flow in g/s (drop icon). The
battery percentage is on the info page (hold TARE).

On USB, board C also shows the battery percentage (bottom left) and the time until the
battery is full (top left, `1.2h`, or `FULL`). A charging card appears for 4 s after plugging
in USB and after switching on with USB connected; a key or a load ends it early.

![Real frames of board C while charging](img/device_screenshot_charging.png)

New in 1.2.0 (drawn on a PC with the code of the firmware):

![New screens](img/new_screens_1.2.png)

## Board C (`env:board_c`)

ESP32-C3-WROOM-02-N4, pins from `pcb/design_c/circuit.py`. Differences to the SuperMini build:

- One core: BLE, HX711 task and main loop share it. 80 SPS from the HX711 (measured: 87-91).
- Battery percentage and charge rate come from the MAX17048 fuel gauge, the charger state from
  the BQ24073. `batcal` is not needed.
- Charge time: constant current up to 80 %, then a falling current. It starts from
  `GZ_CHARGE_MA` / `GZ_CELL_MAH` (400 mA with JP1 bridged, 1000 mAh) and is corrected by the rate
  the fuel gauge measures. It is an estimate; it has not been compared with a full charge yet.
- Deep sleep wakes on the POWER key, and on plugging in USB if USB was absent before. The USB port
  disappears while the board sleeps. No auto sleep on USB power.
- `GZ_DISPLAY_FLIP` is 0 (flat enclosure, display pins on the left).
- `GZ_KEYS_SWAPPED` is 1 (since 2026-12-23): key T on J7 (GPIO4, pad printed PWR), key P on J6 (GPIO3, pad printed TARE).
  In the flat2 enclosure this keeps the key wires short and away from the antenna. For keys wired as printed on the board,
  use `env:board_c_swapped` (*Swapped* in the web flasher). Both keys confirmed on the second board C on 2026-12-23.
- No automatic flash writes while the slide switch is OFF and USB is absent.

Still open from the checklist in `docs/VARIANT_C_CONCEPT.md` section 12: 32 kHz crystal as sleep
clock (the prebuilt Arduino core uses the internal RC oscillator), light sleep / power management, a
hint for charging paused by temperature, sleep current measurement. (Light sleep is used since 1.2.0, only with Bluetooth off.)

GaggiMate test of board C: **passed** on 2026-12-23 (connected by the user with the real machine).
GaggiMate stops every scale scan while the machine is in standby, so it must be switched on to
find the scale. The crystal of this board is at about -5 ppm (second SuperMini: -53 ppm).

## Serial console (115200 baud, USB)

`info`, `tare`, `cal <grams>`, `batcal <volts>`, `noise [seconds]`,
`set sleep <min|0>`, `set screen <s|0>`, `set dec <1|2>`, `set bright <0..2>`, `set timer <0|1>`, `set summary <0|1>`,
`set dose <0..4>`, `set links <0..2>` (0 = Bluetooth off), `set msleep <0|1>`, `fb` (screen dump),
`blescan [s]`, `txp <dBm>` (BLE TX power −24…+21), `phycal` (force full RF calibration),
`raw [s]` (print every HX711 sample), `lp [s]` (try the light sleep on USB; the port disappears meanwhile),
`rate <10|80>`, `oled <on|off>`, `radio off` (find noise sources),
`clk [s]` (stream the crystal-clocked µs counter to measure the crystal offset against the host),
`sleep [seconds]` (with seconds: also wake up by timer, to test the wake-up path),
`reboot`. Opening the USB port resets the chip; the previous boot's timing is kept in
RTC memory and printed at start-up ("previous boot: ...").

## Build and flash

The easy way is the **[web flasher](https://drlocke.github.io/grind-zero/)**: board, keys and version by mouse click, nothing to install.
From source, with [PlatformIO](https://platformio.org):

```
pio run -e supermini
pio run -e supermini -t upload    # battery switch OFF first (provisional wiring!)
pio run -e board_c -t upload      # board C: own power path, the battery may stay connected
pio run -e xiao -t upload         # XIAO ESP32S3
```

`board_c_swapped`, `supermini_swapped` and `xiao_swapped` are the same builds with the two keys exchanged. `info` on the serial console
shows which pins the installed firmware uses.

The partition table is the WeighMyBru² one, so the NVS (calibration) is kept.

## Tests on a PC

The code is plain C++ where possible and runs on a PC. All tests, as the GitHub workflow runs them:

```
sh host/run_tests.sh
```

| File in `host/` | Checks |
|---|---|
| `filter_test.cpp`, `display_test.cpp`, `replay_test.cpp` | Filter, tare and the calmness of the shown number (they print figures, no pass or fail), with synthetic noise and a real recording of board C (`host/data/`) |
| `shot_test.cpp` | Auto timer and dose with 720 simulated shots: flows, cups, dripping, noise |
| `sim.cpp` | The whole firmware with a simulated HX711, keys, battery, Bluetooth and sleep: speed of the loop, menus, all settings |
| `ble_driver_test.cpp` | The original scale drivers of GaggiMate and Gaggiuino (fetched, MIT license) against `BleScale.cpp`: find, connect, weights, tare, reconnect, machine and phone at once |
| `record.cpp` | Records the display while whole stories run in the simulation: `sh host/record.sh` writes the GIFs of the README and `web/media/display.json` |
| `preview.cpp` | Draws all screens; `tools/render_preview.py` (needs Pillow) turns them into pictures |

`fb` on the serial console prints the current frame in the format of the preview, so real screenshots can be rendered the same way.

`tools/machine_client` does the driver test over the air: it turns a spare board C into the Bluetooth side of a Gaggiuino or
GaggiMate, connects to the scale and prints weight, rate, gaps and tare time. It compiles, it has not been run yet.

## Known issue: GaggiMate does not find the scale on the SuperMini HW-747

Investigated on 2026-12-04 with GaggiMate v1.10.0 and nightly v1.10.0-11-g459b16fc (instrumented
build on the display, restored afterwards):

- The scale works with GaggiMate's protocol: a Mac replaying the GaggiMate `weighmybru` driver
  connects, receives 20 weights/s with valid checksums, and tare works.
- The GaggiMate display (LilyGo T-RGB, ESP32-S3) never receives a single packet from the
  SuperMini, at any TX power (-12 to +9 dBm), any advertising interval, public or random address,
  even a few centimetres away. The same happens with the original WeighMyBru² firmware.
- In the other direction the SuperMini does not receive a test advertisement of the GaggiMate
  display either, while the Mac receives both, and both ESP32 boards receive the same phones.

Cross-check with two more boards (same day): a plain ESP32-WROOM dev board running this
firmware's `BleScale.cpp` with a simulated weight is found by GaggiMate at once, connects,
reconnects automatically, and GaggiMate shows the weight continuously (no gaps). The WROOM
also receives the SuperMini. A second ESP32-S3 SuperMini is NOT
found by GaggiMate either, so it is not a single faulty board.

Conclusion: the SuperMini boards and the GaggiMate display cannot decode each other's radio
signal, while both work with other devices; most likely a carrier
frequency offset of the crystals that adds up between the two boards (not proven, no RF
measurement). It cannot be trimmed from the Arduino framework. A board with a certified module
(ESP32-S3-MINI-1 or similar, PCB variant A) or another ESP32-S3 board should be tested.
Serial commands `blescan` and `txp` remain for such tests.
