# MCU choice, power budget and assembly cost (2026-12-04)

Status: **working paper of the design phase; board C came out of it.** Prices are live JLCPCB parts-library prices of 2026-12-04;
assembly fees are taken from the real JLC quotes of variant A (2026-12-03) and variant B
(2026-12-04). Currents are **estimates from datasheets, not measurements**.

## 1. Why the MCU has to change

The ESP32-S3 SuperMini HW-747 (two units of the same batch) is not received by the GaggiMate
display (LilyGo T-RGB, ESP32-S3), and does not receive it either; phones and a Mac receive both.
Measured crystal offset of SuperMini #2: **−53.1 ppm** (±0.1 ppm, 3 min against NTP time), i.e.
the radio is ≈ 130 kHz low on every channel. Espressif requires ±10 ppm. A plain ESP32-WROOM
board running the GRIND ZERO BLE code is found by GaggiMate, connects and delivers weight.
Details: `firmware/README.md` ("Known issue").

Consequence: **variant B as designed (hand-soldered SuperMini) cannot work with this GaggiMate.**
Any board or module must be bench-tested against the GaggiMate display (and its crystal offset
measured with the firmware's `clk` stream) before it is soldered in or ordered.

## 2. MCU / module candidates (JLC, 10 pcs prices)

| Part | LCSC | USD | X-ray | Notes |
|---|---|---|---|---|
| ESP32-S3-MINI-1-N8 (variant A today) | C2913206 | 4.15 | **yes** | pads under the module → JLC **Standard PCBA only** |
| ESP32-C3-MINI-1-N4 | C2838502 | 2.76 | **yes** | Standard only |
| **ESP32-C3-WROOM-02-N4** | **C2934560** | **2.65** (3.04 at 5 pcs) | **no** | side pads, PCB antenna, 18 × 20 mm, 4.9 k in stock → **Economic PCBA expected** |
| ESP32-C6-WROOM-1-N4 | C6034714 | 3.50 | no | only 170 in stock |
| ESP32-H2-MINI-1 / ESP8684 modules | – | – | – | not in stock |
| bare chips (ESP32-C3FH4 1.91, CH592F 0.67, nRF52810 3.50, …) | | | no | own crystal + antenna RF design (exactly what failed on the SuperMini); CH59x/nRF need a different SDK |

In the variant A BOM only the S3 module carries JLC's `xrayFlag`; all 30 other lines do not.
"No X-ray → Economic allowed" is an inference from JLC's data and must be confirmed when the
BOM is uploaded (in stage 4 JLC deselected the S3 module under Economic PCBA).

The ESP32-C3 is sufficient: BLE 5, USB Serial/JTAG for flashing and console, 400 KB SRAM
(firmware uses 33 KB), 4 MB flash (firmware 0.6 MB), single core is enough. Limits to respect:
deep-sleep wake only on **GPIO0–5**, ADC1 only on GPIO0–4, strapping pins GPIO2/8/9, USB on
GPIO18/19, 32 kHz crystal (if fitted) on GPIO0/1.

## 3. Assembly cost, 5 assembled boards (USD, before shipping/VAT)

| | A (S3-MINI, Standard) – quote | A with C3-WROOM-02 (Economic) – estimate | B (SuperMini by hand) – quote | **B with C3-WROOM-02 (Economic) – estimate** |
|---|---|---|---|---|
| PCB (+ panel fee for A) | 33.20 | ≈ 8.20 | 5.10 | 5.10 |
| Setup + stencil | 34.02 | ≈ 9.80 | 9.79 | 9.79 |
| Components | 56.80 | ≈ 48.60 | 5.86 | ≈ 23.20 |
| Feeder / extended-part fees | 48.05 | ≈ 37.10 (12 ext.) | 6.18 (2 ext.) | ≈ 18.54 (6 ext.) |
| SMT, X-ray, other | 13.11 | ≈ 3.90 | 0.94 | ≈ 1.35 |
| **Total** | **185.18** | **≈ 108** | **27.87** + 5 SuperMinis | **≈ 58** |

Variant B with the module adds (per board): ESP32-C3-WROOM-02-N4 (3.04), USB-C 16P C393939
(0.07), LDO RT9080-33GJ5 C20617299 (0.11, 2 µA quiescent, 600 mA), 32.768 kHz crystal
SC-32S C97606 (0.18) + 2 × 12 pF C1547 (basic), 5.1 k CC resistors C25905 (basic), EN RC
(basic). Each extended part costs ≈ 3.09 USD loading fee per order under Economic PCBA.

Options to go lower (≈ 50 USD): leave out the 32 kHz crystal (−4 USD, but BLE light sleep then
needs the main crystal and saves less), use a cell with its own protection board and leave the
XB5353A unpopulated (−3.5 USD). USB ESD protection USBLC6-2SC6 would add ≈ 3.3 USD.

The B-with-module board needs a new schematic and layout (stages 2–3): module with its antenna
at a board edge and copper keep-out, USB-C, LDO, power path VBUS/battery → LDO.

## 4. Power budget

| Consumer | SuperMini today (awake) | Measure | Target |
|---|---|---|---|
| ESP32 + BLE, CPU never sleeps | 22–30 mA | automatic light sleep between radio events (needs an ESP-IDF sdkconfig: `CONFIG_PM_ENABLE`, tickless idle, BLE modem sleep; not possible with the precompiled Arduino core) + 32 kHz crystal; ESP32-C3 instead of S3 | 2–5 mA |
| OLED 128 × 32 | 5–12 mA | dim after 20 s, off after 60 s (firmware done) | 0–3 mA |
| HX711 + load cell | ≈ 4.5 mA | 80 SPS (RATE high) and duty-cycle sampling while idle | ≈ 1 mA idle |
| SuperMini power LED | 2–4 mA, also asleep | no always-on LED on the PCB (desolder on the SuperMini) | 0 |

Runtime with 100 mAh (estimate): awake with display on ≈ 2–2.5 h today, ≈ 10–15 h with all
measures; display off, waiting for a load ≈ 30–50 h; deep sleep: months instead of days.
A 803040 cell (≈ 1000 mAh) multiplies this by about ten.

## 5. Requirements for the next PCB revision (power)

1. MCU module ESP32-C3-WROOM-02-N4 (Economic PCBA), bench-tested against GaggiMate first.
2. 32.768 kHz crystal on GPIO0/1 for BLE light sleep.
3. LDO with µA quiescent current (RT9080-33 class), dropout low enough for a LiPo down to 3.3 V.
4. No always-on LEDs (charge status only through GPIOs, as in variant B).
5. HX711 RATE pin under GPIO control (80 SPS), HX711 power-down via SCK in sleep.
6. Battery divider switched or ≥ 1 MΩ (as in variant B).
7. Touch keys on wake-capable pins: on the C3 only GPIO0–5 can wake from deep sleep; GPIO0/1
   are taken by the 32 kHz crystal and GPIO2 is a strapping pin, so the keys go to GPIO3–5
   (and the battery ADC to another ADC1 pin of GPIO0–4 that is still free → pin plan in stage 2).
8. Battery space for 803040 (8 × 30 × 40 mm).

## 6. Battery space and connection (2026-12-04)

Free space behind the variant B board (see `docs/img/battery_space.png`, generated by
`docs/img/battery_space.py` from the coordinates in docs/PARTS.md): 30 × 48.8 mm right of the left
screw domes and left of the right domes/switch, height z 1.6–12.1 (10.5 mm). Keeping ≈ 1 mm for
swelling, the cell may be up to ≈ 9.5 mm thick.

- Fits: 803040 (8 × 30 × 40, ≈ 1000 mAh) and 903040 (9 × 30 × 40, ≈ 1100–1200 mAh).
- A 34 × 50 mm cell (803450, ≈ 1500 mAh) does not fit without moving screw domes and making the pod
  longer; more capacity therefore needs an enclosure change.
- Recommended cell: EREMIT 803040, 1000 mAh, with PCM, JST-PH 2.0 (≈ 6.63 € each for 3 incl.
  shipping, 2026-12-04, https://www.eremit.de/p/eremit-3-7v-1000mah-lipo-akku-803040).

Connection on the next board revision (user request): **JST-PH 2.0 connector and solder pads in
parallel**, behind the on-board protection, so unprotected cells can be used as well.
- PH 2.0 SMD right angle, e.g. WAFER-PH2.0-2PWB C3029440 (0.06 USD, 287 k in stock, extended):
  ≈ 3.4 USD per order of 5 boards (loading fee 3.09 + parts).
- On-board protection XB5353A C80628 (one chip with FET, 2.8 µA, as in variant B): ≈ 3.5 USD per
  order of 5 boards (loading fee 3.09 + 5 × 0.08 + basic R/C). Works in series with a cell's own PCM.
- Height: the right-angle PH connector is ≈ 5.6 mm high; on the board (underside z 2.7) its top is
  at z ≈ 9.3, which collides with the display clamp (z ≥ 8.7, y 31.5–48.5). Place it on a small
  board tongue behind the clamp (y > 48.5, towards the battery) – to be solved in the layout stage.
