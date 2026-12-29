# GRIND ZERO PCB – stage 2 report: schematic

**Status:** rev. S2-1, 2026-12-02 – **APPROVED by the user on 2026-12-02.**
**Basis:** concept `pcb/concept_a/REPORT.md` rev. C10, approved by the user on 2026-12-02.
**Signature:** DrLocke

## 1. Deliverables

| File | Content |
|---|---|
| `pcb/design/circuit.py` | Single source of truth: every part, value, LCSC number, footprint, pin → net, and the design note of each part |
| `pcb/design/gen_schematic.py` | Generates the KiCad project from `circuit.py` (deterministic; do not edit the `.kicad_sch` files by hand) |
| `pcb/design/gen_footprints.py` | Wire-pad footprints (preliminary, final in stage 3) |
| `pcb/design/check_netlist.py` | Netlist check: KiCad netlist vs. `circuit.py` vs. a separate datasheet expectation table, plus recomputed design values |
| `pcb/design/build_stage2.sh` | One command: self-check → footprints → schematic → ERC → netlist → check → PDF; stops on any ERC violation or check failure |
| `pcb/kicad/` | KiCad project `grindzero.kicad_pro`, root sheet + 5 sub-sheets, netlist `grindzero.net.xml`, PDF `grindzero_schematic.pdf` |
| `pcb/lib/grindzero_sch.kicad_sym` | Generated schematic symbols (pins carry correct electrical types for ERC) |
| `pcb/design/checks/` | `stage2_erc.rpt` (ERC report), `stage2_netlist_check.md` (pin table, 222 rows) |
| `pcb/design/img/` | PNG renderings of all sheets (below) |

Sheets: 1 overview · 2 USB input and charger · 3 battery, protection and fuel gauge · 4 3.3 V LDO, auto-on and switch · 5 ESP32-S3 module and pads · 6 HX711.

## 2. How the schematic is drawn

Every pin ends in a short wire and a net label. Nets that stay on one sheet use local labels; nets that cross sheets use global labels (boxed). This "label per pin" style is generated, not hand-drawn, so it cannot contain a stray wire or an unconnected junction, and every connection can be checked by machine.
**Limitation:** the topology (for example the order of parts in the battery path) is not visible as a drawing. It is described in §4 and in the concept's block diagram. A hand-drawn power-path view can be added if you want one.

| Sheet | Image |
|---|---|
| 2 USB + charger | ![](img/sheet-2.png) |
| 3 Battery | ![](img/sheet-3.png) |
| 4 LDO + switch | ![](img/sheet-4.png) |
| 5 ESP32-S3 | ![](img/sheet-5.png) |
| 6 HX711 | ![](img/sheet-6.png) |

## 3. Checks and results

| # | Check | Result |
|---|---|---|
| 1 | `circuit.py` self-check: every symbol pin assigned exactly once, no single-pin nets, no duplicate references | PASS (116 symbols incl. 6 power flags, 71 nets) |
| 2 | KiCad ERC, all severities (errors, warnings, exclusions) | **0 violations** |
| 3 | ERC negative test: copy of the project with 3 injected faults (unconnected pin, removed no-connect flag, misspelt label) | all 3 detected – the ERC is not vacuous |
| 4 | Exported netlist vs. `circuit.py`: components, values, footprints, LCSC numbers, every pin → net | PASS, 0 differences |
| 5 | Datasheet expectation table: 222 pins of 37 active parts/connectors, each with its reason (written separately from `circuit.py`) | PASS, 222/222 |
| 6 | Recomputed design values from the netlist (charge current, ILIM, timer, AVDD, dividers, EN RC, CC, I²C, DW01A hold-up) | PASS (table in `checks/stage2_netlist_check.md`) |
| 7 | Independent reviews, 3 reviewers with separate focus (A: USB/charger/LDO, B: battery/protection, C: MCU/HX711 + every symbol pin vs. footprint pad vs. real package) | A: 0 critical / 0 major / 11 minor · B: 0 critical / 2 major / 6 minor · C: 0 critical / 0 major / 9 minor |
| 8 | Confirmation review of the changes made after round 1 (reviewer D) | 0 critical / 0 major / 4 minor (§5) |

Key computed values: charge current 247 / 494 mA · pre-charge timer 56 min, safety timer 9.3 h (K_TMR 48 s/kΩ typ.) · ILIM 1.03 A (inactive in USB500) · HX711 AVDD 2.917 V · USB_PRESENT 2.93–3.00 V · VBAT_ADC 2.10 V at 4.2 V · EN RC 10 ms.
A bug in the first version of the check script itself (safety timer without the factor 10 of DS eq. 7) was found and fixed; the circuit value (70 k) was right.

## 4. Changes against concept rev. C10

All without new part types (no extra feeder fee); one value type is dropped (100 Ω), so the BOM has **30 unique parts** instead of 31 and **91 placed parts**.

| Ref | Before | Now | Reason |
|---|---|---|---|
| **R25, C7, C24, D4** (DW01A VCC) | R25 100 Ω, C7 100 nF | **R25 10 kΩ, C7 + C24 = 2 × 10 µF 10 V 0603, D4 BAV70 parallel to R25** (anodes BPLUS, cathode DW_VCC) | Review B F1 (major): a hard short BPLUS → GND collapsed the DW01A supply within ≈ 10 µs. In that case the reverse-polarity P-FET Q3 has \|V_GS\| = V_VM − V_SS, so it turns linear while the DW01A is unpowered and cannot trip. The R25/C hold-up (τ ≈ 100–130 ms) keeps VCC ≥ 2.45 V (worst C) for the 20 ms maximum overcurrent delay even from a 3.0 V cell; V_VM is then ≥ 0.33 V ≫ 170 mV, so the DW01A trips. D4 (review D) charges the capacitors in < 1 ms when the cell is connected, so the DW01A does not see a slow supply ramp (no over-discharge latch at power-up); during a short D4 is reverse-biased and does not discharge the hold-up. Cost: overcharge trip +30 mV typ / +60 mV max (I_CC × R25): window 4.25–4.41 V (no I_CC minimum in the datasheet); the BQ24073 still regulates 4.2 V (max 4.23 V), and the margin to the trip grows |
| C10, C11 (LDO in/out) | 1 µF 25 V 0402 | 10 µF 10 V 0603 | Review A M1: a 1 µF 0402 keeps only ≈ 0.5 µF at 3.3–4.4 V, at the TLV757P minimum of 0.47 µF effective, worst with JP4 opened for current measurement |
| C22 (new) | – | 1 µF 25 V parallel to C1 on VBUS | Review A M2: ≥ 1 µF effective at 5 V on BQ IN (DS: 1–10 µF) |
| C23 (new) | – | 100 nF at the USBLC6 rail pin (3V3) | Review A M3, ST application circuit |

Documentation-only changes: `circuit.py` explains why duplicate driver pins (BQ OUT 11, BAT 3) are typed passive; the check report uses the real USB_ON maximum (4.5 V) for the USB_PRESENT check.

## 5. Review findings and disposition

### Round 1 (reviewers A, B, C)

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| B-F1 | MAJOR | DW01A unpowered during a BPLUS short (see §4) | **Bounded** (R25, C7, C24, D4): the DW01A now trips. **Remaining risk (D-1):** during the up-to-20 ms overcurrent delay Q3's body diode (7–36 W) and the FS8205A (3–35 W) exceed their pulse ratings with low-resistance cells at high charge [EST]; inherent to the Q3 topology, no cure with BOM parts. Mitigation: TP3 (VBAT) placed away from GND test pads; manual warns against probing VBAT next to GND. Bench test on board #1 (current-limited short through a shunt, scope VM, DW_VCC, current) |
| B-F2 | MAJOR | Concept claim about cells below ≈ 1.5 V was wrong for the old 100 Ω / 100 nF supply (the DW01A was unpowered in the low phase of the BQ detection loop, so a deep cell could be revived slowly). **With the new hold-up (review D, finding 3)** the DW01A stays powered for part of each low phase, FET1 conducts and the BQ detection sink drains the deep cell (with C7 + C24 + D4: ≈ 1–4.7 mA average vs. ≈ 16 µA refill, only for cells below Q4's turn-on ≈ 0.65–1.45 V) [EST] | **Correction to REPORT C10 §1.2 / R10:** a cell below ≈ 1.5 V on USB is drained further and must be replaced (same conclusion as the concept, different mechanism); no PCB change. Firmware rule (stage 6): if the deep/missing-cell signature persists, keep CE high (latched) and show "cell deeply discharged – replace" until the cell is reconnected. Bench test with a cell drained to ≈ 1.0 V |
| B-F3 | minor | After a DW01A overcurrent/short trip (and possibly at first connection) the board stays off until USB is plugged in: the standby load is ≈ 120–500 kΩ, release needs > 500 kΩ [DW01A-G] | Documentation / manual: "after any protection trip: plug in USB" (extends the commissioning rule) |
| B-F4 | minor | Reverse blocking with USB relies on Q4 leakage < 250 nA (DS guarantees only ≤ 1 µA at 30 V) | Marked [ASSUMED]; part of bench test R11 |
| B-F5 | minor | Overcharge margin BQ max 4.23 V vs DW01A VOC min 4.25 V, 25 °C only | Accepted (firmware 80 % limit; R25 shift moves the trip up, which widens this margin) |
| B-F6 | minor | DW01A TD open (internal pull-down, as in the application circuit); no TVS on the internal BAT pads; commissioning rule not on silkscreen; NTC return must be isolated from cell − | TD/TVS accepted; silkscreen and NTC note → stage 3 / manual |
| A-M1, M2, M3 | minor | Effective capacitance on LDO and VBUS; USBLC6 rail bypass | **Fixed** (§4) |
| A-M4 | minor | ESP D+ pull-up back-drives an unpowered host while on battery | Firmware rule: disable the USB-Serial-JTAG pull-up while USB_PRESENT is low |
| A-M5 | minor | USB500 without enumeration (500 mA before enumeration) | Known design choice (REPORT C10 §1.4), recorded as accepted spec deviation |
| A-M6 | minor | JP5 open + switch OFF + USB: 3–4 µA into the unpowered GPIO2; LED dark | Documentation |
| A-M7 | minor | Internal 45 k pull-downs would override the 1 MΩ-level USB_PRESENT / SW_SENSE | Firmware rule: no internal pull-down on GPIO2 / GPIO13 |
| A-M8, C-M7 | minor | LED land smaller than Lite-On's recommendation; polarity only via the EasyEDA symbol | Stage 3: Lite-On land, check orientation in JLC's placement preview |
| A-M9 | minor | BQ24073 exposed pad without thermal vias / paste segmentation | Stage 3 |
| A-M10, A-M11 | minor | Passive typing of duplicate pins; check-report wording; U1 footprint LCSC property shows the DW01A number (BOM field is correct) | Fixed (documentation); footprint property cleaned in stage 3 |
| C-M1 | minor | HX711 input common-mode margin 0.158 V (VBG typ only) | Accepted (already in REPORT); measure AVDD/VBG on board #1 |
| C-M2 | minor | HX711 channel B inputs floating (datasheet silent) | Accepted [ASSUMED]; channel B is never selected (no 26-pulse read) |
| C-M3 | minor | GPIO3/4/5 drive low ≈ 60 µs at power-up against external push-pull outputs | Accepted (REPORT C10) |
| C-M4 | minor | EN RC may not reset cleanly on a very fast OFF → ON flick | Bench test on board #1 |
| C-M5 | minor | 2 × 10 µF on 3V3 vs. Espressif's 22 µF | Accepted; with C10/C11 now 10 µF the 3V3 net has ≈ 30 µF nominal |
| C-M6 | minor | USB-C footprint locating holes are plated holes without copper ring | Stage 3: make them NPTH |
| C-M8, C-M9 | minor | TOUCH_PWR = firmware TOUCH_SLEEP_PIN; load-cell colours unverified; MINI-1-N8 has no PSRAM | Documentation; PSRAM-free build already planned (REPORT C10 §8.6) |

The AO3400A/AO3401A pin drawing is image-only, so the reviewers could not check it from text. Checked visually on the rendered AOS datasheet page 1 (rev. 3.1): top view with the pin-1 dot at G, S on the same side, D alone opposite → **1 G, 2 S, 3 D**. Both SOT-23 footprints have pads 1/2 on one side and pad 3 opposite, numbered counter-clockwise from the top (standard). **Verified.**

### Round 2 (reviewer D, confirmation of the §4 changes)

Reviewer D re-analysed the R25/C7 change: 0 critical, 0 major, 4 minor.

| ID | Finding | Disposition |
|---|---|---|
| D-1 | Hold-up limits the short to ≤ 20 ms but does not eliminate the pulse overstress of Q3 / FS8205A (see B-F1) | Documented as remaining risk; TP3 placement and manual warning |
| D-2 | Slow VCC ramp (10 k × C) at cell connection could latch over-discharge (cells 2.6–3.06 V) or overcurrent (switch ON) until USB is plugged in | **Fixed** for cells ≥ 3.1 V: D4 BAV70 parallel to R25. Commissioning rule kept as a safe default: "connect the cell with the switch OFF and USB unplugged, then plug in USB once" (silkscreen + manual) |
| D-3 | Deep cell: the longer DW01A supply lets the detection sink drain the cell | B-F2 text corrected; firmware rule 3 stops it |
| D-4 | Documentation: worst-case hold-up was 2.00–2.10 V (no margin), overcharge floor 4.25 V not 4.28 V, B-F1 "bounded" not "fixed", REPORT C10 line 87 still shows 100 Ω / 100 nF | Fixed here: C24 added (worst case now 2.45 V, check 6); REPORT C10 is the approved record and is superseded by this report for R25/C7 |

Other results of review D: the three capacitor changes stay inside all datasheet ranges (BQ OUT 31 µF of 4.7–47 µF, IN 2 µF, 3V3 ≈ 30 µF nominal vs. TLV757P 0.47–200 µF; LDO inrush ≈ 0.18 A); reverse-cell current falls from ≈ 37 to ≈ 33 µA and the hot-plug peak through R25 from ≤ 84 mA to ≤ 0.84 mA; the charger battery detection without a cell is unaffected; alternatives (BAV70 in series, R25 from BAT_P, 5.1 k, 15–20 k) are worse.

Confirmation of D4 + C24 (reviewer D, follow-up): **0 critical, 0 major.** Netlist implements exactly D4 (pins 1/2 BPLUS, 3 DW_VCC) and C24 (DW_VCC–BAT_N). Hold-up 2.42 V worst / 2.54 V typ after 20 ms (independent simulation). Reverse cell: no new path (D4 reverse-biased, ≈ 33 µA unchanged). Cell hot-plug inrush through D4: ≤ 1.4 A per diode for ≈ 20 µs, I²t ≈ 800× below the BAV70 surge rating; the pulse passes Q3's body diode far below its 27 A pulse rating. ESD: positive transients land on 20 µF, negative ones are blocked by D4 and see R25. Overcharge accuracy unchanged (D4 forward current ≈ nA at the 30–60 mV R25 drop). Power-up: VCC above the over-discharge threshold in ≤ 3 ms for cells ≥ 3.2 V (10–14 ms at 3.1 V), so the power-up latch (D-2) is resolved for cells ≥ 3.1 V; only cells ≤ ≈ 3.0 V may start latched and are released by plugging in USB. Battery-side capacitance ≈ 40 µF nominal, inside the BQ24073's 4.7–47 µF. Deep-cell drain (D-3) roughly doubles and stays minor (firmware rule 3). Layout: C7/C24 at U3 pins 5/6, D4 between BPLUS and that node.

## 6. New firmware rules (for firmware/README.md, stage 6)

1. Disable the USB D+ pull-up (USB-Serial-JTAG) while USB_PRESENT is low (A-M4).
2. Never enable internal pull-downs on GPIO2 (USB_PRESENT) or GPIO13 (SW_SENSE) (A-M7).
3. Deep-cell lock: on a persistent deep/missing-cell signature keep CE high (latched) and ask for cell replacement (B-F2).

## 7. Carried into stage 3 (layout)

Official Espressif footprint for the module (MINI-1/MINI-1U compatible) · C7/C24/D4/R25 next to U3, TP3 (VBAT) not adjacent to a GND pad · LED land per Lite-On, orientation check · USB-C locating holes as NPTH · BQ24073 thermal vias + paste segmentation · C23 next to U1 pin 5, C10/C11 at U5 · final wire-pad sizes and silkscreen (cell polarity, "connect cell with USB unplugged", "after a protection trip plug in USB") · NTC isolation note · footprint property cleanup.

## 8. Open assumptions (unchanged from the concept unless listed in §5)

HX711 channel B open · DW01A comparator and timers work at VCC ≥ 2 V during the hold-up (the datasheet specifies OD-low at VCC = 2 V only) · C7/C24 effective ≈ 4.9–6.6 µF each at 3 V (X5R 0603 derating) · power-on state of the DW01A not documented (bench test R6) · Q4 leakage < 250 nA.

## 9. Approval

Approved by the user on 2026-12-02. Next: stage 3 (layout). Nothing is ordered.
