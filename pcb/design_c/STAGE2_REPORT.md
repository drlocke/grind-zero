# GRIND ZERO PCB variant C – stage 2 report: schematic

**Status:** schematic rev. C-S2-1, 2026-12-04 – **APPROVED by the user on 2026-12-04** (go-ahead for stage 3 layout).
**Concept:** `docs/VARIANT_C_CONCEPT.md` rev. C8 (decisions by the user 2026-12-04; six independent QA rounds,
rounds 5 and 6 without any finding above MINOR, the last two also covering this schematic).
**Signature:** DrLocke

## 1. Result

| Item | Value |
|---|---|
| Sheets | 5: USB/charger/auto-on · battery/protection/fuel gauge · LDO/switch · ESP32-C3 module · HX711 |
| Parts | 93 symbols, 55 nets; assembled by JLC: 75 parts per board, 37 unique LCSC parts (9 extended, 1 preferred extended, 27 basic) |
| Hand-soldered by the user | SW1 slide switch SK12D07VG5, J4 JST-PH S2B-PH-K-S, the 4 USB-C shell legs |
| ERC (all severities) | **0 violations** (`checks/stage2_erc.rpt`) |
| Netlist vs `circuit.py` and vs the independent datasheet table (147 pins) | **0 failures** (`checks/stage2_netlist_check.md`); netlist also re-parsed independently by QA rounds 5 and 6 |
| Computed values | 26 of 26 in range (charge current, timers, dividers, logic levels incl. internal pulls, LDO enable, NTC window, I2C, AVDD) |
| Component cost, 5 boards | **43.64 USD (8.73 per board)** before attrition (`checks/stage2_bom_cost.txt`, JLC API live 2026-12-04) |
| Reproducible | `pcb/design_c/build_stage2.sh` (self-check → schematic → ERC → netlist → checks → PDF) |

![](img/stage2_block_diagram.png)

Schematic: `pcb/kicad_c/grindzero_c_schematic.pdf` (pages as images in `img/stage2_sheet-*.png`).

## 2. Circuit

| Block | Parts | Function |
|---|---|---|
| USB input | J1 USB-C 16P, R1/R2 5.1k, U1 USBLC6 (rail on 3V3), R3/R4 22 Ω | Sink-only USB-C, ESD at the connector, series resistors at the module |
| Charger | U2 BQ24073, R5 ILIM 1.5k, R6 ISET 3.3k (+ R7 4.7k via JP1), R8 TMR 68k, R9 CE 2.2k, C2–C8 | Power path: VSYS 4.4 V from USB, cell charged separately at 270 mA (459 mA with JP1, cells ≥ 800 mAh), termination on (TD = GND), USB500 (EN2 = GND, EN1 = USB_ON). CE on GPIO20 with a 2.2k pull-down: charging enabled whenever the ESP is off |
| Cell temperature | RT1 NTC 10k (B25/50 3380 K), JP2, J2 | TS window ≈ 0.2–51 °C; on-board NTC by default, wired NTC on the cell by jumper |
| Auto-on | Q1 AO3401A, R10, R11, R12/R13 10k/33k | PGOOD → USB_ON = VSYS → EN1, LDO enable (via D2) and USB_PRESENT (3.30–3.45 V) on GPIO5 |
| Charge LED | D1 red 0603, R14 1k, R15 100k | Lit by CHG (≈ 1.3 mA); CHG also read on GPIO10 |
| Cell input | J3 pads + J4 JST-PH (parallel, "ONE cell only"), Q2/Q3 reverse-polarity FETs, U3 XB5353A, R16–R18, C9 | As variant B; protection 4.30 / 2.40 V, 3 A |
| Fuel gauge | U4 MAX17048, C10 | On BPLUS, I2C; ALRT unconnected |
| 3.3 V | U5 RT9080-33 (Richtek), C11/C12, JP3 (current measurement), D2 BAV70, R19 1M, C13 | Enable = switch ON **or** USB present; switch OFF = 3V3 off, charging continues |
| Switch | SW1 SK12D07VG5, R20 10k, Q4 + R21–R24 | ON throw feeds VSYS via 10k to the OR; sense inverter → 10k → GPIO21 |
| MCU | U6 ESP32-C3-WROOM-02-N4, C14–C16, R25/C17 + D3 (EN), Y1 32.768 kHz + R26/R27 0 Ω + C18/C19 20 pF, R28/R29 4.7k I2C | Pin plan of the concept §2; BOOT (GPIO9 = SCL) and EN on test pads |
| Front end | U7 HX711, Q5 S8550, R30/R31, C20–C24, R32/R33 | Unchanged from variants A/B (AVDD 2.92 V, RATE 80 SPS) |
| Pads | J5 OLED, J6/J7 touch, J8 load cell, TP1–TP7 | |

GPIO map: 0/1 32 kHz crystal · 2 HX711 RATE · 3 touch tare · 4 touch power · 5 USB_PRESENT · 6 HX711 DOUT ·
7 HX711 SCK · 8 SDA · 9 SCL (BOOT) · 10 CHG · 18/19 USB · 20 charger CE · 21 switch sense.

## 3. Open points for stage 3 (layout)

- Entry check: JST-PH S2B socket with mated plug, entry along x, against domes, cell and display clamp (CAD).
- Antenna placement: compare front and rear edge; away from the touch electrodes, the cell and the plate.
- Switch at the right edge, outside the display clamp area y 31.5–48.5; lever centreline 2.7 mm above the board.
- NTC far from U2 (slot or thermal gap); LED under a light hole.

## 4. Firmware and assembly notes

Collected in the concept §9 (assembly sheet) and §12 (firmware port checklist).
