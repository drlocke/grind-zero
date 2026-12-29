# GRIND ZERO PCB variant C – stage 3 report: layout

**Status:** layout rev. C-S3-3, **approved by the user on 2026-12-05** (including M2 antenna placement and the 3V3
power-path exception). Silkscreen reworked after the user's objection and checked in independent review rounds
(§4.2); routing re-done for it (§5); ESP32 3D model offset fixed (§1).
**Basis:** schematic rev. C-S2-1 (approved 2026-12-04), unchanged except one footprint (U2 exposed pad, §2).
**Signature:** DrLocke

## 1. Result

| Item | Value |
|---|---|
| Board | 2 layers, 1.0 mm. Outline (enclosure frame): x 56.1–95.0, y 9.0–51.0, with a rear tongue x 59.5–89.0 up to y 56.5; on the left a notch x < 59.25, y 21.0–28.0 and a cut corner x < 59.5, y > 46.5 around the two wall posts (≥ 3.52 mm from the post centres) |
| Mounting | 3 × M2: H1 (58.3 \| 31.0), H2 (91.5 \| 48.5), H3 (58.6 \| 16.0); no F.Cu track or via within r 2.3 mm (screw heads) |
| Height | PCB underside z 2.7, top z 3.7 (as variant B) |
| Parts | 75 per board assembled by JLC (top side); hand-soldered by the user: SW1 slide switch, J4 JST-PH, the 4 USB-C shell legs; bottom side: test pads TP1–TP7 only |
| Routing | 1505 mm of track (F 787 / B 718 mm), 155 vias 0.6/0.3, tented (61 GND incl. 8 thermal vias); GND pours on both layers |
| Track widths | Cell/power nets 0.5 mm, 3V3/V3V3_LDO/AVDD 0.4 mm, signals 0.25 mm. Freerouting's neck-downs widened per segment under DRC control (`widen_power.py`, 0.05 mm steps); the trunks of the power paths that missed their drop limit widened up to 0.8 mm (`widen_trunk.py`) |
| Current paths (`checks/stage3_power_paths.md`) | **PASS**: 10 of 11 paths OK; 1 accepted with a written reason (3V3, §3) – **needs your approval** |
| KiCad DRC (all severities, JLC rules, schematic parity) | **0 violations, 0 unconnected, 0 parity issues** (`checks/stage3_drc.rpt`) |
| Enclosure clearance (`checks/stage3_heights.md`, `plot_board.py`) | **PASS**: highest point z 8.55 (JST-PH); display clamp 0.30 mm over SW1; touch pocket P 0.70 mm; clamp screws 1.9 / 2.2 mm; wall posts 3.52 mm from the board edge (collar r 3.2 + 0.3 required) |
| Silkscreen (`checks/stage3_silk.md`, `check_silk.py`) | **PASS**: 60 items; JLC rules (text ≥ 1.0 mm, stroke ≥ 0.153 mm, ≥ 0.15 mm from mask openings, holes and the edge), every footprint label nearest to a pad of its own part, ≥ 0.10 mm between neighbouring letters (S8), words in a row ≥ 2 × their letter gaps apart (S9) |
| 3D models (`checks/stage3_models.md`, `check_models.py`) | **PASS**: every STEP model within 0.5 mm of its courtyard. The ESP32 module's model sat 3.1 mm off (towards J6 and the parts behind the module) in all renders and in the height check up to rev. C-S3-3 draft; fixed by the model offset in the library footprint (y 3.1 mm: the model is centred on the body, the footprint origin is 3.1 mm off the body centre). Copper, courtyard and JLC placement were not affected |
| Reproducible | `finish_stage3.sh` (schematic → board → stored Freerouting session → hand edits `post_edits.py` → neck-down widening → via nudging → trunk widening → GND island bridges → DRC → power-path check → silkscreen check → 3D model placement), then `render_stage3.sh` (plots, height check, 3D renders) |

| Top | Bottom (seen from below) |
|---|---|
| ![](img/stage3_render_top.png) | ![](img/stage3_render_bottom.png) |

![](img/stage3_render_iso.png)

Silkscreen as plotted from the Gerbers (round 5 reviewer's export; bottom mirrored, as seen from below):

| Top | Bottom (seen from below) |
|---|---|
| ![](img/stage3_silk_top_gerber.png) | ![](img/stage3_silk_bottom_gerber.png) |

Routing plot (red F.Cu, blue B.Cu, yellow vias, enclosure keep-outs, wall posts with collar): `img/stage3_routing.png`;
placement plot: `img/stage3_placement.png`.

![](img/stage3_routing.png)

## 2. Layout decisions

- **Module and antenna:** ESP32-C3-WROOM-02 at the front edge, rotated 180°, its antenna (x 66–84, y 2.9–9.0)
  overhangs the board edge, so there is no copper under it. GND pours on both layers under the module body;
  no F.Cu tracks under it (vias allowed, the module underside is solder-masked except the pads); 4 thermal vias in
  its GND pad array.
  - The concept asked for a front/rear comparison. The rear edge was tried first: USB-C and the switch behind the
    display collided with the OLED pocket, its solder joints and a lid dome, so the module moved to the front.
  - **Risk (not verified):** the antenna sits between the two touch pockets. The TTP223 modules are ≈ 5 mm higher
    (z ≥ 9.1) and overlap the antenna in x. RF can cause false touches, and the electrodes can detune the antenna.
    Check on the first board (stage 7): RSSI to the GaggiMate display, and touch behaviour while Bluetooth/Wi-Fi
    is transmitting. **Your decision** (review M2).
- **Right wall:** USB-C J1 (mouth at x 96.35, wall opening y 13.25–25.75) and the SW1 lever (slot y 27.7–32.3,
  z ≈ 5.2–7.6) sit on the front part of the right wall, outside the display clamp area (y 31.5–48.5).
  - Which lever position is ON is an assumption from the drawing; check with a multimeter before mounting.
- **USB:** CC resistors R1/R2, ESD U1 (USBLC6) and the 22 Ω series resistors R3/R4 sit next to J1.
  - Both data lines pass through the USBLC6 pads (D+ pins 1/6, D− pins 3/4), then R3/R4 directly behind U1. The
    J1 side (two D+ rows, two D− rows, U1, R3/R4) is pre-routed and locked (`route_board.py` USB_ROUTES).
  - The two D− rows are joined at the pad tips (x 89.85, inside the receptacle outline), the two D+ rows on the left
    of the pad row.
  - VBUS: 0.4 mm stubs to vias, then a B.Cu spine to C3 and the charger. Test pad TP1 (VBUS) next to C3.
  - No tracks under the receptacle body; copper keep-out around both locating pegs.
- **Charger block** (BQ24073 with C2–C8, R5–R11, Q1, JP1) behind the module.
  - U2 exposed pad: own footprint variant `QFN-16_L3.0-W3.0-P0.50-TL-EP1.7C`, 1.7 mm copper. The library EP1.7
    was 1.8 mm effective and violated the pin clearance.
  - 4 thermal vias to an unbroken B.Cu pour (no B.Cu tracks under U2). *Changed in stage 4 (STAGE4_REPORT.md §2.2):*
    the vias moved from the diagonals onto the axes and the paste windows into the corners, so no paste is printed
    over a drill.
- **3.3 V block** (RT9080 U5, JP3, D2 OR, switch sense Q4) under the display area, OLED pads J5 at the right edge.
- **HX711 front end:** as variants A/B at the left rear, next to the load-cell pads J8.
- **Rear tongue:** cell pads J3 and JST-PH J4 (entry towards +x), reverse-polarity FETs Q2/Q3, protection U3,
  fuel gauge U4, solder jumper JP2, on-board NTC RT1 at (74.0 \| 55.6), ≈ 28 mm from the charger U2, next to the cell.
  - Cell nets are 0.5 mm with 0.3 mm clearance, and 0.5 mm from the pour.
  - No F.Cu pour around RT1 (rule area x 72.6–75.4, y 54.4–56.5); its GND pad reaches the pour through one via.
- **Crystal** Y1 (32.768 kHz) with C18/C19 at the front left, next to module pins 17/18, via 0 Ω R26/R27; no B.Cu
  tracks under it (rule area x 58.4–63.0, y 9.4–13.3), so its ground is unbroken.
- **EN:** test pad TP6 next to R25/C17 (ESP_EN now 20 mm instead of 81 mm).
- **Vias next to pads:** `nudge_vias.py` moves every unlocked via that comes closer than 0.2 mm to a pad of its own
  net or sits under a footprint's silkscreen, DRC-checked per via (28 moved in the current session).
- **GND islands:** `bridge_gnd.py` gives every pour fragment that the moved vias or wider tracks cut off one GND
  via to the main ground, never in or within 0.2 mm of a GND pad. The current session needs none: the island under
  the charger U2 that the VBUS trunk enclosed is joined by a pre-routed B.Cu GND link (79.75 \| 29.15–33.8).
- **Hand-soldered pads** (SW1, J4, solder jumpers, wire pads): 0.5 mm clearance to the pour; SW1/J5 GND solid
  (thermal spokes were starved by the pour clearance).
- **Charge LED** D1 at (74.3 \| 24.6); a light hole follows in stage 5.
- **Silkscreen** (rev. C-S3-3, see §4.2): text 1.0 mm high, 0.16 mm stroke; character width 0.7–1.15 per label so
  that neighbouring letters keep ≥ 0.10 mm (stroke-font "3V3" needs width 1.15 for that) and words in a row are at
  least twice as far apart as the letters inside them; silk outside the board moved to a drawing layer.
  - Top: wire pads by function next to each pad – load cell J8 "E+ E− A− A+", touch J6 "VCC G TARE" and J7
    "VCC G PWR", OLED J5 "VCC G SDA SCL" ("VCC" as on the modules); cell pads J3 "+"/"−", JST-PH J4 "+" at pin 1,
    J2 "NTC"; "ONE CELL ONLY / PADS OR PH" in two lines (J3 and J4 are in parallel); jumpers JP1 "800mAh+" (open; bridge for cells
    ≥ 800 mAh, 459 mA charge current), JP2 "NTC INT WIRE" (NTC on the board – default, exposed copper bridge 1–2 –
    or wired at J2), JP3 "mA" (bridged by copper; cut to measure the 3.3 V current); pin-1 dots at U1–U5, U7, D1,
    D3; a line along the board-side edge of SW1 (two pieces, between vias).
  - Bottom (mirrored, reads from below): test pads TP1–TP7 "VBUS VSYS BAT+ 3V3 GND EN BOOT", identity
    "GRIND ZERO PCB C1  DrLocke", "JLCJLCJLCJLC" (order-number field).
  - Silk keeps vias out: `route_board.py` adds a via keep-out (both layers) around every footprint silk item, so
    the routing session has to be re-done when footprint silk moves (§5); board texts have none – `nudge_vias.py`
    moves vias out from under them.

## 3. Power paths

`check_power_paths.py` now computes the drop from the DC resistance of the whole track network between the two pads
(nodal analysis, parallel branches and vias included, pours not counted), not only from the widest single path.

Rev. C-S3-3 (session after the silkscreen rework, §5). VBUS now runs on a pre-routed 0.6 mm B.Cu trunk from the
USB-C vias to C3/U2 (`route_board.py` PREROUTES); BAT_N is re-led by two hand edits (`post_edits.py`: E1 J4.2 on
F.Cu past J4.1, E2 U3.2 → C9.2 at 0.5 mm). Widening the trunks (`widen_trunk.py`, up to 0.8 mm where the DRC allows)
gives (full table: `checks/stage3_power_paths.md`):

| Path | Max. current | Drop | Narrow length | Result |
|---|---|---|---|---|
| BAT_P J4.1 / J3.1 → Q2 | 0.5 A | 11 / 3 mV | 0 mm | OK |
| BAT_N J4.2 / J3.2 → U3 | 0.5 A | 17 / 4 mV | 0 mm | OK (full class width) |
| BPLUS Q2 → U2 BAT (2 pins) | 0.46 A | 13 / 13 mV | 0.4 / 0 mm | OK (neck-down ≤ 1.5 mm) |
| VBUS J1 (both rows) → U2 IN | 0.5 A | 10 / 7 mV | 0.3 mm | OK |
| VSYS U2 OUT → U5 | 0.35 A | 9 mV | 0.2 mm | OK |
| V3V3_LDO U5 → JP3 | 0.35 A | 2 mV | 0 mm | OK |
| 3V3 JP3 → module pin 1 | 0.35 A (TX peaks) | 32 mV | 18 mm at 0.35 mm | **accepted with reason** (limit 30 mV) |

Reason (in the check report, **needs your approval**):
- **3V3:** 32 mV at the 0.35 A TX peaks (microseconds to milliseconds; average ≈ 0.1 A, ≈ 9 mV). The module still
  sees ≥ 3.20 V from the RT9080 (3.3 V ± 2 %), far above the ESP32-C3 minimum of 3.0 V. The route runs around SW1;
  its 0.35 mm segments fail the DRC at 0.4 mm (SW1, C3, VSYS, SW_COM). The exceptions for BPLUS and VBUS of rev.
  C-S3-2 are no longer needed.

## 4. Reviews

### 4.1 Layout review (rev. C-S3-1)

Independent layout review (fresh reviewer, given the board, the scripts, the enclosure model and the concept) on
rev. C-S3-1: no CRITICAL, 6 MAJOR, 12 MINOR findings. It re-ran the DRC with parity and its own netlist comparison
(0 mismatches).

| # | Finding | Disposition |
|---|---|---|
| M1 MAJOR | Board corner 0.025 mm from the base post under the lid boss (55.725 \| 50.0); notch only 0.375 mm from the post at y 24.5; posts missing from the checks | **Fixed.** Corner cut at y 46.5, notch x 59.25 / y 21.0–28.0. Both edges are 3.52 mm from the post centres; this also clears the counterbore collar (d 6.4 up to z 2.8, above the PCB underside z 2.7), which the review had not mentioned. `plot_board.py` draws post and collar and fails below 3.5 mm |
| M2 MAJOR | Antenna next to both touch electrodes | **Your decision.** Recommendation: accept and test in stage 7 (RSSI, touch while transmitting). The rear placement was tried and rejected (§2). Variants A/B had the SuperMini antenna in a similar spot |
| M3 MAJOR | No thermal gap at the on-board NTC | **Partly fixed:** no F.Cu pour around RT1. The B.Cu pour and one GND via stay: a gap on both layers isolated RT1's ground. No slot. RT1 is 28 mm from U2 and next to the cell; check the reading while charging in stage 7 |
| M4 MAJOR | ≈ 60 vias 0.00–0.03 mm from same-net pads | **Fixed for 54 vias** (`nudge_vias.py`, ≥ 0.2 mm, DRC-checked). 10 remain at 0.02–0.11 mm because every move broke a DRC rule (GND at C5, C13, U6.9, R9, U1.2; BAT_P R17; BAT_N U3; SW_COM D2; ESP_EN U6.2; TOUCH_TARE J6). None of them is inside a pad, and all vias are tented. Plus the 8 locked thermal vias (U2 and module pad) |
| M5 MAJOR | D− join of the two rows runs under the USB-C body | **Open, stage 4:** check the C2765186 drawing for metal under the body at x 89.85; if needed, join A7/B7 outside the body |
| M6 MAJOR | ESD on D− only on a stub | **Fixed:** D− passes through U1 pins 3/4 like D+ through pins 1/6 |
| M7 MINOR | D+/D− on unrelated long paths | **Improved:** R3/R4 moved next to U1; from there to the module D+ 29 mm / 2 vias, D− 47 mm / 6 vias (Freerouting). Harmless at USB full speed (12 Mbit/s); accepted |
| M8 MINOR | B.Cu ground under the module cut up | **Accepted:** a keep-out for B.Cu tracks under the module core left 6 connections unroutable. All ground fragments are connected (bridge via), checked by `bridge_gnd.py` |
| M9 MINOR | VBUS branch to TP1 under the HX711 | **Fixed:** TP1 next to C3 / J1 |
| M10 MINOR | EN line 81 mm | **Fixed:** TP6 next to R25/C17, ESP_EN 20 mm |
| M11 MINOR | HX711 inputs on different layers | **Accepted:** INA_P (F.Cu) and INA_N (B.Cu) run parallel, ≈ 1 mm apart, over ≈ 5 mm; the enclosed area (≈ 10 mm², mostly from the 2.54 mm pad pitch of J8) is small against the load-cell cable. Moving INA_N to F.Cu is blocked by R31/C22 |
| M12 MINOR | Thermal vias in the U2 exposed pad with paste | **Accepted** (common practice for this package; the vias are tented on the bottom) |
| M13 MINOR | Silkscreen gaps | **Fixed**, then reworked in rev. C-S3-3 (§2, §4.2): pin-1 dots, cell and connector labels on the top next to the pads, text 0.16 mm, off-board silk moved to a drawing layer |
| M14 MINOR | SW1 only 0.3 mm under the display clamp | **Accepted:** solder SW1 flat on the board (assembly note) |
| M15 MINOR | Overhangs, no rails/fiducials | **Open, stage 4** (JLC panel rules) |
| M16 MINOR | Hand-soldered pads in solid pours | **Accepted:** thermal spokes were starved by the 0.5 mm pour clearance; use a hotter tip |
| M17 MINOR | Crystal ground pour cut | **Fixed:** no B.Cu tracks under Y1/C18/C19 |
| M18 MINOR | USB-C pads 0.186 mm from the locating holes | **Open, stage 4:** manufacturer land pattern; confirm in the JLC DFM check |

Found during the fixes (not in the review): a GND bridge via was placed inside the R6.2 pad; `bridge_gnd_islands`
now keeps bridge vias ≥ 0.2 mm from GND pads.

Not verified: RF behaviour, the real thermal coupling of RT1, the accuracy of the 3D models beyond their placement
(the USB-C uses a GCT model, not C2765186). The placement of every model on its footprint is checked by
`check_models.py` since rev. C-S3-3; a silkscreen reviewer had reported the module offset in round 2 and it was left
open then – the user found it in the render.

### 4.2 Silkscreen review rounds (rev. C-S3-3)

After rev. C-S3-2 the user objected that the labels did not look right. The silkscreen was then checked in rounds of
two fresh, independent reviewers each – one from the board file, one only from the Gerbers it exported itself; no
reviewer saw the conclusions of an earlier round – and fixed between rounds until a round found nothing.

| Round | Findings | Main fixes |
|---|---|---|
| 1 | 2 × 3–6 MAJOR: all wire-pad labels on the bottom although the pads are top-only (the user's objection was right); test pads TP1–TP7 unlabelled; "+"/"−" at J3 next to other parts' GND pads; MINOR clearances and wording | Labels moved to the top next to each pad; bottom test-pad labels; J3 marks re-placed; `check_silk.py` added (JLC rules, label ownership S7) |
| 2 | No wrong net or pin-1 mark; MINOR: J7 "ON" read like the switch, "1 CELL ONLY" ambiguous, "I 3V3" unreadable, no SW1 outline, J5 labels read as "SDASCL", "800mAh+" close to Q1, identity text over vias | "PWR", "ONE CELL: PADS OR PH", "3V3 mA", SW1 edge line, J5 width 0.7, positions; routing re-done (§5) |
| 3 | No ERROR; MINOR: stroke-font letters run together at widths < 1.0 ("V3" 0.007 mm in "3V3", "XT" in "EXT", "3V3 mA" closes), JP2 does not say it selects the NTC | Rule S8 (≥ 0.10 mm between letters) in `check_silk.py`; "VCC" at the module pads, test pad "3V3" width 1.15, JP3 "mA", JP2 "NTC INT WIRE", "PADS OR PH: 1 CELL" |
| 4 | No ERROR; MINOR: bottom "BAT+" and "VSYS" 0.51 mm apart read as one word; "1 CELL" reads like "1S" and does not warn against a second cell; SW1 has no ON mark | Rule S9 (words in a row ≥ 2 × the letter gaps apart; flagged J8 too, now width 0.9); VSYS width 0.95, 0.8 mm to BAT+; "ONE CELL ONLY" / "PADS OR PH" in two lines; SW1 ON mark **not added**: the concept (docs/VARIANT_C_CONCEPT.md open points) has the ON direction checked on a real part first and the marking put on the enclosure – your decision |
| 5 | **Both reviewers: CLEAN** (0 ERROR, 0 MINOR) | – (review loop ended) |

Notes kept without change (raised by reviewers, no error; round 5 also: lower-case letters only 0.83 mm tall in
"800mAh+", "mA", "DrLocke"; "PH" printed nowhere else; module U6 without a pin-1 mark – check its rotation in the JLC
preview; the J5 labels lose up to ≈ 0.05 mm on the pad side if JLC widens the mask openings): J5 labels are 0.150 mm from their pads (JLC minimum met
exactly; centred on 2.54 mm pitch); TP3 "BAT+" is the BPLUS rail behind the reverse-polarity FET (reads the cell
voltage); terminology "G" on the top pads vs "GND" at the test pad; "C1" in the identity means variant C, first
spin; "JLCJLCJLCJLC" needs "specify a location" when ordering; SW1 ON direction not marked until it is checked on
a real part; no reference designators printed (assembly by JLC, rework with the assembly drawing).

## 5. Routing history

1. Freerouting with GND as a B.Cu plane, keep-outs as rule areas, pre-routed VBUS/USB-C stubs.
2. The first session left 2 connections open: TMR (fixed by rotating R8) and USB_PRESENT (module pin 4).
3. A fresh full Freerouting run on the final placement routed every connection (rev. C-S3-1).
4. After the review: R3/R4 next to U1, USB pre-routes extended and locked, TP1/TP6 moved, outline cut for the posts,
   crystal and NTC rule areas; a second fresh Freerouting run is the stored session `route_work/board.ses`. No
   grid-router fixes are needed (`fixes.txt` is empty).
5. Post-processing: neck-down widening, via nudging, trunk widening, GND island bridges (all DRC-checked).
6. Rev. C-S3-3, after the silkscreen rework: the moved footprint silk blocked vias of the stored session, so the
   board was routed again. The silk via keep-out was reduced to what JLC needs (`SILK_VIA_GAP` 0.05 mm: via copper
   r 0.3 → drill edge ≥ 0.2 mm from silk; it was 0.32 mm and left the grid router no room). Pre-routes for the VBUS
   trunk and a GND link under U2; several fresh Freerouting runs with different pass counts until one routed every
   connection with 0 DRC findings (stored as `route_work/board.ses`); hand edits `post_edits.py` E1/E2 for BAT_N.
   Silk changed after that only where it keeps clear of the session's vias (SW1 line in two pieces, JP3 label).

## 6. Open points

**Stage 4 (fabrication data):**
- BOM/CPL for Economic PCBA.
- Rotation check in the JLC preview: module, BQ24073, MAX17048, XB5353A, HX711, USBLC6, SOT-23 parts.
- Gate 1: does JLC accept the WROOM-02 under Economic PCBA? (else Standard, ≈ +50 USD).
- C2765186 drawing: anything metal under the body at the D− join (M5)?
- Edge rails / fiducials if JLC asks (M15); USB-C locating holes in the DFM check (M18); live stock; quote.
- Upload to JLC only with your OK and login.

**Stage 5 (enclosure):**
- USB-C opening y 13.25–25.75 and switch slot y 27.7–32.3 / z ≈ 5.2–7.6 in the right wall.
- New board posts at H1–H3.
- Base pockets under the THT leads (z down to −0.4).
- Cell moved back to y ≥ 57.7.
- Light hole for D1.

**Stage 7 (first board):** antenna/touch interaction (§2), NTC reading while charging at 459 mA, switch ON
position, test against GaggiMate before the board goes into the scale.

## 7. Approval

Approved by the user on 2026-12-05: layout rev. C-S3-3, M2 (antenna next to the touch modules, to be tested in
stage 7) and the 3V3 power-path exception (§3). Still open for later stages: SW1 ON marking after checking the lever
direction on a real part (enclosure label), J5 pin order against the real OLED module, firmware button pins
(TARE = GPIO3, PWR = GPIO4). Next: stage 4 (fabrication data).
