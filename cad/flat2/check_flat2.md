# Checks of the flat2 concept

```
== bodies
ok    shell  [watertight True, bodies 1, 30.6 cm3]
ok    shell_pla  [watertight True, bodies 1, 30.4 cm3]
ok    block  [watertight True, bodies 1, 0.2 cm3]
ok    bottom  [watertight True, bodies 1, 14.9 cm3]
ok    lid  [watertight True, bodies 1, 0.5 cm3]
ok    shutter  [watertight True, bodies 1, 0.0 cm3]
ok    cradle  [watertight True, bodies 1, 0.1 cm3]
ok    bezel  [watertight True, bodies 1, 1.2 cm3]
-> bodies: PASS
board model: 221 boxes, x -49.43..-9.20 y -13.40..40.20 z 2.20..9.05
== collisions in place
ok    shell between z 0 and the plate top  [z 0.05..14.04]
      131 pairs tested
      gap board - shell: 0.00
      gap board - bottom: 0.55
      gap board - lid: 0.39
      gap board - display: 0.60
      gap battery - shell: 0.30
      gap battery - bottom: 0.00
      gap alu plate - shell: 0.55
      gap board - battery: 11.10
      gap cell - shell: 0.16
      USB socket: cradle 0.08, wall hole 0.05
      gap antenna - display 2.91, - plate screws 7.27, - lid screws 42.20, - alu plate 8.54, - key T 2.60, - battery 23.13
-> places: PASS
== assembly paths
ok    display: up 0.9 back past the ledge, forward, up  [56 poses, worst 0.000 mm3]
ok    lid: up 1.3 right and 1.3 back, forward, up, left into the hook  [60 poses, worst 0.000 mm3]
ok    key T: up 4.2 beside and 1.5 back, forward, then slanting into place  [51 poses, worst 0.000 mm3]
ok    key P: up 4.2 beside and 1.5 back, forward, then slanting into place  [51 poses, worst 0.000 mm3]
ok    board with shutter: up 6.0 right of its place, 6.0 left (0.15 low), up  [73 poses, worst 0.000 mm3]
ok    switch in its rear position  [-0.000 mm3]
ok    battery from below  [24 poses, worst 0.000 mm3]
ok    bottom plate with the USB cradle swings in on its front tabs  [11 poses, worst 0.000 mm3]
-> paths: PASS
== tightness: which openings lead into the dry bay
ok    everything closed: bay separate from the outside and from the wet trough
      open only here -> bay reached: display window (glued glass): True
      open only here -> bay reached: USB-C hole: True
      open only here -> bay reached: switch slot: True
      open only here -> bay reached: load-cell cable hole: True
-> tight: PASS
== thin walls (per 0.2 layer, printed upside down)
  shell < 0.42: 0 spots
  shell < 0.8: 2 spots
      x -49.3 y 8.6  z 3.6..7.0  max 1.5 mm2/layer
      x -49.5 y 9.1  z 2.8..7.4  max 0.7 mm2/layer
  bottom < 0.8: 0 spots
  lid < 0.8: 0 spots
  cradle < 1.2: 0 spots
  skins (vertical) < 1.15:
      0.5-0.7: 1219 rays, x -46..46 y -18..-3 z from 12.2; e.g. [(np.float64(0.6), np.float64(-46.3), np.float64(-17.7), np.float64(12.2)), (np.float64(0.6), np.float64(-46.3), np.float64(-17.0), np.float64(12.2)), (np.float64(0.6), np.float64(-46.3), np.float64(-16.3), np.float64(12.2))]
      0.7-0.95: 33 rays, x -45..-11 y -18..33 z from 10.3; e.g. [(np.float64(0.7), np.float64(-35.3), np.float64(-17.7), np.float64(12.1)), (np.float64(0.7), np.float64(-35.3), np.float64(-17.0), np.float64(12.1)), (np.float64(0.7), np.float64(-35.3), np.float64(-16.3), np.float64(12.1))]
      0.95-1.15: 530 rays, x -47..35 y -18..39 z from 1.8; e.g. [(np.float64(1.0), np.float64(-31.7), np.float64(-17.7), np.float64(1.8)), (np.float64(1.0), np.float64(-30.9), np.float64(-17.7), np.float64(1.8)), (np.float64(1.0), np.float64(-30.2), np.float64(-17.7), np.float64(1.8))]
-> thin: PASS
== screws and feet
ok    material between a foot recess and a countersink  [2.40 mm]
      screw heads: lowest point z 0.30, load-cell screw heads z 0.20; feet reach z -2.14 (rim z 0)
-> screws: PASS
== layer grid (0.2 from the top face)
      horizontal faces off the grid (print height: mm2): {np.float64(3.75): np.float64(6.0), np.float64(5.05): np.float64(3.5), np.float64(5.28): np.float64(7.8), np.float64(6.65): np.float64(8.3), np.float64(6.95): np.float64(13.2), np.float64(7.05): np.float64(28.1), np.float64(7.7): np.float64(5.3), np.float64(8.55): np.float64(4.6), np.float64(9.05): np.float64(22.0), np.float64(9.25): np.float64(4.0), np.float64(9.55): np.float64(48.2), np.float64(10.3): np.float64(5.3), np.float64(11.35): np.float64(8.3), np.float64(12.18): np.float64(7.8), np.float64(12.3): np.float64(39.8)}
      load-cell seat (tilted 0.34 deg): print height 9.414..9.445
      seat corner heights: [np.float64(9.42), np.float64(9.43), np.float64(9.44), np.float64(9.45)]
-> grid: PASS
== printed upside down: ceilings (flatter than 45 deg) that no support from the bed can reach
      ceilings in all 11098 mm2 (nearly all outside, under the weighing plate)
      bridge 1.4 wide, 12 mm2, z 3.3, x -49.8..-48.4 y -1.3..7.7
      bridge 1.4 wide, 3 mm2, z 7.1, x -20.9..-19.5 y -17.6..-15.2
      bridge 1.2 wide, 5 mm2, z 3.7, x -50.4..-49.2 y 11.8..15.6
ok    no inner bridge wider than 5 mm
-> printing: PASS
```
