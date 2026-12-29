# v27 wall check (structural walls >= 1.4 mm)

Tool: `cad/pod/tools/check_walls.py` (LIMIT 1.4; TPU parts LIMIT 0.8: flexible parts; the switch-cap socket walls are 1.4 all the same;
TPU lip ring LIMIT 0.42: it is a seal, only printability counts), allow list `cad/pod/tools/walls_allow_v27.json`.
Every part is cut every 0.2 mm in z and every 0.5 mm in x and y; material removed by a morphological opening with a
1.4 mm disk is a wall thinner than 1.4 mm. Its local thickness (largest inscribed disk, raster 0.04 mm, median over
the piece) is reported. Clusters inside an allow box (with at least the box's minimum thickness) are "classified":
features that carry no load and need not keep a shape (seal lips, skins, snap hooks, nubs) or single-slice tangent
cuts of round or leaning features. Everything else would be "open" and has to be fixed.

The base is printed in two materials: the PLA part (`base_pla`, with the PLA signature) and the PETG load-cell block
(`base_petg`) are checked each on its own, because PLA and PETG do not bond: a wall only counts in one material.

**Result: 0 open clusters in every part of both options.** Base and lid are checked together with their
second-colour parts (signature, logo/buttons, light pipe), as printed.

Sections every 0.2 mm in z and 0.5 mm in x and y; flagged = removed by an opening with a 1.4 mm disk (lip ring 0.42, other TPU 0.8), pieces >= 0.3 mm thick. Axes: z = seen in a print layer (side wall), x/y = seen in a vertical section (floor, ceiling, rib).

## Option A: base_pla.3mf + base_sign.3mf: 0 open, 50 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.44 | 51.0, 43.5, 5.5 | 51.0…51.0 | 43.5…43.5 | 5.5…5.5 | z | 1 | single slice: rising floor of the open cable channel |
| 1 | 0.52 | 97.1, 18.6, 0.9 | 52.3…97.2 | -0.6…47.0 | 0.5…2.7 | xyz | 266 | USB-C dip: raised inner sill (v27, 0.93 wide, 0.54 between the J1 shell-leg pockets; 0.4 high) beside the 0.8 groove floor of the dip; the stop for the TPU lip fin, loaded only by the TPU cover; groove floor under the USB-C opening: 0.8 under a 1.3 wide notch in the 1.6 floor (the plug needs the dip), loaded only by the TPU cover; groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; groove step: inner groove lip beside the notch for the TPU switch block (0.76 x 0.8 high, 4.7 long, on the 1.6 floor); locates the TPU block and takes only its 0.05 press fit (the lever opening has no lid wall above it); pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure; raised inner sill under the board edge (v27): 0.93 wide, 0.4 high, its top is the board underside; the stop for the TPU lip fin, no load; seal lip: outer lip of the seam groove (0.55 x 0.8); positions the TPU lip ring and carries the lid wall in compression (v27: the lid stands only on this rib and the screw pads; short, supported along its whole length); the hard stops are the screw pads under the domes and bosses |
| 2 | 0.52 | 97.1, 64.3, 1.7 | 52.3…97.2 | 32.5…100.1 | 1.4…2.3 | xyz | 228 | seal lip: outer lip of the seam groove (0.55 x 0.8); positions the TPU lip ring and carries the lid wall in compression (v27: the lid stands only on this rib and the screw pads; short, supported along its whole length); the hard stops are the screw pads under the domes and bosses |
| 3 | 0.52 | 58.3, 16.0, 0.3 | 57.8…59.3 | 15.6…16.6 | 0.3…0.3 | xy | 7 | blind-hole cap under a board-post pilot (M2 x 3 needs the depth) |
| 4 | 0.52 | 57.8, 31.0, 0.3 | 57.8…58.8 | 30.6…31.6 | 0.3…0.3 | xy | 6 | blind-hole cap under a board-post pilot (M2 x 3 needs the depth) |
| 5 | 0.52 | 91.3, 48.5, 0.3 | 90.8…92.3 | 48.0…49.0 | 0.3…0.3 | xy | 7 | blind-hole cap under a board-post pilot (M2 x 3 needs the depth) |
| 6 | 0.60 | -11.7, 6.8, 3.0 | -11.7…-11.7 | 6.8…6.8 | 3.0…3.0 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 7 | 0.60 | -11.7, 93.4, 2.2 | -11.7…-11.7 | 93.4…93.4 | 2.2…2.2 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 8 | 0.60 | 34.8, 6.8, 3.0 | 34.8…34.8 | 6.8…6.8 | 3.0…3.0 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 9 | 0.60 | 34.8, 93.4, 2.2 | 34.8…34.8 | 93.4…93.4 | 2.2…2.2 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 10 | 0.76 | 50.8, 22.4, 10.3 | 50.8…50.8 | 22.4…22.4 | 10.3…10.3 | z | 1 | single slice: sloped top of the rim under the plate edge |
| 11 | 0.76 | 50.8, 71.4, 10.3 | 50.8…50.8 | 71.4…71.4 | 10.3…10.3 | z | 1 | single slice: sloped top of the rim under the plate edge |
| 12 | 0.84 | 65.0, 57.2, 2.5 | 63.3…66.8 | 57.2…57.3 | 2.5…3.9 | xz | 16 | cell stop lug 0.9 x 4.0 x 1.65: room between the board edge (y 56.5) and the cell (57.7) is 1.2; loaded only by the ~20 g cell |
| 13 | 0.84 | 83.0, 57.2, 2.5 | 81.3…84.8 | 57.2…57.3 | 2.5…3.9 | xz | 16 | cell stop lug 0.9 x 4.0 x 1.65: room between the board edge (y 56.5) and the cell (57.7) is 1.2; loaded only by the ~20 g cell |
| 14 | 0.84 | 53.6, 24.6, 4.1 | 53.6…53.8 | 23.6…25.1 | 3.9…4.9 | yz | 10 | inner groove lip on the plate-side rise beside the clearance hole of a side-wall screw (0.85 x 0.8, in compression under the lid boss); raised inner sill (v27): 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the raised screw pads and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers); on the plate-side rise beside the boss pads |
| 15 | 0.84 | 53.6, 50.0, 4.0 | 53.6…53.8 | 49.0…50.5 | 3.9…4.9 | yz | 10 | inner groove lip on the plate-side rise beside the clearance hole of a side-wall screw (0.85 x 0.8, in compression under the lid boss); raised inner sill (v27): 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the raised screw pads and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers); on the plate-side rise beside the boss pads |
| 16 | 0.87 | 91.7, 5.4, 0.1 | 91.7…91.8 | 5.2…5.4 | 0.1…0.5 | z | 3 | rim between the pod screw counterbore (93.0, 3.6) and the foot recess (89, 9): 0.6-0.9 high, carries no load (head load goes straight up into the lid dome) |
| 17 | 0.92 | 95.0, 50.6, 1.7 | 95.0…95.0 | 49.5…51.5 | 1.7…2.7 | yz | 11 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill under the board edge (v27): 0.93 wide, 0.4 high, its top is the board underside; the stop for the TPU lip fin, no load |
| 18 | 0.92 | 58.6, 13.6, 2.2 | 58.6…58.6 | 13.6…13.6 | 2.2…2.2 | y | 1 | single slice: tangent cut of a board post |
| 19 | 0.92 | 58.3, 28.6, 2.2 | 58.3…58.3 | 28.6…28.6 | 2.2…2.2 | y | 1 | single slice: tangent cut of a board post |
| 20 | 0.92 | 91.5, 46.0, 2.2 | 91.5…91.5 | 46.0…46.0 | 2.2…2.2 | y | 1 | single slice: tangent cut of a board post |
| 21 | 1.00 | 91.3, 89.0, 1.1 | 91.3…92.8 | 85.0…93.6 | 0.1…1.1 | xyz | 22 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure; rim between the pod screw counterbore (93.0, 96) and the foot recess (91, 89), 0.6 high, carries no load |
| 22 | 1.00 | 90.9, 25.1, 1.5 | 90.9…90.9 | 25.1…25.1 | 1.5…1.5 | z | 1 | web between THT lead pockets, 0.2 high |
| 23 | 1.00 | -38.9, 5.6, 4.5 | -38.9…-38.9 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 24 | 1.00 | -11.5, 5.6, 4.5 | -11.5…-11.5 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 25 | 1.00 | -0.5, 5.6, 4.5 | -0.5…-0.5 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 26 | 1.00 | 35.0, 5.6, 4.5 | 35.0…35.0 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 27 | 1.00 | 58.8, 6.8, 1.1 | 58.3…66.3 | 3.5…10.6 | 1.1…1.1 | xy | 32 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 28 | 1.00 | 58.8, 45.5, 1.1 | 58.3…66.3 | 41.5…49.5 | 1.1…1.1 | xy | 34 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 29 | 1.00 | 85.3, 9.0, 1.1 | 84.8…92.8 | 5.0…13.1 | 1.1…1.1 | xy | 34 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 30 | 1.00 | 91.0, 36.5, 1.1 | 90.9…91.0 | 36.5…38.0 | 1.1…1.1 | y | 4 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 31 | 1.00 | 91.0, 43.0, 1.1 | 91.0…91.0 | 43.0…44.5 | 1.1…1.1 | y | 4 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 32 | 1.08 | -18.2, 49.5, 2.7 | -18.2…-18.2 | 49.5…49.5 | 2.7…2.7 | x | 1 | single slice: tangent cut of the overload-stop boss |
| 33 | 1.16 | 55.9, 97.7, 2.5 | 55.3…56.3 | 97.1…97.8 | 1.7…2.7 | xz | 9 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 34 | 1.16 | 39.7, 43.0, 7.6 | 38.3…40.8 | 43.0…43.2 | 7.5…7.6 | xy | 7 | snap hook of the load-cell cable clip (flexes by design) |
| 35 | 1.16 | 92.3, 97.1, 2.4 | 92.3…93.3 | 97.1…97.8 | 2.1…2.4 | x | 3 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor |
| 36 | 1.24 | 53.8, 3.5, 2.1 | 53.4…53.8 | 3.5…4.0 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 37 | 1.24 | 53.8, 96.0, 2.2 | 53.4…53.8 | 95.5…96.0 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 38 | 1.24 | 94.8, 96.0, 2.2 | 94.6…94.8 | 95.5…96.9 | 1.7…2.7 | yz | 9 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 39 | 1.24 | 94.8, 80.5, 2.1 | 94.8…95.2 | 80.0…80.5 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 40 | 1.24 | 94.8, 58.0, 2.1 | 94.8…95.2 | 57.5…58.0 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 41 | 1.24 | 92.8, 1.8, 2.2 | 92.8…94.8 | 1.8…4.0 | 1.7…2.7 | xyz | 11 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 42 | 1.24 | 55.8, 1.8, 2.3 | 55.3…55.8 | 1.4…1.8 | 1.7…2.7 | xz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 43 | 1.24 | -14.7, 46.0, 2.5 | -14.7…-14.7 | 46.0…46.0 | 2.5…2.5 | y | 1 | single slice: tangent cut of the overload-stop boss |
| 44 | 1.32 | -49.2, 6.7, 0.1 | -49.2…-49.2 | 6.7…6.7 | 0.1…0.1 | z | 1 | foot recess rim beside the bottom chamfer (left foot, ring wall 0.6 high between the d 8.4 recess and the chamfered edge; carries no load) |
| 45 | 1.32 | -49.2, 50.0, 0.1 | -49.2…-49.2 | 50.0…50.0 | 0.1…0.1 | z | 1 | foot recess rim beside the bottom chamfer (left foot, ring wall 0.6 high between the d 8.4 recess and the chamfered edge; carries no load) |
| 46 | 1.32 | -49.2, 93.3, 0.1 | -49.2…-49.2 | 93.3…93.3 | 0.1…0.1 | z | 1 | foot recess rim beside the bottom chamfer (left foot, ring wall 0.6 high between the d 8.4 recess and the chamfered edge; carries no load) |
| 47 | 1.32 | -33.2, 3.5, 7.5 | -33.2…-33.2 | 3.5…3.5 | 7.5…7.5 | x | 1 | single section: tangent cut at the outer edge of a roll-stop boss (d 6.5 round the M3 thread: wall >= 1.58 in every layer) |
| 48 | 1.32 | -33.2, 96.0, 7.5 | -33.2…-33.2 | 96.0…96.0 | 7.5…7.5 | x | 1 | single section: tangent cut at the outer edge of a roll-stop boss (d 6.5 round the M3 thread: wall >= 1.58 in every layer) |
| 49 | 1.32 | 39.7, 45.0, 7.7 | 39.7…39.7 | 45.0…45.0 | 7.7…7.7 | y | 1 | snap hook of the load-cell cable clip (flexes by design) |


Open findings: 0

## Option B: base_pla.3mf + base_sign.3mf: 0 open, 53 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.36 | -7.9, 93.5, 1.0 | -7.9…-7.9 | 93.5…93.5 | 1.0…1.0 | y | 1 | single slice: sliver of base in the corner where a battery-cover screw ear meets the cover recess (z 1.0, inside the recess wall) |
| 1 | 0.44 | 51.0, 43.5, 5.5 | 51.0…51.0 | 43.5…43.5 | 5.5…5.5 | z | 1 | single slice: rising floor of the open cable channel |
| 2 | 0.52 | 97.1, 18.6, 0.9 | 52.3…97.2 | -0.6…47.0 | 0.5…2.7 | xyz | 266 | USB-C dip: raised inner sill (v27, 0.93 wide, 0.54 between the J1 shell-leg pockets; 0.4 high) beside the 0.8 groove floor of the dip; the stop for the TPU lip fin, loaded only by the TPU cover; groove floor under the USB-C opening: 0.8 under a 1.3 wide notch in the 1.6 floor (the plug needs the dip), loaded only by the TPU cover; groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; groove step: inner groove lip beside the notch for the TPU switch block (0.76 x 0.8 high, 4.7 long, on the 1.6 floor); locates the TPU block and takes only its 0.05 press fit (the lever opening has no lid wall above it); pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure; raised inner sill under the board edge (v27): 0.93 wide, 0.4 high, its top is the board underside; the stop for the TPU lip fin, no load; seal lip: outer lip of the seam groove (0.55 x 0.8); positions the TPU lip ring and carries the lid wall in compression (v27: the lid stands only on this rib and the screw pads; short, supported along its whole length); the hard stops are the screw pads under the domes and bosses |
| 3 | 0.52 | 97.1, 64.3, 1.7 | 52.3…97.2 | 32.5…100.1 | 1.4…2.3 | xyz | 228 | seal lip: outer lip of the seam groove (0.55 x 0.8); positions the TPU lip ring and carries the lid wall in compression (v27: the lid stands only on this rib and the screw pads; short, supported along its whole length); the hard stops are the screw pads under the domes and bosses |
| 4 | 0.52 | 58.3, 16.0, 0.3 | 57.8…59.3 | 15.6…16.6 | 0.3…0.3 | xy | 7 | blind-hole cap under a board-post pilot (M2 x 3 needs the depth) |
| 5 | 0.52 | 57.8, 31.0, 0.3 | 57.8…58.8 | 30.6…31.6 | 0.3…0.3 | xy | 6 | blind-hole cap under a board-post pilot (M2 x 3 needs the depth) |
| 6 | 0.52 | 91.3, 48.5, 0.3 | 90.8…92.3 | 48.0…49.0 | 0.3…0.3 | xy | 7 | blind-hole cap under a board-post pilot (M2 x 3 needs the depth) |
| 7 | 0.60 | -21.7, 93.4, 2.2 | -21.7…-21.7 | 93.4…93.4 | 2.2…2.2 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 8 | 0.60 | -11.7, 6.8, 3.0 | -11.7…-11.7 | 6.8…6.8 | 3.0…3.0 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 9 | 0.60 | 34.8, 6.8, 3.0 | 34.8…34.8 | 6.8…6.8 | 3.0…3.0 | x | 1 | single slice: arc end of a drain slot (cleared round a foot) cut tangentially |
| 10 | 0.76 | 50.8, 22.4, 10.3 | 50.8…50.8 | 22.4…22.4 | 10.3…10.3 | z | 1 | single slice: sloped top of the rim under the plate edge |
| 11 | 0.76 | 50.8, 52.2, 10.3 | 50.8…50.8 | 52.2…52.2 | 10.3…10.3 | z | 1 | single slice: sloped top of the rim under the plate edge |
| 12 | 0.84 | 53.6, 24.6, 4.1 | 53.6…53.8 | 23.6…25.1 | 3.9…4.9 | yz | 10 | inner groove lip on the plate-side rise beside the clearance hole of a side-wall screw (0.85 x 0.8, in compression under the lid boss); raised inner sill (v27): 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the raised screw pads and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers); on the plate-side rise beside the boss pads |
| 13 | 0.84 | 53.6, 50.0, 4.0 | 53.6…53.8 | 49.0…50.5 | 3.9…4.9 | yz | 10 | inner groove lip on the plate-side rise beside the clearance hole of a side-wall screw (0.85 x 0.8, in compression under the lid boss); raised inner sill (v27): 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the raised screw pads and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers); on the plate-side rise beside the boss pads |
| 14 | 0.87 | 91.7, 5.4, 0.1 | 91.7…91.8 | 5.2…5.4 | 0.1…0.5 | z | 3 | rim between the pod screw counterbore (93.0, 3.6) and the foot recess (89, 9): 0.6-0.9 high, carries no load (head load goes straight up into the lid dome) |
| 15 | 0.92 | 95.0, 50.6, 1.7 | 95.0…95.0 | 49.5…51.5 | 1.7…2.7 | yz | 11 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill under the board edge (v27): 0.93 wide, 0.4 high, its top is the board underside; the stop for the TPU lip fin, no load |
| 16 | 0.92 | 58.6, 13.6, 2.2 | 58.6…58.6 | 13.6…13.6 | 2.2…2.2 | y | 1 | single slice: tangent cut of a board post |
| 17 | 0.92 | 58.3, 28.6, 2.2 | 58.3…58.3 | 28.6…28.6 | 2.2…2.2 | y | 1 | single slice: tangent cut of a board post |
| 18 | 0.92 | 91.5, 46.0, 2.2 | 91.5…91.5 | 46.0…46.0 | 2.2…2.2 | y | 1 | single slice: tangent cut of a board post |
| 19 | 1.00 | -8.1, 99.1, 0.1 | -8.7…-7.7 | 98.9…99.3 | 0.1…0.4 | xz | 5 | bottom chamfer (0.6 x 45 deg) behind the battery-cover ears: 1.4 above z 0.6 |
| 20 | 1.00 | 19.6, 99.1, 0.1 | 19.3…20.3 | 98.8…99.3 | 0.1…0.4 | xz | 5 | bottom chamfer (0.6 x 45 deg) behind the battery-cover ears: 1.4 above z 0.6 |
| 21 | 1.00 | 46.0, 99.1, 0.1 | 45.3…46.3 | 98.8…99.3 | 0.1…0.4 | xz | 5 | bottom chamfer (0.6 x 45 deg) behind the battery-cover ears: 1.4 above z 0.6 |
| 22 | 1.00 | 90.9, 25.1, 1.5 | 90.9…90.9 | 25.1…25.1 | 1.5…1.5 | z | 1 | web between THT lead pockets, 0.2 high |
| 23 | 1.00 | -38.9, 5.6, 4.5 | -38.9…-38.9 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 24 | 1.00 | -11.5, 5.6, 4.5 | -11.5…-11.5 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 25 | 1.00 | -0.5, 5.6, 4.5 | -0.5…-0.5 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 26 | 1.00 | 35.0, 5.6, 4.5 | 35.0…35.0 | 5.6…5.6 | 4.5…4.5 | z | 1 | single slice: sloped deck surface cut by a print layer |
| 27 | 1.00 | 58.8, 6.8, 1.1 | 58.3…66.3 | 3.5…10.6 | 1.1…1.1 | xy | 32 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 28 | 1.00 | 58.8, 45.5, 1.1 | 58.3…66.3 | 41.5…49.5 | 1.1…1.1 | xy | 34 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 29 | 1.00 | 58.8, 93.4, 1.1 | 58.3…66.3 | 89.5…96.0 | 1.1…1.1 | xy | 31 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 30 | 1.00 | 85.3, 9.0, 1.1 | 84.8…92.8 | 5.0…13.1 | 1.1…1.1 | xy | 34 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 31 | 1.00 | 87.3, 89.0, 1.1 | 86.8…92.8 | 85.0…93.0 | 1.1…1.1 | xy | 30 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 32 | 1.00 | 91.0, 36.5, 1.1 | 90.9…91.0 | 36.5…38.0 | 1.1…1.1 | y | 4 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 33 | 1.00 | 91.0, 43.0, 1.1 | 91.0…91.0 | 43.0…44.5 | 1.1…1.1 | y | 4 | pod foot: 1.0 skin above the 0.6 recess of the domed 8 x 3 foot (user decision 2026-12-19: scale only 0.6 higher; the pod floor is 1.6 and board, lip and tray sit right above); carries only the foot's pressure |
| 34 | 1.08 | -18.2, 49.5, 2.7 | -18.2…-18.2 | 49.5…49.5 | 2.7…2.7 | x | 1 | single slice: tangent cut of the overload-stop boss |
| 35 | 1.16 | 39.7, 43.0, 7.6 | 38.3…40.8 | 43.0…43.2 | 7.5…7.6 | xy | 7 | snap hook of the load-cell cable clip (flexes by design) |
| 36 | 1.24 | 53.8, 3.5, 2.1 | 53.4…53.8 | 3.5…4.0 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 37 | 1.24 | 53.8, 96.0, 2.2 | 53.4…53.8 | 95.5…96.0 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 38 | 1.24 | 55.3, 97.8, 2.3 | 55.3…55.8 | 97.7…97.8 | 1.7…2.7 | xz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 39 | 1.24 | 94.8, 96.0, 2.1 | 94.6…94.8 | 95.5…96.9 | 1.7…2.7 | yz | 9 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 40 | 1.24 | 94.8, 80.5, 2.1 | 94.8…95.2 | 80.0…80.5 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 41 | 1.24 | 94.8, 58.0, 2.1 | 94.8…95.2 | 57.5…58.0 | 1.7…2.7 | yz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 42 | 1.24 | 92.8, 1.8, 2.2 | 92.8…94.8 | 1.8…4.0 | 1.7…2.7 | xyz | 11 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 43 | 1.24 | 55.8, 1.8, 2.3 | 55.3…55.8 | 1.4…1.8 | 1.7…2.7 | xz | 8 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor; raised inner sill (v27) at a raised screw pad: 0.4 high step on the sill inside the groove, the stop for the TPU lip fin (no load); with the pad and the groove it forms steps <= 1.2 high on the 1.6 floor (2 layers) |
| 44 | 1.24 | 92.8, 97.8, 2.3 | 92.8…93.3 | 97.8…97.8 | 2.3…2.4 | x | 2 | groove step: inner groove lip / screw pad, <= 0.8 high on the 1.6 floor |
| 45 | 1.24 | -14.7, 46.0, 2.5 | -14.7…-14.7 | 46.0…46.0 | 2.5…2.5 | y | 1 | single slice: tangent cut of the overload-stop boss |
| 46 | 1.32 | -49.2, 6.7, 0.1 | -49.2…-49.2 | 6.7…6.7 | 0.1…0.1 | z | 1 | foot recess rim beside the bottom chamfer (left foot, ring wall 0.6 high between the d 8.4 recess and the chamfered edge; carries no load) |
| 47 | 1.32 | -49.2, 50.0, 0.1 | -49.2…-49.2 | 50.0…50.0 | 0.1…0.1 | z | 1 | foot recess rim beside the bottom chamfer (left foot, ring wall 0.6 high between the d 8.4 recess and the chamfered edge; carries no load) |
| 48 | 1.32 | -49.2, 93.3, 0.1 | -49.2…-49.2 | 93.3…93.3 | 0.1…0.1 | z | 1 | foot recess rim beside the bottom chamfer (left foot, ring wall 0.6 high between the d 8.4 recess and the chamfered edge; carries no load) |
| 49 | 1.32 | 92.3, 93.6, 0.1 | 92.3…92.3 | 93.6…93.6 | 0.1…0.1 | z | 1 | rim between the pod screw counterbore (93.0, 96) and the foot recess (91, 89), 0.6 high, carries no load |
| 50 | 1.32 | -33.2, 3.5, 7.5 | -33.2…-33.2 | 3.5…3.5 | 7.5…7.5 | x | 1 | single section: tangent cut at the outer edge of a roll-stop boss (d 6.5 round the M3 thread: wall >= 1.58 in every layer) |
| 51 | 1.32 | -33.2, 96.0, 7.5 | -33.2…-33.2 | 96.0…96.0 | 7.5…7.5 | x | 1 | single section: tangent cut at the outer edge of a roll-stop boss (d 6.5 round the M3 thread: wall >= 1.58 in every layer) |
| 52 | 1.32 | 39.7, 45.0, 7.7 | 39.7…39.7 | 45.0…45.0 | 7.7…7.7 | y | 1 | snap hook of the load-cell cable clip (flexes by design) |


Open findings: 0

## Option A: base_petg.3mf: 0 open, 0 classified


## Option B: base_petg.3mf: 0 open, 0 classified


## Option A: lid_inplace.3mf + inlays_inplace.3mf + led_pipe_inplace.3mf: 0 open, 10 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.76 | 57.6, 17.0, 13.7 | 57.6…68.6 | 9.6…24.6 | 13.7…13.7 | xy | 54 | touch skin over a key (capacitive sensing), backed by the module |
| 1 | 0.76 | 79.6, 17.0, 13.7 | 79.6…90.6 | 9.6…24.6 | 13.7…13.7 | xy | 54 | touch skin over a key (capacitive sensing), backed by the module |
| 2 | 0.85 | 57.6, 25.2, 8.8 | 57.6…57.6 | 25.2…25.2 | 8.8…8.8 | x | 1 | single slice: tangent cut of a side-wall screw boss |
| 3 | 0.92 | 74.3, 27.1, 7.8 | 74.3…74.3 | 27.1…27.1 | 7.8…7.8 | y | 1 | single slice: tangent cut of the light-pipe tube |
| 4 | 0.92 | 55.2, 27.1, 8.7 | 55.2…55.2 | 27.1…27.1 | 8.7…8.7 | y | 1 | single slice: tangent cut of a side-wall screw boss |
| 5 | 0.92 | 55.2, 52.5, 8.7 | 55.2…55.2 | 52.5…52.5 | 8.7…8.7 | y | 1 | single slice: tangent cut of a side-wall screw boss |
| 6 | 1.00 | 74.1, 30.2, 13.5 | 73.6…75.1 | 29.6…31.1 | 13.5…13.6 | xy | 8 | skin above the blind M2 x 4 pilot of the display clamp (1.1) |
| 7 | 1.00 | 74.1, 49.8, 13.5 | 73.6…75.1 | 49.0…50.5 | 13.5…13.6 | xy | 8 | skin above the blind M2 x 4 pilot of the display clamp (1.1) |
| 8 | 1.00 | 93.0, 60.5, 7.6 | 93.0…93.0 | 60.5…60.5 | 7.6…7.6 | y | 1 | single slice: tangent cut of a screw dome |
| 9 | 1.00 | 93.0, 83.0, 7.6 | 93.0…93.0 | 83.0…83.0 | 7.6…7.6 | y | 1 | single slice: tangent cut of a screw dome |


## Option B: lid_inplace.3mf + inlays_inplace.3mf + led_pipe_inplace.3mf: 0 open, 10 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.76 | 57.6, 17.0, 13.7 | 57.6…68.6 | 9.6…24.6 | 13.7…13.7 | xy | 54 | touch skin over a key (capacitive sensing), backed by the module |
| 1 | 0.76 | 79.6, 17.0, 13.7 | 79.6…90.6 | 9.6…24.6 | 13.7…13.7 | xy | 54 | touch skin over a key (capacitive sensing), backed by the module |
| 2 | 0.85 | 57.6, 25.2, 8.8 | 57.6…57.6 | 25.2…25.2 | 8.8…8.8 | x | 1 | single slice: tangent cut of a side-wall screw boss |
| 3 | 0.92 | 74.3, 27.1, 7.8 | 74.3…74.3 | 27.1…27.1 | 7.8…7.8 | y | 1 | single slice: tangent cut of the light-pipe tube |
| 4 | 0.92 | 55.2, 27.1, 8.7 | 55.2…55.2 | 27.1…27.1 | 8.7…8.7 | y | 1 | single slice: tangent cut of a side-wall screw boss |
| 5 | 0.92 | 55.2, 52.5, 8.7 | 55.2…55.2 | 52.5…52.5 | 8.7…8.7 | y | 1 | single slice: tangent cut of a side-wall screw boss |
| 6 | 1.00 | 74.1, 30.2, 13.5 | 73.6…75.1 | 29.6…31.1 | 13.5…13.6 | xy | 8 | skin above the blind M2 x 4 pilot of the display clamp (1.1) |
| 7 | 1.00 | 74.1, 49.8, 13.5 | 73.6…75.1 | 49.0…50.5 | 13.5…13.6 | xy | 8 | skin above the blind M2 x 4 pilot of the display clamp (1.1) |
| 8 | 1.00 | 93.0, 60.5, 7.6 | 93.0…93.0 | 60.5…60.5 | 7.6…7.6 | y | 1 | single slice: tangent cut of a screw dome |
| 9 | 1.00 | 93.0, 83.0, 7.6 | 93.0…93.0 | 83.0…83.0 | 7.6…7.6 | y | 1 | single slice: tangent cut of a screw dome |


Open findings: 0

## Option B: bp_cover.3mf: 0 open, 7 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.58 | 17.6, 97.1, 0.1 | 17.6…21.5 | 94.6…98.2 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |
| 1 | 0.58 | 48.0, 97.1, 0.1 | 44.0…48.0 | 94.6…98.1 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |
| 2 | 0.58 | 42.0, 55.9, 0.1 | 42.0…45.9 | 54.8…58.6 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |
| 3 | 0.58 | 26.5, 55.9, 0.1 | 26.5…30.4 | 54.8…58.6 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |
| 4 | 0.58 | -10.3, 70.0, 0.1 | -10.3…-6.3 | 68.1…71.9 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |
| 5 | 0.58 | -10.3, 85.0, 0.1 | -10.3…-6.3 | 83.1…86.9 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |
| 6 | 0.58 | -10.3, 96.2, 0.1 | -10.3…-6.2 | 94.3…98.1 | 0.1…0.9 | xyz | 28 | cover ear round the 90° countersink (d 4.0 at the underside): 0.58 at the bottom edge, 1.4+ from z 0.9 up; the countersunk head bears on the cone |


## Option A: pouch_tray.3mf: 0 open, 0 classified

## touch_frame.3mf: 0 open, 4 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 1.00 | -5.7, -5.1, 0.7 | -5.7…-5.7 | -5.1…-5.1 | 0.7…0.7 | x | 1 | friction nubs on the frame sides, 0.3 proud |
| 1 | 1.00 | -5.7, 5.1, 0.7 | -5.7…-5.7 | 5.1…5.1 | 0.7…0.7 | x | 1 | friction nubs on the frame sides, 0.3 proud |
| 2 | 1.00 | 5.8, -5.1, 0.7 | 5.8…5.8 | -5.1…-5.1 | 0.7…0.7 | x | 1 | friction nubs on the frame sides, 0.3 proud |
| 3 | 1.00 | 5.8, 5.1, 0.7 | 5.8…5.8 | 5.1…5.1 | 0.7…0.7 | x | 1 | friction nubs on the frame sides, 0.3 proud |

## oled_clamp.3mf: 0 open, 1 classified

Classified:

| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |
|---|---|---|---|---|---|---|---|---|
| 0 | 1.00 | 74.3, 52.4, 0.6 | 74.3…74.3 | 52.4…52.4 | 0.6…0.6 | y | 1 | single slice: tangent cut at the outer edge of a clamp ear (ring d 5.2 round the d 2.4 hole: 1.4 wall) |

## Option A: gate_grommet.3mf: 0 open, 0 classified


## Option B: gate_grommet.3mf: 0 open, 0 classified


## switch_cap.3mf: 0 open, 0 classified


## usb_cover.3mf: 0 open, 0 classified



## seal_lip.3mf: 0 open, 0 classified

