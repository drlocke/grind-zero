# GRIND ZERO PCB variant B – stage 4 report: fabrication data

**Status:** rev. B-S4-1, 2026-12-04 – fabrication data generated and checked; uploaded by the user, JLC quote
**27.87 USD** (5 PCBs, 5 assembled, before shipping), placement preview checked; **APPROVED by the user on 2026-12-04.**
**Basis:** layout rev. B-S3-1 (approved 2026-12-04).
**Signature:** DrLocke

## 1. Files (`pcb/fab_b/`)

| File | Content |
|---|---|
| `grindzero_b_gerber.zip` | 12 files: copper F/B, mask F/B, paste F/B, silkscreen F/B, outline, PTH/NPTH drill (Excellon, mm), job file; drill maps left out |
| `grindzero_b_bom_jlc.csv` | 16 lines (one per LCSC part), 40 parts: Comment, Designator, Footprint, LCSC Part # |
| `grindzero_b_cpl_jlc.csv` | 40 lines: Designator, Mid X, Mid Y, Layer (all Top), Rotation |

Reproducible: `pcb/design_b/build_stage4.sh` (DRC with schematic parity → Gerber/drill export → `gen_fab_b.py`
→ Gerber renders → `plot_cpl_b.py`); live stock check: `check_stock_b.py`.

| Gerber top | Gerber bottom | CPL check |
|---|---|---|
| ![](img/stage4_gerber_top.png) | ![](img/stage4_gerber_bottom.png) | ![](img/stage4_cpl_check.png) |

## 2. Checks

| Check | Result |
|---|---|
| KiCad DRC (all severities, schematic parity) on the released board | **0 / 0 / 0** (`checks/stage4_drc.rpt`) |
| BOM/CPL vs `circuit.py` (refs, values, LCSC numbers, all on top, nothing extra or missing) | **PASS** (`gen_fab_b.py`) |
| CPL centre vs footprint pad centre | all 40 within 0.05 mm |
| CPL vs board positions (plot) | **PASS**, no mismatch |
| Local paths in the fab files | none |
| Bottom paste layer | empty (nothing to assemble on the bottom; test pads and B+/B− pads without paste) |
| Live stock and prices, 5 boards (JLC parts API, 2026-12-04) | **PASS**, all 16 parts in stock (lowest: XB5353A 3 494 pcs); 13 basic, 1 preferred extended (TP4056), 2 extended (XB5353A, HX711); component cost ≈ 5.69 USD for 5 boards (`checks/stage4_stock_2026-12-04.txt`) |
| Drills | PTH 0.3 mm (vias), 1.0 mm (B+/B−); NPTH 2.2 mm (M2), 1.6 × 2.4 mm slots (USB-C legs) |

**Polarised parts (pin 1, top view, enclosure frame) – to compare in the JLC placement preview:**

| Ref | Part | CPL rot. | Pin 1 | Where pin 1 must sit |
|---|---|---|---|---|
| U1 | XB5353A SOT-23-5 | 0° | VT (unconnected) | right bottom |
| U2 | TP4056 ESOP-8 | 90° | GND | right bottom (front right of the chip, towards C2) |
| U4 | HX711 SOP-16 | 270° | VSUP (3V3) | left top |
| Q1/Q4 | AO3401A / AO3400A | 0° | gate | right bottom |
| Q2 | AO3401A | 180° | gate | left top |
| Q3 | S8550 | 0° | base | right bottom |
| D1 | B5819W SOD-123 | 90° | cathode (VBUS) | bottom, towards the front edge |

The semiconductor footprints come from JLC's own EasyEDA library (easyeda2kicad), so their zero orientation should
match JLC's parts [ASSUMED]; the JLC preview is the final check.

## 3. JLC rules for Economic PCBA (checked 2026-12-04)

Sources: [JLC PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities),
[PCB assembly FAQ part 2, item 14](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2),
[JLC assembly terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service).

| Rule (Economic PCBA) | This board |
|---|---|
| Single PCB 10 × 10 to 470 × 500 mm | 38.9 × 37.65 mm ✓ |
| 2/4/6 layers, thickness 0.8–1.6 mm; 2 layers 1.0 mm: green or black, HASL (lead-free or leaded), 2–30 pcs | 2 layers, 1.0 mm ✓ |
| Edge rails and fiducials: **not necessary** | none ✓ (no panel, no engineering fee) |
| JLC panelises internally and routes the boards out (±0.2 mm): traces and components > 0.3 mm from the edge | copper ≥ 0.5 mm (DRC); nearest assembled part Q3 0.5 mm, then C7 0.73, D1 0.78, U2 1.24, C10 1.39 mm ✓ |
| Min. package 0402, min. IC pitch 0.4 mm | 0402 / 0.95 mm ✓ |
| No castellated holes / edge plating | none (the SuperMini's castellations are on the module, not on this board) ✓ |
| Reflow 255 ± 5 °C | all parts are standard SMD for lead-free reflow [ASSUMED from the part types] |

The general assembly terms still say "component body ≥ 2.5 mm from the edge" and "edge rails and fiducials are
required"; for Economic PCBA the capabilities table and FAQ item 14 say the opposite (0.3 mm, not necessary). If the
JLC review insists on 2.5 mm, the five parts above would have to move – the upload preview / DFM check will tell.

## 4. Proposed order settings (cheapest that fits; to be confirmed in the quote)

| Setting | Value |
|---|---|
| Base material / layers / size | FR-4, 2 layers, 38.9 × 37.65 mm, 1 design, delivery format single PCB |
| Thickness / colour / finish | 1.0 mm, green, **HASL lead-free** |
| Outer copper | 1 oz |
| Mark on PCB | "Remove Mark" (0 USD in the quote of 2026-12-04) |
| PCB quantity | 5 (minimum) |
| Assembly | **Economic PCBA**, top side, PCBA quantity 2 or 5 (compare both in the quote), no edge rails/fiducials, tooling holes by JLC |
| Confirm production file | optional (costs extra if charged; the CPL preview check is done before ordering anyway) |

Expected cost [EST, before the quote]: PCB ≈ 2–5 USD, Economic setup + stencil ≈ 8–10 USD, extended-part fees
2 × 3 USD, components ≈ 2.5–6 USD (2–5 boards), SMT joints ≈ 1–3 USD, plus shipping. The real numbers come from the
JLC quote.

## 5. JLC quote and placement preview (2026-12-04)

The user uploaded the Gerber zip, BOM and CPL with the settings of §4 (PCB: 2 layers, 1.0 mm, green, lead-free HASL,
"Remove Mark", 5 pcs, single PCB; Economic PCBA, top side, 5 pcs, tooling holes by JLC, no placement confirmation,
parts by customer). Nothing was ordered.

| Item | USD |
|---|---|
| PCB (special offer 4.00 + lead-free HASL 1.10) | 5.10 |
| Economic PCBA setup fee | 8.24 |
| Stencil | 1.55 |
| Components (16 lines; XB5353A bought as 7 pcs) | 5.86 |
| Extended-part fee (XB5353A, HX711; TP4056 as preferred extended without fee) | 6.18 |
| SMT assembly | 0.94 |
| Panel / large size | 0.00 |
| **Total (5 PCBs, 5 assembled), before shipping** | **27.87** |

Shipping was shown as 23.21 USD (DHL Express) on the PCB page; cheaper services are offered at checkout.
Only 2 assembled boards would save ≈ 4 USD [EST: components and SMT scale with the quantity, the fixed fees do not]
→ 5 assembled boards recommended. For comparison: variant A was quoted at 185.18 USD.

**BOM matching:** all 16 lines matched to the intended LCSC parts (JLC "Parts confirmed 16/16").

**Placement preview (JLC viewer, pin-1 marker of the JLC part vs our pad 1):** U1 right bottom ✓, U2 right bottom
(on the GND pad, exposed pad on its pad) ✓, U4 left top ✓, Q1/Q4 right bottom ✓, Q2 left top ✓, Q3 right bottom ✓,
D1 cathode band towards the front edge ✓. Passives are not polarised. The viewer was only zoomed and parts were only
selected in the list – no part was moved.

## 6. Next steps

1. Stage 4 approved on 2026-12-04. The user places the order (quantity, shipping) – no order is placed for them.
2. After ordering: JLC's DFM analysis in the order history (4–6 h) – compare its placement view once more.
3. Meanwhile: stage 5 (enclosure for board B) and stage 6 (firmware pin table for variant B).
