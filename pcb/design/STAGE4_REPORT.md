# GRIND ZERO PCB – stage 4 report: fabrication data

**Status:** fabrication data rev. S4-2 for layout S3-2, 2026-12-03 – **waiting for the user's approval. Nothing is ordered,
nothing is in the JLCPCB cart.**
**Basis:** layout rev. S3-2 (approved 2026-12-03), unchanged except for 4 GND stitching vias removed at the panel tabs.
**Signature:** DrLocke

## 1. Result

| Item | Value |
|---|---|
| Panel | 70 × 70 mm frame, 1 board in a milled window, 5 mouse-bite tabs (5 × 0.6 mm NPTH at 1.0 mm), 3 fiducials 1 mm / 2 mm mask at 5 mm from the frame edges, 4 tooling holes 2.0 mm at 2.5 mm from the frame edges, rails 12.25–13.3 mm |
| Panel DRC (all severities) | **0 violations, 0 unconnected** (`checks/stage4_panel_drc.rpt`) |
| Gerber/drill | Gerber X2, 11 layers, Excellon PTH/NPTH separate; checked in gerbv (`img/stage4_gerber_*.png`), no local paths in any file |
| BOM / CPL | 88 parts on the top side, 31 BOM lines; generator cross-checks refs, values and LCSC numbers against `circuit.py`: **PASS** |
| Stock (JLC API 2026-12-03) | all 31 parts in stock ≥ 3 × the need for 5 boards; scarcest BQ24073 7 569 pcs (`checks/stage4_stock_2026-12-03.txt`) |
| JLC import | Gerber detected as 4 layers 70 × 70 mm; BOM 31/31 lines matched, all selected (U6 requires Standard PCBA) |
| Rotation / pin 1 in the JLC preview | **all 23 ICs, polarised parts, switches and J1 match** (§4) |
| JLC quote (5 PCB, 5 assembled, Standard PCBA) | **185.18 USD** + DHL Express 23.21 USD (§5) |
| Reproducible | `pcb/design/build_stage4.sh`: panel → DRC → Gerber/drill → BOM/CPL/zip → images; aborts on any error |

![](img/stage4_panel_top.png)

## 2. Files

| File | Purpose |
|---|---|
| `gen_panel.py` | Panel from the routed board: window, tabs, mouse bites, pour/track keep-outs at the tabs, fiducials, tooling holes, rail text |
| `gen_fab.py` | JLC BOM (one line per LCSC part) and CPL, Gerber zip (without drill maps), consistency checks against `circuit.py` |
| `build_stage4.sh` | Full stage 4 rebuild (`setopt pipefail`, aborts on DRC violations, BOM/CPL mismatch or local paths in the fab files) |
| `pcb/fab/grindzero_panel_gerber.zip` | Upload file for JLCPCB (14 files) |
| `pcb/fab/grindzero_bom_jlc.csv`, `pcb/fab/grindzero_cpl_jlc.csv` | JLC assembly files |
| `img/stage4_cpl_check.png` | Reference image: CPL position, rotation and pad 1 of every polarised part |

## 3. Reviews and findings

Independent fabrication-data reviewer (local files only), then re-measurement of every fix with the reviewer's own scripts,
then the JLC import itself.

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| F1 | BLOCKER | Slot between TAB_R1 and the USB/LED overhang only 0.30 mm wide (not millable) | **Fixed:** TAB_R1 moved to y 10–15; every slot is now ≥ 2 mm wide (opening test); TAB_R1 also moved away from H3 (≈ 2 mm material instead of 1 mm) |
| F2 | MAJOR | Copper 0.381 mm from the end holes of all tabs (pour keep-out ended at the tab ends) | **Fixed:** pour keep-out extended 1.0 mm past both tab ends; 4 GND stitching vias without tracks removed there; copper now ≥ 0.77 mm from every mouse-bite hole edge; tracks/pads ≥ 1.07 mm from the hole centres |
| S4-1 | MAJOR | Fiducials 4.0 mm from the frame edge: the keep-out (r 1.0) reached 3.0 mm, JLC requires ≥ 3.35 mm including the keep-out (help article updated 2026-09-09); the 3.35 mm claim in the script comment was wrong | **Fixed:** fiducial centres 5.0 mm from both edges |
| S4-2 | MAJOR | No tooling holes; Standard PCBA (forced by the ESP32 module, "Standard only") needs rails, fiducials and tooling holes | **Fixed:** 4 × 2.0 mm NPTH at 2.5 mm from the frame edges (JLC recommendation); JLC option "Edge Rails/Fiducials: Added by Customer", panel stays 70 × 70 mm |
| S4-3 | MAJOR | I first left JLC's default "Economic PCBA"; JLC then deselected U6 | **Fixed:** Standard PCBA, as planned in stage 1; U6 selected |
| F3 | minor | TAB_L1 and TAB_B2 leave 0.91–0.95 mm of FR-4 to the M2 holes H1/H2 | Accepted (no other free edge span); **depanel these two tabs with side cutters, not by bending** |
| F4 | minor | Pours 0.300 mm from the milled edges (meets the rule without margin) | Accepted |
| F5 | minor | MAX17048 exposed pad with 100 % paste | Accepted (small pad 1.2 × 0.8 mm); optional 60–70 % in a later revision |
| F6–F11 | info | Origin offsets (J1 0.175 mm, U6 pad-field centre), rotation risk list, paste on wire pads, BOM line merge, drill maps in the zip, frame distances | Checked in the JLC preview / fixed (BOM merge, zip) / accepted |

## 4. Rotation and pin-1 check in the JLC placement preview

JLC draws pin 1 of its library part (magenta) at our CPL position and rotation. Compared with pad 1 of our footprints
(`img/stage4_cpl_check.png`):

| Parts | Result |
|---|---|
| U1, U2, U3, U4, U5, U6, U7 | pin 1 on our pad 1 |
| Q1–Q9 (AO3400A, AO3401A, FS8205A, S8550) | pin 1 on our pad 1; legs on the pads |
| D3, D4 (BAV70) | pin 1 on our pad 1 |
| D1 (SMF12A) | "+" (anode) left, cathode band and "−" right = our pad 1 (K, VBUS) |
| D2 (side-view LED) | "+" (anode) at the bottom, cathode at the top = our pad 1 (K, CHG_N) |
| SW1, SW2 | legs on the pad sides (a 90° error would put them beside the pads) |
| J1 | receptacle opening at the board edge, contact row inside |

No rotation correction is needed. Placement is confirmed again by JLC ("Confirm Parts Placement: Yes", 0.45 USD).
During the check one view action was recorded in the viewer's undo history; it was undone, and no save request was
sent to JLC between loading the preview and the undo (network log). The quote page was reached afterwards.

## 5. JLC quote (2026-12-03, binding until the files or options change)

| Item | USD |
|---|---|
| PCB: engineering fee (panel by customer) | 25.00 |
| PCB: lead-free HASL | 5.10 |
| PCB: board | 3.10 |
| **PCB subtotal** | **33.20** |
| PCBA: setup | 25.75 |
| PCBA: stencil | 8.27 |
| PCBA: components (31 items, incl. attrition) | 56.80 |
| PCBA: feeder loading | 48.05 |
| PCBA: SMT assembly | 3.91 |
| PCBA: confirm parts placement | 0.45 |
| PCBA: X-ray inspection | 8.25 |
| PCBA: packaging | 0.50 |
| **PCBA subtotal** | **151.98** |
| **JLC total** | **185.18** |
| Shipping DHL Express DDP (quote page) | 23.21 |

Options in this quote: 4 layers, FR-4 TG135, 1.0 mm, green/white, LF HASL, outer 1 oz / inner 0.5 oz, vias plugged,
via plating not specified, min. via 0.3 mm, ±0.2 mm outline, flying probe, panel by customer 1 × 1, Standard PCBA top
side, 5 assembled, edge rails/fiducials by customer, confirm parts placement, build time 3 days (PCB) / 3–4 days (PCBA).
VAT and import handling are not in the quote (stage 1 estimate: ≈ 19 % VAT + handling); check at checkout.
Stage 1 estimated 175.12–192.23 USD JLC subtotal for 5 assembled boards (2 layers); the quote lies inside that range despite the 4 layers and the panel
engineering fee.

## 6. Decisions for the user before ordering

1. **USB-C shell legs:** the quote contains **no hand-soldering**, and the shell slots have no paste. Without an extra
   request the 4 legs stay unsoldered (signal pins and the receptacle are reflowed). Options: ask JLC in the order remark
   to hand-solder the 4 legs (fee unknown), or solder them by hand after delivery (4 joints on the bottom).
2. **Order number mark:** "Remove Mark" is preselected (currently free). Then the bottom placeholder `JLCJLCJLCJLC` is
   printed as plain text; it can be removed from the board first (regenerate, re-upload). Or keep the mark there.
3. **Charger-pad vias (stage 3, L3-6):** with "Plugged" the 4 vias in the BQ24073 pad may be filled from the top. Ask JLC
   before paying, or choose "Epoxy Filled & Capped" (+17.15 USD).
4. **Surface finish:** LF HASL (quoted) or ENIG (≈ +12 USD; flatter for the 0.5 mm QFN and the module pads).
5. Optional: "Confirm Production file: Yes" (JLC recommends it together with the placement confirmation).

## 7. Approval

Pending. After approval and the decisions in §6, the order is placed by the user (or with explicit consent per step);
no order, cart entry or payment happens without it.
