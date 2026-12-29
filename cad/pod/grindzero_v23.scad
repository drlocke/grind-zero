// =====================================================================
//  GRIND ZERO v2.1 (v23) by DrLocke – flat espresso scale (WeighMyBru² electronics)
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
part = "assembly"; // [assembly, base, base_sign, lid, inlays, touch_frame, oled_clamp, none]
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
xiao = [24.0, 18.15, 1.2];  xiao_rail = 2.4;  usb_over = 1.7;  usb_rec = 1.0;   // board, USB-C overhang, receptacle 1 mm behind the outer surface
xiao_fit = 0.15;
hx = [34.2, 20.0, 3.5];          // lies with the long side along x
batt = [30.0, 40.0, 8.0];        // LiPo 803040
sw = [3.6, 8.6, 3.5];  sw_act = 4.0;   // slide switch SS12D00G2 (actuator 4 mm) lying on its side, actuator down
sw_z0 = sw_act + 0.3;   // switch body bottom: actuator ends 0.3 mm inside the underside
foot_d = 8.4;  foot_recess = 0.6;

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
xiao_x0 = px1 - usb_rec - usb_over - xiao[0];  xiao_y0 = tch_P[1] - xiao[1]/2;
xiao_z0 = floor_t + xiao_rail;  usb_y = xiao_y0 + xiao[1]/2;  usb_z = xiao_z0 + xiao[2] + 1.63;
hx_x0 = pin0 + 5.2;  hx_y0 = 28.0;      // 5 mm free behind the wall for the cell leads
batt_x0 = pin0 + 3.5;  batt_y0 = 53.0;
sw_c = [pin0 + 37.65, 70.0];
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
wboss = [[pin0 + 2.4, 24.5], [pin0 + 2.4, 50.0]];  wboss_d = 5.2;  wpost_d = 5.6;   // M2 x 8, lid boss wall 1.75 mm, base post wall 1.6 mm   // lid boss wall 1.55 mm, base post wall 1.4 mm (screws M2 x 6)   // screw bosses in the plate-side wall + skirt (long side, between the corners)
dome_z0 = 4.8;
cable_y = 44.0;                          // open channel bridge -> pod
foot_pos = [[-44.4, 6.8], [-44.4, cy], [-44.4, 93.4],          // left edge
            [-6.0, 6.8], [-6.0, 93.4],                           // middle, front / back
            [30.0, cy],                                          // right of the cell screws
            [40.5, 6.8], [40.5, 93.4],                           // junction, front / back
            [62.5, 6.8], [62.5, cy], [62.5, 93.4],               // pod, inner column
            [91.0, 11.5], [91.0, 38.0], [91.0, 89.0]];           // pod, right edge (under the ⏻ key)
usb_open = [13.0, 7.2];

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
cb_top = 2.2;
module m2cb() { translate([0, 0, -1]) cylinder(d = 4.1, h = 1 + 2.2); translate([0, 0, -1]) cylinder(d = 2.4, h = 30); }   // M2 DIN 912, head fully recessed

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
sign_x = 72.0;
module sign2d() { translate([sign_x, cy]) rotate(90) mirror([0, 1]) at2([0, 0], px_sign_size()) px_sign(); }   // under the pod, along the long side
module base_sign() { translate([0, 0, 0]) linear_extrude(0.4) sign2d(); }    // first two layers, second colour

// ---------------------------------------------------------------------
//  LID (pod cover, print top-down)
// ---------------------------------------------------------------------
module lid_outer() {
    hull() {
        translate([0, 0, zp]) linear_extrude(eps) pod2d();
        for (k = [0:6]) { t = k*90/6; translate([0, 0, ZT - r_top + r_top*sin(t)]) linear_extrude(eps) pod2d(-r_top*(1 - cos(t))); }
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
module usb2d(o = 0) { offset(o) offset(1.6) offset(-1.6) square([usb_open[1], usb_open[0]], center = true); }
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
                    // stops for the XIAO's USB end: the lid wall is 0.5 mm thicker beside the opening (board cannot move out when unplugging)
                    for (yy = [usb_y - xiao[1]/2 + 0.2, usb_y + usb_open[0]/2]) translate([pin1 - 0.5, yy, zp]) cube([1.0, usb_y + xiao[1]/2 - 0.2 - (usb_y + usb_open[0]/2), yy > usb_y ? usb_z + 3.4 - zp : xiao_z0 + xiao[2] + 1.5 - zp]);   // on the notch side also backs the fingernail notch
                    // hold-down rib on the USB-C shell: the board cannot lift or tilt when plugging
                    translate([pin1 - 5.0, usb_y - 2.5, usb_z + 3.26/2 + 0.15]) cube([5.0 + 0.5, 5.0, ZT]);
                    // battery ribs
                    for (yy = [batt_y0 + 10, batt_y0 + 28]) translate([batt_x0 + 3, yy, floor_t + batt[2] + 0.1]) cube([batt[0] - 6, 2.0, ZT]);
                }
            }
        }
        // notches for the counterbore collars of the base posts (inside of the wall only)
        for (p = concat(dome, wboss)) intersection() { translate([0, 0, zp - 1]) linear_extrude(cb_top + 0.6 + 0.15 - zp + 1) pod2d(-1.2 + 0.15); translate([p[0], p[1], zp - 1]) cylinder(d = 6.4 + 0.3, h = cb_top + 0.6 + 0.15 - zp + 1); }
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
        for (p = oled_boss) translate([p[0], p[1], 2]) cylinder(d = 1.8, h = ZT - 0.9 - 2);
        for (b = wboss) translate([b[0], b[1], 2]) cylinder(d = 1.7, h = ZT - 0.9 - 2);
        // fingernail notch at the short side of the USB-C cover: 1.6 mm deep at the cover edge, 5.6 mm tall, ramps out over 4.5 mm.
        // Top and bottom faces 45° (no support when the lid prints upside down), no hole into the housing.
        translate([px1, usb_y + usb_open[0]/2 - 0.8, usb_z]) hull() {
            translate([-nn_d, 0, -(2.8 - nn_d)]) cube([nn_d + 1, 0.01, 2*(2.8 - nn_d)]);     // deepest part, at the cover edge
            translate([0, 0, -2.8]) cube([1, 0.01, 5.6]);                                     // 45° faces up and down
            translate([0, 0.8 + 4.5, -0.6]) cube([1, 0.01, 1.2]);                             // ramp out to the side
        }
        // USB-C opening (room for the plug body and a silicone dust plug), rounded
        translate([pin1 - 1, usb_y, usb_z]) rotate([0, 90, 0]) linear_extrude(wall + 3) usb2d();
        // cable passage wet -> pod: open to the bottom, sits over the cable gate of the base
        translate([px0 - 1, cable_y - gate_w/2 - 0.3, zp - 1]) cube([wall + 2, gate_w + 0.6, gate_h + 0.3 - zp + 1]);   // flat top: no point that prints through
    }
}

// ---------------------------------------------------------------------
//  BASE (print bottom-down)
// ---------------------------------------------------------------------
gate_w = 4.4;  gate_h = 7.0;
tun_w = 3.2;  tun_z0 = deck_hi + 0.4;      // open cable channel: floor above the deck, rises 0.6 mm towards the pod (water runs back to the drain)
// struts across the junction: [y, [[x, z top], ...]]
struts = [[11.0,  [[px0 - 6, 9.4], [px0 + 2.0, 9.4], [58.5, 4.2]]],      // front, under the T key
          [38.5,  [[px0 - 6, 9.4], [px0 + 2.0, 9.4], [56.0, 6.0]]],      // middle, beside the cable channel, ends before the HX711 holder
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
        translate([xiao_x0 - 1, xiao_y0 - 1, 0]) cube([30, xiao[1] + 2, 10]);
        translate([px0 - 5, cable_y - gate_w/2 - 0.3, 0]) cube([10, gate_w + 0.6, 10]);
        translate([sw_c[0] - sw[0]/2 - 2.6, sw_c[1] - sw[1]/2 - 2.6, 0]) cube([pin1 + 1 - (sw_c[0] - sw[0]/2 - 2.6), sw[1] + 5.2, 10]);
        for (st = struts) translate([px0, st[0] - rib_t/2 - 0.3, 0]) cube([wall + 3, rib_t + 0.6, 10]);
        for (b = wboss) translate([px0, b[1] - 3.7, 0]) cube([b[0] - px0 + 3.2, 7.4, 10]);
    }
    difference() { intersection() {
        linear_extrude(20) pod2d(-wall - 0.2);
        union() {
            xiao_holder();
            translate([hx_x0 - t_fit - 2.0, hx_y0 + 3, floor_t - eps]) cube([2.0, hx[1] - 6, 2.5]);
            translate([hx_x0 + 4, hx_y0 - t_fit - 2.0, floor_t - eps]) cube([hx[0] - 8, 2.0, 2.3]);
            translate([hx_x0 + 4, hx_y0 + hx[1] + t_fit, floor_t - eps]) cube([hx[0] - 8, 2.0, 2.5]);
            translate([batt_x0 - t_fit - 2.0, batt_y0 + 5, floor_t - eps]) cube([2.0, batt[1] - 10, 3]);
            translate([batt_x0 + batt[0] + t_fit, batt_y0 + 27, floor_t - eps]) cube([2.0, batt[1] - 32, 3]);
            translate([sw_c[0], sw_c[1], 0]) difference() {       // switch pocket, body raised for the 4 mm actuator
                translate([-sw[0]/2 - 2.15, -sw[1]/2 - 2.15, 0]) cube([sw[0] + 4.3, sw[1] + 4.3, sw_z0 + sw[2]]);
                translate([-sw[0]/2 - 0.15, -sw[1]/2 - 0.15, sw_z0]) cube([sw[0] + 0.3, sw[1] + 0.3, 10]);
            }
            for (p = dome) translate([p[0], p[1], 0]) cylinder(d = 5.6, h = dome_z0 - t_slide);
        }
    }
    for (b = wboss) translate([px0, b[1] - 3.2, floor_t]) cube([b[0] - px0 + 3.2, 6.4, 10]); }    // room for the lid bosses
    for (b = wboss) intersection() { linear_extrude(20) pod2d(-wall - 0.2); translate([b[0], b[1], 0]) cylinder(d = wpost_d, h = dome_z0 - t_slide); }   // posts under the bosses
    for (p = concat(dome, wboss)) intersection() { linear_extrude(20) pod2d(-1.2); translate([p[0], p[1], 0]) cylinder(d = 6.4, h = cb_top + 0.6); }   // collar around the counterbore, into the wall footprint
}
// XIAO: corner pads (wires underneath stay free), side guides, two snap hooks at the inner end, stops at the USB end
xl = xiao[0] + 2*xiao_fit;  xw = xiao[1] + 2*xiao_fit;  xx0 = xiao_x0 - xiao_fit;  xy0 = xiao_y0 - xiao_fit;
module xiao_holder() {
    for (ix = [0, 1], iy = [0, 1]) translate([xx0 + ix*(xl - 3.0), xy0 + iy*(xw - 3.0), floor_t - eps]) cube([3.0, 3.0, xiao_rail + eps]);     // pads
    for (iy = [0, 1]) for (ix = [0, 1]) translate([xx0 + 2.0 + ix*(xl - 8.0), iy ? xy0 + xw : xy0 - 1.2, floor_t - eps]) cube([4.0, 1.2, xiao_rail + xiao[2] - 0.2]);   // side guides
    for (yy = [xy0 + xw*0.3, xy0 + xw*0.7]) translate([xx0 - 1.6, yy - 2.0, floor_t - eps]) {        // snap hooks, inner end
        cube([1.6, 4.0, xiao_rail + xiao[2] + 1.2]);
        translate([1.6 - eps, 0, xiao_rail + xiao[2] + 0.15]) hull() { cube([0.6, 4.0, 0.6]); translate([0, 0, 0.6]) cube([0.01, 4.0, 0.45]); }
    }
    for (yy = [xy0, xy0 + xw - 2.5]) translate([xx0 - 2.0, yy, floor_t - eps]) cube([2.0, 2.5, xiao_rail + xiao[2]]);   // rigid stops, inner end (plug pushing in)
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
module base() { intersection() { base_raw(); translate([-200, -200, 0]) cube([400, 400, 50]); } }   // nothing below the underside (tilted seat parts are cut off flat)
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
        for (p = foot_pos) translate([p[0], p[1], -eps]) cylinder(d = foot_d, h = foot_recess + eps);
        translate([sw_c[0], sw_c[1], 0]) { translate([-1.2, -2.6, -1]) cube([2.4, 5.2, 10]); hull() { translate([-2.4, -3.8, -eps]) cube([4.8, 7.6, eps]); translate([-1.2, -2.6, 1.2]) cube([2.4, 5.2, eps]); } }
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
// USB-C cover, TPU 95A, printed face down. fit_o: clearance per side in the case opening, fit_i: grip on the receptacle shell (negative = interference)
module usb_cover(fit_o = 0.05, fit_i = -0.10) {
    difference() {
        rotate([0, 0, 0]) linear_extrude(wall) usb2d(-fit_o);
        translate([0, 0, usb_rec]) linear_extrude(wall) offset(fit_i) hull() for (s = [-1, 1]) translate([0, s*(8.94 - 3.26)/2]) circle(d = 3.26, $fn = 40);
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
module d_xiao() {
    translate([xiao_x0, xiao_y0, xiao_z0]) cube(xiao);
    translate([xiao_x0 + 1.5, xiao_y0 + 1.6, xiao_z0 + xiao[2] - eps]) cube([xiao[0] - 6, xiao[1] - 3.2, 2.3 + eps]);
    translate([xiao_x0 + xiao[0] - 7.3 + usb_over, usb_y, usb_z]) rotate([0, 90, 0]) linear_extrude(7.3) hull() for (s = [-1, 1]) translate([0, s*(8.94 - 3.26)/2]) circle(d = 3.26);
}
module d_hx() { translate([hx_x0, hx_y0, floor_t]) cube(hx); }
module d_batt() { translate([batt_x0, batt_y0, floor_t]) cube(batt); }
module d_touch() { for (c = [tch_T, tch_P]) translate([c[0] - touch[0]/2, c[1] - touch[1]/2, ZT - touch_res - touch[2]]) cube(touch); }
module d_switch() { translate([sw_c[0] - sw[0]/2, sw_c[1] - sw[1]/2, sw_z0]) cube(sw); translate([sw_c[0] - 0.75, sw_c[1] - 1.5, sw_z0 - sw_act]) cube([1.5, 3.0, sw_act + eps]); }
module dummies() {
    plate_dummy(); cell_dummy(); color("green") d_hx(); color("royalblue") d_xiao(); color("orange") d_batt();
    color("red") d_touch(); color("black") oled_dummy(); color("white") d_switch();
}
module assembly(ex = 0) {
    color("#2a2d32") base(); color("#39ff7a") base_sign();
    color("#33373c") translate([0, 0, ex]) lid(); color("#39ff7a") translate([0, 0, ex]) inlays();
    color("#8a8f94") translate([0, 0, ex*0.6]) { touch_frame(tch_T); touch_frame(tch_P); oled_clamp(); }
    translate([0, 0, ex*0.3]) dummies();
}
module flip() { translate([0, 0, ZT]) rotate([180, 0, 0]) children(); }

if (part == "base") base();
else if (part == "base_sign") base_sign();
else if (part == "lid") flip() lid();
else if (part == "inlays") flip() inlays();
else if (part == "touch_frame") translate([0, 0, -tp_z0]) touch_frame([0, 0]);
else if (part == "oled_clamp") translate([0, 0, -clamp_z0]) oled_clamp();
else if (part == "lid_inplace") lid();
else if (part == "inlays_inplace") inlays();
else if (part == "frames_inplace") { touch_frame(tch_T); touch_frame(tch_P); }
else if (part == "clamp_inplace") oled_clamp();
else if (part == "plate_dummy") plate_dummy();
else if (part == "d_cell") cell_dummy();
else if (part == "d_hx") d_hx();
else if (part == "d_xiao") d_xiao();
else if (part == "d_batt") d_batt();
else if (part == "d_touch") d_touch();
else if (part == "d_oled") oled_dummy();
else if (part == "d_switch") d_switch();
else if (part == "usb_cover") usb_cover();
else if (part == "usb_cover_tight") usb_cover(0.0, -0.15);
else if (part == "usb_cover_loose") usb_cover(0.10, -0.05);
else if (part == "usb_cover_inplace") translate([px1 - usb_rec + wall - wall, usb_y, usb_z]) rotate([0, -90, 0]) translate([0, 0, -usb_rec]) usb_cover();
else if (part == "none") { }
else if (part == "exploded") assembly(18);
else assembly();
