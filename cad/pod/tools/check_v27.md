# v27 geometry checks (options A and B)

# Option A (cell in the pod)

## 1. Printed parts closed (watertight)

- OK – all printed parts watertight: 24 parts, not closed: []
- OK – no zero-volume sheets in the printed parts (closed shells of no thickness pass the watertight test): parts with sheets: []

## 2. Overlaps (manifold booleans, mm³)

| A | B | overlap | |
|---|---|---|---|
| base | seal_lip_inplace | 0.344 | TPU block of the lip ring 0.05 per side in the sill notch |
| lid_inplace | usb_cover_inplace | 4.691 | USB cover 0.1 press fit on the sides and the top of the opening |
| lid_inplace | seal_lip_inplace | 32.309 | lip fin drawn unbent 0.2 into the lid underside (section 4) + TPU block 0.05 per side in the lever opening |
| lid_inplace | gate_grommet_inplace | 1.531 | grommet 0.05 interference in the notch |
| usb_cover_inplace | seal_lip_inplace | 1.640 | lip fin drawn unbent 0.2 into the cover bottom (section 4) |
| seal_lip_inplace | gate_grommet_inplace | 0.464 | lip fin drawn unbent 0.2 into the grommet bottom (section 4) |
| lid_inplace | frames_inplace | 2.240 | snap nubs of the touch frames |
| base | d_screws | 5.209 | board screws M2 x 3 in their pilots |
| base | d_fasteners | 36.567 | M3 roll-stop threads in the 2.5 pilots |
| lid_inplace | d_oled | 1.175 | dummy glass 0.01 mm into the lip |
| lid_inplace | d_fasteners | 45.147 | M2 x 10 threads in the 1.7 lid pilots |
| switch_cap_29 | d_switch | 12.609 | d_switch is the lever travel envelope (lever fit: section 6) |
| switch_cap_31 | d_switch | 12.609 | d_switch is the lever travel envelope (lever fit: section 6) |
| pouch_tray_inplace | d_batt | 2245.968 | tray only with the vape pouch, d_batt is the 803040 here (pouch: check_cells.py) |
- OK – no unexpected overlaps: 137 pairs, all others 0; unexpected []
- OK – screw heads (incl. the load-cell cap heads) and feet against the printed parts: overlap 0.000 mm³

## 2a. PETG block in the PLA base (one print job, two nozzles)

- OK – PLA/PETG split clean: no non-manifold edges that the whole base does not have: non-manifold edges not in the base: base_pla 0, base_petg 0 (base itself 126)
- OK – base_pla + base_petg = base, no overlap: PLA 50960 + PETG 347 = 51307 mm³ (base 51307), overlap 0.000
- OK – material between the cap heads and the load cell is PETG: smallest PETG share in the clamp ring 100.0 %
- OK – layer joint under the clamp layer: PETG round the head recess >= 1.4 wide (recess edge to the block's outside): narrowest 1.41 mm (layer pairs z 2.9-3.9, 8 hole outlines: head recesses and screw holes)
- OK – PETG block held by its shape: PLA walls on its top edge on both sides and at the +x end, PLA beside it down to the floor, PLA floor under it: block top under PLA 26 / 26 mm² (-y / +y half), 15 mm² at the +x end; band 0.05-0.7 beside the block at z 1.6 / 2.35 / 3.5 (except its -x end face; B: back flange below z 2.0) PLA >= 100 %; block bottom (94 mm²) on PLA 100 % (not bonded; the head recess is open below)

## 2b. Built-in supports (Support_PLA + Support_interface_PETG; slicer supports off)

- OK – supports do not overlap the base or each other: overlap 0.0000 mm³
- OK – every support can be pulled out downwards (swept down 12 mm: no contact with the base): overlap of the swept supports 0.0000 mm³
- OK – first layer of the supports is PLA (the PETG interface starts at z 0.2): PLA from z 0.00, PETG from z 0.20
- OK – side gaps to the walls: >= 0.3 to a wall of the same material (it would weld), >= 0.2 to the other one (no bond): PLA support to PLA wall 0.299 at (19.8, 49.4, 1.3); PLA support to PETG wall 0.199 at (19.8, 49.4, 2.9); PETG support to PLA wall 0.199 at (91.0, 89.0, 0.3); PETG support to PETG wall 9.000 at None
- OK – first layer of the supports >= 0.4 from the base (squish and a wider first line must not close the gap): 0.399 mm
- OK – no support feature < 0.42 mm in any layer: 0 []
- OK – support tops reach what they carry (interface top = ceiling of the base; PLA top = ceiling or PETG interface; open only under screw and pilot holes and under the 0.3 gap along the walls): 1104 top faces; not touching: 0 []
- OK – ceilings over the bed carried by the supports (exact section areas, >= 85 %; open only the 0.2-0.3 edge strips along the walls): z 0.6: 701 of 773 mm² (91 %); z 3.2: 40 of 46 mm² (87 %); open strips wider than 0.34: 0.000 mm²
- OK – no ceiling over air without a support (layer by layer; besides the bottom chamfer steps and the signature only bridges <= 5 mm²): small bridges / slope steps 57.3 mm² in all; larger unsupported ceilings: []

## 3. Board C parts against the printed parts

- OK – board parts against base: 0 samples inside; smallest gap 0.30 mm at [94.5, 34.35, 3.09]
- OK – board parts against lid_inplace: 0 samples inside; smallest gap 0.15 mm at [94.91, 20.54, 7.11]
- OK – board parts against led_pipe_inplace: 0 samples inside; smallest gap 0.50 mm at [74.0, 24.45, 4.9]
- gate_grommet_inplace: no board part nearby
- OK – board parts against switch_cap_29: 0 samples inside; smallest gap 0.00 mm at [97.33, 28.37, 4.8]
- OK – board parts against seal_lip_inplace: 0 samples inside; smallest gap 0.18 mm at [95.1, 28.09, 4.02]
- pouch_tray_inplace: no board part nearby
- OK – USB-C cover grip on the J1 shell (interference <= 0.12): largest interference 0.100 mm at [96.33, 15.03, 5.22]
- OK – lid can be lowered straight down over the fitted board, grommet, TPU switch block and pouch tray: 0 of 198140 sample points have lid material below them

## 4. Pod seam: TPU lip ring

- lip ring 0.28 g TPU (flat print [45.4, 99.8, 2.8] mm); grommet 0.09 g
- OK – grommet against the base: overlap 0.000 mm³
- OK – USB cover against the base: overlap 0.000 mm³
- OK – seam closed by the lip all along the straight runs (lid, grommet and USB-C cover as printed 0.05 high: no PLA contact counts; seam zone up to 0.59 above the sill - the lever slot above the TPU block is closed by the switch cap, section 6): 576 sections normal to the ring (front/back every 1 mm, sides every 0.5 mm, ramps every 0.1, corners left out; 0 unusable []): 0 with a path from outside into the pod []; 10 closed without the lip as well
- OK – fin top pressed down by lid, grommet and USB-C cover: 0.15 as printed (0.05 high), 0.2 with the lid screwed down: 432 flat sections: interference 0.15-0.16 as printed (below 0.13 at []), 0.20-0.21 drawn
- OK – raised inner sill 0.4 above the sill top (option A: none at the back between the rear domes, x 55.6-93.0): 397 flat sections at 0.40-0.40, 35 without it ['back 56.34', 'back 57.34', 'back 58.34'] ... back 90.34
- OK – lid stepped back over the raised inner sill: >= 0.2 above it (0 only on the dome and boss pads and under the TPU grommet, checked by position): 432 sections, gap 0.00-0.60; 0 at 43 (all at pads/grommet: True) [('back', 55.3), ('front', 55.3), ('front', 56.3), ('plate side', 2.8)]; elsewhere < 0.2: []
- OK – lip still pressed on the ramps and their feet (lid, grommet, cover 0.05 high as printed; vertical overlap >= 0.08): 132 ramp sections: 0.11-0.16 (lowest at [(0.1129999999998379, 'plate side 93.31'), (0.11300000000000843, 'plate side 93.31'), (0.12627356640310516, 'right 25.81')]); normal to a 45° ramp the overlap is about 0.7 x this
- OK – fin cannot get pinched: swung inwards about its root (stopped where it meets the base) it reaches no lid/base crevice: 432 flat sections, swing 0-90° about 3 root points; pinch possible at 0 []
- OK – material under the groove >= 0.4 mm: min 0.79 at [96.6, 20.2], 5 % quantile 1.59, median 1.59
- OK – TPU block at the lever: y 27.65-32.35, top 0.4 under the lever (z 4.4 inside / 4.1 outside): block y 27.65-32.35, z 1.60-4.14 at x 97.08
- OK – lip ring printable flat (one height on the bed): no features < 0.42, every layer within 0.2 (45°) of the one below: 0 thin [], 13 layers, unsupported 0.000 mm², bed face z 0.00
- OK – lip ring: one closed ring on the bed: 1 piece(s) on the bed, 1 hole(s)
- OK – load-cell cable hole bottom 0-0.4 above the open channel floor: channel floor z 5.52, hole bottom z 5.80
- OK – grommet: no features < 0.42 mm (printed flange down): 0 []
- OK – grommet: no overhang > 45° (printed flange down): 0.24 mm²

## 5. Screws, feet, roll stops

- OK – fastener dummy complete: 8 pod screws, 14 feet, 2 roll-stop set screws, 0 cover screws
- OK – pod screw M2 x 10 countersunk at (55.62, 3.60): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 3.60): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (55.62, 96.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 96.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 58.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 80.50): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 8 countersunk at (55.23, 24.50): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-8), tip z 8.1, pilot end z 8.40, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (55.23, 50.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – foot at (91.0, 89.0) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (91.0, 40.5) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (89.0, 9.0) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (62.5, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (62.5, 45.5) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (62.5, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (40.5, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (40.5, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (30.0, 50.1) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-6.0, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-6.0, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-44.4, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-44.4, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-44.4, 50.1) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – feet clear of the screw heads (countersinks, foot recesses beside them): smallest gap 1.00 mm (foot at (89.0, 9.0))
- OK – every screw head inside the underside (pod, cover, load cell: >= 0.1 above z 0; the feet stand 1.9 proud, ~1.4 pressed): feet down to z -1.89, lowest head z 0.10: 1.99 mm above the table
- OK – roll stop M3 x 10 at (-30.0, 3.5): set screw z 1.85-11.85 (not below the underside), air to the plate 0.50 (set 0.5), thread 8.5 mm in the boss (top z 10.35), wall round the thread >= 1.58
- OK – roll stop M3 x 10 at (-30.0, 96.0): set screw z 1.85-11.85 (not below the underside), air to the plate 0.50 (set 0.5), thread 8.5 mm in the boss (top z 10.35), wall round the thread >= 1.58
- OK – no drip skirt: plate 2.0 above the rim (front, back, left): smallest gap plate -> base under the plate 2.00 mm at [-29.75, 4.8, 12.35]

## 6. Switch lever cap (TPU)

- OK – lever opening found (lid + TPU block): slot y 27.70-32.30, z 4.14-7.70
- OK – switch_cap_29: flange covers the slot by >= 0.1 (with the plug clearance it adds up to 0.2: 1.7 web between slot and USB-C opening), no overlap with the lid, clear of a 12.0 x 6.5 USB-C plug: flange beyond the slot edge >= 0.20 mm, overlap lid 0.000, gap to the plug 0.10 mm
- OK – switch_cap_31: flange covers the slot by >= 0.1 (with the plug clearance it adds up to 0.2: 1.7 web between slot and USB-C opening), no overlap with the lid, clear of a 12.0 x 6.5 USB-C plug: flange beyond the slot edge >= 0.10 mm, overlap lid -0.000, gap to the plug 2.10 mm
- OK – lever in the socket: lever 2.0 x 2.0 (KiCad model) in a 1.9 socket (0.05 interference per side), sticks out 2.67 mm, socket depth 3.6
- OK – cap printable (flange down): no features < 0.42, no overhang > 45°: 0 thin, overhang 0.08 mm²

## 7. Print checks (base bottom down, lid upside down)

- OK – sliced base and lid (0.2 layers, lid settled 0.05) do not overlap at the seam: largest overlap in one layer band 0.000 mm² at None
- OK – USB-C cover against the sliced base (dip ramps): largest overlap in one layer 0.000 mm²
- base: horizontal faces within 0.02 of a slicing plane (they print 0.1 higher or lower; fine where nothing mates): z 0.12, z 1.48, z 1.49, z 3.3, z 3.51, z 3.71, z 3.72, z 3.88, z 4.09, z 4.1, z 4.11, z 4.28, z 4.29, z 4.3, z 4.31, z 4.32, z 4.48, z 4.49, z 4.5, z 4.51, z 4.52
- OK – base: seam faces (sill, groove bottoms, wall bottoms) not on a slicing plane (0.2 layers, cut at mid-layer): 0.00 mm² at z []
- lid_inplace: horizontal faces within 0.02 of a slicing plane (they print 0.1 higher or lower; fine where nothing mates): z 11.55
- OK – lid_inplace: seam faces (sill, groove bottoms, wall bottoms) not on a slicing plane (0.2 layers, cut at mid-layer): 0.00 mm² at z []
- OK – base_pla: no features < 0.42 mm that the whole base does not have (each material on its own): 0 []
- OK – base_petg: no features < 0.42 mm that the whole base does not have (each material on its own): 0 []
- OK – base: no new features < 0.42 mm (vs v26): 0 []
- base: overhang faces > 45° 1264 mm² in total; new compared with v26: 0.00 mm² []
- OK – lid_inplace: no new features < 0.42 mm (vs v26): 0 []
- lid_inplace: overhang faces > 45° 692 mm² in total; new compared with v26: 0.00 mm² []
- usb_cover: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)
- touch_frame: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)
- oled_clamp: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)
- switch_cap: 0 spots < 0.42 mm []; overhang > 45° 0.08 mm² (print orientation of the export)
- pouch_tray: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)

# Option B (cell under the plate)

## 1. Printed parts closed (watertight)

- OK – all printed parts watertight: 25 parts, not closed: []
- OK – no zero-volume sheets in the printed parts (closed shells of no thickness pass the watertight test): parts with sheets: []

## 2. Overlaps (manifold booleans, mm³)

| A | B | overlap | |
|---|---|---|---|
| base | seal_lip_inplace | 0.344 | TPU block of the lip ring 0.05 per side in the sill notch |
| lid_inplace | usb_cover_inplace | 4.691 | USB cover 0.1 press fit on the sides and the top of the opening |
| lid_inplace | seal_lip_inplace | 31.725 | lip fin drawn unbent 0.2 into the lid underside (section 4) + TPU block 0.05 per side in the lever opening |
| lid_inplace | gate_grommet_inplace | 1.961 | grommet 0.05 interference in the notch |
| usb_cover_inplace | seal_lip_inplace | 1.640 | lip fin drawn unbent 0.2 into the cover bottom (section 4) |
| seal_lip_inplace | gate_grommet_inplace | 0.882 | lip fin drawn unbent 0.2 into the grommet bottom (section 4) |
| lid_inplace | frames_inplace | 2.240 | snap nubs of the touch frames |
| base | d_screws | 5.209 | board screws M2 x 3 in their pilots |
| base | d_fasteners | 61.484 | M3 roll-stop threads in the 2.5 pilots, M2 x 6 cover-screw threads |
| lid_inplace | d_oled | 1.175 | dummy glass 0.01 mm into the lip |
| lid_inplace | d_fasteners | 45.147 | M2 x 10 threads in the 1.7 lid pilots |
| switch_cap_29 | d_switch | 12.609 | d_switch is the lever travel envelope (lever fit: section 6) |
| switch_cap_31 | d_switch | 12.609 | d_switch is the lever travel envelope (lever fit: section 6) |
| bp_gasket_inplace | d_fasteners | 5.749 | M2 shanks through the d 1.5 punched gasket holes (the sponge stretches) |
- OK – no unexpected overlaps: 156 pairs, all others 0; unexpected []
- OK – screw heads (incl. the load-cell cap heads) and feet against the printed parts: overlap 0.000 mm³

## 2a. PETG block in the PLA base (one print job, two nozzles)

- OK – PLA/PETG split clean: no non-manifold edges that the whole base does not have: non-manifold edges not in the base: base_pla 0, base_petg 0 (base itself 124)
- OK – base_pla + base_petg = base, no overlap: PLA 48943 + PETG 323 = 49266 mm³ (base 49266), overlap 0.000
- OK – material between the cap heads and the load cell is PETG: smallest PETG share in the clamp ring 100.0 %
- OK – layer joint under the clamp layer: PETG round the head recess >= 1.4 wide (recess edge to the block's outside): narrowest 1.41 mm (layer pairs z 2.9-3.9, 8 hole outlines: head recesses and screw holes)
- OK – PETG block held by its shape: PLA walls on its top edge on both sides and at the +x end, PLA beside it down to the floor, PLA floor under it: block top under PLA 21 / 23 mm² (-y / +y half), 11 mm² at the +x end; band 0.05-0.7 beside the block at z 1.6 / 2.35 / 3.5 (except its -x end face; B: back flange below z 2.0) PLA >= 100 %; block bottom (87 mm²) on PLA 100 % (not bonded; the head recess is open below)

## 2b. Built-in supports (Support_PLA + Support_interface_PETG; slicer supports off)

- OK – supports do not overlap the base or each other: overlap 0.0000 mm³
- OK – every support can be pulled out downwards (swept down 12 mm: no contact with the base): overlap of the swept supports 0.0000 mm³
- OK – first layer of the supports is PLA (the PETG interface starts at z 0.2): PLA from z 0.00, PETG from z 0.20
- OK – side gaps to the walls: >= 0.3 to a wall of the same material (it would weld), >= 0.2 to the other one (no bond): PLA support to PLA wall 0.299 at (19.8, 49.4, 1.3); PLA support to PETG wall 0.199 at (19.8, 49.4, 2.9); PETG support to PLA wall 0.199 at (91.0, 89.0, 0.3); PETG support to PETG wall 0.300 at (16.5, 77.5, 1.7)
- OK – first layer of the supports >= 0.4 from the base (squish and a wider first line must not close the gap): 0.399 mm
- OK – no support feature < 0.42 mm in any layer: 0 []
- OK – support tops reach what they carry (interface top = ceiling of the base; PLA top = ceiling or PETG interface; open only under screw and pilot holes and under the 0.3 gap along the walls): 1717 top faces; not touching: 0 []
- OK – ceilings over the bed carried by the supports (exact section areas, >= 85 %; open only the 0.2-0.3 edge strips along the walls): z 0.6: 651 of 717 mm² (91 %); z 2.0: 361 of 407 mm² (89 %); z 3.2: 40 of 46 mm² (87 %); z 9.8: 1883 of 1919 mm² (98 %); open strips wider than 0.34: 0.000 mm²
- OK – no ceiling over air without a support (layer by layer; besides the bottom chamfer steps and the signature only bridges <= 5 mm²): small bridges / slope steps 131.9 mm² in all; larger unsupported ceilings: []

## 3. Board C parts against the printed parts

- OK – board parts against base: 0 samples inside; smallest gap 0.30 mm at [94.5, 34.35, 3.09]
- OK – board parts against lid_inplace: 0 samples inside; smallest gap 0.15 mm at [94.91, 20.54, 7.11]
- OK – board parts against led_pipe_inplace: 0 samples inside; smallest gap 0.50 mm at [74.0, 24.45, 4.9]
- gate_grommet_inplace: no board part nearby
- OK – board parts against switch_cap_29: 0 samples inside; smallest gap 0.00 mm at [97.33, 28.37, 4.8]
- OK – board parts against seal_lip_inplace: 0 samples inside; smallest gap 0.18 mm at [95.1, 28.09, 4.02]
- OK – USB-C cover grip on the J1 shell (interference <= 0.12): largest interference 0.100 mm at [96.33, 15.03, 5.22]
- OK – lid can be lowered straight down over the fitted board, grommet, TPU switch block: 0 of 179038 sample points have lid material below them

## 4. Pod seam: TPU lip ring

- lip ring 0.28 g TPU (flat print [45.4, 99.8, 2.8] mm); grommet 0.16 g
- OK – grommet against the base: overlap -0.000 mm³
- OK – USB cover against the base: overlap 0.000 mm³
- OK – seam closed by the lip all along the straight runs (lid, grommet and USB-C cover as printed 0.05 high: no PLA contact counts; seam zone up to 0.59 above the sill - the lever slot above the TPU block is closed by the switch cap, section 6): 576 sections normal to the ring (front/back every 1 mm, sides every 0.5 mm, ramps every 0.1, corners left out; 0 unusable []): 0 with a path from outside into the pod []; 19 closed without the lip as well
- OK – fin top pressed down by lid, grommet and USB-C cover: 0.15 as printed (0.05 high), 0.2 with the lid screwed down: 432 flat sections: interference 0.15-0.16 as printed (below 0.13 at []), 0.20-0.21 drawn
- OK – raised inner sill 0.4 above the sill top: 432 flat sections at 0.40-0.40, 0 without it []
- OK – lid stepped back over the raised inner sill: >= 0.2 above it (0 only on the dome and boss pads and under the TPU grommet, checked by position): 432 sections, gap 0.00-0.20; 0 at 53 (all at pads/grommet: True) [('back', 55.3), ('back', 56.3), ('front', 55.3), ('front', 56.3)]; elsewhere < 0.2: []
- OK – lip still pressed on the ramps and their feet (lid, grommet, cover 0.05 high as printed; vertical overlap >= 0.08): 132 ramp sections: 0.11-0.16 (lowest at [(0.1129999999998379, 'plate side 93.31'), (0.11300000000000843, 'plate side 93.31'), (0.12627356640310516, 'right 25.81')]); normal to a 45° ramp the overlap is about 0.7 x this
- OK – fin cannot get pinched: swung inwards about its root (stopped where it meets the base) it reaches no lid/base crevice: 432 flat sections, swing 0-90° about 3 root points; pinch possible at 0 []
- OK – material under the groove >= 0.4 mm: min 0.79 at [96.6, 20.2], 5 % quantile 1.59, median 1.59
- OK – TPU block at the lever: y 27.65-32.35, top 0.4 under the lever (z 4.4 inside / 4.1 outside): block y 27.65-32.35, z 1.60-4.14 at x 97.08
- OK – lip ring printable flat (one height on the bed): no features < 0.42, every layer within 0.2 (45°) of the one below: 0 thin [], 13 layers, unsupported 0.000 mm², bed face z 0.00
- OK – lip ring: one closed ring on the bed: 1 piece(s) on the bed, 1 hole(s)
- OK – load-cell cable hole bottom 0-0.4 above the open channel floor: channel floor z 5.52, hole bottom z 5.80
- OK – battery tunnel ends in the grommet hole: tunnel mouth z 6.40-8.66, hole bottom z 5.80
- OK – grommet: no features < 0.42 mm (printed flange down): 0 []
- OK – grommet: no overhang > 45° (printed flange down): 0.45 mm²

## 5. Screws, feet, roll stops

- OK – fastener dummy complete: 8 pod screws, 13 feet, 2 roll-stop set screws, 7 cover screws
- OK – pod screw M2 x 10 countersunk at (55.62, 3.60): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 3.60): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (55.62, 96.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 96.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 58.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (93.03, 80.50): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 8 countersunk at (55.23, 24.50): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-8), tip z 8.1, pilot end z 8.40, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – pod screw M2 x 10 countersunk at (55.23, 50.00): thread wall in the lid (from d 2.0) >= 1.59 mm (z 5-10), tip z 10.1, pilot end z 11.00, countersink wall at z 0.65 carries the head cone: 4.27 of 4.27 mm², hole clear inside r 1.3
- OK – foot at (91.0, 89.0) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (91.0, 40.5) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (89.0, 9.0) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (62.5, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (62.5, 45.5) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (62.5, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (40.5, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (30.0, 48.5) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-16.0, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-6.0, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-44.4, 93.4) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-44.4, 6.8) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – foot at (-44.4, 50.1) stands on full material: 0.00 mm² of the d 8.0 foot face not on material at z 0.65 (recess ceiling z 0.6)
- OK – feet clear of the screw heads (countersinks, foot recesses beside them): smallest gap 1.00 mm (foot at (89.0, 9.0))
- OK – every screw head inside the underside (pod, cover, load cell: >= 0.1 above z 0; the feet stand 1.9 proud, ~1.4 pressed): feet down to z -1.89, lowest head z 0.10: 1.99 mm above the table
- OK – roll stop M3 x 10 at (-30.0, 3.5): set screw z 1.85-11.85 (not below the underside), air to the plate 0.50 (set 0.5), thread 8.5 mm in the boss (top z 10.35), wall round the thread >= 1.58
- OK – roll stop M3 x 10 at (-30.0, 96.0): set screw z 1.85-11.85 (not below the underside), air to the plate 0.50 (set 0.5), thread 8.5 mm in the boss (top z 10.35), wall round the thread >= 1.58
- OK – no drip skirt: plate 2.0 above the rim (front, back, left): smallest gap plate -> base under the plate 2.00 mm at [-29.75, 4.8, 12.35]
- OK – cover screw M2 x 6 countersunk at (28.5, 56.8): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40
- OK – cover screw M2 x 6 countersunk at (44.0, 56.8): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40
- OK – cover screw M2 x 6 countersunk at (-8.1, 96.2): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40
- OK – cover screw M2 x 6 countersunk at (19.6, 96.2): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40
- OK – cover screw M2 x 6 countersunk at (46.0, 96.2): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40
- OK – cover screw M2 x 6 countersunk at (-8.1, 70.0): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40
- OK – cover screw M2 x 6 countersunk at (-8.1, 85.0): pilot top 7.40 (tip 6.1, 6.7 with the foam crushed), material above 3.80, thread wall >= 1.40

## 6. Switch lever cap (TPU)

- OK – lever opening found (lid + TPU block): slot y 27.70-32.30, z 4.14-7.70
- OK – switch_cap_29: flange covers the slot by >= 0.1 (with the plug clearance it adds up to 0.2: 1.7 web between slot and USB-C opening), no overlap with the lid, clear of a 12.0 x 6.5 USB-C plug: flange beyond the slot edge >= 0.20 mm, overlap lid 0.000, gap to the plug 0.10 mm
- OK – switch_cap_31: flange covers the slot by >= 0.1 (with the plug clearance it adds up to 0.2: 1.7 web between slot and USB-C opening), no overlap with the lid, clear of a 12.0 x 6.5 USB-C plug: flange beyond the slot edge >= 0.10 mm, overlap lid -0.000, gap to the plug 2.10 mm
- OK – lever in the socket: lever 2.0 x 2.0 (KiCad model) in a 1.9 socket (0.05 interference per side), sticks out 2.67 mm, socket depth 3.6
- OK – cap printable (flange down): no features < 0.42, no overhang > 45°: 0 thin, overhang 0.08 mm²

## 7. Print checks (base bottom down, lid upside down)

- OK – sliced base and lid (0.2 layers, lid settled 0.05) do not overlap at the seam: largest overlap in one layer band 0.000 mm² at None
- OK – USB-C cover against the sliced base (dip ramps): largest overlap in one layer 0.000 mm²
- base: horizontal faces within 0.02 of a slicing plane (they print 0.1 higher or lower; fine where nothing mates): z 0.12, z 1.48, z 1.49, z 3.28, z 3.3, z 3.48, z 3.5, z 3.51, z 3.52, z 3.7, z 3.71, z 3.72, z 3.91, z 4.09, z 4.1, z 4.11, z 4.28, z 4.3, z 4.31, z 4.32, z 4.48, z 4.49, z 4.5, z 4.51, z 4.52
- OK – base: seam faces (sill, groove bottoms, wall bottoms) not on a slicing plane (0.2 layers, cut at mid-layer): 0.00 mm² at z []
- lid_inplace: horizontal faces within 0.02 of a slicing plane (they print 0.1 higher or lower; fine where nothing mates): z 11.55
- OK – lid_inplace: seam faces (sill, groove bottoms, wall bottoms) not on a slicing plane (0.2 layers, cut at mid-layer): 0.00 mm² at z []
- OK – base_pla: no features < 0.42 mm that the whole base does not have (each material on its own): 0 []
- OK – base_petg: no features < 0.42 mm that the whole base does not have (each material on its own): 0 []
- OK – base: no new features < 0.42 mm (vs v26): 0 []
- base: overhang faces > 45° 3551 mm² in total; new compared with v26: 0.00 mm² []
- OK – lid_inplace: no new features < 0.42 mm (vs v26): 0 []
- lid_inplace: overhang faces > 45° 692 mm² in total; new compared with v26: 0.00 mm² []
- usb_cover: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)
- touch_frame: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)
- oled_clamp: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)
- switch_cap: 0 spots < 0.42 mm []; overhang > 45° 0.08 mm² (print orientation of the export)
- bp_cover: 0 spots < 0.42 mm []; overhang > 45° 0.00 mm² (print orientation of the export)

## 8. Option B: cell, cover, gasket, tunnel

| A | B | overlap mm³ | smallest gap mm | at |
|---|---|---|---|---|
| d_batt | base | 0.000 | 0.10 | [49.65, 69.69, 7.27] |
| d_batt | bp_cover | 0.000 | 0.00 | [-2.05, 92.76, 1.4] |
| bp_cover | base | 0.000 | 0.15 | [41.48, 57.31, 0.72] |
| bp_gasket_inplace | base | 0.000 | 0.00 | [13.97, 94.66, 2.0] |
| bp_gasket_inplace | bp_cover | 0.000 | 0.00 | [49.4, 93.8, 1.4] |
| plate_dummy | base | 0.000 | 1.00 | [-9.06, 65.38, 10.97] |
| d_cell | base | 0.000 | 0.00 | [18.55, 44.8, 4.61] |
| bp_tunnel | lid_inplace | 0.000 | 1.10 | [51.22, 38.0, 6.4] |
| d_batt | lid_inplace | 0.000 | 1.68 | [49.65, 69.69, 7.27] |
| d_cellheads | bp_cover | 0.000 | 2.20 | [19.81, 55.15, 0.22] |
| bp_tunnel | bp_cover | 0.000 | 0.76 | [47.15, 62.1, 3.4] |
- OK – cell, cover, gasket, tunnel: no overlaps: see table
- OK – plate (incl. hill) >= 1.0 above the hump: 1.00 mm
- OK – load-cell M3 heads >= 0.3 from the cover: 2.20 mm
- OK – air above the cell 0.3-0.6 mm (803450 dummy incl. its thickness tolerance), skin above >= 1.4: cell top z 9.40, pocket ceiling z 9.80, skin 1.40 mm
- OK – cover gasket: one closed band with 7 screw holes + the pocket opening: 1 piece(s), 8 holes
- OK – cover gasket: every strip >= 0.9 mm (cut by hand): 0.14 mm² lost by a 0.45 opening
- OK – no opening through the base under the cover (z 2.25): 0 []
- tunnel section 2.6 x 0.7 + 50° roof: 2 wires (d 1.0, d 1.0) fit: True (smallest air to the wall 0.00, between wires 0.00 mm)
- tunnel section 2.6 x 0.7 + 50° roof: 4 wires (d 1.0, d 1.0, d 0.5, d 0.5) fit: True (smallest air to the wall 0.00, between wires 0.00 mm)
- OK – tunnel takes 2 x d 1.0 (cell) + 2 x d 0.5 (NTC pair): wire centres placed on the floor / above

Result: PASS
