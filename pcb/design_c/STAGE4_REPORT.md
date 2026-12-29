# GRIND ZERO PCB variant C – stage 4 report: fabrication data

**Status:** rev. C-S4-1, 2026-12-05 – fabrication data generated, reviewed in two rounds (round 2: no ERROR/MAJOR);
uploaded by the user, JLC quote **88.25 USD** (Economic PCBA, 5 PCBs, 5 assembled, before shipping); **ordered by the
user (reported 2026-12-09) = stage 4 approved.** See §8.
**Basis:** layout rev. C-S3-3 (approved 2026-12-05) with two stage-4 fixes from the review (§5): U2 thermal vias and
paste windows (§2.2), stale "LCSC Part" footprint fields. Routing otherwise unchanged (only the 4 vias moved).
**Signature:** DrLocke

## 1. Files (`pcb/fab_c/`)

| File | Content |
|---|---|
| `grindzero_c_gerber.zip` | 12 files: copper F/B, mask F/B, paste F/B, silkscreen F/B, outline, PTH/NPTH drill (Excellon, mm), job file; drill maps left out |
| `grindzero_c_bom_jlc.csv` | 37 lines (one per LCSC part), 75 parts: Comment, Designator, Footprint, LCSC Part # |
| `grindzero_c_cpl_jlc.csv` | 75 lines: Designator, Mid X, Mid Y, Layer (all Top), Rotation |

Reproducible: `pcb/design_c/build_stage4.sh` (DRC → Gerber/drill export → `gen_fab.py` → Gerber renders →
`plot_cpl.py`); live stock check: `check_stock.py`.

| Gerber top | Gerber bottom | CPL check |
|---|---|---|
| ![](img/stage4_gerber_top.png) | ![](img/stage4_gerber_bottom.png) | ![](img/stage4_cpl_check.png) |

## 2. Checks

| Check | Result |
|---|---|
| KiCad DRC (all severities, schematic parity) on the released board | **0 / 0 / 0** (`checks/stage4_drc.rpt`) |
| BOM/CPL vs `circuit.py` (refs, values, LCSC numbers, all on top, nothing extra or missing) | **PASS** (`gen_fab.py`) |
| CPL centre vs footprint pad centre | all within 0.05 mm except J1 (origin 0.175 mm from the pad-box centre, because the four shell legs are not symmetric to the signal row; JLC places on the part's own origin – check in the preview) |
| CPL vs board positions (plot) | **PASS**, no mismatch |
| Bottom paste layer | empty (nothing assembled on the bottom; test pads without paste) |
| Live stock and prices, 5 boards (JLC parts API, 2026-12-05) | **PASS**, all 37 parts in stock (lowest: XB5353A 3 487, module 4 557, BQ24073 7 493 pcs); 27 basic, 1 preferred extended (R8 68 k), 9 extended; component cost ≈ 41.3 USD for 5 boards before attrition (`checks/stage4_stock_2026-12-05.txt`) |
| Drills | PTH 0.3 mm (155 vias), 0.75 mm (J4 JST-PH), 1.0 mm and 1.6 × 0.7 mm slots (SW1), 0.6 × 1.4 / 1.7 mm slots (J1 shell legs); NPTH 2.2 mm (3 × M2), 0.7 mm (J1 locating pegs) |
| Board | 38.95 × 47.55 mm, 2 layers, 1.0 mm (job file) |
| Stage-3 checks after the fixes (`finish_stage3.sh`) | DRC 0 / 0 / 0, power paths, silkscreen and 3D models PASS |
| Paste on wire pads | J2, J3, J5–J8 (hand-solder pads incl. the 3 × 3.5 mm cell pads) get paste → they come back pre-tinned with a solder dome; harmless, kept. No paste on JP1–JP3, TP1–TP7, J4, SW1 |

### 2.1 Parts at or over the board edge

Measured on the board file (pad and courtyard polygons against the outline):

| Ref | Nearest pad to edge | Courtyard | Note |
|---|---|---|---|
| U6 module | 0.50 mm | **6.09 mm over the front edge**, 18 mm wide (x 66–84) | the PCB antenna overhangs on purpose (Espressif keep-out, approved in stage 3) |
| J1 USB-C | 0.37 mm (front shell legs) | **1.35 mm over the right edge** | receptacle mouth flush with the enclosure opening (stage 3) |
| Y1 | 0.45 mm | inside | |
| RT1, R26, C16, C14 | 0.58–0.67 mm | inside | |
| all others | ≥ 1.1 mm | inside | |

All pads meet JLC's Economic rule "traces and components > 0.3 mm from the edge". **No JLC page says anything about
parts that overhang the outline** (checked 2026-12-05: edge-rails article, PCBA FAQ part 2, PCBA capabilities,
process-edge specification, assembly terms – see §3). Economic PCBA panelises the boards internally with mouse bites; an
overhanging antenna needs a gap to the neighbouring board in that panel. Whether JLC does that by itself, asks a
question, or adds rails at a fee will only show in the upload / DFM review → part of **gate 1**.

If JLC insists on the general terms (body ≥ 2.5 mm from the edge, rails required), eleven parts are closer than
2.5 mm (Y1, RT1, R26, C16, C14, C18, Q5, C10, R27, D3, U4) and **standard rails would collide with an overhang**:
the overhangs are on two adjacent sides (front: module antenna, right: USB-C), so neither a front/rear nor a
left/right rail pair is free. Then a customer panel with rails cut back at the overhangs would be needed
(the user decides; variant B was accepted without rails with parts 0.5 mm from the edge).

### 2.2 U2 exposed pad: paste no longer over the thermal vias (review fix)

The review found the four 0.3 mm thermal vias of U2 (BQ24073) at the diagonals (± 0.45 | ± 0.45 mm), right under
the four paste windows (≈ 92 % of each drill covered): solder would run into the vias (voids, weak GND/thermal
joint). Fix: vias on the axes (± 0.6 | 0 and 0 | ± 0.6 mm, 0.55 mm hole to hole – the project rule is ≥ 0.5 mm), paste
windows 0.55 mm moved to ± 0.575 mm so they end at the pad edge. Result: drill to paste ≥ 0.150 mm, paste outside the
pad copper 0.002 mm² (rounded pad corners), paste coverage 39 % of the 2.8 mm² pad (before ≈ 36–42 %). The via rings
reach 0.05 mm past the pad edge, ≥ 0.224 mm from the signal pads (measured on the Gerbers; DRC clean). Larger windows would bring the paste
closer than 0.15 mm to the drills; 39 % is on the low side of the usual 40–80 % for exposed pads [general practice,
not checked against TI's stencil example] – kept. The open via barrels (bottom tented) can soak up part of the
solder [EST]; electrically irrelevant (GND also via pins 5, 8, 15), thermally the worst case with JP1 closed is
≈ 0.6–0.9 W [EST: 5 V in, 459 mA into a 3.0 V cell], where the BQ24073's thermal regulation lowers the charge
current – slower charging, no damage. To be watched in stage 7 (charging at 459 mA).

![](img/stage4_u2_paste.png)

### 2.3 M5: D− join under the USB-C body – closed

The A7/B7 (D−) join runs on F.Cu at x 89.75–89.95 mm, 0.23–0.43 mm in front of the signal-pad toes. The SHOU HAN
drawing of C2765186 (TYPE-C 16PIN 2MD(073), rev. A, bottom view and recommended layout) shows: a plastic band
carries the 16 pin tails and the two Ø 0.50 locating pegs; the stainless-steel shell (with its dovetail seam)
starts ≈ 0.45 mm in front of the peg centres, i.e. at x ≈ 90.5 on this board [measured from the drawing to scale,
± 0.1 mm]. The join therefore sits under the plastic band, ≈ 0.5 mm behind the metal, and is covered by solder mask.
No change needed. The footprint's pad, leg and peg positions match the recommended layout (pad toe ↔ rear legs
4.17 / 4.18, pegs 3.68 from the front-leg line; our NPTH 0.7 mm for the 0.65 mm in the drawing).

### 2.4 M18: USB-C pads next to the locating holes

The recommended layout itself puts the pad toes 0.49 mm from the peg centres (0.165 mm copper to the 0.65 mm hole);
on this board 0.18 mm (0.181 mm measured on the Gerbers) from the GND pads A1B12/B1A12 to the 0.7 mm NPTH – below
JLC's 0.2 mm NPTH-to-copper guideline. Manufacturer pattern, kept (both pads GND, the drill can at worst nick a pad
end); JLC's DFM check will say if it objects. The DRC rule comment in `grindzero_c.kicad_dru` now states this.

### 2.5 J1 shell legs

The four plated shell slots of J1 have no paste, so the reflow does not solder them; Economic PCBA does no
through-hole soldering. **Solder the four legs by hand** after delivery (slots open on both sides) – without them
only the 0.3 mm signal pads hold the receptacle against plugging forces. Same for J4 and SW1 (hand-soldered parts).

## 3. JLC rules for Economic PCBA (checked 2026-12-05)

Sources: [JLC PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities),
[PCB assembly FAQ part 2, item 14](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2),
[edge rails / fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order),
[process edges and positioning holes](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes),
[JLC assembly terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service).

| Rule (Economic PCBA) | This board |
|---|---|
| Single PCB 10 × 10 to 470 × 500 mm; delivery as single PCB or panel with mouse bites | 38.95 × 47.55 mm, single PCB ✓ |
| 2 layers, 1.0 mm, HASL lead-free | ✓ |
| Edge rails and fiducials: **not necessary** | none ✓ |
| JLC routes the boards out of its panel (± 0.2 mm): traces and components > 0.3 mm from the edge | nearest pad 0.37 mm (J1 front legs), copper ≥ 0.5 mm by DRC ✓ – but see the overhangs in §2.1 |
| Min. package 0402, min. pitch 0.4 mm | 0402 / 0.5 mm (QFN-16, TDFN-8) ✓ |
| No through-hole assembly | J4 (JST-PH), SW1 (slide switch) and the TTP223/OLED/load-cell wires are hand-soldered; the **4 THT shell legs of J1 stay unsoldered** – solder them by hand (mechanical strength of the USB-C) |
| Module accepted under Economic? | JLC's part page lists C2934560 (and all other 36 parts) as "Economic and Standard" (review, 2026-12-05); still **gate 1**, because variant A's S3 module was deselected under Economic in the upload |

The general assembly terms still say "component body ≥ 2.5 mm from the edge" and "edge rails and fiducials are
required"; for Economic PCBA the capabilities table and FAQ item 14 say the opposite. Variant B's upload under the
same rules was accepted with parts 0.5 mm from the edge.

## 4. Polarised parts – to compare in the JLC placement preview

Pin 1 in the top view, enclosure frame (front edge = module side at the bottom of the renders):

| Ref | Part | CPL rot. | Pin 1 | Where pin 1 must sit |
|---|---|---|---|---|
| U1 | USBLC6-2SC6 SOT-23-6 | 90° | I/O1 (USBC_DP) | right bottom |
| U2 | BQ24073 QFN-16 | 0° | TS | left top |
| U3 | XB5353A SOT-23-5 | 0° | VT (unconnected) | right bottom |
| U4 | MAX17048 TDFN-8 | 0° | GND | left bottom |
| U5 | RT9080 TSOT-23-5 | 0° | VSYS (VIN) | left bottom |
| U6 | ESP32-C3-WROOM-02 | 180° | 3V3 | right bottom (antenna towards the front edge) |
| U7 | HX711 SOP-16 | 270° | VSUP (3V3) | left top |
| Q1–Q4 | AO3401A / AO3400A | 0° | gate | right bottom |
| Q5 | S8550 | 0° | base | right bottom |
| D1 | red LED 0603 | 0° | cathode (CHG_N) | left |
| D2 | BAV70 SOT-23 | 0° | anode 1 (USB_ON) | right bottom |
| D3 | 1N4148W SOD-123 | 0° | cathode (3V3) | left |
| J1 | USB-C | 90° | – | mouth towards the right edge; footprint follows the SHOU HAN drawing, not JLC's own footprint → check that JLC's part sits on the pads (origin may differ) |
| Y1 | 32.768 kHz | 90° | not polarised | – |

The review compared every footprint with JLC's own EasyEDA footprint for the LCSC number: U1, U3–U7, Y1, Q1–Q5 and D2
are identical (same pads, numbering and origin); U2 (own EP variant), D1 (KiCad LED 0603), D3 (B5819W-style SOD-123)
and J1 differ in pad details but have pin 1 / the cathode on the same side. That JLC's zero orientation follows its
EasyEDA footprint is common practice [ASSUMED]; the JLC preview is the final check.

## 5. Independent review of the fabrication data

Automated reviewers with the full brief, no conclusions handed over, working from the files, repeated until one
round found nothing serious.

| Round | Reviewer | Findings | Action |
|---|---|---|---|
| 1 | Gerbers / drill (regenerated and compared byte by byte, own Gerber parser, JLC PCB limits) | MAJOR: U2 paste over the 4 thermal-via drills; MAJOR: J1 shell legs without paste; MAJOR: overhangs and < 2.5 mm edge distances vs. the general terms; MINOR: paste on wire pads; MINOR: J1 peg NPTH 0.181 mm from GND pads, DRC-rule comment wrong; MINOR: J4 annular ring 0.225 mm (≥ 0.18 min.); INFO: inside outline corners come out rounded by the router (≈ R0.5 [EST]), job file finish "None" (set in the order form) | U2 fixed (§2.2); J1 legs by hand (§2.5); overhangs → gate 1 (§2.1); wire-pad paste kept (§2); peg comment corrected (§2.4); J4 kept (hand-soldered); corners: a ≈ R0.5 fillet adds board only within 0.5 mm of each inside corner; the three corners next to the wall posts are 4.97 / 4.97 / 5.15 mm from the post centres → ≥ 4.47 mm, the rule is 3.5 mm ✓; the fourth (89 \| 51) is not near a post |
| 1 | BOM / CPL (parts looked up on JLC/LCSC, JLC EasyEDA footprints downloaded and compared pad by pad) | No ERROR. All 75 parts are the intended ones, ratings fit (caps vs. net voltages, crystal CL 12.5 pF with 2 × 20 pF), every polarised part should come out right (§4). MAJOR: rails vs. overhangs; MAJOR: J1 legs unsoldered; MINOR: stale "LCSC Part" fields (D3 → C8598 = B5819W, U1 → C351410) beside the correct "LCSC" field; MINOR: U2 paste coverage ≈ 40 % | rails/overhang → gate 1; J1 by hand; `gen_board.py` now sets "LCSC Part" = "LCSC" (the BOM CSV was already right); U2 coverage kept (§2.2) |
| 2 | Re-check of the fixed data (own Gerber parser, regenerated files, DRC with zone refill, all LCSC fields) | No ERROR, no MAJOR. Both fixes confirmed on the Gerbers: drills only under no paste (≥ 0.150 mm), paste coverage 38.8 %, mask web ≥ 0.22 mm, vias GND on both layers into a 27 mm² bottom GND island, 17/17 "LCSC Part" = "LCSC", BOM = circuit.py, Gerbers = zip = regenerated, DRC 0/0/0. MINOR: report said 0.175 mm via ring to pins (Gerbers: 0.224); MINOR: "< 0.5 W" optimistic. INFO: the shared library files still carry the stale "LCSC Part" values (board overwritten by `gen_board.py`) | report corrected; library files left as they are (shared with variants A/B; the board and BOM are right) |

## 6. Proposed order settings (cheapest that fits; to be confirmed in the quote)

| Setting | Value |
|---|---|
| Base material / layers / size | FR-4, 2 layers, 38.95 × 47.55 mm, 1 design, delivery format single PCB |
| Thickness / colour / finish | 1.0 mm, green, **HASL lead-free** |
| Outer copper | 1 oz |
| Mark on PCB | "Remove Mark" (0 USD in variant B's quote); alternative "Specify a location" uses the JLCJLCJLCJLC placeholder on the bottom silk |
| PCB quantity | 5 (minimum) |
| Assembly | **Economic PCBA**, top side, PCBA quantity 5 (compare 3), no edge rails/fiducials, tooling holes by JLC |
| Confirm production file | optional |

Expected cost [EST from the concept, docs/VARIANT_C_CONCEPT.md §3]: ≈ 89–92 USD for 5 assembled boards before shipping (components
≈ 44, 9 extended-part fees ≈ 27.8, setup + stencil ≈ 9.8, PCB ≈ 5.1, joints ≈ 1.9; R8 preferred-extended fee 0–3.1).
Live component cost today: 41.3 USD before attrition. **Risk:** if JLC forces Standard PCBA for the module or the
overhang, ≈ +50 USD. The real numbers come from the JLC quote.

## 7. Next steps

1. **Gate 1 (user, JLC login):** upload the zip, BOM and CPL with §6 – no order. Check: module C2934560 accepted
   under Economic; any remark on the antenna/USB-C overhang; BOM matching 37/37; placement preview against §4.
2. If JLC refuses the module or the overhang: the user decides (Standard PCBA ≈ +50 USD; or a break-off support tab
   under the antenna; or hand-soldering the module).
3. Stage 4 approval by the user, then the user places the order. Nothing is ordered for them.

## 8. JLC upload, quote and order (user, 2026-12-06 to 2026-12-09)

- **Gate 1 passed:** the module C2934560 stayed under **Economic PCBA**.
- **Y1 (crystal C32346):** JLC's BOM step flagged it as "difficult to process; checked after ordering, extra fees if the
  advanced PCBA option is needed". The user selected it anyway; it **went through as Economic** (user, 2026-12-09).
- **First quote 143.46 USD was Standard PCBA:** the surface finish had defaulted to **OSP**, with which JLC priced
  Standard PCBA (setup 25.75, stencil 8.27, feeder loading 57.35) and enlarged the board to 70.9 × 71.5 mm (Standard
  minimum 70 × 70 mm [inference from the numbers]). With **lead-free HASL** Economic PCBA was available again:
  **88.25 USD** (concept estimate 89–92 USD).
- Shipping and customs (advice, not a project decision): DDP services or EuroPacket avoid payment at the door; since
  2026-07-01 the EU charges a flat 3 EUR duty per item line on consignments ≤ 150 EUR plus import VAT
  ([JLC EU tax reform FAQ](https://jlcpcb.com/help/article/eu-customs-reform-faq)).
- Placement preview: not sent to me for review; the pin-1 table (§4) was not compared by me. To check on the delivered
  boards (stage 7) together with the J1 legs (hand-solder) and the switch/JST parts (LCSC C5149834, C173752).
