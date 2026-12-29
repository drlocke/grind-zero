// =====================================================================
//  GRIND ZERO v2.3 (v25) by DrLocke – flat espresso scale, enclosure for board variant C
//  v25 vs v24 (concept K4 + battery options): printed drip skirt around the alu plate (front, left, back),
//  drain slots through the tray deck (liquid falls into the drip tray instead of standing in the tray),
//  two battery options selected by batt_opt – open the entry files instead of this one:
//    grindzero_v25_battery_pod.scad   – cell in the pod (803040 / 903040 / vape pouch), simple print, no supports
//    grindzero_v25_battery_plate.scad – cell under the weighing plate (803450), plug-in connector in the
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
part = "assembly"; // [assembly, base, base_sign, lid, inlays, led_pipe, touch_frame, oled_clamp, usb_cover, plate_skirt, gate_grommet, bp_cover, bp_gasket, bp_gasket_2d, none]
cell_screw = "cap"; // [cap, button, csk]   M3 DIN 912 / ISO 7380 / DIN 7991, all fully recessed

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
ch = 1.0;               // bottom chamfer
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

/* [Electronics] */
touch = [11.0, 15.0, 2.6];  touch_res = 0.8;  btn_y = 17.0;  btn_dx = 11.0;
oled_pcb = [38.0, 12.0, 1.0];  oled_glass = [30.0, 11.5, 1.4];  oled_lip = 1.0;  oled_win = [25.0, 9.1];  disp_y = 40.0;   // window: 1 mm rest for the glass all round (was 27 x 11.1)   // window 0.2 mm less free space above and below the display
oled_gap_np = 2.35;  oled_gap_p = 5.65;   // PCB beyond the glass: end without pins / pin end (from the photo)
// free zones on the PCB back, measured from the pin end: [from, to]
oled_free_B = [3.4, 8.0];     // between the pin pads and U2
oled_free_A = [28.0, 37.8];   // label zone ("YY 0426") at the far end
// board variant C (enclosure frame: x = KiCad x, y = 100 - KiCad y)
pcb_z0 = 2.7;  pcb_t = 1.0;  pcb_z1 = pcb_z0 + pcb_t;
pcb_outline = [[89.0, 51.0], [95.0, 51.0], [95.0, 9.0], [56.1, 9.0], [56.1, 21.0], [59.25, 21.0], [59.25, 28.0],
               [56.1, 28.0], [56.1, 46.5], [59.5, 46.5], [59.5, 56.5], [89.0, 56.5]];
pcb_holes = [[58.3, 31.0], [91.5, 48.5], [58.6, 16.0]];   // H1..H3, M2 x 3 DIN 912 from the top (head d 3.8 x 2.0)
post_d = 5.0;  post_pilot = 1.7;  post_skin = 0.45;         // pilot ends 0.45 above the underside (M2 x 3 tip z 0.7: 0.25 margin)
// THT leads under the board (x, y, slot length x, slot length y): SW1 (3 pins + 2 tabs), J4 (2 pins), J1 shell legs
tht = [[92.8, 28.0, 1.0, 1.0], [92.8, 30.0, 1.0, 1.0], [92.8, 32.0, 1.0, 1.0], [92.8, 34.15, 1.6, 0.7], [92.8, 25.85, 1.6, 0.7],
       [61.6, 51.8, 0.75, 0.75], [61.6, 53.8, 0.75, 0.75],
       [89.525, 15.18, 0.6, 1.7], [93.735, 15.18, 0.6, 1.4], [89.525, 23.82, 0.6, 1.7], [93.735, 23.82, 0.6, 1.4]];
tht_pocket = 0.4;   // floor pocket depth under the leads: 1.5 mm under the board for trimmed leads + fillet
usb_rec = 1.0;      // J1 mouth (x 96.33) about 1 mm behind the outer wall face (97.325)
usb_y = 19.5;  usb_z = pcb_z1 + 0.15 + 3.16/2;       // J1 SK USB-C 16P: shell 8.94 x 3.16, 0.15 mm above the board (KiCad model)
usb_w = 13.0;  usb_top = usb_z + 3.6;                // opening 13 mm wide, open down to the floor (zp), top rounded
usb_shell_top = 7.01;                                 // J1 highest point (KiCad model)
sw_y = 30.0;  sw_slot = [27.7, 32.3];  sw_lz = [4.4, 7.7];   // SW1 SK12D07VG5: lever 2 x 2, travel 2 mm; drawing z 5.4-7.4,
                                                             // KiCad/EasyEDA model z 4.7-6.7: slot covers both (check on the real part)
led = [74.3, 24.6];  led_top = 4.8;  led_pipe_d = 2.2;  led_tube_d = 4.2;   // charge LED D1 (0603, top view)
batt_h = cell_type == "903040" ? 9.0 : 8.0;   // 803040 (~1000 mAh) / 903040 (~1100-1200 mAh): lid ribs sit 0.3 mm above
batt = [30.0, 40.0, cell_type == "903040" ? 9.0 : 8.0];
// vape pouch 17 x 45 x 7 (no PCM, capacity unknown): on the pouch_tray at z 4.3, front end 3.55 mm over the tongue (y 52.95-56.5)
// (bare there except RT1 at z 4.05 and the J3/J2 pads), right of the J4 plug (mated plug rear x 69.85, JST PH drawing)
pouch = [17.0, 45.0, 7.0];  pouch_z = 4.3;
foot_d = 8.4;  foot_recess = 0.6;

/* [K4: drip skirt and drain slots] */
sk_t = 1.2;  sk_fit = 0.1;  sk_lip = 1.4;      // skirt wall, gap to the plate edge, lip below the plate underside (to z 10.6)
sk_end = 47.0;                                  // skirt arms end at this x (clear of the thin tip where the corner arc meets the pod side)
slot_w = 2.4;  slot_pitch = 6.0;  slot_len = 18.0;  slot_bar = 4.0;   // drain slots along x, broken by 4 mm bars

/* [Pod seam gasket] */
// silicone O-ring cord d 1.0 (60-70 Shore A) in a groove under the lid walls, 25 % squeeze, groove fill 80 %
sl_d = 1.0;  sl_w = 1.3;  sl_dep = 0.75;
sl_o = 0.55;            // groove starts this far inside the outer wall face (0.55 rib outside, 0.15 contact inside)
sill_h = 0.75;          // plate-side wall stands on a sill of the base: the floor under that groove stays 1.6 thick
usb_lift = -0.05;       // USB-C cover bottom (after the 0.05 fit offset) = floor top: it presses the cord 0.25 like the lid
gr_hole = 2.4;  gr_fl = 0.8;  gr_int = 0.05;   // gate grommet (TPU 95A): cable holes, inner flange, interference

/* [Battery under the plate (batt_opt = "plate")] */
bp_cell = [50.0, 34.0, 8.0];     // 803450 (~1500 mAh): wires leave at one 34 mm end – put that end to the right
bp_c = [-5.4, 59.6];             // cell corner: hump 1.1 mm right of the plate hill (x <= -8.4 for y <= 65.4)
bp_slot = 5.0;                   // wire + connector slot at the right end (JST PH 2.0 pair on its side: 4.5 x 6 x ~12)
bp_fit = 0.3;  bp_air = 0.2;  bp_skin = 0.8;  bp_wall = 1.6;
bp_cov_t = 1.5;  bp_gas_t = 0.5; // cover flush with the underside (1.5: stiff enough at the screwless front-left corner); flat gasket 1 mm EPDM sponge, pressed to 0.5
bp_flange = 4.5;  bp_flange_r = 1.2;  bp_scr_o = 2.4;   // cover edge (right side: bridge, no screws) / screw axis from the pocket edge

/* [Fits] */
t_fit = 0.25;  t_slide = 0.3;

$fn = 40;  eps = 0.01;

// ---------------------------------------------------------------------
cy = P/2;
hill_h = hill[2] - stack_corr;
base_t = 3.1 + 1.35;      // same for all screw types (lid fits every base); cap head fully recessed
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
tp_z0 = ZT - touch_res - touch[2] - 1.2;
batt_x0 = 59.0;  batt_y0 = 57.95;     // right of the rear-left dome (x <= 58.43), left of the right domes (x >= 90.2)
pouch_x0 = 72.9;  pouch_y0 = pinb - 0.3 - pouch[1];    // x 72.9-89.9 (domes from x 90.2), y 52.95-97.95 (0.45 to the clamp boss)
guide_top = 4.0;                      // base guides/lugs end below the pouch (z 4.3)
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
wboss = [[pin0 + 2.4, 24.5], [pin0 + 2.4, 50.0]];   // y 24.5 fixed by the board notch; 1.0 mm wall to the T touch pocket from z 8.1 up: M2 x 6 there (tip z 7.3)
  wboss_d = 5.2;  wpost_d = 5.6;   // screw bosses inside the plate-side wall (M2 x 10 ISO 7380 from below like the domes; M2 x 6 at y 24.5)
dome_z0 = 4.8;
cable_y = 44.0;                          // open channel bridge -> pod
foot_pos_pod = [[-44.4, 6.8], [-44.4, cy], [-44.4, 93.4],          // left edge
            [-6.0, 6.8], [-6.0, 93.4],                           // middle, front / back
            [30.0, cy],                                          // right of the cell screws
            [40.5, 6.8], [40.5, 93.4],                           // junction, front / back
            [62.5, 6.8], [62.5, cy], [62.5, 93.4],               // pod, inner column
            [91.0, 11.5], [91.0, 38.0], [91.0, 89.0]];           // pod, right edge (under the ⏻ key)
// battery under the plate: rear-middle foot left of the cover, rear junction foot dropped (pod feet carry it), [30, cy] forward
foot_pos_plate = [[-44.4, 6.8], [-44.4, cy], [-44.4, 93.4], [-6.0, 6.8], [-16.0, 93.4], [30.0, 48.5], [40.5, 6.8],
                  [62.5, 6.8], [62.5, cy], [62.5, 93.4], [91.0, 11.5], [91.0, 38.0], [91.0, 89.0]];
foot_pos = batt_opt == "plate" ? foot_pos_plate : foot_pos_pod;

echo(str("plate top = pod top ", ZT, " mm | with feet ", ZT + 2 - foot_recess, " mm | base_t ", base_t, " | footprint ", px1 - xb0, " x ", yb1 - yb0));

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
cb_top = 1.3;           // pod screws M2 x 10 ISO 7380 (head 3.5 x 1.1): bearing face 0.3 under the floor top, head 0.2 recessed
module m2cb() { translate([0, 0, -1]) cylinder(d = 3.9, h = 1 + cb_top); translate([0, 0, -1]) cylinder(d = 2.4, h = 30); }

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
// light pipe for the charge LED: printed into the lid as a further material (natural/clear PETG), closes the bore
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
nn_d = 1.6;
// USB-C opening profile in (u, v) = (y - usb_y, z - usb_z): 13 mm wide, top corners rounded, straight down to z = zb
module usb2d(o = 0, zb = zp - 1) { offset(o) hull() { translate([-usb_w/2, zb - usb_z]) square([usb_w, 0.01]);
    for (s = [-1, 1]) translate([s*(usb_w/2 - 1.6), usb_top - usb_z - 1.6]) circle(1.6); } }
// switch-lever slot profile in (y, z): 4.6 x 3.3 mm; its lower edge is a 4.6 mm bridge when the lid prints upside down
// (v23's USB opening bridged 9.8 mm)
module sw2d() { translate([sw_slot[0], sw_lz[0]]) square([sw_slot[1] - sw_slot[0], sw_lz[1] - sw_lz[0]]); }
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
            difference() { lid_outer(); translate([0, 0, zp - 1]) linear_extrude(z_ti - zp + 1) pod2d(-wall); }
            for (yy = [yb0, yb1 - 2.0]) translate([px0, yy, zp]) cube([2.0, 2.0, z_bw - r_e - zp + eps]);     // square next to the base
            for (k = [0:14]) let(dz = r_e/15, z0 = z_bw - r_e + k*dz, rr = max(0.01, (k + 0.5)*dz))         // round grows at 45°
                translate([0, 0, z0]) linear_extrude(dz + eps) intersection() { rrect_lr(px0, yb0, px1, yb1, rr, PR);
                    union() { translate([px0, yb0]) square([2.0, 2.0]); translate([px0, yb1 - 2.0]) square([2.0, 2.0]); } }
            // screw bosses in wall + skirt (long side)
            intersection() { lid_outer(); for (b = wboss) translate([b[0], b[1], dome_z0]) cylinder(d = wboss_d, h = ZT); }   // screw bosses inside, at the plate-side wall
            intersection() {
                lid_outer();
                union() {
                    // screw domes, merged with the walls
                    for (p = dome) translate([p[0], p[1], dome_z0]) cylinder(d = 5.2, h = ZT);
                    for (k = [4, 5]) rib(dome[k], [pin1 + 0.5, dome[k][1]], dome_z0, ZT);
                    // OLED clamp bosses (ribbed to the touch pocket walls / each other)
                    for (p = oled_boss) translate([p[0], p[1], oled_z0]) cylinder(d = 5.2, h = ZT);
                    // touch pocket walls 2 mm
                    for (c = [tch_T, tch_P]) translate([c[0], c[1], tp_z0]) linear_extrude(ZT) difference() {
                        square([tp_w[0] + 4, tp_w[1] + 4], center = true); square(tp_w, center = true); }
                    // backs the fingernail notch (in front of the USB opening), above the board edge
                    translate([pin1 - 0.6, usb_y - usb_w/2 - 5.0, pcb_z1 + 0.2]) cube([1.0, 5.0, ZT]);   // up to the top: no ledge in print
                    // hold-down rib on the USB-C shell (0.15 mm air): the board cannot lift when unplugging
                    translate([pin1 - 2.6, usb_y - 3.0, usb_shell_top + 0.15]) cube([2.6 + 0.5, 6.0, ZT]);
                    // light-pipe tube for the charge LED D1 (ends 0.5 mm above the LED)
                    translate([led[0], led[1], led_top + 0.5]) cylinder(d = led_tube_d, h = ZT);
                    // battery ribs, left half only (the pouch lies right of x 72.9): 803040/903040 0.3 mm air, foam pad on top
                    if (batt_opt == "pod") for (yy = [batt_y0 + 10, batt_y0 + 28]) translate([batt_x0 + 3, yy, floor_t + batt_h + 0.3]) cube([pouch_x0 - 1.4 - batt_x0 - 3, 2.0, ZT]);
                }
            }
        }
        // plate-side wall stands on the sill of the base (45° ramps next to the front and back walls)
        sill_hull(px0 - 1, pin0 + 0.5, zp - 1, 0);
        // pocket in the right wall: lets the display sit in the middle
        translate([pin1 - 1, disp_y - oled_pcb[1]/2 - 0.3, oled_z0 - 2.3]) cube([1 + oled_wp, oled_pcb[1] + 0.6, oled_pcb[2] + 2.3 + 0.3]);
        // slots for the struts
        for (st = struts) translate([px0 - 1, st[0] - rib_t/2 - 0.25, zp - 1]) cube([wall + 2, rib_t + 0.5, st[1][0][1] + 0.4 - zp + 1]);
        // display window + glass pocket
        translate([win_cx - oled_win[0]/2, disp_y - oled_win[1]/2, ZT - oled_lip - 1]) cube([oled_win[0], oled_win[1], 3]);
        translate([gx - oled_glass[0]/2 - t_fit, disp_y - oled_glass[1]/2 - t_fit, oled_z1 - eps]) cube([oled_glass[0] + 2*t_fit, oled_glass[1] + 2*t_fit, oled_glass[2]]);
        // touch pockets
        for (c = [tch_T, tch_P]) translate([c[0] - tp_w[0]/2, c[1] - tp_w[1]/2, tp_z0 - 1]) cube([tp_w[0], tp_w[1], ZT - touch_res - tp_z0 + 1]);
        // inlay recesses
        translate([0, 0, ZT - 0.4]) linear_extrude(1) icons2d();
        // pilot holes (end 0.9 mm under the top)
        for (p = dome) translate([p[0], p[1], 2]) cylinder(d = 1.7, h = ZT - 0.9 - 2);
        for (p = oled_boss) translate([p[0], p[1], 2]) cylinder(d = 1.8, h = ZT - 0.6 - 2);   // M2 x 4 tip z 12.7: 0.4 margin, 0.6 skin
        for (b = wboss) translate([b[0], b[1], 2]) cylinder(d = 1.7, h = ZT - 0.9 - 2);
        // fingernail notch at the front short side of the USB-C cover: 1.6 mm deep at the cover edge, 5.6 mm tall, ramps out over 4.5 mm.
        // Top and bottom faces 45° (no support when the lid prints upside down), no hole into the housing.
        translate([px1, usb_y - usb_w/2 + 0.8, usb_z]) mirror([0, 1, 0]) hull() {
            translate([-nn_d, 0, -(2.8 - nn_d)]) cube([nn_d + 1, 0.01, 2*(2.8 - nn_d)]);     // deepest part, at the cover edge
            translate([0, 0, -2.8]) cube([1, 0.01, 5.6]);                                     // 45° faces up and down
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
gate_top = 8.6;         // lid notch top: load-cell cable hole d 2.4 sits on the channel floor (z 5.55 at the wall)
gate_y = batt_opt == "plate" ? [38.0, cable_y + 2.5] : [cable_y - 2.5, cable_y + 2.5];   // notch span; B: + battery pigtail
pig_hole = [40.0, 4.2];  // option B: battery pigtail hole in the grommet (y, z), the tunnel ends there
gr_holes = batt_opt == "plate" ? [[cable_y, 6.75], pig_hole] : [[cable_y, 6.75]];     // grommet holes (y, z)
tun_w = 3.2;  tun_z0 = deck_hi + 0.4;      // open cable channel: floor above the deck, rises 0.6 mm towards the pod (water runs back to the drain)
// v24 struts across the junction (through slots in the lid wall) – removed in v25: the seam cord runs under the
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
        translate([br_x0, yb0, floor_t - eps]) cube([0.1, yb1 - yb0, z_bw - br_drop - floor_t]);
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
        translate([pin1 - 3, 8.0, 0]) cube([5, 44.0, 10]);
        // rear, behind the 803040 (the cell needs y 57.95-97.95; the upstand would start at y 96.1)
        translate([batt_x0 - 0.5, pinb - 3, 0]) cube([90.1 - batt_x0 + 0.5, 5, 10]);   // to x 90.1 for the pouch
        // front, under the module overhang (antenna to y 2.9, module underside z 3.7)
        translate([65.0, pinf - 1, pcb_z1 - 0.3]) cube([20.0, 4.0, 10]);
    }
    // low dam on the right under the board (top 0.1 mm below the PCB, clear of the THT fillets at x <= 94.4)
    // (not inside the USB opening span, where the J1 shell legs sit at x 93.7)
    for (yy = [[8.0, usb_y - usb_w/2], [usb_y + usb_w/2, 52.0]]) translate([94.55, yy[0], floor_t - eps]) cube([pin1 - 0.15 - 94.55, yy[1] - yy[0], pcb_z0 - 0.1 - floor_t + eps]);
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
            for (p = dome) translate([p[0], p[1], 0]) cylinder(d = 5.6, h = dome_z0 - t_slide);
        }
    }
    for (b = wboss) translate([px0, b[1] - 3.2, floor_t]) cube([b[0] - px0 + 3.2, 6.4, 10]); }    // room for the lid bosses
    for (b = wboss) intersection() { linear_extrude(20) pod2d(-wall - 0.2); translate([b[0], b[1], 0]) cylinder(d = wpost_d, h = dome_z0 - t_slide); }   // posts under the bosses
}
module cell_holes() {
    seat() {
        if (cell_screw == "csk") for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, 0]) { translate([0, 0, -eps]) cylinder(d1 = 6.4, d2 = 3.3, h = 1.6); cylinder(d = 3.3, h = 30); }
        else { hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, -1]) cylinder(d = cell_screw == "cap" ? 5.9 : 6.0, h = 1 + (cell_screw == "cap" ? 3.1 : 1.75));
               for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, 0]) cylinder(d = 3.3, h = 30); }
    }
}
stop_x = cx0 + 9.0;        // under the free end of the cell, between its screw holes and the gauges
drain_x = cx0 + 1.2;      // lowest point of the pocket (seat is tilted)
module base() { intersection() {   // nothing below the underside (tilted seat parts are cut off flat)
    difference() {
        union() { base_raw(); if (batt_opt == "plate") bp_hump(); }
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
        if (batt_opt == "plate") { offset(2.5) bp_hump2d(); offset(1.5) bp_recess2d(); }   // not into the cover ledge
    }
}

// ---------------------------------------------------------------------
//  BATTERY UNDER THE PLATE (batt_opt = "plate")
//  Pocket open to the underside, closed by bp_cover (screwed, flat gasket). Above the cell the base stays closed
//  (0.8 mm skin, top z 10.0 = rim height, 2 mm under the plate). The cell plugs into a short pigtail in the slot at
//  its right end (JST PH 2.0); the pigtail (BAT+, BAT-, NTC) runs through a closed tunnel in the bridge and leaves
//  it in the cable gate of the pod. Pocket ceiling and cover land need supports from the bed (open underside).
// ---------------------------------------------------------------------
bp_z0 = bp_cov_t;  bp_land = bp_cov_t + bp_gas_t;
bp_ztop = bp_z0 + bp_cell[2] + bp_air;  bp_top = bp_ztop + bp_skin;
hill_y1 = cy + hill[1]/2;
bp_x0 = bp_c[0] - bp_fit;  bp_xc = bp_c[0] + bp_cell[0] + bp_fit;  bp_x1 = bp_xc + bp_slot;
bp_y0 = bp_c[1] - bp_fit;  bp_y1 = bp_c[1] + bp_cell[1] + bp_fit;
// M2 x 4 ISO 7380 (head 3.5 x 1.1-1.3) from below: bearing face z 1.0 (head recess 1.0 deep in the 1.5 cover, heads
// 0.1-0.3 below the underside), tip z 5.0 (5.5 if the foam is crushed flat), thread 3 mm in the base (from the land z 2.0).
// [x, y, pilot top]: at x 17 the base only reaches z 6.25 (load-cell end, no hump), so that pilot stops at 5.8; it sits
// 0.6 further back, so its wall towards the load-cell clearance (y <= 55.21 from z 3.4 up) is 1.44 – towards the cell
// pocket it is 0.95 (a bulge there touches nothing). Further left the base is only 3.3 high: no screws there.
// x 28.5 (not 24): 1.4+ mm from the load-cell screw recess and inside the front hump wall (x >= 26).
bp_screws = [[17.0, bp_y0 - bp_scr_o + 0.6, 5.8], [28.5, bp_y0 - bp_scr_o, 6.5], [44.0, bp_y0 - bp_scr_o, 6.5],
             [bp_x0 - bp_scr_o, bp_y1 + bp_scr_o, 6.5], [19.6, bp_y1 + bp_scr_o, 6.5], [46.0, bp_y1 + bp_scr_o, 6.5],
             [bp_x0 - bp_scr_o, 70.0, 6.5], [bp_x0 - bp_scr_o, 85.0, 6.5]];
// outward directions of each screw's cover edge (the head recess runs out through the edge: no sliver wall)
function bp_out(p) = concat(abs(p[1] - (bp_y0 - bp_scr_o)) < 0.01 ? [[0, -1]] : [], abs(p[1] - (bp_y1 + bp_scr_o)) < 0.01 ? [[0, 1]] : [],
                            abs(p[0] - (bp_x0 - bp_scr_o)) < 0.01 ? [[-1, 0]] : []);
// cover + gasket recess outline. x < 14.6: front edge at y 55.9, clear of the load-cell clearance pocket (y <= 55.2, its
// floor only z 1.3 there), else the two cuts would open a slot through the base
bp_front_cut = [15.0, 55.9];
module bp_recess2d() { difference() { bp_pocket2d(bp_flange, bp_flange_r); translate([-P, -P]) square([P + bp_front_cut[0], P + bp_front_cut[1]]);
    translate([50.5, 97.9]) square(10); } }   // back-right corner: the sill ramps down there, the lid slit reaches z 1.6
// the M3 cap head of the load cell (base recess d 5.9 at hole_x, cy + hole_dy) reaches into the cover outline: notch
// (same seat() transform as cell_holes(): the cell is shifted, rotated and tilted)
module bp_cellhead2d(o = 0.4) { offset(o) projection() seat() hull() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, -1]) cylinder(d = 5.9, h = 4.1); }
module cell_heads() { seat() for (s = [-1, 1]) translate([hole_x, cy + s*hole_dy, 0.1]) cylinder(d = 5.5, h = 3.0); }   // M3 DIN 912 heads (dummy)
tun2_w = 2.6;  tun2_h = 1.3;  tun2_x = bp_x1 - 1.3;   // tunnel 2.6 wide, 1.3 high + 45° roof
tun2_path = [[tun2_x, bp_y0 + 1.6, bp_land + 0.6], [tun2_x, 52.6, bp_land + 0.6], [tun2_x, 47.0, floor_t],
             [tun2_x, pig_hole[0], floor_t],                                                   // under the open channel
             [br_end - tun2_w/2 - 0.4, pig_hole[0], pig_hole[1] - tun2_h/2],                  // up to the grommet hole height
             [br_end + tun2_w/2 + 0.1, pig_hole[0], pig_hole[1] - tun2_h/2]];               // level run, full section through the bridge face
module bp_pocket2d(o = 0, o_r = -1) { translate([bp_x0 - o, bp_y0 - o]) square([bp_x1 - bp_x0 + o + (o_r < 0 ? o : o_r), bp_y1 - bp_y0 + 2*o]); }
module bp_hump2d() {
    hull() { bp_pocket2d(bp_wall); translate([bp_x0 - bp_wall, yb1 - rim - 0.5]) square([bp_x1 + bp_wall - (bp_x0 - bp_wall), 1.0]); }
    translate([bp_x0 - bp_scr_o - 2.3, hill_y1 + 1.0]) square([bp_scr_o + 2.3 + 1, yb1 - rim - hill_y1 - 0.5]);   // left wall (screws)
    translate([26.0, bp_y0 - bp_scr_o - 2.3]) square([br_x0 + 0.5 - 26.0, bp_scr_o + 2.3 + 1]);                  // front wall (screws)
}
module bp_hump() { translate([0, 0, floor_t - eps]) linear_extrude(bp_top - floor_t + eps) intersection() { bp_hump2d(); translate([-P, -P]) square([P + br_end, 3*P]); } }
module tun2_sec(p) { translate(p) hull() { translate([-tun2_w/2, -tun2_w/2, 0]) cube([tun2_w, tun2_w, tun2_h]);
    translate([-0.01, -0.01, 0]) cube([0.02, 0.02, tun2_h + 0.6*tun2_w]); } }   // roof 50°: stays >= 45° where the tunnel slopes
module bp_tunnel_cut() { for (i = [0 : len(tun2_path) - 2]) hull() { tun2_sec(tun2_path[i]); tun2_sec(tun2_path[i + 1]); } }
module bp_tunnel() { intersection() { bp_tunnel_cut(); translate([-P, -P, -1]) cube([P + br_end + 0.05, 3*P, 30]); } }   // the void in the base (checks)
module bp_cuts() {
    translate([0, 0, bp_z0 - eps]) linear_extrude(bp_ztop - bp_z0 + eps) bp_pocket2d();                // cell + connector slot
    translate([0, 0, -1]) linear_extrude(1 + bp_land) bp_recess2d();                                        // cover + gasket recess
    for (p = bp_screws) translate([p[0], p[1], bp_land - eps]) cylinder(d = 1.7, h = p[2] - bp_land + eps);   // M2 pilots
    bp_tunnel_cut();     // past the bridge face only air above the sill (z >= 3.35)
}
// stiffening rib on the inner face along the right edge (that edge has no screws): inside the connector slot, left of
// the wire tunnel, under the plug (z 2.5)
bp_rib = [bp_xc + 0.3, tun2_x - tun2_w/2 - 0.3, bp_y0 + 0.8, bp_y1 - 0.8, bp_cov_t + 1.3];   // x0, x1, y0, y1, z top
module bp_cover() { difference() { union() { linear_extrude(bp_cov_t) difference() { offset(-0.15) bp_recess2d(); bp_cellhead2d(); }
        translate([bp_rib[0], bp_rib[2], bp_cov_t - eps]) cube([bp_rib[1] - bp_rib[0], bp_rib[3] - bp_rib[2], bp_rib[4] - bp_cov_t + eps]); }
    for (p = bp_screws) translate([p[0], p[1], -1]) { cylinder(d = 2.3, h = 5);
        hull() { cylinder(d = 3.9, h = 1 + 1.0); for (d = concat(bp_out(p), [[for (k = [0:1]) sum_k(bp_out(p), k)]]))
            translate([3*d[0], 3*d[1], 0]) cylinder(d = 3.9, h = 1 + 1.0); } } } }   // head recess 1.0; corner screw: the whole corner goes
function sum_k(v, k) = len(v) == 0 ? 0 : v[0][k] + sum_k([for (i = [1:1:len(v) - 1]) v[i]], k);
// flat gasket, cut from 1 mm EPDM sponge (template: part bp_gasket_2d as SVG, print at 100 %): one closed band, as large
// as the cover, reaching 0.25 into the pocket (inside the 0.3 cell fit) and 2.5 into the connector slot, so every strip
// is >= 0.9 wide; holes d 1.5 punched for the screws (the sponge stretches over the M2). No hard stop: tighten until the cover is flush (foam ~0.5 mm).
module bp_gasket2d() { difference() { offset(-0.15) bp_recess2d();
    translate([bp_x0 + 0.25, bp_y0 + 0.25]) square([bp_x1 - 2.5 - bp_x0 - 0.25, bp_y1 - bp_y0 - 0.5]);
    bp_cellhead2d(); for (p = bp_screws) translate([p[0], p[1]]) circle(d = 1.5); } }
module bp_gasket() { translate([0, 0, bp_cov_t]) linear_extrude(bp_gas_t) bp_gasket2d(); }
module bp_cell_dummy() { translate([bp_c[0], bp_c[1], bp_z0]) cube(bp_cell);
    translate([bp_xc + 0.25, bp_y0 + 8, bp_z0 + 1.5]) cube([4.5, 13.0, 6.0]); }      // JST PH pair, on its side, in the slot

// ---------------------------------------------------------------------
//  K4 DRIP SKIRT (PETG, printed upright, glued to the alu plate edge with 2K epoxy – plate and skirt upside down on a
//  flat table, so both tops end flush): front, left and back;
//  the pod side stays open (1.2 mm gap). Water running over the edge drips off the lip outside the base.
// ---------------------------------------------------------------------
module plate_skirt() {
    z_lip = z_pu - sk_lip;
    intersection() {
        union() {
            translate([0, 0, z_lip]) linear_extrude(ZT - z_lip) difference() { plate2d(sk_fit + sk_t); plate2d(sk_fit); }
        }
        translate([-P, -P, 0]) cube([P + sk_end, 3*P, 30]);   // the pod side stays open
    }
}
// ---------------------------------------------------------------------
//  POD SEAM GASKET
//  Cord in a groove under all four lid walls. Front, right and back: groove in the floor (1.6), floor 0.85 under it.
//  Plate side: the lid wall stands on a 0.75 mm sill of the base (45° ramps next to the front and back walls), the
//  groove sits in the sill. Cable gate: TPU grommet pressed onto the cord by the notch top. USB-C opening: the TPU
//  cover presses the cord. Hard stop = lid wall on the floor/sill beside the groove.
// ---------------------------------------------------------------------
z_sill = floor_t + sill_h;
sill_y = [yb0 + wall, yb1 - wall];      // inner faces of the front and back walls
sill_pts = [[sill_y[0], 0], [sill_y[0] + sill_h, sill_h], [sill_y[1] - sill_h, sill_h], [sill_y[1], 0]];
ramp_sh = sl_dep*(sqrt(2) - 1);         // groove bottom ramp moved inwards: gap normal to the 45° ramp = sl_dep too
groove_pts = [[sill_y[0] + ramp_sh, 0], [sill_y[0] + sill_h + ramp_sh, sill_h], [sill_y[1] - sill_h - ramp_sh, sill_h], [sill_y[1] - ramp_sh, 0]];
// solid from z0 up to (floor_t + sill height at y) + dz, x0..x1, along the plate-side wall
module sill_hull(x0, x1, z0, dz) { for (i = [0:2]) hull() for (q = [sill_pts[i], sill_pts[i + 1]])
    translate([x0, q[0], z0]) cube([x1 - x0, 0.01, floor_t + q[1] + dz - z0]); }
module sl_ring2d() { difference() { pod2d(-sl_o); pod2d(-sl_o - sl_w); } }
module seal_groove() {
    difference() {
        translate([0, 0, floor_t - sl_dep]) linear_extrude(30) sl_ring2d();
        translate([px0 - 2, sill_y[0], -1]) cube([4.2, sill_y[1] - sill_y[0], 40]);
    }
    for (i = [0:2]) hull() for (q = [groove_pts[i], groove_pts[i + 1]])
        translate([px0 + sl_o, q[0], floor_t + q[1] - sl_dep]) cube([sl_w, 0.01, 30]);
    translate([px0 + sl_o, sill_y[0] - 0.01, floor_t - sl_dep]) cube([sl_w, ramp_sh + 0.02, 30]);      // flat bits before the ramps
    translate([px0 + sl_o, sill_y[1] - ramp_sh - 0.01, floor_t - sl_dep]) cube([sl_w, ramp_sh + 0.02, 30]);
}
module seal_cord() {     // dummy: the cord, relaxed (d 1.0), on the groove bottom
    difference() {
        translate([0, 0, floor_t - sl_dep]) linear_extrude(sl_d) offset(-(sl_w - sl_d)/2) sl_ring2d();
        translate([px0 - 2, sill_y[0], -1]) cube([4.2, sill_y[1] - sill_y[0], 40]);
    }
    for (i = [0:2]) hull() for (q = [groove_pts[i], groove_pts[i + 1]])
        translate([px0 + sl_o + (sl_w - sl_d)/2, q[0], floor_t + q[1] - sl_dep]) cube([sl_d, 0.01, sl_d]);
    for (y = [sill_y[0] - 0.01, sill_y[1] - ramp_sh - 0.01]) translate([px0 + sl_o + (sl_w - sl_d)/2, y, floor_t - sl_dep]) cube([sl_d, ramp_sh + 0.02, sl_d]);
}
// gate grommet, TPU 95A: fills the lid notch (0.05 interference), presses the cord, inner flange against the wall.
// Holes with a 0.3 slit up to the top (cable is pushed in from above); print flange down (x up), no supports.
module gate_grommet() {
    difference() {
        union() {
            translate([br_end + 0.05, gate_y[0] - gr_int, z_sill]) cube([pin0 - br_end - 0.05, gate_y[1] - gate_y[0] + 2*gr_int, gate_top + gr_int - z_sill]);
            translate([pin0, gate_y[0] - gr_fl, z_sill]) cube([gr_fl, gate_y[1] - gate_y[0] + 2*gr_fl, gate_top - z_sill]);
        }
        for (h = gr_holes) { translate([br_end - 1, h[0], h[1]]) rotate([0, 90, 0]) cylinder(d = gr_hole, h = 10);
            translate([br_end - 1, h[0] - 0.15, h[1]]) cube([10, 0.3, 20]); }
    }
}

module base_raw() {
    difference() {
        union() {
            chamfer_prism(0, floor_t) foot2d();
            rim_solid();
            bridge_solid();
            deck_solid();
            seat() translate([fix_x0 - 3.0, cy - 9, floor_t - eps]) cube([cx1 + 3.0 - fix_x0 + 3.0, 18, base_t + 2.0 - floor_t]);
            for (c = clip_pos) clip(c);
            for (st = struts) strut(st);
            pod_inside();
            sill_hull(br_end - eps, pin0 + 0.6, floor_t - eps, 0);     // plate-side sill (merges with the upstand)
        }
        rim_round_cut();
        // cell: free space under the free end / flexure, clamped-end seat
        seat() {
            translate([cx0 - 1.0, cy - cell[1]/2 - 0.8, floor_t]) cube([fix_x0 - 2.0 - cx0 + 1.0, cell[1] + 1.6, 30]);
            translate([fix_x0 - 2.0 - eps, cy - cell[1]/2 - 0.8, base_t - 0.4]) cube([2.0 + 2*eps, cell[1] + 1.6, 30]);
            translate([fix_x0, cy - cell[1]/2 - t_fit, base_t]) cube([cx1 - fix_x0 + 0.3, cell[1] + 2*t_fit, 30]);
            translate([drain_x, cy, -1]) cylinder(d = 3.0, h = 10);            // the one drain (lowest point)
            translate([stop_x, cy, -1]) cylinder(d = stop_pilot, h = 10);      // overload stop, M3 hand-tapped
        }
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
        difference() { translate([-fw/2, -fl/2, 0]) cube([fw, fl, 1.2]); translate([-fw/2 + 2.0, -fl/2 + 2.0, -1]) cube([fw - 4.0, fl, 4]); }
        for (sx = [-1, 1]) for (yy = [-fl/3, fl/3]) translate([sx*(fw/2 + 0.1), yy, 0.6]) cube([0.4, 1.0, 1.2], center = true);
    }
}
module oled_clamp() {   // flat frame: presses only on the two free zones of the PCB back (full width), open over all parts
    wy0 = disp_y - oled_pcb[1]/2 - t_fit;  wy1 = disp_y + oled_pcb[1]/2 + t_fit;
    xb0 = opx1 - oled_free_B[1];  xb1 = opx1 - oled_free_B[0];  xa0 = opx1 - oled_free_A[1];  xa1 = opx1 - oled_free_A[0];
    translate([0, 0, clamp_z0]) difference() {
        union() {
            translate([xa0, wy0 - 2.2, 0]) cube([xb1 - xa0, wy1 - wy0 + 4.4, clamp_t]);                         // frame
            for (p = oled_boss) hull() { translate([p[0], p[1], 0]) cylinder(d = 5.4, h = clamp_t); translate([p[0] - 4, p[1] < disp_y ? wy0 - 2.2 : wy1, 0]) cube([8, 2.2, clamp_t]); }
        }
        translate([xa1, wy0 - 0.3, -1]) cube([xb0 - xa1, wy1 - wy0 + 0.6, clamp_t + 2]);                             // window over U2, resistors, capacitors, via row
        for (p = oled_boss) translate([p[0], p[1], -1]) cylinder(d = 2.7, h = clamp_t + 2);                          // generous clearance for M2
    }
}
// USB-C cover, TPU 95A, printed face down (local x = along the wall, y = height around usb_z, z = depth into the wall).
// Profile = opening (bottom rests on the floor top) minus fit_o; the pocket grips the receptacle shell (fit_i < 0).
module usb_cover(fit_o = 0.05, fit_i = -0.10) {
    difference() {
        linear_extrude(wall) usb2d(-fit_o, zp + usb_lift);
        translate([0, 0, usb_rec]) linear_extrude(wall) offset(fit_i) hull() for (s = [-1, 1]) translate([s*(8.94 - 3.26)/2, 0]) circle(d = 3.26, $fn = 40);
        // 0.3 x 45° lead-in on the bottom inner edge: slides over the seam cord instead of dragging it out of the groove
        translate([0, zp - usb_z - 0.02, wall + 0.02]) rotate([45, 0, 0]) cube([40, 0.36*sqrt(2), 0.36*sqrt(2)], center = true);   // off the faces: clean mesh
    }
}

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
module d_parts() { import("../tools/board_c_parts.stl"); }
module d_switch() { translate([90.6, 25.65, pcb_z1]) cube([4.4, 8.7, 4.7]); translate([95.0, 28.0, pcb_z1 + 1.7]) cube([5.0, 4.0, 2.0]); }
module d_screws() { for (h = pcb_holes) translate([h[0], h[1], pcb_z1]) { cylinder(d = 3.8, h = 2.0); translate([0, 0, -3]) cylinder(d = 2.0, h = 3); } }
module d_batt() { if (batt_opt == "plate") bp_cell_dummy(); else if (cell_type == "pouch") translate([pouch_x0, pouch_y0, pouch_z]) cube(pouch); else translate([batt_x0, batt_y0, floor_t]) cube(batt); }
// tray for the vape pouch (PETG, printed flat): sits between the 803040 guides; deck z 4.3 under the pouch, low channel
// on the left for the cell wires (to the J4 plug from +x), locating rib for the pouch's left edge. Pouch: double-sided tape.
module pouch_tray() {
    x0 = batt_x0;  x1 = batt_x0 + batt[0];  y0 = batt_y0 - 0.1;  y1 = pinb - 0.2;
    translate([0, 0, floor_t]) {
        translate([pouch_x0 - 0.3, y0, 0]) cube([x1 - pouch_x0 + 0.3, y1 - y0, pouch_z - floor_t]);                 // deck
        translate([x0, y0, 0]) cube([pouch_x0 - 0.3 - x0 + eps, y1 - y0, 1.0]);                                        // channel floor
        translate([pouch_x0 - 1.5, y0 + 3, 0]) cube([1.2, y1 - y0 - 6, pouch_z - floor_t + 3.0]);                       // locating rib
    }
}
module d_touch() { for (c = [tch_T, tch_P]) translate([c[0] - touch[0]/2, c[1] - touch[1]/2, ZT - touch_res - touch[2]]) cube(touch); }
module dummies() {
    plate_dummy(); cell_dummy(); color("#1f6f3a") d_pcb(); color("#c9b37a") d_parts(); color("white") d_switch();
    color("silver") d_screws(); color("orange") d_batt(); color("red") d_touch(); color("black") oled_dummy();
    if (batt_opt == "pod" && cell_type == "pouch") color("#8a8f94") pouch_tray();
    if (batt_opt == "plate") { color("#9aa3ad") bp_cover(); color("#2b6cb0") bp_gasket(); }
    color("#e04040") seal_cord();
}
module assembly(ex = 0) {
    color("#2a2d32") base(); color("#39ff7a") base_sign();
    color("#c0c4c9") translate([0, 0, ex*0.3]) plate_skirt();
    color("#33373c") translate([0, 0, ex]) lid(); color("#39ff7a") translate([0, 0, ex]) inlays();
    color("#8a8f94") translate([0, 0, ex*0.6]) { touch_frame(tch_T); touch_frame(tch_P); oled_clamp(); }
    color("#ff5a3c") translate([0, 0, ex]) led_pipe();
    color("#3a6ea5") translate([0, 0, ex*0.5]) gate_grommet();
    translate([0, 0, ex*0.3]) dummies();
}
module flip() { translate([0, 0, ZT]) rotate([180, 0, 0]) children(); }

if (part == "base") base();
else if (part == "base_sign") base_sign();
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
else if (part == "d_batt") d_batt();
else if (part == "d_cellheads") cell_heads();
else if (part == "pouch_tray") translate([0, 0, -floor_t]) pouch_tray();
else if (part == "pouch_tray_inplace") pouch_tray();
else if (part == "d_touch") d_touch();
else if (part == "d_oled") oled_dummy();
else if (part == "d_switch") d_switch();
else if (part == "usb_cover") usb_cover();
else if (part == "usb_cover_tight") usb_cover(0.0, -0.15);
else if (part == "usb_cover_loose") usb_cover(0.10, -0.05);
else if (part == "usb_cover_inplace") translate([px1, usb_y, usb_z]) multmatrix([[0, 0, -1, 0], [-1, 0, 0, 0], [0, 1, 0, 0]]) usb_cover();
else if (part == "plate_skirt") translate([0, 0, -(z_pu - sk_lip)]) plate_skirt();
else if (part == "plate_skirt_inplace") plate_skirt();
else if (part == "gate_grommet") translate([0, 0, pin0 + gr_fl]) rotate([0, 90, 0]) gate_grommet();   // flange down
else if (part == "gate_grommet_inplace") gate_grommet();
else if (part == "seal_cord") seal_cord();
else if (part == "bp_gasket_2d") bp_gasket2d();
else if (part == "bp_cover") bp_cover();
else if (part == "bp_gasket") translate([0, 0, -bp_cov_t]) bp_gasket();
else if (part == "bp_gasket_inplace") bp_gasket();
else if (part == "bp_tunnel") bp_tunnel();
else if (part == "none") { }
else if (part == "exploded") assembly(18);
else assembly();
