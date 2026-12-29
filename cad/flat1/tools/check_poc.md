# Front-panel PoC – checks (tools/check_poc.py)

Geometry checks of the PoC model. Not a print release; the PoC simplifies the tray (flat deck, no slopes), the load-cell clamp (v27 block as a box) and the cover screws.

## Variant flat

Shell 100.85 x 119.84 mm (footprint 12086 mm², v27 147.75 x 100.95 = 14915 mm²: -19 %), shell 49.5 cm³, cover 7.7 cm³; shell watertight True, cover watertight True.

### Fit
- OK – PETG clamp block inside the shell: outside -0.000 mm³
- OK – d_board against shell: no overlap: overlap 0.000 mm³, penetration not measured (soup)
- OK – d_board against cover: no overlap: overlap 0.000 mm³, penetration not measured (soup)
- OK – d_batt against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_batt against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_oled against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_oled against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_touch against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_touch against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_cell against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_cell against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_feet against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_feet against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_antenna against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_antenna against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_hill against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_hill against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – plate against shell: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – plate against cover: no overlap: overlap 0.000 mm³, penetration 0.00 mm
- OK – d_board against d_batt: no overlap: overlap 0.000 mm³
- OK – d_board against d_oled: no overlap: overlap 0.000 mm³
- OK – d_board against d_touch: no overlap: overlap 0.000 mm³
- OK – d_oled against d_touch: no overlap: overlap 0.000 mm³
- OK – d_batt against d_cell: no overlap: overlap 0.000 mm³
- OK – d_board against d_cell: no overlap: overlap 0.000 mm³
- OK – board outline -> bay walls >= 0.2 at board height (z 4.0): 0.30 mm
- OK – d_batt against sled: no overlap: overlap 0.000 mm³
- OK – d_cell against sled: no overlap: overlap 0.000 mm³
- OK – d_feet against sled: no overlap: overlap 0.000 mm³
- OK – d_antenna against sled: no overlap: overlap 0.000 mm³
- OK – d_oled against sled: no overlap: overlap 0.000 mm³
- OK – d_touch against sled: no overlap: overlap 0.000 mm³
- OK – sled against shell: no overlap: overlap 0.000 mm³
- OK – sled against cover: no overlap: overlap 0.000 mm³
- OK – board (parts, leads) against sled: no overlap (the board only rests on it): overlap 0.0000 mm³
- OK – clearance sled -> shell >= 0.25: 0.70 mm
- OK – clearance sled -> cover >= 0.08: 0.10 mm
- OK – cover against shell: no overlap: overlap 0.000 mm³

### Display clamps, inlays, load-cell cable
- OK – display clamp against shell: no overlap: overlap 0.000 mm³
- OK – display clamp against cover: no overlap: overlap 0.000 mm³
- OK – display clamp against d_touch: no overlap: overlap 0.000 mm³
- OK – display clamp against d_antenna: no overlap: overlap 0.000 mm³
- OK – display clamp against d_board: no overlap: overlap 0.0000 mm³
- OK – display clamp -> TPU frame >= 0.3: 0.89 mm
- OK – display clamp -> cover >= 0.35: 0.39 mm
- OK – display clamp -> shell >= 0.29 (0.3 under the shelf before tightening): 0.30 mm
- OK – display clamp posts on the board back: no overlap, 0.02 nominal gap: overlap 0.000 mm³, gap 0.020 mm
- OK – display clamp screw x -8.5: tip (z 8.1 at most) -> parts on the display board >= 0.4: 0.45 mm
- OK – display clamp screw x -8.5: screwdriver path from below free (r 2.2): free
- OK – display clamp screw x -8.5: 1.4 wall round the pilot: 
- OK – display clamp screw x -1.0: tip (z 8.1 at most) -> parts on the display board >= 0.4: 0.45 mm
- OK – display clamp screw x -1.0: screwdriver path from below free (r 2.2): free
- OK – display clamp screw x -1.0: 1.4 wall round the pilot: 
- OK – inlays against shell: no overlap (they fill their recesses): overlap 0.000 mm³
- inlay volume 63 mm³
- OK – load-cell cable: channel 2.5 in front of the cell open (x -31..25, z 5-10), hole x 23 z 7 into the bay: 
- OK – load-cell cable channel: solid under its floor (z 3.6-4.8) above the cover groove: 0 open points
- OK – cable hole: no board part in line behind it (y > 37.5, r 1.9): 0 part vertices
- OK – 1.4 bay wall between channel and bay at z 7 (closed except the cable hole): wall 28.4 mm², expected about 27.4

### Cover (TPU lip seal, screws, front tabs)
- OK – TPU lip (in place) against shell: touching only (rounding of the offsets): overlap 0.000 mm³, penetration 0.000 mm
- OK – clearance TPU frame -> sled >= 0.3: 0.48 mm
- OK – clearance TPU frame -> d_board >= 0.3: 0.40 mm
- OK – clearance TPU frame -> d_batt >= 0.2: 0.65 mm
- OK – TPU frame against cover: no overlap (glued on its top): overlap 0.000 mm³
- OK – clearance TPU frame -> d_cell >= 0.2: 2.85 mm
- OK – TPU lip a closed ring at z 2.6, outer face on the recess wall (gap <= 0.02): Polygon, 1 holes, worst gap 0.019 mm
- OK – TPU lip a closed ring at z 3.1, outer face on the recess wall (gap <= 0.02): Polygon, 1 holes, worst gap 0.001 mm
- OK – free lip 0.4 beyond the recess wall (interference): 0.40 mm
- OK – cover screw (0, 10) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (0, 24) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (0, 37) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (-9.8, 62) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (-9.8, 85) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (5, 91.65) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (25, 91.65) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (40.95, 85) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (40.95, 62) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (-44.6, -5.0) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (-30, -5.0) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (-21, -5.0) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (-3, -5.0) into the shell: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – cover screw (44.6, 37.6) into the sled: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink: pilot True, rim True, countersink True
- OK – countersunk heads (d 3.8, 90°) 0.2 above the cover underside, nothing below z 0: cover lowest z 0.000
- OK – front tab x -34.5: tip 1.55 behind the front face (0.8 into the slot), play >= 0.08, shell under the tip: tip 1.55, play 0.15 mm, shell under the tip 1.6 mm²
- OK – front tab x -20.7: tip 1.55 behind the front face (0.8 into the slot), play >= 0.08, shell under the tip: tip 1.55, play 0.15 mm, shell under the tip 1.6 mm²
- OK – front tab x -6.9: tip 1.55 behind the front face (0.8 into the slot), play >= 0.08, shell under the tip: tip 1.55, play 0.15 mm, shell under the tip 1.6 mm²
- OK – front tab x 6.9: tip 1.55 behind the front face (0.8 into the slot), play >= 0.08, shell under the tip: tip 1.55, play 0.15 mm, shell under the tip 1.6 mm²
- OK – front tab x 20.7: tip 1.55 behind the front face (0.8 into the slot), play >= 0.08, shell under the tip: tip 1.55, play 0.15 mm, shell under the tip 1.6 mm²
- OK – front tab x 34.5: tip 1.55 behind the front face (0.8 into the slot), play >= 0.08, shell under the tip: tip 1.55, play 0.15 mm, shell under the tip 1.6 mm²
- OK – cover ribs -> sled >= 0.8 (play of cover, screws and the turns about H2 and H1/H3): 0.80 mm
- OK – screw head room on the board top at H1 (r 2.0): 0 part vertices inside
- OK – screw head room on the board top at H3 (r 2.0): 0 part vertices inside
- OK – clearance d_batt -> shell >= 0.25: 0.30 mm
- OK – clearance d_hill -> shell >= 0.4: 0.50 mm
- OK – clearance plate -> shell >= 1.0: 1.15 mm
- OK – clearance d_board -> cover >= 0.15: 0.78 mm
- OK – air under the plate edge (outer 1.0 mm of the plate) >= 2.0: 2.00 mm at x -4.2, y 0.1
- OK – air under the plate elsewhere (hump over the bay) >= 1.15: 1.15 mm at x -0.5, y 2.1
- OK – side wall tops even along y (x ±49.6, ±50.2; y 5-95): spread <= 0.02: x -50.2: z 9.97..9.97, x -49.6: z 10.33..10.33, x 49.6: z 10.33..10.33, x 50.2: z 9.97..9.97

### Assembly path (board + sled slide in)
- OK – path 'up from below, 6.1 left / 1.5 forward of the place, 0.2 low': no overlap with the shell: free
- OK – path 'up from below, 6.1 left / 1.5 forward of the place, 0.2 low': no overlap with the shell with 0.2 play sideways: free
- OK – path '1.5 back': no overlap with the shell: free
- OK – path '1.5 back': no overlap with the shell with 0.2 play sideways, 0.05/0.099 down, 0.15 up: free
- OK – path '6.1 right': no overlap with the shell: free
- OK – path '6.1 right': no overlap with the shell with 0.2 play sideways, 0.05/0.099 down, 0.15 up: free
- OK – path '0.2 up into place (H2 screw)': no overlap with the shell: overlap 0.000 mm³ at offset (0.0, 0.0, 0.0), small-part points inside 0
- OK – path '0.2 up into place (H2 screw)': no overlap with the shell with 0.2 play sideways: overlap 0.000 mm³ at offset (0.2, 0.0, 0.0), small-part points inside 0
- OK – final place: board + sled against the shell (contact at the H2 post only): overlap 0.0000 mm³

### Antenna (WROOM-02 PCB antenna)
- OK – antenna not under the alu plate: antenna y -13.40..-6.75, plate y 0.00..100.25
- OK – antenna -> plate >= 5.0 (assumed; Espressif asks for no metal near the antenna, verify with an RSSI test): 9.6 mm
- OK – antenna -> d_oled >= 4.0 (assumed; Espressif asks for no metal near the antenna, verify with an RSSI test): 5.0 mm
- OK – antenna -> d_touch >= 4.0 (assumed; Espressif asks for no metal near the antenna, verify with an RSSI test): 4.3 mm
- OK – antenna -> shell inside >= 0.3: 2.53 mm

### Seal (bay closed upwards)
- OK – hump skin over the bay solid at z 10.2: open area 0.00 mm²
- OK – hump skin over the bay solid at z 10.9 (where the ceiling is at 9.8): open area 0.00 mm²
- OK – skin over the 45° ceiling slopes (right wall, plate front edge) >= 1.4 normal: thinnest 1.42 mm, 0 ray starts not in the shell
- OK – panel top skin over the front strip closed except the display window (z 12.6): open 248.3 mm², expected 248.3 mm²

### Print (shell bottom-down, overhangs > 45° not on the bed)
- z   1.2:    386.3 mm² foot recess ceilings (8.4 bridges)
- z   1.4:    170.8 mm² screw boss ends (the cover bears on them; on supports from the bed)
- z   1.5:     47.3 mm² front tab slot roofs (bridges 8.3, 0.95 deep)
- z   2.2:     17.2 mm² 
- z   3.2:     45.6 mm² 
- z   3.4:     68.9 mm² lip groove roof: 0.2 steps per 0.2 layer (45°)
- z   3.6:     68.6 mm² lip groove roof (45°)
- z   3.8:     68.4 mm² lip groove roof (45°)
- z   4.0:     68.1 mm² lip groove roof (45°)
- z   4.2:     67.6 mm² lip groove roof (45°)
- z   4.4:     62.8 mm² lip groove roof (45°)
- z   4.6:     54.7 mm² lip groove roof (45°)
- z   4.7:     16.6 mm² H2 post end, hanging from the bay ceiling (printed on its support)
- z   4.8:    142.5 mm² lip groove roof (45°)
- z   5.0:     44.5 mm² small flats where the groove roof meets bosses (on supports from the bed)
- z   6.7:     26.0 mm² cover screw pilot ends (small)
- z   8.3:     14.2 mm² J1 hole top (bridge 9.6)
- z   8.6:      9.9 mm² switch-lever slot top (bridge 4.6)
- z   8.7:      1.1 mm² 
- z   9.0:    202.2 mm² 
- z   9.5:      2.0 mm² H2 pilot hole top (small)
- z   9.8:   3279.6 mm² bay ceiling under the plate (support)
- z   9.9:      5.5 mm² USB-C plug pocket top (bridge 13)
- z  11.4:    765.4 mm² 
- z  12.2:    109.2 mm² 
- z  12.4:    347.3 mm² panel top inside (support or bridge)
- total downward area > 45° (not on the bed): 6095 mm²
- OK – designed-in support sup_pla: watertight, no overlap with the shell: overlap 0.001 mm³
- OK – designed-in support sup_petg: watertight, no overlap with the shell: overlap 0.000 mm³
- OK – support PLA and PETG interface do not overlap (only touch): overlap 0.000 mm³

### Feet (d 8 x 3 domed, recess 1.2)
- OK – feet stand 1.8 proud (v27: same feet 2.4 proud in 0.6 recesses): lowest point z -1.79
- OK – feet stand >= 1.5 further down than any screw head (countersunk, 0.2 inside the cover): margin 1.99 mm
- OK – 1.4 of shell round every foot recess (sections z 0.3-0.9): worst missing area 0.20 mm²
- OK – solid above every foot recess up to the board/ledge (z 1.25-3.35, d 11.2): worst open area 0.10 mm²
- OK – face wall behind the bezel recess >= 1.4 (normal rays at x -46.5, -23.0, 26.0, 47.5): thinnest 1.60 mm at x -46.5, y -17.7, z 12.9
- OK – front panel corner walls >= 1.4 (z 3.6-12.2): thinnest 1.40 mm in 20 measured corner slices

Result: PASS
