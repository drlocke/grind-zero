# GRIND ZERO PCB variant B – stage 2 report: schematic

**Status:** schematic rev. B-S2-1, 2026-12-04 – **reviewed (1 MAJOR fixed), APPROVED by the user on 2026-12-04.**
**Concept:** variant B, user-approved 2026-12-04 in the chat: cheapest version, the user's ESP32-S3 SuperMini (HW-747)
is hand-soldered onto the board, JLC Economic PCBA, 2 layers, single board without panel/break-off tabs, faster
charging with a second charger (+≈ 1–2 USD). Variant A (module, rev. S3-2, `pcb/design`, `pcb/kicad`) is kept unchanged.
**Signature:** DrLocke

## 1. Result

| Item | Value |
|---|---|
| Sheets | 3: battery/protection/charger/switch · SuperMini and pads · HX711 |
| Parts | 58 symbols, 35 nets; assembled by JLC: 40 parts, 16 unique LCSC parts (2 extended, 1 preferred extended, 13 basic) |
| ERC (all severities) | **0 violations** (`checks/stage2_erc.rpt`) |
| Netlist vs `circuit.py` and vs the independent datasheet table (90 pins) | **0 failures** (`checks/stage2_netlist_check.md`) |
| Computed values | all in range (charge currents, C-rates, dividers, AVDD, thermal) |
| Component cost, 5 boards | ≈ 5.5 USD before attrition (`checks/stage2_bom_cost.txt`, JLC API 2026-12-04, before Q4/C12 were added: +0.4 USD) |
| Reproducible | `pcb/design_b/build_stage2.sh` (self-check → footprints → schematic → ERC → netlist → checks → PDF) |

![](img/stage2_block_diagram.png)

Schematic: `pcb/kicad_b/grindzero_b_schematic.pdf` (pages as images in `img/stage2_sheet-*.png`).

## 2. Circuit

| Block | Parts | Function |
|---|---|---|
| Cell input | J1 pads, Q1 AO3401A, Q4 AO3400A, R1 1M, R20 100k | Reverse-polarity P-FET; its gate is pulled down by Q4 only when the BAT+ pad is above the BAT− pad. A reversed cell keeps Q1 off even when a charger lifts BPLUS (review B2-F1). Cells below ≈ 1.5 V are not charged (wanted for upcycled cells) |
| Protection | U1 XB5353A, R2 100 Ω, C1 100 nF | One chip with integrated FET in the − path (DS fig. 1): overcharge 4.30 V, over-discharge 2.40 V, overcurrent 3 A (2.1–3.9 A), short 20 A, 2.8 µA |
| Charger | U2 TP4056, R3 10k, R4 4.7k + JP1 | Second charger from the 5V pin (VBUS) in parallel to the SuperMini's TP4054 (100 mA): 130 mA, ≈ 380 mA with JP1 bridged (DS R_PROG table) → **230 / 480 mA total**. JP1 is labelled ">=800mAh". TEMP grounded (no NTC), CE = VCC. CHRG → GPIO2, STDBY → GPIO10 |
| Power switch | Q2 AO3401A, R5 1M, R6 10k, C12 100 nF, J2 pads, R7 | Slide switch only switches the gate (µA): ON = cell → SuperMini B+, soft start ≈ 1 ms. OFF throw → GPIO12 (sense). With the switch OFF the cell is isolated (≈ 10–15 µA total) and U2 still charges from USB |
| Diode fix | D1 SS34 | Parallel to the SuperMini's BAT60B (B+ → VBUS), which is known to fail at USB plug-in with a cell attached (esp32.com thread; mechanism unproven). D1 carries the battery current and the switch-on inrush (3 A, 80 A surge); it is reverse-biased while USB is present |
| Measurement | R8/R9 1M/1M + C4 → GPIO7; R10/R11 1M/1M + C5 → GPIO3 | Battery voltage (factor 2.0 as in the existing firmware); USB detection by ADC on GPIO3, where the SuperMini already has its own 100k/100k USB_IN divider (nologo schematic): USB ≥ 2.2 V, battery-backed VBUS ≤ 2.08 V → firmware threshold 2.14 V with hysteresis, or use "CHRG low or STDBY low" |
| MCU | U3 SuperMini (hand-soldered) | USB-C, 3.3 V LDO (ME6217), ESP32-S3; castellated edge pins, B+/B− through 1.0 mm plated holes from below |
| Front end | U4 HX711 + Q3 S8550 + R16/R17 + caps | Unchanged from the approved variant A (AVDD 2.92 V, RATE pull-up = 80 Hz, GPIO11 switchable) |
| Pads | J3 OLED, J4/J5 touch, J6 spare (TX, RX, GPIO13, 3V3, GND), J7 load cell, TP1–TP5 | Wire pads with labels, test pads |

GPIO map (SuperMini print): 1 touch power · 2 CHRG · 3 USB sense · 4 touch tare · 5 HX711 DT · 6 HX711 SCK ·
7 battery · 8 SDA · 9 SCL · 10 STDBY · 11 HX711 RATE · 12 switch sense · 13 spare · TX/RX spare.
GPIO 4–9 are unchanged from today's wiring and the WeighMyBru² pin config. **Touch power moves from GPIO3 to GPIO1**: the SuperMini schematic puts its USB_IN divider (100k/100k from VBUS) on GP3, which would fight the touch module and cost ≈ 40 µA. The variant B firmware environment gets its own pin table (firmware/README.md).

## 3. What the user has to do on the SuperMini

- Remove the WS2812 RGB LED (≈ 1 mA idle on 3V3) if long standby with the switch ON matters.
- Solder the SuperMini flat onto the board: castellated pins along both long edges; B+/B− by filling the two
  plated holes from below (a short wire may be inserted).
- First commissioning: connect the cell, then plug in USB once – the XB5353A may stay off after the very first
  cell connection until a charger is seen (DS note 3, p. 7). Do not use upcycled cells that rest below 2.0 V.
- Optional: remove the BAT60B diode next to the USB-C (D1 on our board takes over its job).
- Rule until the board is proven: switch OFF before plugging in USB or flashing.

## 4. Reviews

Independent reviewer (fresh, analytical, datasheets in `the datasheets`), then my own re-check of every
finding against the datasheets.

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| B2-F1 | MAJOR | Reversed cell + USB: Q1 (gate fixed to cell−) is turned on by the charger lifting BPLUS; the reversed cell would be driven further into reversal | **Fixed:** Q4 AO3400A gate driver from the cell polarity, R1 1M pull-up to BPLUS (topology of the approved variant A). Verified: reversed cell → Q4 off → Q1 Vgs = 0, body diodes of Q1 and Q4 reverse-biased |
| B2-F4 | minor | TP4056 charge current is higher than the formula (DS table: 10k → 130 mA, 3.2k → ≈ 380 mA) | **Fixed:** values from the table in the check; total 230 / 480 mA; JP1 labelled ">=800mAh" |
| B2-F8 | minor | D1 note inaccurate (no inrush through D1 at USB plug-in; inrush at switch-on) | **Fixed:** note corrected, C12 100 nF soft start (≈ 1 ms). Optional for the user: remove the BAT60B on the SuperMini (D1 replaces it) |
| B2-F12 | info | SuperMini USB_IN divider pin not verified | **Checked by me:** it is GP3 (nologo schematic) → touch power moved to GPIO1, USB sense moved to GPIO3 |
| B2-F2 | minor | Float voltage (TP4056 max 4.242 V) only 8 mV below the XB5353A overcharge detection (min 4.25 V) | Accepted: a nuisance trip is safe and releases at 4.10 V |
| B2-F3 | minor | STDBY alone is not "full" with two chargers in parallel | Firmware rule: full = CHRG high and VBAT ≥ 4.15 V |
| B2-F5 | minor | Standby with the switch ON and the ESP in deep sleep ≈ 110–170 µA (TP4056 VCC on the battery-backed VBUS 55–100 µA, SuperMini divider 21 µA) → ≈ 3–5 months on 400 mAh | Accepted: switch OFF is the storage mode (≈ 10–15 µA) |
| B2-F6 | minor | On battery 3V3 drops below 3.0 V at a cell of ≈ 3.5–3.6 V (diode + LDO dropout); HX711 AVDD 2.92 V needs VSUP ≥ 3.02 V | Firmware: low-battery cut-off at ≈ 3.5 V; protection 2.40 V is the backstop |
| B2-F7 | minor | USB-sense window narrower than first computed | Fixed in the check (2.08 V vs 2.20 V, threshold 2.14 V); CHRG/STDBY as a second indicator |
| B2-F9 | minor | XB5353A may stay off after the very first cell connection (DS note 3) | Assembly note: plug in USB once after soldering the cell; discard upcycled cells below 2.0 V |
| B2-F10 | info | Layout traps: BAT_N must stay isolated from the GND pour; TP4056 up to 0.86 W (thermal vias, away from the cell); D1 orientation | Stage 3 checklist; D1/U1/U2 orientation in the JLC preview |
| B2-F11/F13 | info | Pin checks pass; optional removals (I2C pull-ups, RATE pull-up, a 100 nF) | Kept: each saves < 0.01 USD (basic parts), they keep defined defaults |

## 5. Open points for stage 3

- SuperMini footprint positions are **estimated from the vendor photo** (first pin 2.8 mm from the USB end, B+/B−
  2.4 mm from the USB end at x −3.9 / +0.7 mm). The user's caliper measurements replace them before the layout.
- Enclosure clearance (stage 5): SuperMini on top of the 1.0 mm board, USB-C opening height, light path for the
  SuperMini's blue charge LED (optional – the firmware knows the charge state from CHRG/STDBY).

## 6. Changes made in stage 3 (layout-driven, schematic re-checked: ERC 0, netlist/datasheet table 0 failures)

- **GPIO map:** every signal now leaves the SuperMini on the pin row facing its destination, so nothing has to cross
  under the module (F.Cu is kept free there). Front row: IO8 touch tare, IO9 battery voltage (ADC1_CH8), IO10 STDBY,
  IO11 CHRG, IO13 touch power (RTC GPIO, deep-sleep wake). Rear row: IO1 SDA, IO2 SCL, IO3 USB sense (unchanged: the
  SuperMini's own divider), IO4 switch sense, IO5/IO6 HX711, IO7 HX711 RATE. IO12 is left free. The section 2 GPIO list
  above is superseded by this one; the firmware gets a variant B pin table.
- **J6** reduced to TX / RX / GND (3 pads, rear right); 3V3 and GND remain available on TP4/TP5 and the other pads.
- **D1** B5819W (SOD-123, 1 A, 9 A surge, basic part) instead of SS34 (SMA, does not fit between the board edge and the
  SuperMini pads); the switch-on inrush is limited to ≈ 0.1 A by the C12 soft start.

## 7. Approval

Approved by the user on 2026-12-04. Next: stage 3 (layout, 2 layers, single board without panel) after the user's
caliper measurements of the SuperMini (board thickness, total height incl. USB-C, button height, USB-C overhang,
first pin from the USB end, B+/B− pad positions and sizes).
