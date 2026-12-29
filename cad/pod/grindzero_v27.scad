// =====================================================================
//  GRIND ZERO v2.5 (v27) by DrLocke – flat espresso scale, enclosure for board variant C
//  v27 vs v26 (v26 stays as it is): base and lid PLA; the fixed end of the load cell is clamped in a PETG block that
//  prints in the same job as the PLA base (second nozzle; PLA and PETG do not bond, a flange locks the block in the
//  base): the screw preload sits on PETG only (creep, warmth); no drip skirt (2.0 mm gap plate -> rim, water under the
//  plate leaves through the drain slots); the seam cord is replaced by a printed TPU lip ring (prints flat in one height,
//  lies in the unchanged 3D groove), with a TPU block at the switch lever (the base block of v26 is gone: a ring cannot
//  be threaded through its closed channel) sitting in a notch of the sill; domed rubber feet d 8 x 2.5 in 0.6 recesses
//  (1.9 proud, about 1.4 pressed); designed-in supports as parts of their own (PLA bodies, PETG interface; slicer supports off); all screw
//  heads below the underside again (countersunk pod and battery-cover screws in 90° countersinks that print without
//  supports, load-cell heads 0.2 inside).
// ---------------------------------------------------------------------
//  history v26:
//  v26 vs v25: every wall that carries load or must hold its shape is >= 1.4 mm (cad/tools/check_walls.py); the seam
//  groove sits in a 0.8 mm sill under all four lid walls (floor under the groove 1.6, a dip under the USB-C opening
//  keeps the plug clearance); pod and battery-cover screw heads stand proud (no counterbores, feet 1.8 proud);
//  load-cell clamp layer 1.7 (plate top 0.35 higher); display lip, light-pipe tube, drip skirt, touch frames 1.4;
//  adjustable roll stops in the front and back rim (M3 set screws); TPU cap over the switch lever; option B: pocket
//  ceiling 1.4, 0.4 air above the cell, M2 x 5 cover screws, no screw at x 17.
// ---------------------------------------------------------------------
//  history v25: K4 drip skirt, drain slots, battery options, pod seam gasket
//  v25 vs v24 (concept K4 + battery options): printed drip skirt around the alu plate (front, left, back),
//  drain slots through the tray deck (liquid falls into the drip tray instead of standing in the tray),
//  two battery options selected by batt_opt – open the entry files instead of this one:
//    grindzero_v26_battery_pod.scad   – cell in the pod (803040 / 903040 / vape pouch), simple print, no supports
//    grindzero_v26_battery_plate.scad – cell under the weighing plate (803450), plug-in connector in the
//                                       pocket, screwed bottom cover + foam gasket; base needs supports from the bed
//  Pod seam gasket: silicone O-ring cord d 1.0 in a groove under all four lid walls (closed loop). For that the
//  struts through the plate-side wall are gone (that wall now stands on a sill of the base), the cable gate is
//  closed by a TPU grommet, and the pod screws are M2 x 10 ISO 7380 (head inside the floor: no collars, no notches).
// ---------------------------------------------------------------------
//  history v24: GRIND ZERO v2.2 – enclosure for board variant C
//  (pcb/kicad_c: ESP32-C3-WROOM-02, BQ24073, MAX17048, HX711 on one 1.0 mm board).
//  v24 vs v23: SuperMini/HX711 holders, the old slide switch (and its floor hole) and the old
//  battery guides are gone; new: 3 PCB posts (M2 x 3 DIN 912, PCB underside z 2.7), USB-C and
//  switch-lever openings in the right wall, THT lead pockets, hold-down rib on the USB-C shell,
//  light pipe for the charge LED, 803040/903040 compartment behind the board tongue (y >= 57.7),
//  printed tray for the 17 x 45 x 7 vape pouch (its front end reaches over the bare part of the tongue).
//  Board data: cad/tools/board_c.json + board_c_parts.stl (cad/tools/*.py).
// ---------------------------------------------------------------------
//  history v23: GRIND ZERO v2.1 – flat espresso scale (WeighMyBru² electronics)
//  Platform = ready-made alu plate (100.25 x 100.25 x 1.7) + load cell KT470AE/500g.
//  Design B: no frame around the plate – the plate is the top of its half, the base
//  steps back underneath. Pod (display, buttons, logo) beside it, top flush with the plate.
//  v1.2: base = solid rim + low inner deck (falls to one drain), full-height bridge with 3 struts
//  into the pod, cable tunnel, adjustable overload stop, feet bosses, clean junction contour.
//  x = 0 plate centre | y = 0 plate front | z = 0 underside
//  FDM rules: walls >= 2.0 mm where structural, nothing < 1.0 mm, no supports needed
//  (lid printed top-down, base bottom-down), fits 0.25 (bought) / 0.15..0.3 (printed).
// =====================================================================
include <../grindzero_pixels.scad>

/* [Output] */
batt_opt = "pod";      // [pod, plate]   pod = cell behind the board; plate = cell under the weighing plate
cell_type = "803040";  // [803040, 903040, pouch]   batt_opt "pod": which cell the assembly/dummies show; the lid ribs follow batt_h
part = "assembly"; // [assembly, base, base_pla, base_petg, sup_pla, sup_petg, base_sign, lid, inlays, led_pipe, touch_frame, oled_clamp, usb_cover, switch_cap, seal_lip, gate_grommet, bp_cover, bp_gasket, bp_gasket_2d, none]
cell_screw = "cap"; // [cap]   M3 DIN 912 in a recess (the head sits about 0.2 inside the underside); v27 is built for
                    // cap heads only (the PETG block carries the head recess); the button/csk branches are v26 leftovers
assert(cell_screw == "cap", "v27: the PETG block is laid out for M3 DIN 912 cap heads only");

/* [Calibration from test prints] */
stack_corr = 0.95;                       // real plate stack lower than measured (v12: 1.35 -> 0.4 too much)
seat_dx = -1.48;  seat_dy = -0.72;  seat_rot = -0.14;   // plate centring (v10 + v12 gap measurements)

/* [Platform and cell] */
P = 100.25;  PR = 4.0;  PT = 1.7;
hill = [20.0, 30.5, 2.5];  hill_over = 6.1;  c_off = 1.2;
cell = [47.0, 10.0, 6.0];  hole_dx = 3.5;  hole_dy = 3.0;

/* [Body] */
inset = 1.0;            // base steps back under the plate
gap_pod = 1.2;          // plate edge -> pod
pod_w = 46;
wall = 2.0;  top_t = 1.6;  floor_t = 1.6;
zp = 1.6;               // parting line = floor top
ch = 0.6;               // bottom chamfer (v25: 1.0; smaller keeps the floor under the seam groove full)
r_top = 1.5;            // rounding of the pod top edge
gap_plate = 2.0;        // air under the plate (rim lower than before)
rim = 3.0;              // solid rim under the plate edge
deck_hi = 4.6;  deck_lo = 3.2;   // inner deck: high at the rim, low at the cell pocket
x_a = P/2;              // flat support surface (plate rest, z_bw) right up to the plate edge
r_k = 0.5;              // small round from the flat support into the 45° rise (behind the plate edge)
x_k = P/2 + r_k*tan(22.5);                   // corner of flat and 45° line
x_seam = P/2 + 0.425;                        // seam point P on the 45° rise
t_seam = 0.6;                                // seam runs at right angles to the slope for 0.6 mm: 90° edges on both parts
t_d = t_seam/sqrt(2);
x_lidv = x_seam + t_d + 0.15;                // vertical face of the lid below the short perpendicular seam
x_lid = x_lidv;
ov = P/2 + gap_pod - x_lid;
r_fil = 2.0;                                 // round between the 45° rise and the vertical pod wall
br_fall = 1.0;          // bridge top falls this much to front and back
r_e = 1.5;              // rounding of all outer edges along the transition (= pod top edge rounding)
pod_rl = r_e;           // pod corner radius on the plate side
yb0 = -0.7;  xb0 = -P/2 - 0.3;  yb1 = P;   // outer contour (unibody): front 1.7, left 1.3, back 1.0 further out than before
r_body = 4.5;           // outer corner radius on the plate side
tilt_dz = 0.6;          // plate was 0.6 mm higher on the left: seat tilted to compensate
rib_t = 2.0;            // struts
stop_d = 7.0;  stop_pilot = 2.5;  stop_air = 1.0;   // overload stop boss (M3 set screw from below)
// roll stops (v26): M3 x 10 set screws from below through the front and back rim, under the plate edge zone near the
// load-cell end; set like the centre stop (touch, then one turn back = 0.5 mm): a hard press on the front or back edge
// twists the load cell, these stop the plate long before its edge reaches the rim (2.0 below)
roll_d = 6.5;

/* [Electronics] */
touch = [11.0, 15.0, 2.6];  touch_res = 0.8;  btn_y = 17.0;  btn_dx = 11.0;
oled_pcb = [38.0, 12.0, 1.0];  oled_glass = [30.0, 11.5, 1.4];  oled_lip = 1.4;  oled_win = [25.0, 9.1];  disp_y = 40.0;   // window: 1 mm rest for the glass all round (was 27 x 11.1)   // window 0.2 mm less free space above and below the display
oled_gap_np = 2.35;  oled_gap_p = 5.65;   // PCB beyond the glass: end without pins / pin end (from the photo)
// free zones on the PCB back, measured from the pin end: [from, to]
oled_free_B = [3.4, 8.0];     // between the pin pads and U2
oled_free_A = [28.0, 37.8];   // label zone ("YY 0426") at the far end
// board variant C (enclosure frame: x = KiCad x, y = 100 - KiCad y)
// pcb_dz: the board sits 0.1 higher than in the KiCad export (board_c_parts.stl is drawn for z 2.7): post tops and board
// seats at z 2.8 lie on the 0.2 layer grid (2.7 lay on a slicing plane: posts 2.6 or 2.8 at random, M2 x 3 tip on the pilot end)
pcb_dz = 0.1;
pcb_z0 = 2.7 + pcb_dz;  pcb_t = 1.0;  pcb_z1 = pcb_z0 + pcb_t;
pcb_outline = [[89.0, 51.0], [95.0, 51.0], [95.0, 9.0], [56.1, 9.0], [56.1, 21.0], [59.25, 21.0], [59.25, 28.0],
               [56.1, 28.0], [56.1, 46.5], [59.5, 46.5], [59.5, 56.5], [89.0, 56.5]];
pcb_holes = [[58.3, 31.0], [91.5, 48.5], [58.6, 16.0]];   // H1..H3, M2 x 3 DIN 912 from the top (head d 3.8 x 2.0)
post_d = 5.0;  post_pilot = 1.7;  post_skin = 0.55;         // pilot ends 0.6 above the underside as printed (0.55 nominal, 3 layers; M2 x 3 tip z 0.8: 0.2 margin)
// THT leads under the board (x, y, slot length x, slot length y): SW1 (3 pins + 2 tabs), J4 (2 pins), J1 shell legs
tht = [[92.8, 28.0, 1.0, 1.0], [92.8, 30.0, 1.0, 1.0], [92.8, 32.0, 1.0, 1.0], [92.8, 34.15, 1.6, 0.7], [92.8, 25.85, 1.6, 0.7],
       [61.6, 51.8, 0.75, 0.75], [61.6, 53.8, 0.75, 0.75],
       [89.525, 15.18, 0.6, 1.7], [93.735, 15.18, 0.6, 1.4], [89.525, 23.82, 0.6, 1.7], [93.735, 23.82, 0.6, 1.4]];
tht_pocket = 0.2;   // floor pocket depth under the leads: 1.4 mm under the board for leads trimmed to <= 1.0 incl. fillet; floor 1.4
usb_rec = 1.0;      // J1 mouth (x 96.33) about 1 mm behind the outer wall face (97.325)
usb_y = 19.5;  usb_z = pcb_z1 + 0.15 + 3.16/2;       // J1 SK USB-C 16P: shell 8.94 x 3.16, 0.15 mm above the board (KiCad model)
usb_w = 13.0;  usb_top = ceil((usb_z + 3.6) * 5) / 5;   // opening 13 mm wide, open down to the floor (zp), top rounded; top on the
                                                      // 0.2 grid (9.2: prints at 9.25, 9.2 after the lid settles; 9.13 printed 9.0)
usb_shell_top = 7.01 + pcb_dz;                        // J1 highest point (KiCad model)
sw_y = 30.0;  sw_slot = [27.7, 32.3];  sw_lz = [4.4, 7.7];   // SW1 SK12D07VG5: lever 2 x 2, travel 2 mm; drawing z 5.4-7.4,
                                                             // KiCad/EasyEDA model z 4.7-6.7: slot covers both (check on the real part)
led = [74.3, 24.6];  led_top = 4.8 + pcb_dz;  led_pipe_d = 2.2;  led_tube_d = 5.0;   // charge LED D1 (0603, top view)
batt_h = cell_type == "903040" ? 9.0 : 8.0;   // 803040 (~1000 mAh) / 903040 (~1100-1200 mAh): lid ribs sit 0.4 mm above (on the layer grid: 0.3 printed as 0.2)
batt = [30.0, 40.0, cell_type == "903040" ? 9.0 : 8.0];
// vape pouch 17 x 45 x 7 (no PCM, capacity unknown): on the pouch_tray at z 4.4, front end 3.55 mm over the tongue (y 52.95-56.5)
// (bare there except RT1 at z 4.15 and the J3/J2 pads), right of the J4 plug (mated plug rear x 69.85, JST PH drawing)
pouch = [17.0, 45.0, 7.0];  pouch_z = 4.4;    // tray deck 2.0 thick (on the layer grid), 0.25 above RT1
foot_d = 8.4;  foot_recess = 0.6;  foot_h = 2.5;   // v27: domed rubber feet d 8 x 2.5 measured (sold as 3, they give ~0.5 when pressed): 1.9 proud (all screw heads
                                                  // sit in countersinks); floor above 1.0 in the pod (1.6 floor; user decision
                                                  // 2026-12-19: 0.6 recess = scale 0.6 higher than with 8 x 2 feet, not 1.0), >= 3 under the plate

/* [K4: drain slots (v27: no drip skirt)] */
slot_w = 2.4;  slot_pitch = 6.0;  slot_len = 18.0;  slot_bar = 4.0;   // drain slots along x, broken by 4 mm bars

/* [Pod seam gasket] */
// groove under the lid walls (v26: silicone O-ring cord d 1.0, 20 % squeeze; v27: the TPU lip ring below).
// All seam heights lie on the 0.2 mm layer grid of both parts (base from z 0, lid from ZT = 14.05 down: its faces at
// 2.4 / 4.6 print at 2.45 / 4.65, 0.05 off a slicing plane, and the lid settles 0.05 lower on its screw pads). v26.0 had
// 0.75 (2.35): the lid wall bottom lay exactly on a slicing plane, the plate-side walls could print 0.2 high.
sl_d = 1.0;  sl_w = 1.3;  sl_dep = 0.8;   // groove as v26 (sl_d: v26 cord, only for reference)
// TPU lip ring (v27), profile in (u, v): u across the groove from its outer edge, v up from the groove bottom.
// Inward-leaning fin pressed down by the lid: foot 1.2 x 0.2 (0.05 clear to the groove sides); fin 0.6 wide in a layer
// (0.54 normal to its faces) leaning 25° inward from u 0.05-0.65 at v 0.2 to its top at v 1.0, 0.2 above the lid
// underside (v 0.8). The lid, the grommet and the USB-C cover press the fin top down by 0.2 (the v26 cord had 0.2
// squeeze) and the fin bends further inward. The inner sill stands rs_h = 0.4 above the lid underside (v 1.2) and the lid
// steps back over it (rebate rs_gap in front of it, rs_clr above it): the lid no longer rests on the inner sill, so there
// is no crevice for the fin tip, and the raised edge stops it. Fin length 0.88: even swung about its root the tip stays
// below v 1.09, and bent down to v 0.8 it reaches at most the inner groove wall (u 1.3). Profile in 4 layers of 0.2, as
// sliced (the flat ring and the ring in place use the same layers). Earlier v27 drafts: a lid-pressed fin leaning outward
// (could slide over the 0.55 outer rib and get pinched) and a radial wiper against the outer wall (water passed above it).
lp_foot = [0.05, 1.25, 0.2];  lp_fin_w = 0.6;  lp_fin_u = 0.05;  lp_lean = 25;  lp_h = 1.0;  lp_n = 4;
rs_h = 0.4;  rs_clr = 0.2;  rs_gap = 0.2;   // raised inner sill above the sill top; lid rebate: clearance above it, in front of it
sw_fit = 0.05;     // TPU block at the switch lever: interference to the sill notch and the lid opening, per side
sl_o = 0.55;            // groove starts this far inside the outer wall face (0.55 outer rib: with the screw pads the lid's only bearing)
sill_h = 0.8;           // all lid walls stand on a sill of the base: the floor under the groove stays 1.6 thick
usb_lift = -0.05;       // USB-C cover bottom (after the 0.05 fit offset) = floor top: it presses the lip fin like the lid
gr_hole = 2.4;  gr_fl = 0.8;  gr_int = 0.05;  gr_gap = 0.25;   // gate grommet (TPU 95A): cable holes, inner flange, interference in the notch

/* [Battery under the plate (batt_opt = "plate")] */
bp_cell = [50.0, 34.0, 8.0];     // 803450 (~1500 mAh): wires leave at one 34 mm end – put that end to the right
bp_c = [-5.4, 59.5];             // cell corner: hump 1.1 mm right of the plate hill (x <= -8.4 for y <= 65.4); y 59.5: back cover screws 1.4 from the thread to the pocket and 1.4 from the cover recess to the back face
bp_slot = 4.85;                  // wire + connector slot at the right end (JST PH 2.0 pair on its side: 4.5 x 6 x ~12); right wall 1.43
bp_fit = 0.3;  bp_air = 0.4;  bp_skin = 1.4;  bp_wall = 1.6;   // air 0.4: 803450 cells measure up to ~8.3; ceiling 1.4 (v25: 0.8)
bp_cov_t = 1.4;  bp_gas_t = 0.6; // cover flush with the underside; flat gasket 1 mm EPDM sponge, pressed to 0.6 (40 %).
                                 // On the 0.2 layer grid: recess 1.4, land 2.0, pocket ceiling 9.8, hump top 11.2 (v26.0: 1.5 / 9.9 / 11.3
                                 // lay on slicing planes; cover_plate_v26.md: bending of the 1.4 cover)
bp_flange = 2.0;  bp_flange_r = 0.7;  bp_scr_o = 2.4;   // cover edge beyond the pocket (right side: 1.43 to the seam groove) / screw axis from the pocket edge
bp_ear = 2.65;  bp_hole = 2.2;   // cover ears around the screws: 1.55 from the hole (d 2.2) to the cover edge (>= 1.4 with the facets)

/* [Fits] */
t_fit = 0.25;  t_slide = 0.3;

$fn = 40;  eps = 0.01;

// ---------------------------------------------------------------------
cy = P/2;
hill_h = hill[2] - stack_corr;
cap_ceil = 3.4;           // cap-head recess ceiling (seat frame; as printed 3.20-3.24 deep, so the 3.0 head sits about 0.2 inside,
                          // user 2026-12-19: no proud heads; ceiling off the slicing planes); v27 before: 3.0 (0.2 proud)
base_t = 3.0 + 1.8;       // seat face 4.8: clamp layer under the cell base_t - cap_ceil = 1.4 (PETG, compression only; v27 before 1.8,
                          // v26: 3.1 + 1.7, v25: 1.35)
z_c0 = base_t;  z_c1 = z_c0 + cell[2];  z_pu = z_c1 + hill_h;  ZT = z_pu + PT;
z_bw = z_pu - gap_plate;                 // top of the base wall under the plate
z_ti = ZT - top_t;
cx0 = c_off - cell[0]/2;  cx1 = c_off + cell[0]/2;  hole_x = cx1 - hole_dx;  fix_x0 = cx1 - 7.0;
hill_x0 = cx0 - hill_over;
px0 = P/2 + gap_pod;  px1 = px0 + pod_w;  cxp = (px0 + px1)/2;
br_end = px0 - 0.15;  br_x0 = br_end - 5.5;   // bridge: 5.5 mm wide, flat support right up to the pod wall (no lip on the pod)
br_drop = 0.3;          // inside the front/back strips the bridge top falls 0.3 mm towards the tray (water runs away from the joint)
pin0 = px0 + wall;  pin1 = px1 - wall;  pinf = yb0 + wall;  pinb = yb1 - wall;   // pod interior
tilt = -asin(tilt_dz/P);
tch_T = [cxp - btn_dx, btn_y];  tch_P = [cxp + btn_dx, btn_y];
tp_w = [touch[0] + 2*t_fit, touch[1] + 2*t_fit];
frame_t = 1.4;   // touch frame thickness (v25: 1.2)
tp_z0 = ZT - touch_res - touch[2] - frame_t;
batt_x0 = 59.0;  batt_y0 = 57.95;     // right of the rear-left dome (x <= 58.43), left of the right domes (x >= 90.2)
pouch_x0 = 72.9;  pouch_y0 = pinb - 0.3 - pouch[1];    // x 72.9-89.9 (domes from x 90.2), y 52.95-97.95 (0.55 to the clamp ear)
guide_top = 4.0;                      // base guides/lugs end below the pouch (z 4.4)
bay_z = floor_t + sill_h;             // A: battery bay floor (raised to the sill top)
oled_z1 = ZT - oled_lip - oled_glass[2];            // PCB top (glass bottom)
oled_z0 = oled_z1 - oled_pcb[2];                   // PCB back
clamp_t = 1.6;  clamp_z0 = oled_z0 - clamp_t;
oled_boss = [[cxp, disp_y - 9.8], [cxp, disp_y + 9.8]];
oled_ledge = 3.0;                                 // glass without picture at the flush end (30 mm glass, 27 mm picture)
win_cx = cxp;                                     // display window exactly in the middle of the pod
opx0 = win_cx - (oled_win[0] + 2)/2 - oled_ledge;  // PCB far end (left) = glass edge (flush); based on the 27 mm picture
opx1 = opx0 + oled_pcb[0];                        // PCB pin end (right, wires on the back), sits in the wall pocket
gx = opx0 + oled_glass[0]/2;                      // glass centre
oled_wp = opx1 + 0.1 - pin1;                      // pocket depth in the right wall (0.1 mm air at the PCB end)
dome = [[pin0 + 2.3, pinf + 2.3], [pin1 - 2.3, pinf + 2.3], [pin0 + 2.3, pinb - 2.25], [pin1 - 2.3, pinb - 2.25], [pin1 - 2.3, 58.0], [pin1 - 2.3, 80.5]];
wboss = [[pin0 + 1.9, 24.5], [pin0 + 1.9, 50.0]];   // y 24.5 fixed by the board notch; x moved 0.5 towards the wall: 1.5 mm from the pilot to the T touch pocket
  wboss_d = 5.2;  wpost_d = 5.6;   // screw bosses inside the plate-side wall (M2 x 10 ISO 7380 from below like the domes)
dome_z0 = 4.8;          // rib start at the right domes (the domes themselves reach down to the sill pads)
cable_y = 44.0;                          // open channel bridge -> pod
roll_pos = [[-30.0, yb0 + 4.2], [-30.0, yb1 - 4.2]];   // thread wall >= 1.4 up to the top layer under the rounded rim edge   // roll stops (x, y)
foot_pos_pod = [[-44.4, 6.8], [-44.4, cy], [-44.4, 93.4],          // left edge
            [-6.0, 6.8], [-6.0, 93.4],                           // middle, front / back
            [30.0, cy],                                          // right of the cell screws
            [40.5, 6.8], [40.5, 93.4],                           // junction, front / back
            [62.5, 6.8], [62.5, 45.5], [62.5, 93.4],             // pod, inner column (middle one clear of the J4 lead pockets)
            [89.0, 9.0], [91.0, 40.5], [91.0, 89.0]];            // pod, right edge (under the ⏻ key); clear of the J1/SW1 lead pockets and screw heads
// battery under the plate: rear-middle foot left of the cover, rear junction foot dropped (pod feet carry it), [30, cy] forward
foot_pos_plate = [[-44.4, 6.8], [-44.4, cy], [-44.4, 93.4], [-6.0, 6.8], [-16.0, 93.4], [30.0, 48.5], [40.5, 6.8],
                  [62.5, 6.8], [62.5, 45.5], [62.5, 93.4], [89.0, 9.0], [91.0, 40.5], [91.0, 89.0]];
foot_pos = batt_opt == "plate" ? foot_pos_plate : foot_pos_pod;

echo(str("plate top = pod top ", ZT, " mm | with feet ", ZT + foot_h - foot_recess, " mm | base_t ", base_t, " | footprint ", px1 - xb0, " x ", yb1 - yb0));

// ---------------------------------------------------------------------
module rrect(a0, b0, a1, b1, r) { translate([a0 + r, b0 + r]) offset(r) square([a1 - a0 - 2*r, b1 - b0 - 2*r]); }
module plate2d(g = 0) { rrect(-P/2 - g, -g, P/2 + g, P + g, PR + g); }
module under2d(o = 0) { offset(o) rrect(-P/2 + inset, inset, P/2 - inset, P - inset, max(PR - inset, 3)); }
module rrect_lr(a0, b0, a1, b1, rl, rr) { hull() { for (y = [b0 + rl, b1 - rl]) translate([a0 + rl, y]) circle(rl);
    for (y = [b0 + max(rr, 0.01), b1 - max(rr, 0.01)]) translate([a1 - max(rr, 0.01), y]) circle(max(rr, 0.01)); } }
module pod2d(o = 0) { offset(o) rrect_lr(px0, yb0, px1, yb1, pod_rl, PR); }
module body2d(o = 0) { offset(o) rrect_lr(xb0, yb0, px0 + 1, yb1, r_body, 0); }   // base under the plate incl. bridge: one contour with the pod
module body2d_r() { rrect_lr(xb0, yb0, px0 + 6, yb1, r_body, 0); }   // outline for the edge rounding (right side far away)
module hole2d() { offset(r = 1.5) offset(delta = -1.5) body2d(-rim); }               // inside of the rim, rounded corners
module foot2d(o = 0) { union() { body2d(o); pod2d(o); } }
module yz(x0, x1) { translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children(); }
module rib(a, b, z0, z1, t = 2.0) { hull() { translate([a[0], a[1], z0]) cylinder(d = t, h = z1 - z0, $fn = 12); translate([b[0], b[1], z0]) cylinder(d = t, h = z1 - z0, $fn = 12); } }
module seat() { translate([P/2, 0, z_pu]) rotate([0, tilt, 0]) translate([-P/2, 0, -z_pu])     // tilt about the plate's right edge
    translate([seat_dx, seat_dy, 0]) translate([hole_x, cy, 0]) rotate(seat_rot) translate([-hole_x, -cy, 0]) children(); }
module chamfer_prism(o2d_o, z1) {    // footprint with a 45° bottom chamfer, straight up to z1
    // stepped 45° chamfer (works for non-convex outlines; steps = 0.2 mm layers)
    for (k = [0:4]) translate([0, 0, k*ch/5]) linear_extrude(ch/5 + eps) offset(-ch + (k + 0.5)*ch/5) children();
    translate([0, 0, ch - eps]) linear_extrude(z1 - ch + eps) children();
}
// pod screws 7 x M2 x 10 + 1 x M2 x 8 countersunk (90°, head d 3.8: ISO 7046 / DIN 965 / ISO 14581; user 2026-12-20, so the
// screw holes need no supports) from below, in 90° countersinks d 4.0 at the underside down to the d 2.4 hole (z 0.8; 45° over
// the bed). Head top z 0.1 (user 2026-12-19: proud heads scratch the counter), tips z 10.1 (M2 x 10) / 8.1 (M2 x 8); the base
// under the lid domes is 2.8 thick (sill pads), under the plate-side bosses 5.0.
pod_csk_z = 0.1;
module m2cb() { translate([0, 0, -1]) cylinder(d = 2.4, h = 30); translate([0, 0, -eps]) cylinder(d1 = 4.0 + 2*eps, d2 = 2.4, h = (4.0 - 2.4)/2 + eps); }

// ---------------------------------------------------------------------
//  INLAYS (second colour): logo, buttons, signature
// ---------------------------------------------------------------------
module at2(c, sz) { translate([c[0] - sz[0]/2, c[1] - sz[1]/2]) children(); }
module ring2d(c) { translate(c) difference() { circle(7.0, $fn = 120); circle(5.9, $fn = 120); } }
module t_ic(c) { translate(c) { translate([-3.4, 1.9]) square([6.8, 1.3]); translate([-0.65, -3.8]) square([1.3, 5.7]); } }
module p_ic(c) { translate(c) { difference() { circle(3.9, $fn = 96); circle(2.6, $fn = 96); polygon([[0, 0], [-4.5*tan(42), 4.5], [4.5*tan(42), 4.5]]); } translate([-0.65, -0.2]) square([1.3, 4.4]); } }
module icons2d() {
    ring2d(tch_T); ring2d(tch_P); t_ic(tch_T); p_ic(tch_P);
    at2([cxp, 83.5], px_bean_size()) px_bean();
    at2([cxp, 65], px_grind_size()) px_grind();
    at2([cxp, 55], px_zero_size()) px_zero();
}
module inlays() { translate([0, 0, ZT - 0.4]) linear_extrude(0.4) icons2d(); }
// light pipe for the charge LED: printed into the lid as a further material (natural/clear PLA in v27), closes the bore
module led_pipe() { translate([led[0], led[1], led_top + 0.5]) cylinder(d = led_pipe_d, h = ZT - led_top - 0.5); }
sign_x = 72.0;
module sign2d() { translate([sign_x, cy]) rotate(90) mirror([0, 1]) at2([0, 0], px_sign_size()) px_sign(); }   // under the pod, along the long side
module base_sign() { translate([0, 0, 0]) linear_extrude(0.4) sign2d(); }    // first two layers, second colour

// ---------------------------------------------------------------------
//  LID (pod cover, print top-down)
// ---------------------------------------------------------------------
module lid_outer() {
    hull() {
        translate([0, 0, zp]) linear_extrude(eps) pod2d();
        for (k = [0:6]) { t = k*90/6; translate([0, 0, min(ZT - eps, ZT - r_top + r_top*sin(t))]) linear_extrude(eps) pod2d(-r_top*(1 - cos(t))); }   // top ends exactly at ZT
    }
}
z_seam = z_bw + (x_seam - x_k);                        // height where base and lid meet (45° slope)
z_c45 = z_bw + (P/2 + gap_pod - x_k);                   // 45° line at the pod wall (corner before rounding)
zc_fil = z_c45 + r_fil*(sqrt(2) - 1);                   // rounding meets the wall here
x_tfil = P/2 + gap_pod - r_fil + r_fil/sqrt(2);         // rounding starts here on the 45° line
function sk_top(x) = x <= x_tfil ? z_seam + (x - x_seam) : zc_fil - sqrt(max(0, r_fil*r_fil - pow(x - (P/2 + gap_pod - r_fil), 2)));
x_sk = P/2 + 0.275;                // skirt top flat up to here, then 45° up to the wall (no flat overhang when printed upside down)
module skirt() {                   // pod housing reaches under the plate edge: hides the joint, overlaps the rim; top 45°
    intersection() {
        translate([0, yb1 + 1, 0]) rotate([90, 0, 0]) linear_extrude(yb1 - yb0 + 2) polygon(concat(
            [[x_seam + 0.106, z_seam + 0.106]],                                                  // P' (on the 45° line, 0.15 mm from the base)
            [for (i = [1:24]) let(x = x_seam + 0.106 + (px0 - x_seam - 0.106)*i/24) [x, sk_top(x)]],
            [[px0 + 0.3, zc_fil], [px0 + 0.3, zp], [x_lidv, zp], [x_lidv, z_seam + 0.106 - (x_lidv - x_seam - 0.106)]]));
        linear_extrude(30) translate([x_seam, yb0]) square([px0 + 1.5 - x_seam, yb1 - yb0]);
    }
}
nn_d = 1.6;  nn_h = 2.2;   // fingernail notch depth, half height
// USB-C opening profile in (u, v) = (y - usb_y, z - usb_z): 13 mm wide, top corners rounded, straight down to z = zb
module usb2d(o = 0, zb = zp - 1) { offset(o) hull() { translate([-usb_w/2, zb - usb_z]) square([usb_w, 0.01]);
    for (s = [-1, 1]) translate([s*(usb_w/2 - 1.6), usb_top - usb_z - 1.6]) circle(1.6); } }
// switch-lever opening in (y, z): 4.6 wide, open down to the sill (v24-v26.0: a closed slot z 4.4-7.7 - the wall under the
// lever stopped the lid from going on over the soldered switch). v27: a TPU block of the lip ring fills it under the lever
// (sw_tpu_block), the TPU cap covers it from outside.
module sw2d() { translate([sw_slot[0], zp - 1]) square([sw_slot[1] - sw_slot[0], sw_lz[1] - zp + 1]); }
// ---- rounded outer edges along the transition (front and back) + around the rim under the plate
function T_edge(x) = x <= x_seam ? tr_top(x) : sk_top(x);
edge_pts = concat([for (i = [0:70]) let(x = P/2 - 0.4 + (px0 - 0.002 - (P/2 - 0.4))*i/70) [x, T_edge(x)]], [[px0, zc_fil], [px0, zc_fil + 0.4]]);
// cutter = swept square minus swept circle; sweeps built from hulls of thin slices (clean, manifold)
function tang(i) = let(a = edge_pts[max(0, i - 1)], b = edge_pts[min(len(edge_pts) - 1, i + 1)], d = b - a) d/norm(d);
module slice_at(i) { t = tang(i);  n = [-t[1], t[0]];  q = edge_pts[i];
    multmatrix([[-n[0], 0, t[0], q[0]], [0, 1, 0, yb0], [-n[1], 0, t[1], q[1]], [0, 0, 0, 1]]) linear_extrude(0.01, center = true) children(); }
module profile_cutters() {
    ym = (yb0 + yb1)/2;
    for (k = [0, 1]) translate([0, ym, 0]) mirror([0, k, 0]) translate([0, -ym, 0]) difference() {
        for (i = [0:len(edge_pts) - 2]) hull() for (j = [i, i + 1]) slice_at(j) translate([-0.6, -0.6]) square([r_e + 0.6, r_e + 0.6]);
        for (i = [0:len(edge_pts) - 2]) hull() for (j = [i, i + 1]) slice_at(j) translate([r_e, r_e]) circle(r_e, $fn = 48);
    }
}
module rim_round_cut() {
    n = 15;
    for (k = [0:n - 1]) { z0 = z_bw - r_e + k*r_e/n;  zm = z0 + r_e/(2*n);  ins = r_e - sqrt(max(0, r_e*r_e - pow(zm - (z_bw - r_e), 2)));
        translate([0, 0, z0]) linear_extrude(r_e/n + eps) intersection() { difference() { offset(1) body2d_r(); offset(-ins) body2d_r(); } translate([-P, -P]) square([P + br_end, 3*P]); } }
}
module lid() {
    difference() {
        union() {
            // inner corners rounded r 1.5 like the inner edge of the seam groove (covers the groove in the plate-side corners)
            difference() { lid_outer(); translate([0, 0, zp - 1]) linear_extrude(z_ti - zp + 1) offset(r = 1.5) offset(delta = -1.5) pod2d(-wall); }
            for (yy = [yb0, yb1 - 2.0]) translate([px0, yy, zp]) cube([2.0, 2.0, z_bw - r_e - zp + eps]);     // square next to the base
            for (k = [0:14]) let(dz = r_e/15, z0 = z_bw - r_e + k*dz, rr = max(0.01, (k + 0.5)*dz))         // round grows at 45°
                translate([0, 0, z0]) linear_extrude(dz + eps) intersection() { rrect_lr(px0, yb0, px1, yb1, rr, PR);
                    union() { translate([px0, yb0]) square([2.0, 2.0]); translate([px0, yb1 - 2.0]) square([2.0, 2.0]); } }
            // screw bosses in wall + skirt (long side)
            intersection() { lid_outer(); for (b = wboss) translate([b[0], b[1], z_ps + rs_h]) cylinder(d = wboss_d, h = ZT); }   // screw bosses inside, at the plate-side wall, down to the raised pads (z 5.0; v26 4.6)
            intersection() {
                lid_outer();
                union() {
                    // screw domes, merged with the walls
                    for (p = dome) translate([p[0], p[1], z_sill + rs_h]) cylinder(d = 5.2, h = ZT);    // down to the sill pads of the base (z 2.8 with the raised inner sill; v26 2.4)
                    for (k = [4, 5]) rib(dome[k], [pin1 + 0.5, dome[k][1]], dome_z0, ZT);
                    // OLED clamp bosses; the front one ribbed to the light-pipe tube, the tube ribbed to both touch pocket walls;
                    // the back one is a 2.2 mm stub (d 5.2) under the 1.6 top skin, no wall within 13 mm (nothing to tie it to)
                    for (p = oled_boss) translate([p[0], p[1], oled_z0]) cylinder(d = 5.2, h = ZT);
                    rib([led[0], oled_boss[0][1] - 1.2], [led[0], led[1] + 2.3], oled_z0, ZT);
                    rib([tch_T[0] + tp_w[0]/2 + 1.6, led[1]], [led[0] - 2.3, led[1]], tp_z0, ZT);
                    rib([tch_P[0] - tp_w[0]/2 - 1.6, led[1]], [led[0] + 2.3, led[1]], tp_z0, ZT);
                    // touch pocket walls 2 mm
                    for (c = [tch_T, tch_P]) translate([c[0], c[1], tp_z0]) linear_extrude(ZT) difference() {
                        square([tp_w[0] + 4, tp_w[1] + 4], center = true); square(tp_w, center = true); }
                    // backs the fingernail notch (in front of the USB opening), above the board edge
                    translate([pin1 - 1.0, usb_y - usb_w/2 - 5.0, pcb_z1 + 0.2]) cube([1.4, 5.0, ZT]);   // up to the top: no ledge in print; 1.4 behind the notch
                    // hold-down rib on the USB-C shell (0.15 mm air drawn, about 0.1 as printed): the board cannot lift when unplugging
                    translate([pin1 - 2.6, usb_y - 3.0, usb_shell_top + 0.15]) cube([2.6 + 0.5, 6.0, ZT]);
                    // light-pipe tube for the charge LED D1 (ends 0.5 mm above the LED)
                    difference() { translate([led[0], led[1], led_top + 0.5]) cylinder(d = led_tube_d, h = ZT);
                        translate([led[0] - 3, led[1] - 3, 0]) cube([6, 3 - 2.15, 7.2]); }   // flat at y 22.45 below z 7.2: 0.25 clear of the WROOM shield (y <= 22.2, top 6.9)
                    // battery ribs, left half only (the pouch lies right of x 72.9): 803040/903040 0.4 mm air, foam pad on top
                    if (batt_opt == "pod") for (yy = [batt_y0 + 10, batt_y0 + 28]) translate([batt_x0 + 3, yy, bay_z + batt_h + 0.4]) cube([pouch_x0 - 1.4 - batt_x0 - 3, 2.0, ZT]);
                }
            }
        }
        // all walls stand on the sill of the base (dip under the USB-C opening); stepped back over the raised inner sill
        seam_cut();
        lid_rebate();
        // pocket in the right wall: lets the display sit in the middle
        // (its floor rises 45° into the wall: the lid prints upside down, a flat 0.6 floor would be a free ledge)
        hull() { translate([pin1 - 1, disp_y - oled_pcb[1]/2 - 0.3, oled_z0 - 2.3]) cube([1, oled_pcb[1] + 0.6, oled_pcb[2] + 2.3 + 0.3]);
                 translate([pin1 - 1, disp_y - oled_pcb[1]/2 - 0.3, oled_z0 - 2.3 + oled_wp]) cube([1 + oled_wp, oled_pcb[1] + 0.6, oled_pcb[2] + 2.3 + 0.3 - oled_wp]); }
        // slots for the struts
        for (st = struts) translate([px0 - 1, st[0] - rib_t/2 - 0.25, zp - 1]) cube([wall + 2, rib_t + 0.5, st[1][0][1] + 0.4 - zp + 1]);
        // display window + glass pocket
        translate([win_cx - oled_win[0]/2, disp_y - oled_win[1]/2, ZT - oled_lip - 1]) cube([oled_win[0], oled_win[1], 3]);
        translate([gx - oled_glass[0]/2 - t_fit, disp_y - oled_glass[1]/2 - t_fit, oled_z1 - eps]) cube([oled_glass[0] + 2*t_fit, oled_glass[1] + 2*t_fit, oled_glass[2]]);
        // touch pockets
        for (c = [tch_T, tch_P]) translate([c[0] - tp_w[0]/2, c[1] - tp_w[1]/2, tp_z0 - 1]) cube([tp_w[0], tp_w[1], ZT - touch_res - tp_z0 + 1]);
        // inlay recesses
        translate([0, 0, ZT - 0.4]) linear_extrude(1) icons2d();
        // pilot holes: countersunk M2 x 10, head top z 0.1, tip z 10.1 -> pilots end at 11.0 (off the slicing planes);
        // the front plate-side boss (y 24.5, next to the T touch pocket) takes an M2 x 8: tip 8.1, pilot ends at 8.4 as before
        // (deeper would leave < 1.4 to the T touch pocket; an M2 x 6 would grip only 1.1 mm of the lid)
        for (p = concat(dome, wboss)) translate([p[0], p[1], 2]) cylinder(d = 1.7, h = pod_pilot_end(p) - 2);
        for (p = oled_boss) translate([p[0], p[1], 2]) cylinder(d = 1.8, h = clamp_z0 + 4 + 0.35 - 2);   // M2 x 4 from the clamp: tip + 0.35 (pilot end z 13.0, off the lid's slicing planes; skin 1.05)
        // fingernail notch at the front short side of the USB-C cover: 1.6 mm deep at the cover edge, 4.4 mm tall (z 3.8-8.2:
        // 1.4 mm of wall stays under it, v25: 5.6 tall, 0.3 left), ramps out over 4.5 mm.
        // Top and bottom faces 45° (no support when the lid prints upside down), no hole into the housing.
        translate([px1, usb_y - usb_w/2 + 0.8, z_sill + 1.4 + nn_h]) mirror([0, 1, 0]) hull() {
            translate([-nn_d, 0, -(nn_h - nn_d)]) cube([nn_d + 1, 0.01, 2*(nn_h - nn_d)]);   // deepest part, at the cover edge
            translate([0, 0, -nn_h]) cube([1, 0.01, 2*nn_h]);                                 // 45° faces up and down
            translate([0, 0.8 + 4.5, -0.6]) cube([1, 0.01, 1.2]);                             // ramp out to the side
        }
        // USB-C opening (room for the plug body and a silicone dust plug), rounded
        yz(pin1 - eps, px1 + 1) translate([usb_y, usb_z]) usb2d();
        // switch-lever slot (lever protrudes about 2.7 mm)
        yz(pin1 - 1, px1 + 1) sw2d();
        // light-pipe bore (filled by the led_pipe part, second material, flush with the top)
        translate([led[0], led[1], led_top]) cylinder(d = led_pipe_d, h = ZT);
        // cable passage wet -> pod: open to the bottom, closed by the gate grommet
        translate([px0 - 1, gate_y[0], zp - 1]) cube([wall + 2, gate_y[1] - gate_y[0], gate_top - zp + 1]);   // flat top: no point that prints through
    }
}

// ---------------------------------------------------------------------
//  BASE (print bottom-down)
// ---------------------------------------------------------------------
gate_top = 10.0;        // lid notch top, 0.05 off the lid's slicing planes (prints at 10.05, 10.0 after the lid settles; 1.34 above the battery tunnel mouth in B: face seal land). Grommet holes d 2.4 centred z 7.0: bottom 5.8, 0.25 above the open channel floor (z 5.55 at the wall), 1.2 TPU under it to the rise
gate_y = batt_opt == "plate" ? [36.9, cable_y + 2.5] : [cable_y - 2.5, cable_y + 2.5];   // notch span; B: + battery pigtail
pig_hole = [39.3, 7.0];  // option B: battery pigtail hole in the grommet (y, z), the tunnel ends there (1.8 from the open cable channel)
gr_holes = batt_opt == "plate" ? [[cable_y, 7.0], pig_hole] : [[cable_y, 7.0]];     // grommet holes (y, z)
tun_w = 3.2;  tun_z0 = deck_hi + 0.4;      // open cable channel: floor above the deck, rises 0.6 mm towards the pod (water runs back to the drain)
// v24 struts across the junction (through slots in the lid wall) – removed in v25: the seam gasket runs under the
// whole plate-side wall now; the bridge solid already fills x <= br_end, the struts only reached 3 mm into the pod
struts = [];
struts_v24 = [[11.0,  [[px0 - 6, 9.4], [px0 + 2.0, 9.4], [55.6, 7.1]]],      // front, under the T key, ends 0.5 mm before the board edge (x 56.1)
          [38.5,  [[px0 - 6, 9.4], [px0 + 2.0, 9.4], [55.6, 6.6]]],      // middle, beside the cable channel, ends 0.5 mm before the board edge
          [89.5,  [[px0 - 6, 9.4], [px0 + 0.5, 9.4], [54.0, 4.0]]]];     // back, ends before the battery
clip_pos = [[br_x0 - 6, cable_y]];     // cable leaves the cell at its right end: one clip before the channel
module strut(s) { pr = s[1]; for (i = [0:len(pr) - 2]) hull() for (q = [pr[i], pr[i+1]]) translate([q[0] - 0.05, s[0] - rib_t/2, floor_t - eps]) cube([0.1, rib_t, q[1] - floor_t]); }
module inner2d() { intersection() { hole2d(); translate([-P, -P]) square([P + br_x0, 3*P]); } }
module pocket2d() { translate([seat_dx, seat_dy]) translate([cx0 - 1.5, cy - cell[1]/2 - 1.5]) square([fix_x0 - cx0 + 1.5, cell[1] + 3.0]); }
module rim_solid() {     // full-height rim, front/back strips run through to the pod (clean outer contour)
    translate([0, 0, floor_t - eps]) linear_extrude(z_bw - floor_t) difference() {
        intersection() { body2d(); translate([-P, -P]) square([P + br_end, 3*P]); }
        hole2d();
        translate([br_x0 + 1, yb0 + rim]) square([P, yb1 - yb0 - 2*rim]);
    }
}
function tr_top(x) = x <= P/2 ? z_bw                                                        // flat support surface
                    : x <= x_k + r_k*tan(22.5)/sqrt(2) ? z_bw + r_k - sqrt(max(0, r_k*r_k - pow(x - P/2, 2)))   // small round
                    : z_bw + (x - x_k);                                                    // 45° rise
module bridge_solid() {    // flat support up to the pod wall; highest at the wall, falls slightly towards the tray
    hull() {
        translate([br_x0 - 0.05, yb0, floor_t - eps]) cube([0.15, yb1 - yb0, z_bw - br_drop - floor_t]);   // 0.05 into the deck: no coincident faces
        translate([br_end - 0.1, yb0, floor_t - eps]) cube([0.1, yb1 - yb0, z_bw - floor_t]);
    }
}
module deck_solid() {      // low inner deck, falls from the rim to the cell pocket
    difference() {
        translate([0, 0, floor_t - eps]) linear_extrude(deck_hi - floor_t) inner2d();
        hull() { translate([0, 0, deck_hi]) linear_extrude(1) offset(-0.8) inner2d(); translate([0, 0, deck_lo]) linear_extrude(eps) pocket2d(); }
    }
}
module clip(c) { for (s = [-1, 1]) translate([c[0] - 1.5, c[1] + s*1.2 + (s < 0 ? -2.0 : 0), floor_t - eps]) {
    cube([3, 2.0, deck_hi + 3.6 - floor_t]); translate([0, s < 0 ? 2.0 : -0.5, deck_hi + 2.6 - floor_t]) hull() { cube([3, 0.5, 1.0]); translate([0, s < 0 ? -0.5 : 0.5, -0.5]) cube([3, 0.01, 1.5]); } } }
module pod_inside() {
    // upstand inside the lid walls (alignment + water labyrinth)
    difference() {
        translate([0, 0, floor_t - eps]) linear_extrude(4.6 - floor_t) difference() { pod2d(-wall - 0.15); pod2d(-wall - 2.15); }
        translate([px0 - 5, gate_y[0] - gr_fl - 0.3, 0]) cube([10, gate_y[1] - gate_y[0] + 2*gr_fl + 0.6, 10]);
        for (st = struts) translate([px0, st[0] - rib_t/2 - 0.3, 0]) cube([wall + 3, rib_t + 0.6, 10]);
        for (b = wboss) translate([px0, b[1] - 3.7, 0]) cube([b[0] - px0 + 3.2, 7.4, 10]);
        // right side under the board: replaced by the low dam below
        translate([pin1 - 3, dome[1][1] + 2.8, 0]) cube([5, 52.0 - dome[1][1] - 2.8, 10]);   // from the dome cut on: 0.3+ clear of the lid's block at y 8.0
        // rear, behind the 803040 (the cell needs y 57.95-97.95; the upstand would start at y 96.1)
        if (batt_opt == "pod") translate([dome[2][0], pinb - 3, 0]) cube([dome[3][0] - dome[2][0], 5, 10]);   // between the rear domes (cell, pouch)
        // room for the lid domes, which reach down to the sill pads (square: the upstand ends square, no slivers)
        for (p = dome) translate([p[0] - 2.9, p[1] - 2.9, z_sill]) cube([5.8, 5.8, 10]);
        // front, under the module overhang (antenna to y 2.9, module underside z 3.7); top z 3.4 on the layer grid
        translate([65.0, pinf - 1, pcb_z1 - 0.4]) cube([20.0, 4.0, 10]);
    }
    // right side under the board: the sill (to x 94.55, clear of the THT fillets at x <= 94.4) is the dam (v25: 0.6 mm dam)
    difference() { intersection() {
        linear_extrude(20) pod2d(-wall - 0.2);
        union() {
            // PCB posts + ribs to the walls
            for (h = pcb_holes) translate([h[0], h[1], 0]) cylinder(d = post_d, h = pcb_z0);
            for (h = [pcb_holes[0], pcb_holes[2]]) translate([pin0 - 1, h[1] - 1.0, floor_t - eps]) cube([h[0] - pin0 + 1, 2.0, pcb_z0 - floor_t + eps]);
            translate([pcb_holes[1][0], pcb_holes[1][1] - 1.0, floor_t - eps]) cube([pin1 - pcb_holes[1][0] + 1, 2.0, pcb_z0 - floor_t + eps]);
            // support pad under J1 (between the shell legs and the board edge)
            translate([91.6, usb_y - 2.0, floor_t - eps]) cube([2.6, 4.0, pcb_z0 - floor_t + eps]);
            // 803040 compartment: side guides between the domes, front lugs behind the board tongue
            if (batt_opt == "pod") for (yy = [[62.0, 76.0], [85.0, 92.0]]) translate([batt_x0 + batt[0] + t_fit, yy[0], floor_t - eps]) cube([1.6, yy[1] - yy[0], guide_top - floor_t]);
            if (batt_opt == "pod") translate([batt_x0 - t_fit - 1.6, 62.0, floor_t - eps]) cube([1.6, 29.0, guide_top - floor_t]);
            if (batt_opt == "pod") for (xx = [63.0, 81.0]) translate([xx, 56.8, floor_t - eps]) cube([4.0, batt_y0 - t_fit - 56.8, guide_top - floor_t]);
            for (p = dome) translate([p[0], p[1], 0]) cylinder(d = 5.6, h = z_sill + rs_h);      // pads under the lid domes (screw clamps floor + pad to the dome), as high as the raised inner sill
        }
    }
    for (b = wboss) translate([px0, b[1] - 3.2, floor_t]) cube([b[0] - px0 + 3.2, 6.4, 10]); }    // room for the lid bosses
    for (b = wboss) intersection() { linear_extrude(20) pod2d(-wall - 0.2); translate([b[0], b[1], 0]) cylinder(d = wpost_d, h = z_ps + rs_h); }   // pads under the bosses, as high as the raised inner sill on the plate-side rise (z 5.0; in the board notches)
    // A: battery bay floor raised to the sill top (the sill behind the cell then has its full 1.4 lip)
    if (batt_opt == "pod") intersection() { linear_extrude(20) pod2d(-wall - 0.2);
        translate([batt_x0 - t_fit - 1.6, batt_y0 - t_fit, floor_t - eps]) cube([batt[0] + 2*t_fit + 3.2, yb1, sill_h + eps]); }
}
module cell_holes() {
    seat() {
        if (cell_screw == "csk") for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, 0]) { translate([0, 0, -eps]) cylinder(d1 = 6.4, d2 = 3.3, h = 1.6); cylinder(d = 3.3, h = 30); }
        else { hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, -1]) cylinder(d = cell_screw == "cap" ? 5.9 : 6.0, h = 1 + (cell_screw == "cap" ? cap_ceil : 1.75));   // v27 cap: ceiling cap_ceil (world z 2.80-2.84, off the slicing planes)
               for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, 0]) cylinder(d = 3.3, h = 30); }
    }
}
// PETG block (v27) under the fixed end of the load cell: prints with the PLA base in one job (second nozzle) and carries the
// whole screw preload (cap-head recess ceiling + 1.8 clamp layer under the cell, both PETG). A compact block, no thin steps:
// FDM layers bond only over their contact width, so the clamp layer sits on >= 1.4 of PETG all round the head recess
// (1.41 at the corners under the step edge, sides 1.55 at the screw axes, -x 2.55 under the step, +x 2.1 / B 1.45). PLA and PETG do not bond, so the shape holds it:
// it stands on a 1.4 PLA floor (bottom world z 1.4, on the layer grid); beside the clamped part it is 1.45 wider than the
// core on the -y and +y sides (+x: A 1.25, B 0.6) and reaches up to the seat face, so the PLA walls beside and behind the cell stand on its
// top edge and hold it down, and the PLA reaches the floor beside it (>= 1.5 wide; option B: not
// below z 2.0 on the +y side, where the flange is open to the battery cover recess). Under the 0.4 step at the clamp edge it
// is PETG up to the step face (its -x end is open to the free-end pocket); beside the step the flanges end at z 3.0 (seat
// frame) under the PLA walls, and their -x ends lock the block in x. Option B: the battery cover recess (bottom z 2.0) starts
// 1.75 beyond the core on the +y side, so the +y flange runs on to the recess wall (same outline, no sliver); the +x flange
// is only 0.6 (the ear of the front cover screw would leave < 1.4 PLA). Everything above the seat face (the walls beside the
// cell) is PLA. Drawn in the seat frame (shift, rotation, tilt), so its faces meet the seat, the step and the head recess
// exactly.
lcb_x = [fix_x0 - 2.0, cx1 + 0.3];  lcb_hw = hole_dy + 3.3/2 + 1.4;  lcb_fl = 1.45;  lcb_ft = 3.0;  lcb_z0 = 1.4;   // 1.4 PETG round the screw holes
lcb_fx1 = lcb_x[1] + (batt_opt == "plate" ? 0.6 : 1.25);   // +x flange: A 1.25 (the PLA end wall beside it, up to its outer step, stays 1.44);
                                                            // B only 0.6 (1.45 of PETG beside the head recess; the ear of the front cover screw at x 28.5 stays >= 1.4 away)
module lc_block_vol() { intersection() {
    union() {
        seat() {
            translate([lcb_x[0], cy - lcb_hw, -5]) cube([fix_x0 - lcb_x[0], 2*lcb_hw, lcb_ft + 5]);     // core under the step up to the flange top
                       // (the PLA wall foot beside the step stays flat at z 3.0); beside the step: under the PLA walls
            hull() {   // under the step: PETG up to the step face, so the clamp layer joins the core over 2.55 (no 0.55 wall); pokes 0.5 into the
                       // free space above (top base_t + 0.1, step face base_t - 0.4) and 0.5 into the free space under the cell at its -x end, with slanted flanks; 0.2 narrower than
                       // the step and the free-end pocket (half-width cell/2 + 0.8), so none of its faces lies in a face of the base (no
                       // zero-thickness fins or non-manifold edges where PLA and PETG are split)
                translate([lcb_x[0] - 0.5, cy - cell[1]/2 - 0.6, base_t - 1.8 - 0.1]) cube([fix_x0 - lcb_x[0] + 0.5 + eps, cell[1] + 1.2, 0.1 + 1.4]);
                translate([lcb_x[0] - 0.5, cy - cell[1]/2 - 0.3, base_t - 1.8 - 0.1]) cube([fix_x0 - lcb_x[0], cell[1] + 0.6, 0.1 + 1.9]);
            }
            translate([fix_x0, cy - lcb_hw, -5]) cube([lcb_x[1] - fix_x0, 2*lcb_hw, base_t + 5]);                    // core up to the seat face
            for (sy = [-1, 1]) translate([fix_x0 - 1.5, sy > 0 ? cy + lcb_hw : cy - lcb_hw - lcb_fl, -5])
                cube([lcb_fx1 - fix_x0 + 1.5, lcb_fl, lcb_ft + 5]);                                   // side flanges (their -x ends lock the block in x)
            translate([fix_x0, cy - lcb_hw - lcb_fl, -5]) cube([lcb_fx1 - fix_x0, 2*(lcb_hw + lcb_fl), lcb_ft + 5]);   // +x flange
            translate([fix_x0, cy - lcb_hw - lcb_fl, -5]) cube([lcb_fx1 - fix_x0, 2*(lcb_hw + lcb_fl), base_t + 5]);  // beside the clamped part the flanges
                       // reach the seat face: at the sides the clamp layer sits on >= 1.55 of PETG (was 0.1 at the screw axes), and the
                       // PLA walls beside and behind the cell stand on the block's edge and hold it down
        }
        if (batt_opt == "plate") difference() {          // B: +y flange runs on to the wall of the battery cover recess
            seat() union() {
                translate([fix_x0 - 1.5, cy + lcb_hw, -5]) cube([lcb_fx1 - fix_x0 + 1.5, 10, lcb_ft + 5]);
                translate([fix_x0, cy + lcb_hw, -5]) cube([lcb_fx1 - fix_x0, 10, base_t + 5]);   // beside the clamped part up to the seat face (no 0.3 ledge)
            }
            translate([0, 0, -10]) linear_extrude(30) bp_recess2d();
        }
    }
    translate([-100, -100, lcb_z0]) cube([300, 300, 50]);
} }
module base_pla() { difference() { base(); lc_block_vol(); } }
module base_petg() { intersection() { base(); lc_block_vol(); } }
// domed rubber foot d 8 x foot_h (spherical cap, sphere r (16 + h^2)/(2 h) = 4.45 for h 2.5), flat face up at z 0 (dummy for the checks)
module foot_dome() { R = (16 + foot_h*foot_h)/(2*foot_h); intersection() { translate([0, 0, -(foot_h - R)]) sphere(r = R, $fn = 48); translate([-5, -5, -foot_h]) cube([10, 10, foot_h]); } }
// Designed-in supports (v27, the slicer's own supports stay off): every face over the bed that would otherwise bridge or need
// painted supports gets a support of its own, in two parts so each takes its own filament in the slicer:
//   Support_PLA            - the support bodies from the bed up (first layer = PLA like the base), 0.3 from the walls
//                            (the first layer and the tall pocket body of option B 0.4)
//                            (no contact, nothing to fuse into the wall); under the PETG head-recess ceiling it reaches the
//                            ceiling itself (PLA on PETG: no bond), its top 0.4 there 0.2 from the PETG walls
//   Support_interface_PETG - 2 layers (0.4) of PETG on top of the PLA bodies, right against the PLA ceilings (no bond),
//                            0.2 from PLA walls (PETG does not bond to PLA, so it may come closer: more face supported),
//                            0.3 from the PETG block (option B: the ring under the cover land)
// Zones: the foot recesses (0.6 deep: 1 layer PLA + 2 layers PETG), the head recess of the load-cell screws (PETG ceiling: PLA only), option B: the battery cover recess and pocket
// (land z 2.0 and ceiling z 9.8). All ceilings lie on the layer grid (the head-recess ceiling is tilted, world z 3.20-3.24:
// its support follows it in the seat frame). Every support
// body can be pulled out downwards (its outline is inside the opening below it).
sup_g = 0.3;  sup_gi = 0.2;  sup_if = 0.4;
sup_gt = 0.4;   // tall PLA body (option B pocket, 9.4 high): seam zits over 47 layers must not bridge the gap
sup_g1 = 0.4;   // first layer (z 0-0.2) of every PLA body: squish and a wider first line must not close the gap
module sup_pla() {
    for (p = foot_pos) translate([p[0], p[1], 0]) cylinder(d = foot_d - 2*sup_g1, h = foot_recess - sup_if);   // = the first layer
    intersection() {   // head recess (same seat() transform as cell_holes()): the whole support in PLA, ceiling seat z 3.0
        seat() union() {
            hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, -1]) cylinder(d = 5.9 - 2*sup_g, h = 1 + cap_ceil - sup_if);
            hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, cap_ceil - sup_if - eps]) cylinder(d = 5.9 - 2*sup_gi, h = sup_if + eps);
        }
        translate([-P, -P, 0.2]) cube([3*P, 3*P, 10]);
    }
    intersection() {   // its first layer
        seat() hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, -1]) cylinder(d = 5.9 - 2*sup_g1, h = 3);
        translate([-P, -P, 0]) cube([3*P, 3*P, 0.2]);
    }
    if (batt_opt == "plate") {
        linear_extrude(0.2) offset(-sup_g1) bp_recess2d();
        translate([0, 0, 0.2]) linear_extrude(bp_land - sup_if - 0.2) offset(-sup_g) bp_recess2d();
        linear_extrude(bp_ztop - sup_if) offset(-sup_gt) bp_pocket2d();   // its PETG cap stays 0.2 from the walls
    }
}
module sup_petg() {
    for (p = foot_pos) translate([p[0], p[1], foot_recess - sup_if]) cylinder(d = foot_d - 2*sup_gi, h = sup_if);
    if (batt_opt == "plate") {
        translate([0, 0, bp_land - sup_if]) linear_extrude(sup_if) difference() { offset(-sup_gi) bp_recess2d(); bp_pocket2d();   // ring under the land only (ends at the pocket edge),
            offset(sup_g) projection() lc_block_vol(); }                                 // 0.3 clear of the PETG block (PETG would weld to PETG)
        translate([0, 0, bp_ztop - sup_if]) linear_extrude(sup_if) offset(-sup_gi) bp_pocket2d();
    }
}
stop_x = cx0 + 9.0;        // under the free end of the cell, between its screw holes and the gauges
drain_x = cx0 + 1.2;      // lowest point of the pocket (seat is tilted)
module base() { intersection() {   // nothing below the underside (tilted seat parts are cut off flat)
    difference() {
        union() { base_raw(); if (batt_opt == "plate") bp_hump(); }
        sw_notch();
        linear_extrude(60, center = true) slots2d();
        if (batt_opt == "plate") bp_cuts();
    }
    translate([-200, -200, 0]) cube([400, 400, 50]); } }

// K4 drain slots through the tray deck: front and rear zones, clear of feet, hump, cable path and rim
module slots2d() {
    zones = [[yb0 + rim + 2.5, cy - 12.0], [cy + 12.0, yb1 - rim - 2.5]];
    x0 = xb0 + rim + 2.5;  x1 = br_x0 - 3.0;
    difference() {
        for (z = zones) for (y = [z[0] : slot_pitch : z[1] - slot_w])
            for (x = [x0 : slot_len + slot_bar : x1 - 6]) translate([x, y]) square([min(slot_len, x1 - x), slot_w]);
        for (f = foot_pos) translate([f[0], f[1]]) circle(d = foot_d + 3.0);
        for (r = roll_pos) translate([r[0], r[1]]) circle(d = roll_d + 3.0);
        if (batt_opt == "plate") { offset(2.5) bp_hump2d(); offset(1.5) bp_recess2d(); }   // not into the cover ledge
    }
}

// ---------------------------------------------------------------------
//  BATTERY UNDER THE PLATE (batt_opt = "plate")
//  Pocket open to the underside, closed by bp_cover (screwed, flat gasket). Above the cell the base stays closed
//  (1.4 mm skin, top z 11.2, 1.15 mm under the plate). Around the cover recess the base is at least 1.4 mm thick above
//  the recess (bp_roof) and beside it (no screw closer than 1.4 to an edge). The cell plugs into a short pigtail in the slot at
//  its right end (JST PH 2.0); the pigtail (BAT+, BAT-, NTC) runs through a closed tunnel in the bridge and leaves
//  it in the cable gate of the pod. Pocket ceiling and cover land need supports from the bed (open underside).
// ---------------------------------------------------------------------
bp_z0 = bp_cov_t;  bp_land = bp_cov_t + bp_gas_t;
bp_ztop = bp_z0 + bp_cell[2] + bp_air;  bp_top = bp_ztop + bp_skin;
hill_y1 = cy + hill[1]/2;
bp_x0 = bp_c[0] - bp_fit;  bp_xc = bp_c[0] + bp_cell[0] + bp_fit;  bp_x1 = bp_xc + bp_slot;
bp_y0 = bp_c[1] - bp_fit;  bp_y1 = bp_c[1] + bp_cell[1] + bp_fit;
// M2 x 6 countersunk (90°, head d 3.8: ISO 7046 / DIN 965 / ISO 14581; user 2026-12-19: no proud heads, M2 x 5 not
// available) from below in 90° countersinks of the 1.4 cover (d 4.0 at the underside: the head sits 0.1 inside), head top
// z 0.1, tip z 6.1 (6.7 if the foam is crushed flat), 4.1 mm thread from the land z 2.0; pilots end at z 7.4.
// [x, y, pilot top]. No screw at x 17 (v25: 0.95 mm wall to the pocket); the front edge between the corner and x 28.5
// is held by the 1.4 mm cover (deflection: cad/tools/cover_plate.py). Further left the base is only 3.3 high.
// x 28.5: 1.4+ mm from the load-cell screw recess and inside the front hump wall (x >= 26).
// back row 2.3 from the pocket (ear 1.4 to the back face of the base, pilot 1.45 to the pocket)
bp_csk_z = 0.1;  bp_scr_l = 6;   // head top, length (countersunk: incl. the head)
bp_screws = [[28.5, bp_y0 - bp_scr_o, 7.4], [44.0, bp_y0 - bp_scr_o, 7.4],
             [bp_x0 - bp_scr_o, bp_y1 + bp_scr_o, 7.4], [19.6, bp_y1 + bp_scr_o, 7.4], [46.0, bp_y1 + bp_scr_o, 7.4],
             [bp_x0 - bp_scr_o, 70.0, 7.4], [bp_x0 - bp_scr_o, 85.0, 7.4]];
// cover + gasket recess outline: 2.0 beyond the pocket (front edge y 57.2: 2.0 from the load-cell clearance pocket),
// 0.7 on the bridge side, ears around the screws
module bp_recess2d() { union() { bp_pocket2d(bp_flange, bp_flange_r);
    for (p = bp_screws) hull() { translate([p[0], p[1]]) circle(r = bp_ear);
        translate([min(max(p[0], bp_x0), bp_x1) - 0.01, min(max(p[1], bp_y0), bp_y1) - 0.01]) square(0.02); } } }
// base material above and beside the recess: 1.4 mm up to z bp_land + 1.4 (the deck around is lower in places)
module bp_roof() { translate([0, 0, floor_t - eps]) linear_extrude(bp_land + 1.4 - floor_t + eps) intersection() {
    offset(1.4) bp_recess2d(); foot2d(); translate([-P, -P]) square([P + br_end, 3*P]); } }
// the M3 cap head of the load cell (base recess d 5.9 at hole_x, cy + hole_dy): cut from the cover outline as a guard; in v27 the
// cover outline stays about 2.2 clear of it, so this cuts nothing (check_v27: heads >= 0.3 from the cover)
// (same seat() transform as cell_holes(): the cell is shifted, rotated and tilted)
module bp_cellhead2d(o = 0.4) { offset(o) projection() seat() hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, -1]) cylinder(d = 5.9, h = 4.1); }
module cell_heads() { seat() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, cap_ceil - 3.0]) cylinder(d = 5.5, h = 3.0); }   // M3 DIN 912 heads (dummy)
tun2_w = 2.6;  tun2_h = 0.7;  tun2_x = bp_x1 - 1.3;   // tunnel 2.6 wide, 0.7 high + 50° roof (ridge 2.26)
tun2_f = floor_t - 0.2;   // floor run z 1.4 (1.4 skin under it): >= 1.4 normal to the roof under the rising floor of the open cable channel
tun2_zr = pig_hole[1] - tun2_h/2 - 0.25;   // level run floor z 6.4: ridge 8.66, >= 1.4 of bridge top above it
tun2_c = 1.5;                               // 45° chamfer in the lower corner of the riser (easier to pull the wires round; a chamfer in
                                            // the upper corner would leave a knife edge at the bridge face)
tun2_path = [[tun2_x, bp_y0 + 1.6, bp_land + 1.4], [tun2_x, 52.6, bp_land + 1.4], [tun2_x, 47.0, tun2_f],   // 1.4 above the recess
             [tun2_x, pig_hole[0] + tun2_c, tun2_f],                                           // under the open channel
             [tun2_x, pig_hole[0], tun2_f + tun2_c],                                           // corner chamfer
             [br_end - tun2_w/2 - 1.4, pig_hole[0], tun2_zr],                                  // riser (1.4 to the bridge face)
             [br_end + tun2_w/2 + 0.1, pig_hole[0], tun2_zr]];                               // level run, full section through the bridge face
module bp_pocket2d(o = 0, o_r = -1) { translate([bp_x0 - o, bp_y0 - o]) square([bp_x1 - bp_x0 + o + (o_r < 0 ? o : o_r), bp_y1 - bp_y0 + 2*o]); }
module bp_hump2d() {
    hull() { bp_pocket2d(bp_wall); translate([bp_x0 - bp_wall, yb1 - rim - 0.5]) square([bp_x1 + bp_wall - (bp_x0 - bp_wall), 1.0]); }
    // walls round the screws: 2.4 from the axis = 1.4 from the cut thread (d 2.0)
    translate([bp_x0 - bp_scr_o - 2.4, hill_y1 + 1.0]) square([bp_scr_o + 2.4 + 1, yb1 - rim - hill_y1 - 0.5]);   // left wall (screws)
    translate([26.0, bp_y0 - bp_scr_o - 2.4]) square([br_x0 + 0.5 - 26.0, bp_scr_o + 2.4 + 1]);                  // front wall (screws)
}
module bp_hump() { translate([0, 0, floor_t - eps]) linear_extrude(bp_top - floor_t + eps) intersection() { bp_hump2d(); translate([-P, -P]) square([P + br_end, 3*P]); }
    bp_roof(); }
// section: 2.6 x 0.7 + 50° roof; the ridge runs along the segment (ax = 0: along x, 1: along y), so a sloped run has no roof
// face flatter than 50° (v26.0 had a pyramid roof: 43° faces on the sloped run)
module tun2_sec(p, ax) { translate(p) hull() { translate([-tun2_w/2, -tun2_w/2, 0]) cube([tun2_w, tun2_w, tun2_h]);
    if (ax == 1) translate([-0.01, -tun2_w/2, 0]) cube([0.02, tun2_w, tun2_h + 0.6*tun2_w]);
    else translate([-tun2_w/2, -0.01, 0]) cube([tun2_w, 0.02, tun2_h + 0.6*tun2_w]); } }
function tun2_ax(i) = let(d = tun2_path[i + 1] - tun2_path[i]) abs(d[1]) >= abs(d[0]) ? (abs(d[1]) + abs(d[0]) > 0.5 ? 1 : tun2_ax(i + 1)) : 0;
module bp_tunnel_cut() { for (i = [0 : len(tun2_path) - 2]) hull() { tun2_sec(tun2_path[i], tun2_ax(i)); tun2_sec(tun2_path[i + 1], tun2_ax(i)); } }
module bp_tunnel() { intersection() { bp_tunnel_cut(); translate([-P, -P, -1]) cube([P + br_end + 0.05, 3*P, 30]); } }   // the void in the base (checks)
module bp_cuts() {
    translate([0, 0, bp_z0 - eps]) linear_extrude(bp_ztop - bp_z0 + eps) bp_pocket2d();                // cell + connector slot
    translate([0, 0, -1]) linear_extrude(1 + bp_land) bp_recess2d();                                        // cover + gasket recess
    for (p = bp_screws) translate([p[0], p[1], bp_land - eps]) cylinder(d = 1.7, h = p[2] - bp_land + eps);   // M2 pilots
    bp_tunnel_cut();     // past the bridge face only air above the sill (z >= 3.35)
}
// stiffening rib on the inner face along the right edge (that edge has no screws): inside the connector slot, left of
// the wire tunnel, under the plug (rib top z 2.7, plug from z 2.9)
bp_rib = [bp_xc + 0.3, tun2_x - tun2_w/2 - 0.3, bp_y0 + 0.8, bp_y1 - 0.8, bp_cov_t + 1.3];   // x0, x1, y0, y1, z top
module bp_cover() { difference() { union() { linear_extrude(bp_cov_t) difference() { offset(-0.15) bp_recess2d(); bp_cellhead2d(); }
        translate([bp_rib[0], bp_rib[2], bp_cov_t - eps]) cube([bp_rib[1] - bp_rib[0], bp_rib[3] - bp_rib[2], bp_rib[4] - bp_cov_t + eps]); }
    for (p = bp_screws) translate([p[0], p[1], 0]) { translate([0, 0, -1]) cylinder(d = bp_hole, h = 5);
        translate([0, 0, -eps]) cylinder(d1 = 4.0 + 2*eps, d2 = bp_hole, h = (4.0 - bp_hole)/2 + eps); } } }   // 90° countersinks (45° over the bed)
// flat gasket, cut from 1 mm EPDM sponge (template: part bp_gasket_2d as SVG, print at 100 %): one closed band, as large
// as the cover, reaching 0.25 into the pocket (inside the 0.3 cell fit) and 2.5 into the connector slot, so every strip
// is >= 0.9 wide; holes d 1.5 punched for the screws (the sponge stretches over the M2). No hard stop: tighten until the cover is flush (foam ~0.6 mm).
module bp_gasket2d() { difference() { offset(-0.15) bp_recess2d();
    translate([bp_x0 + 0.25, bp_y0 + 0.25]) square([bp_x1 - 2.5 - bp_x0 - 0.25, bp_y1 - bp_y0 - 0.5]);
    bp_cellhead2d(); for (p = bp_screws) translate([p[0], p[1]]) circle(d = 1.5); } }
module bp_gasket() { translate([0, 0, bp_cov_t]) linear_extrude(bp_gas_t) bp_gasket2d(); }
module bp_cell_dummy() { translate([bp_c[0], bp_c[1], bp_z0]) cube(bp_cell);
    translate([bp_xc + 0.25, bp_y0 + 8, bp_z0 + 1.5]) cube([4.5, 13.0, 6.0]); }      // JST PH pair, on its side, in the slot

// ---------------------------------------------------------------------
//  POD SEAM GASKET
//  TPU lip ring (v27; v26: cord) in a groove under all four lid walls. v26: all four walls stand on a 0.8 mm sill of the base and the groove
//  sits in the sill, so the floor under the groove is the full 1.6 (v25: 0.85 in front, right and back). Under the
//  USB-C opening the sill dips to the floor (45° ramps; the plug body needs the room): there the floor under the
//  11.5 mm of groove is 0.8 (a 1.3 mm wide notch in the 1.6 floor), loaded only by the TPU cover. On the plate side
//  the sill rises to z 4.6 between the corner domes (45° ramps): the base is 4.6 mm thick across the junction plate
//  area -> pod instead of 2.35 (the struts of v24 had to go for the seal; cad/tools/junction.py). Cable gate: TPU
//  grommet on the sill above the lip ring (v26: pressed onto the cord). Hard stop = screw pads under the domes and bosses and the 0.55 outer rib (v27: the lid steps back over the raised inner sill).
// ---------------------------------------------------------------------
z_sill = floor_t + sill_h;
sill_w = sl_o + sl_w + 1.4;   // 3.25: 1.4 mm of sill inside the groove (reaches 1.25 under the pod interior)
dip_y = [usb_y - usb_w/2 + sill_h, usb_y + usb_w/2 - sill_h];   // dip under the USB-C opening, flat at the floor; the 45° ramps lie
                                                                 // inside the opening (no thin lid wedge beside it), flat 11.5 mm
dip_zone = [dip_y[0] - sill_h - 2, dip_y[1] + sill_h + 2];
// air above the sill top in (y, z) around the dip
module dip_air2d() { polygon([[dip_zone[0] - 1, z_sill], [dip_y[0] - sill_h, z_sill], [dip_y[0], floor_t], [dip_y[1], floor_t],
    [dip_y[1] + sill_h, z_sill], [dip_zone[1] + 1, z_sill], [dip_zone[1] + 1, 30], [dip_zone[0] - 1, 30]]); }
module dip_prism(o = 0) { yz(pin1 - 1, px1 + 1) offset(r = o) dip_air2d(); }
// plate-side rise: profile in (y, z), ramps clear of the corner domes (lid domes reach y 6.2 / 93.4)
z_ps = deck_hi;   // 4.6
rise_y = [6.6, 6.6 + (z_ps - z_sill), 93.25 - (z_ps - z_sill), 93.25];
rise_x = [br_end - eps, px0 + sill_w];
module rise_air2d() { polygon([[yb0 - 2, z_sill], [rise_y[0], z_sill], [rise_y[1], z_ps], [rise_y[2], z_ps], [rise_y[3], z_sill],
    [yb1 + 2, z_sill], [yb1 + 2, 30], [yb0 - 2, 30]]); }
module rise_prism(o = 0, x0 = rise_x[0], x1 = rise_x[1]) { yz(x0, x1) offset(r = o) rise_air2d(); }
module rise_solid() { intersection() { yz(rise_x[0], rise_x[1]) difference() { translate([rise_y[0], floor_t - eps]) square([rise_y[3] - rise_y[0], z_ps - floor_t + eps]); rise_air2d(); }
    linear_extrude(30) foot2d(); } }
module sill2d() { difference() {
    union() { difference() { pod2d(); pod2d(-sill_w); }
        intersection() { translate([br_end - eps, yb0 - 1]) square([px0 + sill_w - br_end + eps, yb1 - yb0 + 2]); foot2d(); } }
    // right side under the board: the THT fillets at x <= 94.4 need the room, the sill ends at the low dam line (lip 0.93)
    translate([pin1 - sill_w, 8.0]) square([94.55 - (pin1 - sill_w), 44.0]);
} }
// block under the switch lever (v27: TPU, part of the lip ring): fills the lid opening from the groove bottom up to 0.4
// under the lever (KiCad model + pcb_dz: lever bottom z 4.8), top falls 0.3 to the outside (drains out). It sits in a
// notch of the sill (floor z 1.6, open to the outside) and is pressed 0.05 per side into the notch and the lid opening;
// the ring runs on through it on both sides. v26 had a base block with a closed channel for the cord.
sw_blk = [sw_slot[0] - sw_fit, sw_slot[1] + sw_fit, 4.4, 4.1];   // y0, y1, top inside, top outside
module sw_notch() { translate([pin1, sw_slot[0], z_sill - sl_dep]) cube([px1 + 1 - pin1, sw_slot[1] - sw_slot[0], 10]); }
module sw_tpu_block() {
    hull() { translate([pin1 - sw_fit, sw_blk[0], z_sill - sl_dep]) cube([0.01, sw_blk[1] - sw_blk[0], sw_blk[2] - (z_sill - sl_dep)]);
             translate([px1 - 0.01, sw_blk[0], z_sill - sl_dep]) cube([0.01, sw_blk[1] - sw_blk[0], sw_blk[3] - (z_sill - sl_dep)]); } }
module sill_solid() { difference() { translate([0, 0, floor_t - eps]) linear_extrude(sill_h + eps) sill2d(); dip_prism(); } rise_solid(); }
// air above the sill top: z_sill, on the plate side the rise (z 4.6), under the USB-C opening the dip
module sill_air() { union() {
    difference() { translate([-2*P, -P, z_sill]) cube([4*P, 3*P, 30]); translate([rise_x[0], -P, -1]) cube([rise_x[1] - rise_x[0], 3*P, 40]); }
    rise_prism(); dip_prism(); } }
// v27: raised inner sill, the sill inside the groove stands rs_h above the sill top (follows the rise and the dip). Under
// the board edge (y 8-52) its top is the board underside (z 2.8; the sill there ends at x 94.55 as before). Option A: none
// at the back between the rear domes, where the 803040 / pouch tray end 0.45 / 0.35 behind the groove (no room for a
// printable strip); the dome pads (raised as well) stand at both ends and the lid rebate leaves 0.6 above the sill there,
// more than the fin is thick: the fin cannot get pinched.
module rs2d() { difference() { intersection() { offset(r = 1.5) offset(delta = -1.5) pod2d(-sl_o - sl_w); sill2d(); }
    if (batt_opt == "pod") translate([dome[2][0], pinb - 5]) square([dome[3][0] - dome[2][0], 10]); } }
module rs_solid() { difference() { translate([0, 0, floor_t - eps]) linear_extrude(10) rs2d(); translate([0, 0, rs_h]) sill_air(); } }
// lid rebate: everything of the lid, grommet and USB-C cover from rs_gap in front of the raised inner sill inwards stays rs_clr
// above it; the lid domes and the plate-side bosses (d 5.2) sit on their raised pads (d 5.6) instead (rs_h)
module rb_cut(dz) { difference() {
    translate([0, 0, zp - 1]) linear_extrude(10) difference() { offset(r = 1.5 + rs_gap) offset(delta = -1.5) pod2d(-sl_o - sl_w); pod2d(-sill_w - 0.5); }
    translate([0, 0, dz]) sill_air(); } }
module lid_rebate() {
    difference() { rb_cut(rs_h + rs_clr); for (p = concat(dome, wboss)) translate([p[0], p[1], -1]) cylinder(d = 5.2, h = 40); }
    rb_cut(rs_h);
}
// lid: nothing below the sill top (the lid wall follows the dip ramps and the plate-side rise, 0.15 clear of its inner face)
module seam_cut() { difference() { translate([0, 0, zp - 1]) linear_extrude(z_sill - zp + 1) offset(3) pod2d(); dip_prism(); }
    // ramps 0.1 clear in y: the sliced lid sits up to 0.05 higher than the sliced base, which on a 45° ramp is 0.05 into it;
    // 0.1 leaves 0.05 as printed (0.15 cost too much squeeze at the ramp feet: v26 cord 0.07)
    yz(px0 - 1, rise_x[1] + 0.15) for (dy = [-0.1, 0.1]) translate([dy, 0]) difference() { translate([rise_y[0] - 1, zp - 1]) square([rise_y[3] - rise_y[0] + 2, z_ps - zp + 1]); rise_air2d(); } }
// inner edge rounded r 1.5 (v26.0: sharp at the plate-side corners, cord centre-line radius only ~0.45): the groove widens
// in the corners (v26: for the d 1.0 cord; v27: the lip ring follows the same outline)
module sl_ring2d() { difference() { pod2d(-sl_o); offset(r = 1.5) offset(delta = -1.5) pod2d(-sl_o - sl_w); } }
ps_band = [px0 + sl_o, px0 + sl_o + sl_w];   // groove band on the plate side
module seal_groove() {
    difference() { translate([0, 0, z_sill - sl_dep]) linear_extrude(30) sl_ring2d(); translate([px0 - 1, rise_y[0], -1]) cube([sill_w + 1, rise_y[3] - rise_y[0], 40]); }
    // on the plate side: groove bottom offset normal to the rise and its ramps
    intersection() { rise_prism(sl_dep, px0, px0 + sill_w); translate([ps_band[0], rise_y[0] - 1, -1]) cube([sl_w, rise_y[3] - rise_y[0] + 2, 40]); }
    // in the dip: groove bottom offset normal to the floor and the ramps
    intersection() { dip_prism(sl_dep); translate([px1 - sl_o - sl_w, dip_zone[0], -1]) cube([sl_w, dip_zone[1] - dip_zone[0], 40]); }
}
// TPU lip ring: band between the offsets d0 and d1 from the pod outline (inner edge rounded like the groove)
module lp_ring2d(d0, d1) { difference() { pod2d(-d0); offset(r = 1.5) offset(delta = -1.5) pod2d(-d1); } }
// layers of the profile: [v0, v1, u0, u1]; the fin layers lean inward, each placed at its mid-height (as sliced)
function lp_layers() = concat([[0, lp_foot[2], lp_foot[0], lp_foot[1]]],
    [for (k = [0:lp_n - 1]) let(v0 = lp_foot[2] + k*(lp_h - lp_foot[2])/lp_n, v1 = v0 + (lp_h - lp_foot[2])/lp_n,
        u0 = lp_fin_u + ((v0 + v1)/2 - lp_foot[2])*tan(lp_lean)) [v0, v1, u0, u0 + lp_fin_w]]);
module seal_lip_ring() { for (L = lp_layers()) translate([0, 0, L[0]]) linear_extrude(L[1] - L[0] + (L[1] < lp_h ? 0.01 : 0)) lp_ring2d(sl_o + L[2], sl_o + L[3]); }
// flat: as printed (groove bottom = bed), free (not bent)
module seal_lip_flat() { seal_lip_ring(); translate([0, 0, -(z_sill - sl_dep)]) sw_tpu_block(); }
// in place: on the groove bottom, along the plate-side rise and the USB-C dip (profile normal to the ramps), free (not bent:
// the fin top overlaps the lid, the grommet and the USB-C cover by the 0.2 interference)
module seal_lip_inplace() {
    difference() {
        translate([0, 0, z_sill - sl_dep]) seal_lip_ring();
        translate([pin1 - 1, dip_zone[0], -1]) cube([wall + 2, dip_zone[1] - dip_zone[0], 40]);
        translate([px0 - 1, rise_y[0], -1]) cube([sill_w + 1, rise_y[3] - rise_y[0], 40]);
    }
    for (L = lp_layers()) {
        intersection() {
            difference() { rise_prism(sl_dep - L[0], px0, px0 + sill_w); rise_prism(sl_dep - L[1] - 0.01, px0 - 1, px0 + sill_w + 1); }
            translate([px0 + sl_o + L[2], rise_y[0] - 0.01, -1]) cube([L[3] - L[2], rise_y[3] - rise_y[0] + 0.02, 11]);
        }
        intersection() {
            difference() { dip_prism(sl_dep - L[0]); dip_prism(sl_dep - L[1] - 0.01); }
            translate([px1 - sl_o - L[3], dip_zone[0], -1]) cube([L[3] - L[2], dip_zone[1] - dip_zone[0], 11]);
        }
    }
    sw_tpu_block();
}
// gate grommet, TPU 95A: fills the lid notch (0.05 interference), stands on the outer rib and presses the lip fin like the lid,
// stepped over the raised inner sill (v27: from x 52.975 it rests on it, z 5.0 – no rs_clr, which would leave only 0.6
// of TPU under the cable hole; the fin cannot reach up there anyway). The step is a 45° chamfer from x 52.575, because
// the grommet prints flange down and a square step would be a 0.4 ceiling; inner flange against the wall.
// Holes with a 0.3 slit up to the top (cable is pushed in from above); print flange down (x up), no supports.
module gate_grommet() {
    difference() {
        union() {
            // block: outer face against the bridge face (pushed there on assembly, held by the notch interference; v26.0 stood
            // 0.05 off it), the play moves to the flange side (gr_gap 0.25: more than the lid's play in x); tunnel mouth (B) and hole are sealed with silicone there
            translate([br_end, gate_y[0] - gr_int, z_ps]) cube([pin0 + gr_gap - br_end, gate_y[1] - gate_y[0] + 2*gr_int, gate_top + gr_int - z_ps]);
            translate([pin0 + gr_gap, gate_y[0] - gr_fl, z_ps]) cube([gr_fl, gate_y[1] - gate_y[0] + 2*gr_fl, gate_top - z_ps]);
        }
        for (h = gr_holes) { translate([br_end - 1, h[0], h[1]]) rotate([0, 90, 0]) cylinder(d = gr_hole, h = 10);
            translate([br_end - 1, h[0] - 0.15, h[1]]) cube([10, 0.3, 20]); }
        gr_rebate();
    }
}
module gr_rebate() { x1 = px0 + sl_o + sl_w - rs_gap;  zr = z_ps + rs_h;   // rests on the raised sill (TPU on PLA): 0.8 TPU under the cable hole
    translate([0, gate_y[1] + 5, 0]) rotate([90, 0, 0]) linear_extrude(gate_y[1] - gate_y[0] + 10)
        polygon([[x1 - (zr - z_ps) - 1, z_ps - 1], [x1, zr], [px0 + 10, zr], [px0 + 10, z_ps - 1]]); }   // 45° line runs on below the bottom face (no vertex in it)

module base_raw() {
    difference() {
        union() {
            chamfer_prism(0, floor_t) foot2d();
            rim_solid();
            bridge_solid();
            deck_solid();
            seat() translate([fix_x0 - 4.5, cy - 9, floor_t - eps]) cube([cx1 + 3.0 - fix_x0 + 4.5, 18, base_t + 2.0 - floor_t]);   // v27: from fix_x0 - 4.5 (v26 - 3.0): 3.0 PLA in front of the -x ends of the PETG side flanges, which lock the block in x
            for (c = clip_pos) clip(c);
            for (st = struts) strut(st);
            pod_inside();
            sill_solid();     // sill under all lid walls (merges with the upstand)
            rs_solid();       // v27: raised inner sill (stop for the lip fin)
            for (r = roll_pos) intersection() { translate([r[0], r[1], floor_t - eps]) cylinder(d = roll_d, h = z_bw - floor_t + eps); linear_extrude(30) body2d(); }
        }
        rim_round_cut();
        // cell: free space under the free end / flexure, clamped-end seat
        seat() {
            translate([cx0 - 1.0, cy - cell[1]/2 - 0.8, floor_t + 0.3]) cube([fix_x0 - 2.0 - cx0 + 1.0, cell[1] + 1.6, 30]);   // floor >= 1.4 at the tilted end
            translate([fix_x0 - 2.0 - eps, cy - cell[1]/2 - 0.8, base_t - 0.4]) cube([2.0 + 2*eps, cell[1] + 1.6, 30]);
            translate([fix_x0, cy - cell[1]/2 - t_fit, base_t]) cube([cx1 - fix_x0 + 0.3, cell[1] + 2*t_fit, 30]);
            translate([drain_x, cy, -1]) cylinder(d = 3.0, h = 10);            // the one drain (lowest point)
            translate([stop_x, cy, -1]) cylinder(d = stop_pilot, h = 10);      // overload stop, M3 hand-tapped
        }
        for (r = roll_pos) translate([r[0], r[1], -1]) cylinder(d = stop_pilot, h = 30);   // roll stops, M3 hand-tapped through
        cell_holes();
        // open cable channel through the bridge (cable is laid in from above)
        hull() { translate([br_x0 - 1, cable_y - tun_w/2, tun_z0]) cube([0.1, tun_w, 30]); translate([px0 + 0.5, cable_y - tun_w/2, tun_z0 + 0.6]) cube([0.1, tun_w, 30]); }
        for (p = concat(dome, wboss)) translate([p[0], p[1], 0]) m2cb();
        seal_groove();
        for (p = foot_pos) translate([p[0], p[1], -eps]) cylinder(d = foot_d, h = foot_recess + eps);
        // PCB post pilots (M2 x 3: 2.0 mm thread, end 0.6 mm above the underside)
        for (h = pcb_holes) translate([h[0], h[1], post_skin]) cylinder(d = post_pilot, h = 10);
        // pockets under the THT leads (trimmed leads + fillets)
        for (t = tht) translate([t[0], t[1], floor_t - tht_pocket]) hull() for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(t[2]/2 - min(t[2], t[3])/2), sy*(t[3]/2 - min(t[2], t[3])/2), 0]) cylinder(d = min(t[2], t[3]) + 1.8, h = 10);
        translate([0, 0, -1]) linear_extrude(1.4) sign2d();
    }
    // overload stop boss (after the pocket cut)
    seat() translate([stop_x, cy, 0]) difference() { cylinder(d = stop_d, h = z_c0 - stop_air); translate([0, 0, -1]) cylinder(d = stop_pilot, h = 10); }
}

// ---------------------------------------------------------------------
//  SMALL PARTS
// ---------------------------------------------------------------------
module touch_frame(c = [0, 0]) {
    fw = tp_w[0] - 0.2;  fl = tp_w[1] - 0.2;
    translate([c[0], c[1], tp_z0]) {
        difference() { translate([-fw/2, -fl/2, 0]) cube([fw, fl, frame_t]); translate([-fw/2 + 2.0, -fl/2 + 2.0, -1]) cube([fw - 4.0, fl, 4]); }
        for (sx = [-1, 1]) for (yy = [-fl/3, fl/3]) translate([sx*(fw/2 + 0.1), yy, frame_t/2]) cube([0.4, 1.0, frame_t], center = true);
    }
}
module oled_clamp() {   // flat frame: presses only on the two free zones of the PCB back (full width), open over all parts
    wy0 = disp_y - oled_pcb[1]/2 - t_fit;  wy1 = disp_y + oled_pcb[1]/2 + t_fit;
    xb0 = opx1 - oled_free_B[1];  xb1 = opx1 - oled_free_B[0];  xa0 = opx1 - oled_free_A[1];  xa1 = opx1 - oled_free_A[0];
    translate([0, 0, clamp_z0]) difference() {
        union() {
            translate([xa0, wy0 - 2.2, 0]) cube([xb1 - xa0, wy1 - wy0 + 4.4, clamp_t]);                         // frame
            // ears d 5.2 (1.4 round the d 2.4 hole): the back ear ends at y 52.4, 0.35 clear of the vape pouch even with the screw play
            for (p = oled_boss) hull() { translate([p[0], p[1], 0]) cylinder(d = 5.2, h = clamp_t); translate([p[0] - 4, p[1] < disp_y ? wy0 - 2.2 : wy1, 0]) cube([8, 2.2, clamp_t]); }
        }
        translate([xa1, wy0 - 0.3, -1]) cube([xb0 - xa1, wy1 - wy0 + 0.6, clamp_t + 2]);                             // window over U2, resistors, capacitors, via row
        for (p = oled_boss) translate([p[0], p[1], -1]) cylinder(d = 2.4, h = clamp_t + 2);                          // clearance for M2 (0.2 play)
    }
}
// USB-C cover, TPU 95A, printed face down (local x = along the wall, y = height around usb_z, z = depth into the wall).
// Profile = opening plus usb_fs on the sides and the top (press fit: seals the opening; v26.0 had 0.05 play, a leak path
// round the cover into the pod), bottom = dip minus fit_o (the lip fin stays below it); the pocket grips the receptacle shell (fit_i < 0).
// Pushed in after the lid is on (lead-in edge first).
usb_fs = 0.10;
module usb_cover(fit_o = 0.05, fit_i = -0.10) {
    difference() {
        linear_extrude(wall) intersection() { usb2d(usb_fs, zp - 1);       // bottom follows the dip (ramps inside the opening)
            // net: bottom on the floor top; ramp faces 0.1 clear in y (the sliced base steps stand up to 0.07 proud of the drawn ramp)
            translate([-usb_y, usb_lift - usb_z]) intersection_for (dy = [-0.1, 0.1]) translate([dy, 0]) offset(delta = -fit_o) dip_air2d(); }
        // pocket on the J1 shell (KiCad model: 8.94 x 3.16, corner radius about 1.3); 0.05 extra height, so the grip is |fit_i| on the sides, |fit_i| - 0.05 top and bottom
        // v27: stepped back over the raised inner sill like the lid (lid_rebate in the cover's frame: world = T + M local)
        multmatrix([[0, -1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, 0]]) translate([-px1, -usb_y, -usb_z]) lid_rebate();
        translate([0, 0, usb_rec]) linear_extrude(wall) offset(fit_i) hull() for (s = [-1, 1], t = [-1, 1]) translate([s*(8.94/2 - 1.3), t*(3.26/2 - 1.3)]) circle(r = 1.3, $fn = 40);
        // 0.3 x 45° lead-in on the bottom inner edge: keeps clear of the groove edge (v26: slid over the cord)
        translate([0, zp - usb_z - 0.02, wall + 0.02]) rotate([45, 0, 0]) cube([40, 0.36*sqrt(2), 0.36*sqrt(2)], center = true);   // off the faces: clean mesh
    }
}

// switch-lever cap, TPU 95A (v26): pushed onto the SK12D07VG5 lever (2 x 2, protrudes ~2.7 from the wall face); its
// flange lies on the wall face and covers the 4.6 x 5.3 slot (open down to the sill) in both lever positions (lever centre y 29 / 31, z 5.8-6.5
// between the drawing and the KiCad model). Splash cover, not a tight seal. The cap is the switch knob.
// Local frame: z = out of the wall (flange at z 0..cap_fl), x = along the wall (y), y = up (z). Printed flange down.
cap_fl = 0.8;  cap_fw = [6.9, 5.6];  cap_fx = [-3.4, 3.5];  cap_fz = [-3.55, 2.8];   // cap_fz: flange in z from the lever centre (centre z 5.8: down to z 2.25, over the TPU block)   // flange along y (local x: -3.4 .. +3.5 from the lever): covers the slot
// (27.7-32.3) by >= 0.1 at the front edge (lever at y 31) and 0.2 at the back edge (lever at y 29), and stays 0.1 clear of a
// 12.0 mm wide USB-C plug body (y <= 25.5) with the lever at y 29. Coverage and plug clearance add up to 0.2: the web between the
// slot and the USB-C opening is only 1.7 wide. A wider plug (spec maximum 12.35) touches the soft flange.
cap_sock = 1.9;  cap_dep = 3.6;  cap_body = 4.7;   // body: 1.4 walls round the socket;   // socket 3.6 deep + 45° roof (lever sticks out 2.67)
module switch_cap() {
    difference() {
        union() {
            translate([cap_fx[0], cap_fz[0], 0]) cube([cap_fx[1] - cap_fx[0], cap_fz[1] - cap_fz[0], cap_fl]);
            translate([-cap_body/2, -cap_body/2, 0]) cube([cap_body, cap_body, cap_dep + cap_sock/2 + 0.8]);   // 0.8 above the roof apex
        }
        translate([-cap_sock/2, -cap_sock/2, -1]) cube([cap_sock, cap_sock, cap_dep + 1]);    // socket, 0.05 interference per side
        translate([0, 0, cap_dep - eps]) linear_extrude(cap_sock/2 + eps, scale = 0.01) square(cap_sock, center = true);   // 45° roof: no bridge
    }
}
// in place on the lever: lever 2.0 x 2.0, centre z 5.8 (5.7 in the KiCad frame + pcb_dz), tip x 100.0 (KiCad model of SW1; d_switch is a coarse envelope), y 29 / 31
module switch_cap_inplace(ly = 29.0, lz = 5.7 + pcb_dz) { translate([px1, ly, lz]) multmatrix([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]]) switch_cap(); }
// ---------------------------------------------------------------------
//  BOUGHT PARTS
// ---------------------------------------------------------------------
module plate_dummy() {
    color("#cfd2d6") translate([0, 0, z_pu]) linear_extrude(PT) plate2d();
    color("#a8acb2") translate([hill_x0, cy - hill[1]/2, z_c1]) cube([hill[0], hill[1], hill_h + eps]);
}
module cell_dummy() { seat() { color("silver") translate([cx0, cy - cell[1]/2, z_c0]) cube(cell); color("white") translate([c_off - 9, cy - 4, z_c0 - 1.2]) cube([18, 8, 1.2 + eps]); } }
module oled_dummy() {
    translate([gx - oled_glass[0]/2, disp_y - oled_glass[1]/2, oled_z1]) cube([oled_glass[0], oled_glass[1], oled_glass[2]]);
    translate([opx0, disp_y - oled_pcb[1]/2, oled_z0]) cube(oled_pcb);
    translate([opx1 - 27.1, disp_y - oled_pcb[1]/2 + 0.3, oled_z0 - 1.2]) cube([27.1 - 8.6, oled_pcb[1] - 0.6, 1.2]);      // parts on the back (U2 .. via row)
    translate([opx1 - 2.8, disp_y - 5.0, oled_z0 - 2.0]) cube([2.4, 10.0, 2.0]);                                         // solder joints of the pins
}
// board C: PCB from the KiCad outline, all parts from the KiCad 3D export (cad/tools/board_c_parts.stl),
// SW1 as boxes from its drawing (the library model is lower than the real part)
module d_pcb() { difference() { translate([0, 0, pcb_z0]) linear_extrude(pcb_t) polygon(pcb_outline);
    for (h = pcb_holes) translate([h[0], h[1], 0]) cylinder(d = 2.2, h = 10); } }
module d_parts() { translate([0, 0, pcb_dz]) import("../tools/board_c_parts.stl"); }
module d_switch() { translate([90.6, 25.65, pcb_z1]) cube([4.4, 8.7, 4.7]); translate([95.0, 28.0, pcb_z1 + 1.7]) cube([5.0, 4.0, 2.0]); }
module d_screws() { for (h = pcb_holes) translate([h[0], h[1], pcb_z1]) { cylinder(d = 3.8, h = 2.0); translate([0, 0, -3]) cylinder(d = 2.0, h = 3); } }
// bought fasteners and feet under the base (checks): 8 countersunk pod screws (7 x M2 x 10 + 1 x M2 x 8, head top z 0.1),
// domed feet d 8 x 2.5 in their 0.6 recesses, roll-stop set screws M3 x 10 DIN 913 with the tip set 0.5 under the plate,
// option B: 7 countersunk cover screws M2 x 6 (head top z 0.1)
roll_set = 0.5;
function pod_scr_len(p) = p == wboss[0] ? 8 : 10;
function pod_pilot_end(p) = p == wboss[0] ? 8.4 : 11.0;
module d_fasteners() {
    for (p = concat(dome, wboss)) translate([p[0], p[1], pod_csk_z]) { cylinder(d1 = 3.8, d2 = 2.0, h = 0.9); cylinder(d = 2.0, h = pod_scr_len(p)); }
    for (f = foot_pos) translate([f[0], f[1], foot_recess]) foot_dome();
    for (r = roll_pos) translate([r[0], r[1], z_pu - roll_set - 10]) cylinder(d = 3.0, h = 10);
    if (batt_opt == "plate") for (p = bp_screws) translate([p[0], p[1], bp_csk_z]) { cylinder(d1 = 3.8, d2 = 2.0, h = 0.9); cylinder(d = 2.0, h = bp_scr_l); }
}
module d_batt() { if (batt_opt == "plate") bp_cell_dummy(); else if (cell_type == "pouch") translate([pouch_x0, pouch_y0, pouch_z]) cube(pouch); else translate([batt_x0, batt_y0, bay_z]) cube(batt); }
// tray for the vape pouch (PLA in v27, printed flat): sits between the 803040 guides; deck z 4.4 under the pouch, low channel
// on the left for the cell wires (to the J4 plug from +x), locating rib for the pouch's left edge. Pouch: double-sided tape.
module pouch_tray() {
    x0 = batt_x0;  x1 = batt_x0 + batt[0];  y0 = batt_y0 - 0.1;  y1 = pinb - 0.2;
    translate([0, 0, bay_z]) {
        translate([pouch_x0 - 0.3, y0, 0]) cube([x1 - pouch_x0 + 0.3, y1 - y0, pouch_z - bay_z]);                   // deck
        translate([x0, y0, 0]) cube([pouch_x0 - 0.3 - x0 + eps, y1 - y0, 1.4]);                                        // channel floor
        translate([pouch_x0 - 1.7, y0 + 3, 0]) cube([1.4, y1 - y0 - 6, pouch_z - bay_z + 3.0]);                       // locating rib
    }
}
module d_touch() { for (c = [tch_T, tch_P]) translate([c[0] - touch[0]/2, c[1] - touch[1]/2, ZT - touch_res - touch[2]]) cube(touch); }
module dummies() {
    plate_dummy(); cell_dummy(); color("#1f6f3a") d_pcb(); color("#c9b37a") d_parts(); color("white") d_switch();
    color("silver") d_screws(); color("orange") d_batt(); color("red") d_touch(); color("black") oled_dummy();
    if (batt_opt == "pod" && cell_type == "pouch") color("#8a8f94") pouch_tray();
    if (batt_opt == "plate") { color("#9aa3ad") bp_cover(); color("#2b6cb0") bp_gasket(); }
    color("#e04040") seal_lip_inplace();
}
module assembly(ex = 0) {
    color("#2a2d32") base_pla(); color("#e8a33d") base_petg(); color("#39ff7a") base_sign();
    color("#33373c") translate([0, 0, ex]) lid(); color("#39ff7a") translate([0, 0, ex]) inlays();
    color("#8a8f94") translate([0, 0, ex*0.6]) { touch_frame(tch_T); touch_frame(tch_P); oled_clamp(); }
    color("#ff5a3c") translate([0, 0, ex]) led_pipe();
    color("#3a6ea5") translate([0, 0, ex*0.5]) gate_grommet();
    color("#3a6ea5") translate([ex*0.3, 0, 0]) switch_cap_inplace();
    translate([0, 0, ex*0.3]) dummies();
}
module flip() { translate([0, 0, ZT]) rotate([180, 0, 0]) children(); }

if (part == "base") base();                 // whole base (checks); print: base_pla + base_petg
else if (part == "base_pla") base_pla();
else if (part == "base_petg") base_petg();
else if (part == "base_sign") base_sign();
else if (part == "sup_pla") sup_pla();
else if (part == "sup_petg") sup_petg();
else if (part == "lid") flip() lid();
else if (part == "inlays") flip() inlays();
else if (part == "led_pipe") flip() led_pipe();
else if (part == "led_pipe_inplace") led_pipe();
else if (part == "touch_frame") translate([0, 0, -tp_z0]) touch_frame([0, 0]);
else if (part == "oled_clamp") translate([0, 0, -clamp_z0]) oled_clamp();
else if (part == "lid_inplace") lid();
else if (part == "inlays_inplace") inlays();
else if (part == "frames_inplace") { touch_frame(tch_T); touch_frame(tch_P); }
else if (part == "clamp_inplace") oled_clamp();
else if (part == "plate_dummy") plate_dummy();
else if (part == "d_cell") cell_dummy();
else if (part == "d_pcb") d_pcb();
else if (part == "d_parts") d_parts();
else if (part == "d_screws") d_screws();
else if (part == "d_fasteners") d_fasteners();
else if (part == "d_batt") d_batt();
else if (part == "d_cellheads") cell_heads();
else if (part == "pouch_tray") translate([0, 0, -bay_z]) pouch_tray();
else if (part == "pouch_tray_inplace") pouch_tray();
else if (part == "d_touch") d_touch();
else if (part == "d_oled") oled_dummy();
else if (part == "d_switch") d_switch();
else if (part == "switch_cap") switch_cap();
else if (part == "switch_cap_29") switch_cap_inplace(29.0);
else if (part == "switch_cap_31") switch_cap_inplace(31.0);
else if (part == "usb_cover") usb_cover();
else if (part == "usb_cover_tight") usb_cover(0.0, -0.15);
else if (part == "usb_cover_loose") usb_cover(0.10, -0.05);
else if (part == "usb_cover_inplace") translate([px1, usb_y, usb_z]) multmatrix([[0, 0, -1, 0], [-1, 0, 0, 0], [0, 1, 0, 0]]) usb_cover();
else if (part == "gate_grommet") translate([0, 0, pin0 + gr_gap + gr_fl]) rotate([0, 90, 0]) gate_grommet();   // flange down
else if (part == "gate_grommet_inplace") gate_grommet();
else if (part == "seal_lip") seal_lip_flat();
else if (part == "seal_lip_inplace") seal_lip_inplace();
else if (part == "bp_gasket_2d") bp_gasket2d();
else if (part == "bp_cover") bp_cover();
else if (part == "bp_gasket") translate([0, 0, -bp_cov_t]) bp_gasket();
else if (part == "bp_gasket_inplace") bp_gasket();
else if (part == "bp_tunnel") bp_tunnel();
else if (part == "none") { }
else if (part == "exploded") assembly(18);
else assembly();
