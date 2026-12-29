# GRIND ZERO PCB – stage 3 report: layout

**Status:** layout rev. S3-2, 2026-12-03 – **APPROVED by the user on 2026-12-03.**
**Basis:** schematic rev. S2-1 (approved 2026-12-02) with the user-approved change R7 = 68 kΩ (see §4), concept
`pcb/concept_a/REPORT.md` rev. C10 (mechanics §5).
**Signature:** DrLocke

## 1. Result

| Item | Value |
|---|---|
| Board | 36.4 × 37.65 mm + USB/LED tab to x 95.0, notch at the left; 1.0 mm FR-4, **4 layers** (user decision 2026-12-03) |
| Stack-up use | F.Cu parts + signals + GND pour · In1.Cu solid GND plane (no tracks) · In2.Cu signals + GND pour · B.Cu signals, bare jumper/test pads, GND pour |
| Parts | 88 assembled (top side only), 10 bare pads on the bottom (5 solder jumpers, 5 test pads), 9 wire-pad groups, 3 M2 holes |
| Routing | 1209 segments, 1.66 m (F 645 / In2 556 / B 460 mm), 191 vias (0.3/0.6 mm; 4 × 0.3/0.45 mm in the charger pad) |
| Widths | power nets (VBUS, VSYS, BPLUS, BAT±, FS_D) ≥ 0.25 mm (mostly 0.25–0.3), 3V3 ≥ 0.2 mm, USB 0.25 mm, signals 0.2 mm (0.15 mm on one grid-routed jumper line) |
| KiCad DRC (all severities, JLC rules, schematic parity) | **0 violations, 0 unconnected, 0 parity issues** (`checks/stage3_drc.rpt`) |
| Enclosure clearance (3D export vs. keep-outs) | **PASS**, ≥ 1.59 mm to every keep-out (`checks/stage3_heights.md`) |
| Reproducible | `pcb/design/finish_stage3.sh` rebuilds the routed board from the sources and the stored Freerouting session and re-runs the DRC |

| Top | Bottom | 3D |
|---|---|---|
| ![](img/stage3_render_top.png) | ![](img/stage3_render_bottom.png) | ![](img/stage3_render_iso.png) |

Placement and routing plots (enclosure frame): `img/stage3_placement.png`, `img/stage3_routing.png`.

## 2. Files

| File | Purpose |
|---|---|
| `gen_board.py` | Board from `circuit.py`: outline, M2 holes, placement table (enclosure frame), nets with the exact schematic names, silkscreen cleanup, labels, pin-1 dots |
| `gen_footprints.py` | Wire/service pad sets with functional labels, Lite-On side-view LED land |
| `legalize.py`, `plot_board.py` | Overlap removal for small parts; placement/routing plots and overlap report |
| `route_board.py` | Net classes, keep-outs (edge 0.35 mm, module centre, USB shell, screw heads, charger pad), pre-routes, Freerouting 2.6 CLI (telemetry disabled), GND stitching, charger thermal vias, pours |
| `fix_route.py`, `relocate_part.py`, `rip_net.py`, `nudge_vias.py` | Grid router for connections Freerouting left open, part relocation, net rip-up, via-to-pad spacing |
| `finish_stage3.sh` | Full rebuild: footprints → schematic checks → board → session import → hand fixes → via nudging → DRC |
| `check_heights.py` | 3D clearance check against the enclosure keep-outs |
| `pcb/kicad/grindzero.kicad_dru` | JLC rules with margin + documented exceptions |
| `route_work/board.ses` | Stored Freerouting session (input of `finish_stage3.sh`) |

## 3. Layout decisions

- **4 layers** (user decision, +≈ 9 USD per JLC quote): with 2 layers 26 of 177 connections stayed unrouted and the ground would have been cut up. In1 is an uninterrupted GND plane (89 % of the board area, only via antipads).
- **Placement by function** (enclosure frame): module with the antenna overhanging the front edge; USB input, charger and battery protection at the rear right next to the USB-C and the BAT pads; LDO at the left middle; VBAT divider behind the module; HX711 at the rear left directly at the load-cell pads; touch/UART/spare pads at the front corners.
- **Bottom side without assembly:** the 5 solder jumpers and 5 test pads sit under the module (JP4 next to the LDO, JP2 under R11), labelled on the bottom silkscreen with cell polarity, identity and the commissioning rule.
- **Timer resistor (user approved 2026-12-03):** R7 = 68 kΩ (C36871, Preferred Extended) replaces 3 × 20 kΩ + 10 kΩ: t_MAXCHG 9.07 h, t_PRECHG 54 min; 3 placements fewer, +1 feeder (≈ +1.4 USD net). Schematic regenerated, ERC/netlist/datasheet checks passed again.
- **Footprints changed in stage 3:** Lite-On land for the charge LED (1.1 × 1.1 mm, gap 0.9 mm, lens towards +x, cathode = pad 1); USB-C shell slots per the SHOU HAN C2765186 drawing (1.7 / 1.4 mm), locating holes NPTH; USB-C 3D stand-in (GCT USB4105, same body, offset 1.30 mm) because the EasyEDA model was a 6-pin variant; charger exposed pad with 4 paste windows (≈ 35 %); wire pads with functional labels; UART/spare pads 1.1 × 1.8 mm at 1.8 mm pitch.
- **Module footprint:** the JLC/EasyEDA footprint matches Espressif's land pattern (fig. 11-1: 60 pads 0.4 × 0.8, 4 corner pads 0.8, 3 × 3 centre pads 1.2 at 1.65 mm) and is kept.

## 4. Changes against schematic rev. S2-1

Only R7 (68 kΩ instead of the 4-resistor chain, R8–R10 removed) and the footprint assignments of the wire pads, UART/spare pads and the LED. Netlist, ERC and the datasheet table (222 pins) were re-run: PASS.

## 5. Reviews

Round 1: two independent reviewers (electrical; fabrication/mechanics). Round 2: confirmation reviewer on rev. S3-2.

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| L1-M1 / L2-M4 | MAJOR | BQ24073 exposed pad without vias, 100 % paste | **Fixed:** 4 GND vias 0.3/0.45 mm in the pad (added after routing, In2/B kept free under it), paste ≈ 35 % in 4 windows, pin-1 window follows the chamfer |
| L1-M2 | MAJOR | 3V3 52 mm/0.2 mm via the jumper under the module | **Improved:** JP4 next to the LDO, branches split at JP4; module branch 31 mm at 0.25 mm on In2 (≈ 40 mV at 0.35 A peak) – accepted, see open points |
| L1-M3 | MAJOR | Copper under the grounded USB shell | **Fixed:** F.Cu keep-out (tracks/vias) under the body; D+/D− joins outside |
| L1-M4 / L2-M5 | MAJOR | 3V3 track under screw head H3 | **Fixed:** F.Cu keep-out r 2.3 mm at H1–H3; nearest foreign copper 2.84–3.51 mm from the hole centres (head r 1.9) |
| L2-M2 | MAJOR | 78 vias touching their own pads (mask web < 0.1 mm, wicking) | **Mostly fixed:** Freerouting `via_touching_pad=false`, `nudge_vias.py` moved 50; 21 remain 0.002–0.112 mm from a same-net pad, none overlaps. **Order with JLC "Plugged" vias (0 USD extra)** |
| L2-M3 | MAJOR | USB-C shell slots too short; legs without paste | **Fixed** slots 1.7/1.4 mm. Leg soldering: JLC hand-solders the 4 shell legs (in the cost estimate) – confirm at order |
| L2-M1 | MAJOR | Break-off tabs impossible at the front edge | **Stage 4:** tabs only where ≥ 1.0 mm is free: rear x 87.6–92.5; left y 27.7–33.4; right y 42–46.5, 14.8–20.5, 8.85–13.0; residues must be sanded flush (enclosure gaps 0.325–0.7 mm) |
| L3-6 | MAJOR | "Plugged" could fill the 4 vias inside the charger pad opening | **Stage 4, before ordering:** confirm with JLC that in-pad vias stay open on top / tented below, otherwise order "Epoxy Filled & Capped" (+17.15 USD) |
| L1 minor | minor | Q5 orientation, U4/C8 distance, HX711 caps, GND via density, wire pads solid to the pour, stack-up note, D2 3D model, silk sizes, pin-1 marks, POS file, JLC order mark | Fixed (Q5/U4 rotated, C18/C20 at their pins, stitching pitch 1.2 mm with 0.8 mm keep-off from signal pads, wire pads with thermal reliefs, 1.0 mm labels, pin-1 dots U2–U5/Q5, bare pads excluded from BOM/CPL, `JLCJLCJLCJLC` on the bottom) |
| L3 minor | minor | VSYS charger→LDO 34 mm/6 vias, D− 34–38 mm loop on In2, 4 decoupling GNDs without a via within 3 mm (U5.2, C11.2, C20.2, U7.5), 43 tiny grid-router segments, top pour solid on 0402 pads (tombstoning), mill radius ≈ 0.5 mm in the inner tab corners | Accepted for this revision (electrically fine at USB full speed and ≤ 0.35 A); inner-corner radius to be relieved in the enclosure (stage 5) |

## 6. Accepted residual points / open items

- 21 vias 0.002–0.112 mm from same-net pads → JLC "Plugged" vias; the 4 charger-pad vias need JLC's confirmation (or epoxy fill, +17 USD).
- 3V3 and VSYS supply paths ≈ 0.1 Ω each (0.5 oz inner copper assumed) → ≈ 70 mV total at the 0.35 A Wi-Fi peak; within budget, measure on board #1.
- The LED has no 3D model (≈ 0.6 mm tall, outside all keep-outs); the USB 3D model is a stand-in (3.31 mm vs. 3.16 mm real – conservative).
- Enclosure items for stage 5: relief for the ≈ 0.5 mm mill radius at the inner tab corners; ≥ 0.5 mm free under the bottom jumpers/test pads (x 66–82, y 10–22, and JP2 at 81.3|37); tab residues.
- Order options for stage 4: 4 layers, 1.0 mm, inner copper 0.5 oz, lead-free HASL (ENIG +12.10 USD recommended by the fabrication reviewer for the 0.5 mm QFN and the module pads – decision in stage 4), vias "Plugged", stack-up JLC standard for 1.0 mm.

## 7. Approval

Approved by the user on 2026-12-03. Next: stage 4 (fabrication data: panel with break-off tabs and fiducials, Gerber/drill, BOM/CPL in JLC format, rotation check in the JLC preview, binding quote). Nothing is ordered.
