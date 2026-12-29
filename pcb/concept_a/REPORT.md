# GRIND ZERO PCB - Stage 1 (concept) review report

**Status:** rev. C10 — **APPROVED by the user on 2026-12-02** (stage 1 complete; stage 2 = schematic). Recorded with the approval: recommendations of section 0/11 accepted (5 boards assembled, confirmed with the stage-4 quote; R6 bench test, R10 and R11 user rules, OFF current 12.5 µA, buy 3 × M2 × 3 DIN 912). Cell choice (bare cell / 803035 / 803040 with low PCM) stays open until stage 5; it does not affect the PCB.

Previous status: **Status:** rev. C10, 2026-12-02 — awaiting user decisions (section 11). Control round 10 on rev. C9: 0 critical; the power reviewer found 0 major; 4 major findings elsewhere (1 firmware rule, 1 print detail, 2 report wording/lists), all fixed here. None of the major findings of rounds 8–10 required a change of the PCB circuit; minor fixes in C9/C10 changed values only (I²C pull-ups 2.2 k, TS/3V3 jumper defaults, OUT 2 × 10 µF).
**Reviews so far:** 10 rounds, 30 independent reviewers (section 10).

**Inputs**
- Live part data: JLCPCB parts API, 2026-12-01/02, in `stock_check_2026-12-01.txt`. Stock changes daily; that file is authoritative.
- Datasheets: manufacturer PDFs plus LCSC copies for the exact BOM parts (see Sources).
- Images: `block_diagram.png` and `concept_layout.png`. The layout top view is true scale; its two lower panels are schematic stack-ups, not true sections.
- Costs: `cost_estimate.py` → `cost_estimate.txt`.
- Collision check: `checks/collision_check_rev_C9.py` + `.out` (round-10 reviewer C; boolean model of rev. C9 incl. USB legs with solder fillet, LED, screws, posts, bridges, restored/lowered ring, chamfered tongue, notch + rib, switch actuator, pad zones vs edges/tabs, per-layer thin-strip check). Result: no collisions at 0.3 mm except the **designed** 0.15 mm switch-pocket fit; the C9 chamfer still produced thin strips < 0.42 mm, fixed in C10 (section 5) and re-checked in stage 5. STLs: `openscad --backend=manifold -o <dir>/<part>.stl -D 'part="<part>"' cad/pod/grindzero_v23.scad`. The C8 model reproduced byte-identically.
- Datasheets used: `datasheets/` (copies of the PDFs/text extracts, so the evidence survives the session).

**Tags:** **[DS]** datasheet · **[LIVE]** JLCPCB/LCSC live · **[EST]** estimate · **[ASSUMED]** to be confirmed in stage 2/3 or on board #1.

---

## 0. User decisions (2026-12-01)
| # | Topic | Decision |
|---|---|---|
| 1 | Assembly | Standard PCBA, module assembled by JLCPCB |
| 2 | Module | "Better over cheaper" → ESP32-S3-MINI-1-**N8** |
| 3 | Battery | Solder pads (≥ 1.5 × 2 mm, docs/PCB_REQUIREMENTS.md §8), no on-board connector |
| 4 | Switch | SS12D00G2 in the floor; position may change |
| 5 | USB-C | y 26 is OK if the TPU cap stays flush and the port does not face the front |
| 6 | HX711 rate | Switchable in firmware; default 80 Hz |
| 7 | Charge current | Switchable in firmware, ~500 mA for 1000 mAh; charge while OFF without the scale running; PD only if useful; charging and flashing over one USB-C |
| 8 | Quantity | 3, or 5 if not much more expensive → **5 recommended** (section 7) |
| 9 | E-cig cell | 45 mm includes the tabs |
| 10 | BLE test | Not possible → online references (section 4) |
| 11 | Extras | Free pads/footprints, charge LED, fuel gauge with 20–80 % limits |

**Still open for the user:**
- the 803040 cell specification (section 5)
- the quantity (3 or 5 assembled)
- R6: re-arming of a protected pack through the 100 k bypass is only proven by a bench test on board #1 (docs/PCB_REQUIREMENTS.md req. 4 depends on it; a bare cell avoids the question)
- R10: a cell left drained with the switch ON is lost below ≈ 1.5 V (user instruction: charge within ~4 weeks after "empty")
- R11: reversed cell → DW01A abs-max excursion (current-limited), commissioning rule "connect the cell without USB"
- OFF current 12.5 µA typ / 24 µA max instead of "≈ 0" (docs/PCB_REQUIREMENTS.md §9; self-discharge dominates)
- purchase of 3 × M2 × 3 DIN 912 screws (not on hand)
- approval

## 1. Architecture
```
USB-C ─┬─ USBLC6 (D+/D-, rail = 3V3) ─ ESP32-S3 native USB
       └─ VBUS ─ SMF12A ─ BQ24073 IN ─ OUT = VSYS ─ TLV75733P ─ 3V3 ─ ESP32-S3-MINI-1-N8, HX711, OLED, 2x TTP223
                             │ PGOOD → AO3401A → USB_ON (= VSYS with valid USB, 10 k pull-down) ─┐
                             │                                                                 ├─ BAV70 → LDO EN (1 M ∥ 10 nF)
                             │ switch: VSYS ─10 k─ ON throw (OFF throw = GND) ─────────────────┘
                             │ BAT (= internal B+)
   AO3401A reverse-polarity P-FET ∥ 100 k bypass (gate: 2 M to B+, pulled down by AO3400A driven from the cell)
                             │ ─ DW01A + FS8205A (low side) ─ BAT+/BAT- pads ─ cell
                             └─ MAX17048 (VDD = internal B+, GND = system GND)
```

### 1.1 Auto-on (PGOOD-based)
| Element | Implementation | Behaviour / evidence |
|---|---|---|
| USB_ON | AO3401A: source VSYS, gate = BQ PGOOD (100 k pull-up to VSYS), drain = USB_ON with **10 k** to GND | PGOOD sinks only for a valid input [DS SLUS810N §9.3.2, Table 9-1]. With valid USB, USB_ON = VSYS (4.3–4.5 V). Otherwise ≤ 50 mV, even at the P-FET's I_DSS of 5 µA (55 °C, spec at 30 V [DS AO3401A]). The 10 k draws 0.44 mA from USB only. |
| EN | BAV70 (JSCJ C68978, Basic) common cathode → EN, 1 M + 10 nF to GND | EN = source − V_F (V_F at µA well below the 0.715 V/1 mA spec): about 3.8–4.2 V from USB_ON [EST]; 2.7–3.7 V on battery via the switch. In steady state EN ≤ 4.5 V (abs max 6.0 V, recommended ≤ 5.5 V [DS TLV757P §5.1/5.3]). When VSYS collapses, the 10 nF holds EN above VIN for ≈ 10–25 ms [EST]. The datasheet allows EN > VIN but notes EN current rises then [DS §6.3.2]; at these µs–ms durations and µA levels this is harmless [ASSUMED]. BAV70 I_R ≤ 2.5 µA at 70 V [DS JSCJ BAV70, `datasheets/bav70.pdf`]. |
| Switch | VSYS → 10 k → ON throw; OFF throw → GND; common → BAV70 anode B + SW_SENSE | The 10 k limits current from a pinched wire or a make-before-break switch. |
| EN1 | USB_ON → 100 k → EN1 (+ internal ≈ 285 k pull-down) | ≈ 3.2 V (≥ 2.5 V if the internal pull-down were as low as 140 k [ASSUMED; datasheet gives only ≈ 285 k]) → USB500. No drain without USB. |
| USB_PRESENT → GPIO2 | USB_ON → 1 M / 2 × 1 M | 2.87–3.0 V; ≥ 2.75 V at the DPPM floor. In supplement mode it may read low, so the firmware debounces it. |
| SW_SENSE → GPIO13 | Switch common → 100 k → AO3400A gate (1 M to GND); drain → GPIO13, 1 M pull-up | Switch ON → low (gate ≥ 2.2 V at VSYS 2.5 V). In charge sleep (switch OFF, pin high) the firmware additionally enables the internal pull-up, which costs nothing there, as margin against worst-case FET leakage. With the switch ON it stays disabled, because it would cost 73 µA. |
| VBUS TVS | SMF12A (C178259) | ESD on VBUS (docs/PCB_REQUIREMENTS.md §2). VBR 13.3–14.7 V, clamp ≈ 19.9 V < BQ IN 26 V "without damage" / 28 V abs max [DS]. DC faults up to 12 V: the BQ goes to OVP; with the switch ON the scale runs from the cell [DS §9.3.3]. A stiff source > 13 V destroys the TVS, which sacrifices itself and protects the rest. |
| USBLC6 | Rail pin 5 → 3V3 | No D+ → VBUS latch path. The TECH PUBLIC C2827654 pinout is identical to ST (checked visually from the image-only PDF; re-verified in stage 2). |

### 1.2 Reverse-polarity protection
**Topology**
- AO3401A: drain = BAT+ pad, source = internal B+.
- Its gate goes to B+ through **2 × 1 M**. An **AO3400A** pulls it down: drain = P-gate, source = BAT− pad, gate = BAT+ pad through **100 k** (ESD on the pad, round 7).
- **100 k from drain to source** across the P-FET (Basic, existing value).

| Case | Result |
|---|---|
| Normal polarity | V_GS(N) = V_cell ≥ 1.45 V → N on → V_GS(P) = −V_cell → P on (≤ 85 mΩ at −2.5 V [DS AO3401A]). This also holds with the DW01A tripped, because the gates are referenced to the cell. |
| Deeply discharged cell (round-9 correction) | **Recoverable only above the N/P turn-on, ≈ 1.5 V worst case** (AO3400A V_GS(th) 0.65 / 1.05 / 1.45 V [DS]; P −0.5…−1.3 V [DS]): there P turns on in the first high phase of the BQ detection loop and charging starts at once. **Below that, with USB, the board drains the cell further:** in the 250 ms low phases of the detection loop the BQ sinks I_BAT(DET) 5–10 mA [DS p.13] through the forward-biased P-FET body diode, while the bypass returns only ≈ 30 µA, so the cell settles near ≈ 0.5 V and is **not** recovered [EST]. Such a cell must be replaced anyway (Li-ion makers advise against recharging cells that fell below ~1.5–2 V [ASSUMED]). Firmware message on the detection-loop signature: "no, deep or reversed cell – check / replace". |
| Pack with its own protection, protector open | The bypass puts the BQ BAT voltage on the pack terminals through 100 k. Whether that wakes the pack's protector depends on its charger-detect pull-up [ASSUMED]. Bench test with the chosen 803040, or use a bare cell (the on-board DW01A protects it). docs/PCB_REQUIREMENTS.md req. 4 is met only if the bench test passes. |
| Reversed cell, no USB | P off, body diode blocks. Through bypass + DW01A VSS→VDD diode ≤ ≈ 37 µA [EST]; slowly discharges the reversed cell (≈ 450 days for 400 mAh). **The DW01A then sits at VDD − VSS ≈ −0.5…−0.7 V, beyond its −0.3 V abs. max**, current-limited by 100 k + 100 Ω; damage unlikely [ASSUMED], documented as an abs-max excursion. |
| Reversed cell, USB plugged in | BAT current ≤ (4.2 + 4.2 V) / 100 k ≈ 84 µA. **The firmware cannot tell a reversed cell from a missing or deeply discharged one** (no sense point on the BAT+ pad; all three show the BQ detection loop: B+ toggling, CHG high-Z). It shows a generic "no, deep or reversed cell – check" message and does **not** hold CE high (that would block the recoveries above and saves only 84 → 37 µA). |
| No cell, USB plugged in | The pads follow the BQ detection loop (0 ↔ 4.2 V at ≈ 2 Hz [DS §9.3.5.4]); with the bypass, N and P turn on in the high phase. **Commissioning rule: always connect the cell with USB unplugged** (silkscreen). Otherwise a reversed cell plugged in hot can see a µs surge of ≈ 28 A [EST], at the I_DM ratings (AO3401A 27 A, FS8205A 25 A [DS]); a single µs pulse is likely inside the SOA [ASSUMED]. |
| ESD on the battery pads | 100 k in series with the N-gate; ±12 V gate rating. |

**Steady-state cost:** gate network 2 × 1 M: 1.85 µA at 3.7 V / 2.1 µA at 4.2 V (2.1 µA used in the budgets) while a cell is connected. A higher value (2 × 4.7 M) would cut this to ≈ 0.45 µA but makes the reversed-cell OFF state depend on N-FET leakage (I_DSS ≤ 1 µA at 30 V [DS]); 2 × 1 M is kept for robust reverse blocking.
**Supply points:** the DW01A (R1 100 Ω / C1 100 nF, VM R2 1 k [DS PUOLOP p.3]) and the MAX17048 are supplied **after** the P-FET.

**Cell protection thresholds (PUOLOP DW01A [DS p.4]):** overcharge 4.25 / 4.30 / 4.35 V (release 4.05–4.15 V) — above the BQ24073 VBAT(REG) max 4.23 V; over-discharge 2.40 / 2.50 / 2.60 V (release 2.80–3.00 V); over-current 130–170 mV with FS8205A ≤ 25 mΩ (4.5 V) / ≤ 32 mΩ (2.5 V) per FET [DS FUXINSEMI] → ≈ 2.0–4.7 A [EST]; short circuit 0.82–1.75 V. ICC 3 / 6 µA.

### 1.3 Operating states
| State | Behaviour |
|---|---|
| Switch OFF, no USB | LDO off. **≈ 12.5 µA typ / ≈ 24 µA max** (section 6). |
| Switch ON, no USB | Normal operation. The firmware warns at its low limit (default 20 %), shows "battery empty – switch off / charge" at VCELL ≈ 3.4 V (from the MAX17048, ±7.5 mV at 25 °C [DS p.2]), then deep-sleeps. **The ESP cannot switch its own LDO off**, so with the switch left ON it keeps drawing ≈ 66–85 µA. The DW01A trips after ≈ 1.5–7 weeks [EST, depends on the capacity left below 3.4 V]. After that the DW01A (≤ 4 µA [DS PUOLOP I_PD]) and the gate network (≈ 2 µA) keep draining; the cell reaches ≈ 1.5 V after roughly another 4–8 weeks [EST] and is then lost (section 1.2). **User instruction: switch off and charge soon after the scale reports empty (at the latest within ~4 weeks).** |
| Switch OFF, USB plugged in | Auto-on. The ESP sets the charge current and the 80 % limit, shows the battery % for ~5 s, then deep-sleeps with RTC hold on CE/ISET_HI; to the user the scale is off. Wake sources are in section 8.2. Unplugging removes EN, so the board turns off. Every wake re-enumerates on a PC (D+ pull-up at reset [DS ESP32-S3 Table 2-1]). While a USB host is enumerated the firmware stays awake for flashing. Flipping the switch ON wakes the ESP via SW_SENSE. |
| Switch ON, USB plugged in | Wake on touch, on USB unplug (GPIO2 any-low) and on a **5-min timer**, so the 80 % rule and the timer-fault rule also run while the scale sleeps (section 8.2). |
| (wake sources, switch ON, no USB) | Wake on touch, on low-battery ALRT and on USB plug-in (GPIO2). Before battery sleep: CE and ISET_HI low. |
| No battery, USB | Supported [DS §9.3.5.4]. Total input ≤ 450–500 mA (USB500), below Espressif's "≥ 0.5 A supply" recommendation [DS MINI-1 Table 6-2] → Wi-Fi/web UI without a cell is a bench-test item; BLE/weighing peaks are far lower. No low-voltage sleep while USB is present. |
| Flashing | USB-C, esptool auto-reset via USB-Serial/JTAG while the firmware runs. Otherwise BOOT + RESET (pod open). |
| Battery hot-plug | PUOLOP DW01A: an over-discharge state is left once the cell rises above V_ODR (2.80–3.00 V) while charging [DS PUOLOP p.4 / state diagram]. Commissioning: connect the cell **without** USB, then plug in USB once. Start-up/latch behaviour [ASSUMED]; bench test. |
| Deeply discharged cell (DW01A tripped) | Charge flows through the FS8205A body diode; the BQ may skip pre-charge [ASSUMED]. Hardware default is therefore **247 mA** (jumper "1000 mAh" open; the silkscreen warns that closing it removes this safeguard). The firmware sets ISET_HI only after a **CE-high** reading of VCELL > 3.5 V, which proves the DW01A has released (with the DW01A tripped and CE high, B+ is not driven). FS8205A copper pour. |

### 1.4 BQ24073 configuration (TI SLUS810N)
| Pin | Connection |
|---|---|
| OUT | VO(REG) 4.3 / 4.4 / 4.5 V [DS p.12] |
| EN1 / EN2 | USB_ON via 100 k / VSS → USB500 (Table 7-2), IINmax 450–500 mA [DS p.12 EC] |
| ILIM | 1.5 k (mandatory; open = no charging [DS p.8]) |
| ISET | **3.6 k** + 3.6 k via AO3400A (GPIO11, 100 k gate pull-down) → **247 mA** (221–271) / **494 mA** (443–542) [K_ISET 797/890/975 AΩ, DS p.13]. Jumper "1000 mAh" across the FET, default open. V_ISET ≈ 2.22 V. Pre-charge 19–29 mA (K_PRECHG 70/88/106 AΩ). |
| CE | GPIO10 + **external 100 k pull-down** ("do not leave CE unconnected" [DS p.8]; GPIO10 is high-Z during reset/boot and with the stock firmware). Costs 33 µA from USB only while CE is held high. |
| TS | 3-pad exclusive jumper, **default closed to the 10 k** (copper bridge; an open TS floats to ≈ VIN − 200 mV [DS V_DIS(TS)] and, with TD low, reads as a cold fault → no charging); alternatively NTC pads. Window 0–50 °C with a 103AT-2 / Vishay type-2 10 k NTC [DS §8.5 footnote, §9.3.6]. |
| TD | VSS |
| TMR | 3 × 20 k + 10 k = **70 k** → t_MAXCHG 7.0 / 9.3 / 11.7 h, pre-charge 42–70 min [K_TMR 36/48/60 s/kΩ, DS p.13; range 18–72 k] |
| CHG | Side-view LED LTST-S270KRKT + 1 k from 3V3 (≈ 1.4 mA) **and GPIO14** with 100 k pull-up to 3V3. Node ≤ 3.3 V, so no back-feed. V_OL ≤ 0.4 V at 5 mA [DS]. |
| PGOOD | Gate of the auto-on P-FET |
| Capacitors | IN 1 µF 25 V; OUT **2 × 10 µF 0603** + 1 µF (OUT also feeds the LDO); BAT **2 × 10 µF 0603**. ≥ 4.7 µF are required [DS p.8]; one 10 µF/10 V X5R keeps only ≈ 4.5–5.5 µF at 4.2 V [ASSUMED DC bias]. |

### 1.5 Charge current, USB-PD
| Setting | Set current | Effective, scale asleep | Effective, scale in use | Use |
|---|---|---|---|---|
| Low (default) | 247 mA | 247 mA | 247 mA | e-cig cell (≈ 0.5–0.7 C) |
| High (firmware / jumper) | 494 mA | ≈ 443–494 mA [EST] | ≈ 330–430 mA [EST] (USB500 minus load) | 1000 mAh: ≈ 2.3–2.6 h incl. CV [EST] |

- **No USB-PD.** The BQ24073 OVP (6.4–6.8 V) rules out 9 V anyway. More voltage would only heat a linear charger, and more than ~0.5 C costs cell life.
- **No CC current detection.** It would add ≤ ≈ 50 mA while the scale sleeps and ≈ 64–164 mA in use [EST]. Not worth 3 GPIOs and the EN1/EN2 suspend pitfall.
- **Thermal [EST]:** 0.6 W typ / 1.2 W worst at 0.49 A. A 2-layer 1.0 mm board gives ≈ 60–80 K/W, so thermal regulation may stretch the charge. Charger ≥ 10 mm from the cell, copper pour, NTC recommended for 494 mA.

### 1.6 LDO dropout and stability (QA checklist)
**Dropout**
- Series resistances:
  - TLV757P: V_DO ≤ 425 mV at 1 A, 85 °C [DS p.6] → 0.425 Ω.
  - Path: AO3401A ≤ 85 mΩ + FS8205A 2 × ≤ 32 mΩ + BQ BAT→OUT ≤ 100 mV at 1 A [DS SLUS810N p.12] = 0.249 Ω.
  - Cell internal resistance: ≈ 0.2–0.4 Ω [ASSUMED].
- Peak current: Wi-Fi TX 355 mA [DS MINI-1 Table 6-4] (BLE at 0 dBm is 189 mA, Table 6-5).
- **Regulated 3.3 V needs an open-circuit cell voltage ≥ 3.54 V + 0.07–0.14 V cell IR [EST].**
- **ESP minimum 3.0 V needs ≥ 3.24 V + 0.07–0.14 V = 3.31–3.38 V** at the Wi-Fi peak. The 3.4 V cut-off leaves 20–90 mV (gauge error ±20 mV over temperature [DS p.2]), minus ≈ 7–14 mV for the other 3V3 loads (OLED, HX711, touch ≈ 10–20 mA [ASSUMED]); in the worst corner (0.4 Ω cell, Wi-Fi TX peak) the margin reaches ≈ 0 mV. BLE-only peaks (189 mA) roughly halve the IR terms; Wi-Fi is only used for the web UI.
- The firmware cut-off is therefore **VCELL 3.4 V**, read from the MAX17048 (±7.5 mV at 25 °C [DS]), not from the ESP ADC: ±50 mV [DS ESP32-S3 Table 5-6] × divider factor 2 = ±100 mV, plus ≈ ±40 mV from 1 % resistors ≈ ±140 mV. Little capacity remains below 3.4 V (typical LiPo curve [ASSUMED]).

**Stability**
- TLV757P: C_OUT 1–200 µF nominal, > 0.47 µF effective [DS §5.3].
- Output: 2 × 10 µF 0603 + 100 nF at the module (Espressif: 22 µF + 0.1 µF, MINI-1 Fig. 9-1) → ≈ 10 µF effective [EST].
- Input: BQ OUT 10 µF.

### 1.7 GPIO allocation (MINI-1-N8)
| Function | GPIO | Notes |
|---|---|---|
| Touch power / tare | 3 / 4 | Unchanged; digital inputs. GPIO3 is the JTAG-select strap, ignored with default eFuses [DS Table 3-5]. |
| HX711 DT / SCK | 5 / 6 | Unchanged. SCK: 100 k pull-up and RTC hold high in sleep. |
| VBAT ADC | 7 | Unchanged; ADC1_CH6, factor 2.0 |
| I²C SDA / SCL | 8 / 9 | Unchanged. **2.2 k pull-ups** (bus ≈ 80–100 pF incl. MAX17048 C_IN 60 pF [DS] → t_R ≈ 150–190 ns < 300 ns at 400 kHz [EST]; sink 1.5 mA; with the OLED module's own pull-ups in parallel ≈ 1.5 k / 2.2 mA [ASSUMED], still within 3 mA Fast-mode and the MAX17048 V_OL rating) |
| D− / D+ | 19 / 20 | |
| BOOT | 0 | |
| ALRT | 1 | 100 k pull-up |
| USB_PRESENT | 2 | |
| CE / ISET_HI | 10 / 11 | RTC hold |
| RATE | 12 | 100 k pull-up = 80 Hz; never held low |
| SW_SENSE | 13 | |
| CHG | 14 | |
| VBAT_EN | 15 | |
| Spare | 16 / 17 / 21 | GPIO18 not brought out (high power-up glitch) |
| UART | 43 / 44 | Not RTC |
| GPIO45 / 46 | – | Unconnected: internal pull-downs → VDD_SPI 3.3 V; GPIO0 high → SPI boot |

- GPIO0–21 are RTC GPIOs.
- Power-up glitches [DS Table 2-2]:
  - GPIO1–14, 17: low.
  - GPIO15/16: listed as XTAL_32K_P/N.
  - GPIO18: low and high.
  - GPIO19: low and high; GPIO20: high and a pull-down glitch.
- All are harmless here: CE low = charging; ISET_HI/VBAT_EN low = off; RATE at 10 Hz for 60 µs. The 60 µs contention with TTP223/HX711 outputs also exists on today's board.
- EN: 10 k / 1 µF RC; RESET across the capacitor.

## 2. Bill of materials (live; all in stock)
| Function | Part | LCSC | USD 1+ | Stock ≈ | Lib |
|---|---|---|---|---|---|
| MCU + radio | ESP32-S3-MINI-1-N8 | C2913206 | 4.72 | 14 k | Ext, **Standard only + X-ray** |
| Charger | BQ24073RGTR | C15220 | 2.22 | 7.6 k | Ext |
| Fuel gauge | MAX17048G+T10 | C2682616 | 1.95 | 29 k | Ext |
| LDO | TLV75733PDBVR | C485517 | 0.20 | 29 k | Ext |
| EN OR | BAV70 (JSCJ) | C68978 | 0.02 | 487 k | Basic |
| Protection IC | DW01A (PUOLOP) | C351410 | 0.04 | 78 k | Ext |
| Protection FETs | FS8205A (FUXINSEMI) | C908265 | 0.07 | 24 k | Ext |
| P-FET × 3 (reverse polarity, VBAT divider, auto-on) | AO3401A | C15127 | 0.08 | 748 k | Basic |
| N-FET × 4 (ISET_HI, VBAT divider, SW_SENSE, reverse-polarity gate) | AO3400A | C20917 | 0.08 | 1.1 M | Basic |
| Load-cell ADC | HX711 | C6705483 | 0.51 | 197 k | Ext |
| AVDD transistor | S8550 | C105432 | 0.02 | 414 k | Basic |
| USB ESD | USBLC6-2SC6 (TECH PUBLIC) | C2827654 | 0.05 | 166 k | Ext |
| VBUS TVS | SMF12A | C178259 | 0.02 | 42 k | Ext |
| USB-C | TYPE-C 16PIN 2MD(073) | C2765186 | 0.07 | 1.1 M | Ext |
| Buttons × 2 | TS-1187A-B-A-B | C318884 | 0.02 | 558 k | Basic |
| Charge LED | LTST-S270KRKT (side view) | C125114 | 0.03 | 28 k | Ext |

**Passives (0402 unless noted)**

| Value | LCSC | Lib |
|---|---|---|
| 5.1 k | C25905 | Basic |
| 10 k | C25744 | Basic |
| 100 k | C25741 | Basic |
| 1 M | C26083 | Basic |
| 3.6 k | C25891 | Ext |
| 1.5 k | C25867 | Basic |
| 20 k | C25765 | Basic |
| 15 k | C25756 | Basic |
| 2.2 k | C25879 | Basic |
| 100 Ω | C25076 | Basic |
| 1 k | C11702 | Basic |
| 10 nF | C15195 | Basic |
| 100 nF | C1525 | Basic |
| 1 µF 25 V | C52923 | Basic |
| 10 µF 0603 | C19702 | Basic |

**Unique parts: 31** (16 parts + 15 passive values). Standard PCBA charges 1.53 USD feeder loading for **every** unique part, Basic included. JLC fee page: "For Standard PCBA orders, all basic and extended components require feeder loading". docs/PCB_REQUIREMENTS.md's "no fee for Basic" applies to Economic PCBA.

**Circuit details fixed in the concept**
- **HX711:**
  - AVDD divider 20 k AVDD→VFB, 15 k VFB→AGND → **2.92 V** (swapped: 2.19 V < 2.6 V min).
  - S8550: E → 3V3, B → BASE, C → AVDD; the CJ pinout is checked in stage 2.
  - Capacitors: VBG 0.1 µF; AVDD 10 µF + 100 nF; DVDD 100 nF; VSUP 100 nF. XI → GND.
  - Bridge common mode is 1.46 V in a 1.20–1.62 V window: only 0.16 V margin.
  - Reference: Avia datasheet Fig. 1.
- **MAX17048:**
  - VDD = internal B+, GND = system GND; CELL → VDD; CTG and QSTRT → GND; 0.1 µF.
  - Settings are re-applied after every reset (STATUS.RI): VRESET 2.5 V ("captive battery" [DS p.13]), Dis = 1, ATHD.
- **VBAT divider:**
  - AO3401A: source = B+, gate 100 k to B+. AO3400A: drain = P-gate, gate = GPIO15 with 100 k pull-down.
  - 100 k / 100 k with 100 nF at GPIO7: τ = 5 ms; read ≥ 50 ms after enabling. 0 µA in sleep.
  - Jumper "VBAT_EN = 3V3" through 10 k, for the stock firmware only. In sleep it costs ≈ 81–93 µA (3V3 → 10 k + 100 k ≈ 30 µA, P-gate 100 k ≈ 34–42 µA, divider ≈ 17–21 µA).
- **Capacitor ratings:** VBUS/IN uses 25 V parts only; 10 V parts only on nodes ≤ 4.5 V.
- **USB:** D+/D− direct, a short pair over solid GND.
- **Layout rules for stage 3:**
  - Keep-out Ø 4.4 mm (parts ≤ 2.2 mm tall) under each clamp screw head at (74.325 | 30.2) and (74.325 | 49.8).
  - PCB screw holes Ø 2.2, head keep-out Ø 4.4.
  - Pads ≥ 0.3 mm from routed edges, ≥ 0.5 mm near break-off tabs.
- **Free extras:**
  1. MINI-1/1U land pattern (confirm in stage 3; the 1U needs a U.FL antenna, not in the BOM).
  2. 3V3 measurement jumper (default closed, copper bridge).
  3. NTC pads.
  4. UART pads.
  5. 3 spare GPIOs.
  6. Test pads VBUS/VBAT/VSYS/3V3/GND.
  7. Load-cell pad colours (E+ red, E− black, A− white, A+ blue).

## 3. Alternatives (summary)
| Topic | Chosen | Rejected |
|---|---|---|
| Charger | BQ24073 | BQ24074 (fallback), BQ24075, MCP73871, BQ25180, TP4056 |
| 3.3 V supply | LDO | Buck-boost TPS63802: 89–92 % efficiency [DS] vs LDO ≈ 3.3/V_cell (≈ 87 % average); with the 3.4 V cut-off the extra usable capacity is only the region below 3.4 V (< 5 % [ASSUMED]). Gain ≈ 5–10 % runtime [EST] vs extra IC + 0.47 µH inductor, switching noise next to the HX711 and ≈ 4 USD extra (feeder fees). |
| Switch | SS12D00G2 → EN | MSK12C02 at the edge, SYSOFF, ship mode |
| Auto-on | PGOOD → P-FET → OR | VBUS dividers (rev. C1–C4) |
| > 0.5 A charging | – | USB-PD, CC detection |
| Reverse polarity | Gate-driven P-FET + 100 k bypass | Firmware-only rule (C5); PTC + crowbar diode (a tripped PTC keeps the reversed cell shorted at ≈ 0.6 W); fuse + crowbar (−0.8 V on BAT for ms exceeds BQ/gauge abs min −0.3 V) |

## 4. BLE (online references; no measurement of our own)
- **Link:** the scale talks to the GaggiMate display, which sits outside the Silvia.
- **Field reports:** no public scale-range complaints. Known dropouts are firmware bugs (#1086, #963, #1085).
- **Link budget [EST]:** ≈ 20–50 dB margin.
- **Risks:**
  - Steel drip tray ≈ 5.6–6.4 mm below the antenna [EST from CAD: floor + feet]. Espressif asks for ≥ 15 mm clearance (HW design guidelines, PCB layout).
  - TTP223 boards beside the antenna's x-range (2.2 mm overlap, 0.65 mm behind, 3.7 mm above).
  - PCB screw at (90.2 | 17.5) ≈ 10 mm away; dome screws ≈ 11 mm; USB shell ≈ 14.5 mm.
- **Measures:**
  - The antenna overhangs the PCB edge.
  - MINI-1U fallback.
  - Firmware TX 0 dBm today; +9…+15 dBm is possible.
  - **Board #1 test:** RSSI on the drip tray with a cup; false touch triggers at higher TX power.

## 5. Mechanics
| Item | Concept |
|---|---|
| PCB | 36.4 × 37.65 mm plus USB/LED tab (y 20.5–36.0, to x 95.0), 1.0 mm, z 3.2–4.2. 0.625 mm to the ring; 0.7 mm to the struts (cut at x 55.4); 0.325 mm to the lid wall at the tab (≈ 0.13 mm with ±0.2 mm routing tolerance [EST]). |
| Fixing | **3 × M2 × 3 DIN 912** (to buy; M2 × 4 would leave 0.2 mm of floor) at **(58.3 \| 31.0), (90.2 \| 44.3), (90.2 \| 17.5)**. Heads inside the board outline, ≥ 0.9 mm from the OLED pads. Ø 4.5 posts with a Ø 1.7 pilot ending at z 0.9 (0.9 mm floor below; wall 1.4 mm), each bridged to the labyrinth ring. Thread engagement 2.0 mm in PETG is enough for the USB plug forces, but marginal [EST]. |
| Ring | **Restore the right ring at y 6.93–19.9** (removed today by the XIAO cut) so post 3 can be tied to it. **Under the tab (y 19.9–36.6) lower the ring to z ≤ 2.2** (tongue height): the USB-C front shell legs end flush with the PCB underside at z 3.2 at x ≈ 92.8–94.6 [DS C2765186 drawing; round 8]. Cut it at the bay rear (x ≈ 58.6–88.3) and at the switch. Lower the front ring locally to z ≤ 3.9 under the module. |
| JLC panel | 70 × 70 break-off frame, rails ≥ 5 mm, **3 fiducials Ø 1 mm** with 2 mm mask opening ≥ 3.35 mm from the frame edge, tooling holes **left to JLC** (their tooling-hole article specifies Ø 1.152 mm NPTH and ignores other holes; the process-edge page shows Ø 2 mm) [JLC help pages]. Frame cut-outs ≥ 5.5 mm under the antenna overhang and ≥ 2 mm at the USB shell overhang (1.33 mm). Tabs only on the rear edge at **x 65–78.5** (pads there end at y ≤ 46.0, ≥ 0.5 mm from tabs) and on the front edge outside x 66.6–82. All pad zones ≥ 0.3 mm from routed edges (load-cell pads start at x ≥ 56.4). |
| Heights | Touch pockets z ≥ 9.1; clamp ≥ 8.7; clamp screw heads ≥ 6.7. Module 6.6; USB 7.36 [DS LCSC drawing, not rendered]; buttons 5.7 [ASSUMED: 1.5 mm button]; screw heads 6.2. |
| USB-C | y 26, faces +x, front 1.0 mm behind the outer face. Lid U-slot down to z 1.6; base tongue z 1.6–2.18, **0.15–0.2 mm narrower per side than the slot**, corners chamfered 45° **tangent to the slot's R1.6 arc minus 0.05 mm and cut off flat where the chamfer is 0.42 mm wide** (top z ≈ 2.55 at 0.15 mm narrowing, ≈ 2.50 at 0.2 mm) — a full chamfer or fillet runs out below 0.42 mm (round 10, per-layer check). Cap grip re-tuned to the 3.16 mm shell; new fingernail notch on the cap's −y side, **depth ≤ 1.5 mm**, backed by a rib on the inside of the lid wall at **x 94.3–95.325 (fused to the wall), y 14.5–19.5**, z ≥ 4.9 (free space verified in the C9 model; below z 4.9 the ring prevents it; back wall there 0.75–1.12 mm). |
| Charge LED | Side-view LED, land 3.10 × 1.10 mm [DS], **centre y 33.9** (land y 32.35–35.45, ≥ 0.5 mm to the tab edge y 36.0), pads ≥ 0.3 mm from x 95.0. Light hole Ø 1.2 at y 33.9, z ≈ 4.6, as a **teardrop pointing −z (assembled)** so it prints without overhang in the inverted lid; sealed with clear material. |
| OLED pads | y 32.5–41.5, **x 89.3–92.2** (≥ 0.3 mm from the routed edge), ≥ 0.9 mm from the rear screw head. BAT pads x 79.0–**87.5**, y 42.0–**46.0** (≥ 0.5 mm from the head keep-out and the rear edge). Test pads and jumpers (TS, 3V3, "1000 mAh", VBAT_EN, AUTO-ON) are placed in stage 3 (space on the 36.4 × 37.65 mm board is ample [EST]). |
| Battery bay | 32.3 × 45.1 mm, free height **8.7 mm** (lid ribs at z ≥ 10.3, foam pad). |
| E-cig cell | 17 × 45 × 7 incl. tabs at **y 52.95–97.95**: 0.45 mm to the clamp boss lobe, 0.30 mm to the rear wall. |
| 803040 | Body 30 × 40 × 8 at x 58.0–88.0, y 53.0–93.0 (0.5 mm to the lobe, 0.63 mm to the rear collars). PCM at the front ≤ 4.8 mm tall at x ≥ 59.23; a PCM taller than 1.3 mm must stay at y ≥ 46.8; a PCM ≤ 1.3 mm reaching under the PCB must stay at x ≤ 87.6 (post 2). Otherwise cell + PCM ≤ 40.5 mm. **User decision:** check the PCM when buying, or use an **803035** (~800 mAh). A bare cell without PCM also avoids the open question in section 1.2. |
| Switch | SS12D00G2 at x 90.6–94.2, y 65–73.5; floor slot moves with it; pocket right wall 0.78 mm. |
| Enclosure changes (stage 5) | All the cuts and restorations above. Remove the XIAO stops, hold-down rib, opening at y 17 + notch, HX711/XIAO holders, old battery stops and old switch pocket. New: U-slot, tongue, light hole, PCB posts, lid ribs. Printability per CLAUDE.md was checked for rev. C7 by the round-8 reviewer C (posts 1.4 mm wall / 0.9 mm floor, bridges, ring, tongue, slot and teardrop build from the floor or print as open notches); the C8 changes (lower ring, narrower tongue, notch depth) are re-checked in round 9. |

## 6. Current budget [EST, datasheet typ / max]
| State | Contributors (typ / max) | Total | 400 / 1000 mAh |
|---|---|---|---|
| OFF, no USB | BQ 4.3/6.5 + DW01A 3/6 + LDO 0.1/1 + MAX17048 3/5 (Dis = 1) + reverse-polarity gate 2.1 + off FETs leakage 0/3 (2 × AO3401A, 1 × AO3400A; ≤ 1 µA each at 25 °C, specified at 30 V [DS]) | **≈ 12.5 / 24 µA** (23.6) | ≈ 3.6 / 9 years typ (≈ 2 / 5 max); self-discharge dominates |
| Switch ON, deep sleep | ESP 8 (typ only, MINI-1 Table 6-7) + LDO 25/31 + BQ 4.3/6.5 + DW01A 3/6 + MAX 3/5 + touch ~5 [ASSUMED] + OLED off ~5 [ASSUMED] + HX711 PD 0.5/1 + EN pull-down 3.5/4.5 + SW_SENSE 6.6/7.1 + reverse-polarity gate 2.1 + off FET leakage 0/3 + MAX17048 bus pull-downs 0.4/0.8. VBAT divider, CE/ISET/RATE/ALRT: 0 (firmware rules, section 8). | **≈ 66 / 85 µA** | ≈ 8.3 months / 1.7 years |
| Active, BLE, display | | ≈ 70–120 mA [ASSUMED] | 3.3–5.7 h / 8.3–14.3 h |
| OFF + USB (charge sleep) | BQ I_CC 1.1–1.5 mA + TS bias 75 µA while charging [DS p.13] + USB_ON 10 k 0.44 mA + PGOOD pull-up 44 µA + EN1 11 µA + EN 1 M 3.7 µA + USB_PRESENT 1.5 µA + ESP/LDO ≈ 35 µA + while active: CHG pull-up 33 µA, ISET_HI 33 µA, CE 12 µA + 33 µA (ext. pull-down) + TVS ≤ 2.5 µA + LED ≈ 1.4 mA while charging | **≈ 1.8–2.3 mA + LED, from USB** | – |

These figures need the new firmware; the stock firmware draws more (section 8.7).

## 7. Cost: 5 PCBs to Germany, incl. 19 % VAT (cost_estimate.txt)
| Assembled | Total (low – high) | Per assembled board |
|---|---|---|
| 3 | **≈ 214 – 224 EUR** | ≈ 71–75 EUR |
| **5 (recommended)** | **≈ 233 – 252 EUR** | ≈ 47–50 EUR |

**Included in the estimate**
- DHL Express DDP (Global Standard Direct is limited to 150 USD; both orders are above that).
- 2 fixtures.
- X-ray at 1.64 USD per component up to 10, 0.82 USD from 11. Whether the lower rate applies to all units or only to units 11+ is not stated: "low" assumes all units, "high" assumes 11+ only [ASSUMED].
- EU handling 2 EUR and 3 EUR duty while the goods are ≤ 150 EUR.
- DHL disbursement 2 % of duties and VAT, minimum 15 EUR (the minimum applies here).
- PCBA duty above 150 EUR: 0 % [ASSUMED].
- "High" also covers a possible THT fee for the USB legs and an allowance for the frame.
- If PCB and PCBA are declared as two lines: + 2–5 EUR.
- EU handling fee, duty rule and DHL disbursement: from the JLC EU customs FAQ (Nov 2026) [LIVE]. Under DDP the 15 EUR disbursement may already be absorbed by the shipping price; then the estimate is ≈ 15 EUR (+ VAT on it) too high, i.e. conservative [ASSUMED].
- JLC also lists a "handling fee" (≥ 14.93 USD) when Economic and Standard totals differ by less than that; it should not apply because the module forces Standard PCBA [ASSUMED] — check in the stage-4 quote.
- The 3-board "low" case is only ≈ 4–5 USD above the 150 USD Global Standard Direct limit; the real quote may allow that cheaper route.

The binding number is the stage-4 quote.

## 8. Firmware requirements arising from the hardware (for firmware/README.md)
1. **Sleep preparation**
   - RTC hold: HX711 SCK high; CE/ISET_HI while charging.
   - On battery: CE and ISET_HI low, RATE not low, VBAT_EN low.
   - MAX17048: Dis = 1, EnSleep = 0, VRESET 2.5 V, re-applied after STATUS.RI. Before sleep: ALSC off, ATHD set, STATUS and CONFIG.ALRT cleared. If GPIO1 is still low (stuck ALRT), leave it out of the wake mask.
2. **Wake sources per state.** On the S3, ext1 accepts only one level for the whole mask [IDF sleep-modes, S3]; use `ESP_EXT1_WAKEUP_ANY_LOW` / `ANY_HIGH` (defined in the S3 `esp_sleep.h` of Arduino-ESP32 2.0.17 / IDF 4.4.7; `ALL_LOW` is a deprecated alias that would break "build without warnings"). ext0, ext1 and the timer can be combined. **Charge sleep without ext0:** force `ESP_PD_DOMAIN_RTC_PERIPH` ON, otherwise the GPIO13 internal pull-up is disabled. **Before every sleep:** read all mask pins, wait for touch release, leave stuck pins out of the mask (prevents wake loops).

   | State | Wake sources |
   |---|---|
   | Charge sleep (switch OFF, USB) | ext1 any-low {GPIO1 ALRT, GPIO13 SW_SENSE} + 5-min timer (+ optional ext0 GPIO3 touch, to show the battery %) |
   | Switch ON, no USB | ext0 GPIO1 low (ALRT, low battery) + ext1 ANY_HIGH {GPIO2 USB, GPIO3 touch} |
   | Switch ON, USB | ext0 GPIO3 high (touch) + ext1 any-low {GPIO1 ALRT, GPIO2 USB_PRESENT} (unplug wakes at once) + 5-min timer |

   Read SW_SENSE and USB_PRESENT on every wake.
3. **Charge control**
   - **Every CE toggle restarts the BQ safety timers** [DS §9.3.5.6: "Reset the timers by toggling the CE pin"]. Therefore: **no routine CE pauses.**
   - **80 % stop:** decided primarily on **SOC**. A VCELL criterion while charging must subtract FET path **and cell IR** (≈ 87–136 mV at 247 mA, 173–272 mV at 494 mA [EST]). **At most one** short CE pause close to the threshold for a clean reading (fresh samples, see below). Then CE high until SOC falls below the restart level (e.g. 75 %).
   - **Firmware charge-time cap:** counts CE-low time **cumulatively per USB session** (from plug-in to unplug), **not reset by the firmware's own CE toggles** (ISET_HI check, 80 % pause); stopped when the limit is reached **or when the BQ terminates** (CHG high-Z = done, e.g. with a 100 % limit). Kept in `RTC_NOINIT_ATTR` memory with a magic value/CRC (survives panic/watchdog resets). Above 7 h (= t_MAXCHG min) without reaching the limit → CE high and "charge fault". The BQ timer slows under DPPM/thermal regulation [DS], the firmware cap does not, so it is set at the BQ minimum.
   - **High current:** ISET_HI only after a **fresh** CE-high reading > 3.5 V: set MAX17048 HIBRT = 0 (active mode, 250 ms sampling; in hibernate VCELL can be 45 s old [DS]), CE high, wait ≥ 2 s (B+ decays slowly), require **two** fresh samples > 3.5 V with STATUS.RI clear — or read B+ via VBAT_EN + ADC under the divider load. **Restore HIBRT to its default 0x8030 right after the check**, and re-apply it at every boot and before every sleep (the gauge's registers survive on B+; left at 0 it would draw 23–40 µA instead of 3–5 µA while OFF). One deliberate CE toggle; restarts the BQ timer, covered by the firmware cap. The same fresh-sample rule applies to the 80 % pause.
   - **Timer fault:** on CHG blinking: a **pre-charge** timeout indicates a bad cell → report "charge fault – check / replace cell", **no retry**; a fast-charge timeout → toggle CE **once**.
   - **Missing, deep or reversed cell:** decided **with CE low only**: steady B+ with CHG low = charging (normal or tripped cell); steady B+ with CHG high-Z = done/refresh; B+ toggling with CHG high-Z over several t_DET (250 ms [DS p.13]) = "no, deep or reversed cell – check / replace" (cannot be told apart, section 1.2). Toggling is observed with VBAT_EN + fast ADC sampling (τ 5 ms) over ≥ 1–2 s — the MAX17048 cannot see it (its VDD is B+). **No CE-high reaction.**
   - **Low battery:** no low-voltage sleep while USB is present. Show "battery empty – switch off / charge" at VCELL 3.4 V.
4. **USB:** stay awake only while a host has **opened** the port (`HWCDC::isConnected()`), not merely enumerated (`isPlugged()` is SOF-based and would keep the board awake forever on a PC). `isConnected()` does not drop when the host closes the port (HWCDC.cpp:125/163), so the firmware writes a heartbeat every few seconds (the TX timeout then clears the flag) and falls asleep after ≈ 60 s without host activity. To flash with the case closed: flip the switch ON (SW_SENSE wake), then flash. GPIO13 pull-up: `pinMode(13, INPUT_PULLUP)` while awake, `rtc_gpio_pullup_en()` only before sleep (S3 has independent RTC/IO-MUX pulls).
5. **Display, HX711, BLE:** send display-off in sleep. HX711: discard the output settling time (50 ms at 80 Hz / 400 ms at 10 Hz [DS HX711 Table 2]) after **every power-down exit** (each wake; SCK held high in sleep) and after power-up, reset, channel or gain change; treat a rate change the same way [ASSUMED]. This affects the < 0.5 s start/tare target (firmware/README.md). BLE TX power configurable.
6. **Build:** new PlatformIO env (8 MB, no `BOARD_HAS_PSRAM`, new pins). Stock-firmware boot on the N8 [ASSUMED from code]; RAM headroom tested on board #1.
7. **Stock firmware on the new board:**
   - With the switch OFF and USB present it runs fully (auto-sleep off by default) and charges to 100 % at 247 mA.
   - Battery value only with the VBAT_EN jumper (+81–93 µA); its ADC reading (raw × 3.3/4095 × 2) is inaccurate. Without the jumper the OLED shows a flashing "0%" (Display.cpp:673–690); "Empty" appears only in the web status (WebServer.cpp:179).
   - Low-voltage behaviour: only a **boot-time** check (VBAT 0.1–3.2 V → message + deep sleep, main.cpp:194–212), nothing at runtime. BLE and Wi-Fi (effectively 10 dBm in STA after `esp_wifi_set_max_tx_power(40)`, 15 dBm in AP; WiFiManager.cpp:658–724) start before that check (main.cpp:76, 145), so a brownout loop is likely with or without the jumper [ASSUMED] until the DW01A trips.
   - Before sleep it only clears the OLED.
   - The section 6 figures do not apply to it.
8. **Filtering:** 80 Hz default (90 vs 50 nV rms per sample).
9. **MAX17048 with the bus held low** (switch OFF): the datasheet contradicts itself (Note 6 vs. Sleep section). Tracking is [ASSUMED]; bench test.

## 9. Risks (open after stage 1)
| # | Risk | Plan |
|---|---|---|
| R1 | BLE above the steel drip tray; metal near the antenna | Section 4; RSSI test on board #1 |
| R2 | Charger heat at 494 mA | Copper pour, distance, NTC; stage 3 |
| R3 | USB-C footprint (overhang, legs on 1.0 mm, THT fee) | Stages 3/4 |
| R4 | MAX17048 SOC accuracy; bus-low behaviour | Comfort feature; bench test |
| R5 | HX711 SNR at AVDD 2.92 V | Measure on board #1 (≈ 9 % loss vs today [ASSUMED]) |
| R6 | DW01A start-up/latch; re-arming of a **protected pack** through the 100 k bypass (cells below ≈ 1.5 V are not recoverable, see R10) | Bench test (section 1.2); user decision |
| R7 | Stock levels: BQ24073 7.6 k, N8 14 k | Re-check in stage 4 |
| R8 | Pinouts: CJ S8550, JSCJ BAV70 | Stage 2 |
| R9 | Weak USB source near full charge: PGOOD may drop (VIN-DPM min 4.35 vs VBAT(REG) + VIN(DT) max 4.36 V) | The 80 % stop avoids it; bench test |
| R10 | Cell left drained with the switch ON (section 1.3): lost if it falls below ≈ 1.5 V (≈ 4–8 weeks after the DW01A trip [EST]) | User instruction (charge soon after "empty"), firmware message |
| R11 | Reversed cell: DW01A at VDD − VSS ≈ −0.5…−0.7 V (abs max −0.3 V), ≤ 37 µA; possibly a small negative excursion on BQ BAT / MAX17048 VDD; hot-plug of a reversed cell with USB ≈ 28 A µs surge at the FET I_DM | Commissioning rule (cell without USB), silkscreen polarity, bench test with a current-limited source |

## 10. Review log
| Round | Rev. | Reviewers | Critical / major | Status |
|---|---|---|---|---|
| 1 | A→B | 1 | 1 / 5 | Fixed |
| – | B→C | – | – | User decisions incorporated (no review) |
| 2 | C→C1 | 1 | 1 / 2 | Fixed |
| – | C1→C2 | – | – | Firmware charge-current feature added (no review) |
| 3 | C2→C3 | 3 | 1 / 8 | Fixed |
| 4 | C3→C4 | 1 | 0 / 1 | Fixed |
| 5 | C4→C5 | 4 | 0 / 15 (1 refuted) | Fixed |
| 6 | C5→C6 | 4 | 0 / 9 | Fixed |
| 7 | C6→C7 | 4 | 0 / 11 (1 already fixed when reported) | Fixed in rev. C7 (below) |
| 8 | C7→C8 | 4 | **0 / 3** — none affects the PCB circuit: CE toggling resets the BQ timers (firmware rule), reversed-cell detection impossible (firmware rule), USB legs vs lowered ring (enclosure) | Fixed in rev. C8; ≈ 30 minor items fixed (CE ext. pull-down, ANY_LOW naming, RTC_PERIPH, pre-sleep pin check, HX711 settling after power-down, JLC frame spec, ring steps, tongue clearance, notch depth, pad zones, VBAT_EN jumper current, protection thresholds in text, buck-boost rationale, datasheets archived, …) |
| 10 | C9→C10 | 4 | **0 / 4** — power reviewer 0 / 0. Major: HIBRT not restored (firmware rule), tongue chamfer still < 0.42 mm (print detail), header wording about circuit changes, inconsistent open-decision lists. None requires a PCB circuit change. | Fixed in rev. C10; minor: OUT 2 × 10 µF, charge-time cap per session, no retry after pre-charge fault, isConnected heartbeat, pull-up API, Wi-Fi TX wording, I²C with OLED pull-ups, citations, EN via BAV70, charge-sleep budget (+TS bias), cut-off margin incl. other loads, no-battery Wi-Fi note, notch rib fused, BAT pads y ≤ 46.0, archive cleaned |
| 9 | C8→C9 | 4 | **0 / 2** — none affects the PCB circuit: ISET_HI check could pass with a stale gauge reading (firmware rule), deep-cell recovery claim wrong below ≈ 1.5 V (claim corrected). Mechanics/cost and consistency reviewers: **0 / 0**. | Fixed in rev. C9; ≈ 30 minor items fixed (I²C 2.2 k, TS/3V3 jumper defaults, charge-time cap definition, cell-IR offset, isConnected, rtc_gpio_pullup_en, stock-firmware wording, tab zones, tongue chamfer, notch rib, tooling holes, cost notes, budget figures, GPIO19 glitch, archive cleaned, R11 added) |

**Major findings of round 7 (rev. C6) and how they were fixed:**
1. Stock file stale for 3.6 k → regenerated before the reviewers finished.
2. Collision script modelled C5 → replaced by the reviewer's C6 model.
3. Rear screw head over the board edge / next to the OLED pads → screws moved, OLED pads moved.
4. Right ring missing at y 6.93–27.07 → restored at y 6.93–19.9, lowered under the tab; post bridged.
5. LED land 3.10 mm ran off the tab → LED centre at y 33.9.
6. Screw web 0.4 mm → fixed by the moved screws.
7. No timer wake in "switch ON + USB" → added.
8. Cell drained with the switch ON → documented, firmware message, user instruction (no hardware self-off possible without a latch circuit).
9. Protected pack not recoverable → 100 k bypass, bench test.
10. Deep cell lockout → 100 k bypass (corrected in round 9: only above ≈ 1.5 V).
11. Duplicate of #2.

≈ 35 minor items were fixed as well, among them:
- N-gate ESD resistor; cut-off threshold; cell internal resistance; BAT 2 × 10 µF.
- ADC accuracy (gauge used for thresholds); VCELL offset; VRESET 2.5 V re-apply; stuck ALRT; IDF 4.4 naming.
- Teardrop orientation; clamp-screw keep-out; X-ray tier ambiguity; USB-C price in the cost model; disbursement basis.
- Wording and tags.

## 11. Before approval
1. Review status: rounds 8, 9 and 10 found **no critical finding and no major finding that requires a change of the PCB circuit**; in round 10 the power reviewer found nothing major at all. The remaining major findings were firmware rules, print details and report wording, fixed in rev. C10. A further full round is possible on request; so far each new round has surfaced new firmware/documentation/print details.
2. User decisions (identical to section 0):
   - the 803040 cell specification (section 5)
   - the quantity (3 or 5 assembled)
   - R6: re-arming of a protected pack through the 100 k bypass is only proven by a bench test on board #1 (docs/PCB_REQUIREMENTS.md req. 4 depends on it; a bare cell avoids the question)
   - R10: a cell left drained with the switch ON is lost below ≈ 1.5 V (user instruction: charge within ~4 weeks after "empty")
   - R11: reversed cell → DW01A abs-max excursion (current-limited), commissioning rule "connect the cell without USB"
   - OFF current 12.5 µA typ / 24 µA max instead of "≈ 0" (docs/PCB_REQUIREMENTS.md §9; self-discharge dominates)
   - purchase of 3 × M2 × 3 DIN 912 screws (not on hand)
   - approval
3. After approval: update docs/PCB_REQUIREMENTS.md to the decisions taken. docs/PCB_REQUIREMENTS.md is outdated today.

## Sources
- TI SLUS810N (BQ2407x), SBVS322C (TLV757P), SLVSEU9D (TPS63802)
- Maxim/ADI MAX17048 19-6171 Rev 7
- PUOLOP DW01A (LCSC C351410), FUXINSEMI FS8205A (LCSC C908265)
- AOS AO3400A / AO3401A
- JSCJ BAV70 (LCSC C68978)
- Jingdao SMF12A (C178259)
- ST DS4260 USBLC6-2 + TECH PUBLIC C2827654
- Lite-On LTST-S270KRKT
- Avia HX711
- Espressif ESP32-S3 datasheet v2.2, MINI-1 datasheet v1.7, HW design guidelines, ESP-IDF sleep-modes (S3)
- USB Type-C R2.0
- jlcpcb.com price / capabilities / VAT / customs pages
- GaggiMate issues
- WeighMyBru² source (master 2026-06-08)
