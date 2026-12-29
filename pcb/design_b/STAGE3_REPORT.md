# GRIND ZERO PCB variant B – stage 3 report: layout

**Status:** layout rev. B-S3-1, 2026-12-04 – **independent layout review done, findings fixed; APPROVED by the user on 2026-12-04.**
**Basis:** schematic rev. B-S2-1 (approved 2026-12-04) with the layout-driven changes listed in `STAGE2_REPORT.md` §6
(GPIO map, J6 = UART pads, D1 = B5819W).
**Signature:** DrLocke

## 1. Result

| Item | Value |
|---|---|
| Board | Single board, no panel: variant A outline (x 56.1–92.5, y 8.85–46.5, left notch kept) with the right edge at x 95.0 for y 8.85–37.5; **2 layers**, 1.0 mm |
| Mounting | 3 × M2: H1 (58.3 \| 31.0), H2 (90.2 \| 44.3), **H3 moved to (71.6 \| 11.2)** (old place is under the SuperMini) – enclosure posts follow in stage 5 |
| Height | **PCB underside z 2.7** (0.5 mm lower than variant A) so the SuperMini's USB-C clears the touch pocket; enclosure posts follow in stage 5 |
| SuperMini | Flat on the board, USB end at x 94.4 (USB-C front x 96.1–96.6), 5V/GND/3V3 row at the front edge (y 17), antenna corner at the rear far end |
| Parts | 40 assembled by JLC (top side), 16 unique LCSC parts; hand-soldered: SuperMini + wire pads |
| Routing | 1048 mm of track (F 465 / B 582), 83 vias 0.6/0.3 (26 GND, 6 of them thermal vias in the TP4056 pad); GND pours on both layers |
| Track widths | Cell/power nets 0.5 mm (203 mm), 3V3/AVDD/GND 0.3 mm, signals 0.25 mm; neck-downs only where the DRC requires them (`widen_power.py`) |
| Current paths (`checks/stage3_power_paths.md`) | **PASS**: 7 of 9 current-carrying paths 0.5 mm end to end; 2 charger paths keep 0.3/0.4 mm for 3.6/2.5 mm (6/8 mV, ≈ 1 K at 0.38/0.4 A) |
| KiCad DRC (all severities, JLC rules, silkscreen text ≥ 1.0/0.15 mm, schematic parity) | **0 violations, 0 unconnected, 0 parity issues** (`checks/stage3_drc.rpt`) |
| Enclosure clearance (3D export + SuperMini box model) | **PASS** (`checks/stage3_heights.md`): USB-C under the touch pocket 0.85 mm, SuperMini under the display clamp screw 0.65 mm [height of the SuperMini parts ASSUMED], display clamp 2.15 mm |
| Reproducible | `finish_stage3.sh` (schematic → board → stored Freerouting session → grid-router fixes → power-track widening → DRC → power-path check), then `render_stage3.sh` (plots, height check, 3D renders) |

| Top | Bottom (seen from below) | 3D |
|---|---|---|
| ![](img/stage3_render_top.png) | ![](img/stage3_render_bottom.png) | ![](img/stage3_render_iso.png) |

Placement and routing plots: `img/stage3_placement.png`, `img/stage3_routing.png` (red F.Cu, blue B.Cu, yellow vias).
SuperMini footprint check against the HW-747 underside photo: `img/supermini_footprint_overlay.png`.

## 2. Layout decisions

- **SuperMini interface:** castellated pads 2.6 × 1.5 mm (1.0 mm outside the module edge for the iron, 1.6 mm inside
  over its inner hole row), no paste (hand-soldered), thermal relief on GND. B+/B−: 1.0 mm plated holes, 1.5 mm top ring,
  2.0 mm bottom pad. Four NPTH clearance holes for the USB-C shell legs that go through the SuperMini.
- **Keep-outs:** no F.Cu tracks, vias or pour under the SuperMini (its underside has bare pads); no vias in a 0.3 mm
  margin around it; no copper on either layer around its ceramic antenna (x 68–76.5, y 22.5–33.2); no F.Cu
  tracks/vias under the M2 screw heads; tracks/vias ≥ 0.6 mm keep-out around the USB-leg holes (DRC rule 0.25 mm, JLC 0.2 mm).
- **Placement by function:** cell pads J1 at the front left directly next to protection (U1), reverse-polarity FETs
  (Q1/Q4) and load switch (Q2), so the unprotected cell copper stays short; dividers and soft start left of the
  SuperMini; charger (TP4056) in the front strip next to the 5V pin with D1, C2, R3/R4, JP1 and C6; HX711 at the rear
  left next to the load-cell pads (as variant A); OLED, switch and UART pads along the rear edge; touch pads at the front
  corners; test pads on the bottom under the SuperMini.
- **SYS path:** Q2 → via → B.Cu under the SuperMini (0.5 mm, ≈ 29 mm, ≈ 30 mΩ) → B+ hole; pre-routed so it stays short.
- **Thermal:** TP4056 exposed pad with 6 vias to the bottom GND pour (up to 0.86 W at 380 mA with JP1 bridged; the chip
  regulates its current at 145 °C).
- **Silkscreen (all text ≥ 1.0 mm / 0.16 mm stroke):** top: "+"/"−" at the cell pads, "800" at JP1, ON/C/OF, TX/RX/G;
  bottom: wire-pad functions (as variant A), test pads, B+/B−, "JP1: >=800mAh", "SWITCH OFF BEFORE USB", identity.

## 3. Reviews

Independent layout reviewer (fresh, given the board, the scripts and the enclosure model), then my own re-check of
each finding and of every fix with the KiCad DRC and the check scripts. The fixes were **not** sent to a second
independent review.

| Finding (layout review) | Disposition |
|---|---|
| B3-R1 – unprotected cell copper (BAT+/BAT−) ran across the board | **Fixed:** J1 moved to the front left next to U1/Q1/Q4; cell tracks 0.5 mm with 0.3 mm clearance to other nets, cell copper 0.5 mm from the pour (DRC rules "cell nets") |
| B3-R2 – SYS/power paths too thin and long | **Fixed:** SYS pre-routed 0.5 mm; Freerouting's 0.25 mm neck-downs on the cell/power nets widened per segment under DRC control (`widen_power.py`); current paths checked electrically (`check_power_paths.py`, table in §1) |
| Hand-solder pads too close to the GND pour | **Fixed:** 0.5 mm pour clearance at the SuperMini pads (incl. B+/B−), the wire pads and JP1 (DRC rule "hand-solder pads to pour") |
| 5 V parts close to the SuperMini pads (iron access) | **Fixed:** charger block moved away from the SuperMini pads |
| TP4056 heat | **Fixed:** 6 instead of 4 thermal vias |
| Vias under the module (bare pads on its underside) | **Fixed:** via keep-out under the SuperMini incl. a margin; dangling stitching vias are pruned |
| B3-R8 – cell polarity and JP1 meaning only on the bottom | **Fixed:** "+"/"−" and "800" on the top silkscreen |
| Silkscreen text below the JLC minimum (library labels 0.8/0.12 mm) | **Fixed:** all variant B text 1.0/0.16 mm; DRC now enforces ≥ 1.0/0.15 mm |
| Stale comments in the footprint script; bottom JP1 text away from JP1 | **Fixed** |
| Solder bumps of the hand-soldered parts below the board (z < 2.7) | Open point for stage 5 (enclosure posts/ribs) |
| Economic PCBA: need for edge rails / fiducials on a single board | Open point for stage 4 (JLC upload preview) |

Additional DRC fixes after the review: a GND track 0.21 mm from a USB-leg hole and the SYS pre-route inside the
enlarged leg keep-out (both fixed by the 0.6 mm keep-out and the SYS route at y 19.6).

## 4. Open points

**Stage 4 (fabrication data):** BOM/CPL for Economic PCBA, rotation check in the JLC preview (B5819W, XB5353A,
TP4056 pin 1), whether JLC asks for edge rails or fiducials on this single board, quote. Upload to JLC only with the
user's OK.

**Stage 5 (enclosure):**
- Posts 0.5 mm lower (PCB underside z 2.7); H3 post moved to (71.6 | 11.2); room below the board for the solder bumps
  of the hand-soldered SuperMini and wire pads.
- USB-C opening at y 26, centre z ≈ 6.6 (box model); the USB-C overhang is 1.7 mm (user) or ≈ 2.2 mm (drawing): one
  caliper check of the real part before printing the enclosure.
- Light hole for the SuperMini's blue charge LED is optional (the firmware knows CHRG/STDBY).

**Before soldering the SuperMini:** its dimensions come from the nologo drawing and a product photo (±0.3 mm for
B+/B− and the USB-C legs) – a caliper check of the user's own module against `img/supermini_footprint_overlay.png`
is recommended before ordering.

## 5. Approval

Approved by the user on 2026-12-04. Next: stage 4 (fabrication data for JLC Economic PCBA, single board).
