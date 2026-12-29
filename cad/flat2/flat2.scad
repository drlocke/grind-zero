// =====================================================================
//  GRIND ZERO - flat scale, second design ("flat2"). By DrLocke. Concept for approval, not a print release.
//  The first design (../flat1/flat1.scad) is untouched.
//
//  What is new (user, 2026-12-23):
//    - no TPU seal; one full-size bottom plate inside a 2.0 rim, 16 countersunk M2 screws, 10 feet on the plate
//    - board C turned over (component side down): every solder pad can be reached with the bottom plate off. The
//      antenna has to stay in the front strip, so USB-C and the switch move to the LEFT wall
//    - display in a tray that is filled with hot glue from below, closed by a screwed lid; window = active picture
//    - switch slot closed from the inside by a shutter that rides on the lever
//  The shell prints upside down (top face on the bed): everything inside grows upwards without supports. All its
//  horizontal faces lie on the 0.2 layer grid counted from the top (z = 14.05 - n x 0.2).
//
//  Coordinates: x = 0 plate centre (left/right as the user sees it), y = 0 plate front edge, z = 0 rim underside.
// =====================================================================
include <../grindzero_pixels.scad>
part = "assembly";      // see the dispatcher at the end
layout = "right";       // lettering: right (user's order T | display | GRIND ZERO | bean) or split (GRIND | display | ZERO)
sec = "x"; at = 0;      // part = section: cut plane
$fn = 48;  eps = 0.01;

/* [Body] */
P = 100.25;  PR = 4.0;  PT = 1.7;  ZT = 14.05;  z_pu = ZT - PT;      // alu plate; top 14.05, underside 12.35
xo = P/2 + 0.3;  y0 = -19.6;  y1 = P;  r_body = 4.5;                 // outline as the first design
w_f = 1.6;  w_s = 2.0;  gap_f = 1.2;                                 // front / side walls, plate -> strip
y_fi = y0 + w_f;  y_pb = -gap_f - w_f;                               // strip inside: -18.0 .. -2.8
z_roof = 10.25;  z_ceil = 8.85;                                      // roof under the plate (2.1 gap; 0.55 under the plate hill), 1.4 skin
z_hump = 11.25;  z_bat = 10.05;                                      // roof over the battery (1.1 gap), 1.2 skin
/* [Bottom plate] */
rim = 2.0;  fit = 0.15;  led = 1.0;                                  // rim width, play, ledge width (45 deg above it)
zb0 = 0.25;  bt = 1.4;  zb1 = zb0 + bt;  z_rim = 0.05;               // plate 0.2 behind the rim (z 0.05): the rim is a drip edge
r_b = 2.2;                                                           // screw bosses: 1.4 round the 1.6 pilot
// M2 x 6 countersunk (tip z 6.5); the two under the touch keys M2 x 4 (tip z 4.5, low bosses)
sc4 = [[-45.1, -12], [45.1, -12]];
// [x, y, web end x, web end y, web underside z]
sc6 = [[-45.1, 37.9, -49, 37.9, zb1], [-45.1, 60, -49, 60, zb1], [-45.1, 82, -49, 82, zb1],
       [45.1, 20, 49, 20, zb1], [45.1, 40, 49, 40, zb1], [45.1, 60, 49, 60, zb1], [45.1, 82, 49, 82, zb1],
       [-0.6, 1.0, -0.6, -2, zb1], [-0.6, 35.8, -0.6, 41, 5.5], [-17, 61, -17, 56, zb1], [17, 61, 17, 57, zb1],
       [0, 78, 0, 99, 5.0], [-20, 95, -20, 99, zb1], [20, 95, 20, 99, zb1]];
screws = concat(sc4, [for (s = sc6) [s[0], s[1]]]);
feet = [[-36.4, -12.0], [0, -10.8], [36.4, -12.0], [-43, 12], [43, 4], [-43, 49], [43, 50], [-43, 93], [0, 93], [43, 93]];
foot_d = 8.4;  foot_rec = 0.6;  foot_h = 3.0;
posts = [[-43, 49], [43, 50], [-43, 93], [0, 93], [43, 93]];         // feet with a post of the shell right above them
tabs_x = [-28, -14, 0, 14, 28];  tab_w = 8;
slot_yz = [[-0.95, zb0 + 0.83], [-0.95, zb1 + 0.1], [0.01, zb1 + 0.1], [0.01, zb0 - 0.13]];

/* [Board C, turned over] */
// frame (KiCad export) -> world: x = 46.9 - xf, y = yf - 16.3, z = 10.75 - zf  (half turn about y)
b_x = 46.9;  b_y = -16.3;  zc = 7.05;  zk = zc + 1.0;                // component face (down) z 7.05, back z 8.05
b_outline = [[89, 51], [95, 51], [95, 9], [56.1, 9], [56.1, 21], [59.25, 21], [59.25, 28], [56.1, 28], [56.1, 46.5], [59.5, 46.5], [59.5, 56.5], [89, 56.5]];
function wb(p) = [b_x - p[0], p[1] + b_y];
holes = [for (h = [[58.3, 31.0], [91.5, 48.5], [58.6, 16.0]]) wb(h)];
slide = 6.0;                                                         // goes up 6.0 right of its place, then left
j1 = [3.2, zc - 0.15 - 1.58];                                        // socket centre y, z
lev = [13.7, zc - 2.0];  trav = 1.0;                                      // lever centre y (mid travel), z; travel +-
// the back of the board also bears on two pads of the roof: right over the socket J1 (between its legs and pegs) and between
// the switch and H2, so a plug cannot bend the board upwards
bpads = [[-47.8, 1.3, -40.4, 5.1], [-47.8, 21.0, -42.0, 25.0]];
// cradle under the socket, super-glued to the bottom plate: carries J1 from below and stops it behind (push of the plug). Two ribs
// across the plug direction sit in 0.4 grooves of the plate. Printed lying on its end, so its height is not tied to the layers;
// 0.10 below the socket (the 1.0 board may vary by 0.1): shim with a strip of tape if the socket still gives
cr = [-47.0, -0.7, -40.2, 7.1];  cr_w = -41.88;  cr_z = [zb1, zc - 3.31 - 0.10, zc - 1.05];     // base outline, face behind J1 (x -42.03), z
cr_r = [-45.9, -41.4];                                               // rib centres x (1.2 wide in 1.6 grooves)
ant = [[-37.1, -13.4], [-19.1, -6.75]];
/* [Switch shutter] */
sl = [4.4, 2.6];                                                     // slot in the wall y, z (lever 2 x 2, travel 2)
shp = [10.4, 4.7, 0.8];  shs = [8.2, 4.3, 0.6];                      // pocket and shutter: y, z, thickness
/* [Battery] */
bat = [40, 30, 8];  bat_p = [1.9, 3.0, zb1];
/* [Load cell as the first design] */
cell_x = [-23.78, 23.22];  cell_y = [44.41, 54.41];  cell_z = [4.8, 10.8];
hill_x = [-29.88, -9.88];  hill_y = [34.16, 64.66];
pock_x = [-31.5, 25.6];  pock_y = [43.6, 55.2];  pock_z = 3.25;  ch_y0 = 41.9;  ch_x1 = 25.02;  ch_z0 = 4.85;
hole_dy = 3.0;  seat_dx = -1.48;  seat_dy = -0.72;  cap_ceil = 3.4;  base_t = 4.8;
cy27 = P/2;  cx1_27 = 24.7;  hole_x27 = cx1_27 - 3.5;  fix_x0 = cx1_27 - 7.0;  tilt = -asin(0.6/P);
module seat() { translate([P/2, 0, z_pu]) rotate([0, tilt, 0]) translate([-P/2, 0, -z_pu])
    translate([seat_dx, seat_dy, 0]) translate([hole_x27, cy27, 0]) rotate(-0.14) translate([-hole_x27, -cy27, 0]) children(); }
drain = [-27.5, 49.4];  cw = [23.0, 7.0, 3.4];                       // drain spout; cable hole x, z, d
/* [Front face] */
bz = 1.0;  rd = 1.2;  rim_b = 1.6;  bz_rc = 4.0;  bz_fit = 0.1;  zf = ZT - rd;   // bezel, its recess (floor 12.85; 0.1-0.2 tape)
yc = (y_fi + y_pb)/2;                                                // centre line of the face: -10.4
key = [11, 15, 2.6];  key_c = 41.2;  z_key = zf - 0.6;               // touch keys: 0.6 skin
// 0.91" module (user's drawing): board 38 x 12, glass 5.0 .. 35.0 from the pin end, picture 22.38 x 5.58, 7.10 from the
// pin end and 2.43 from the upper edge. Pins left; the PICTURE is centred at x 0 and on the face's centre line
pic = [22.38, 5.58];
ob = [-pic[0]/2 - 7.10, yc + pic[1]/2 + 2.43 - 12];                  // board corner (left, front)
gl = [ob[0] + 5.0, ob[1] + 0.25];                                    // glass 30 x 11.5 x 1.4
lip = 0.6;  z_gl = zf - lip;  z_pcb = z_gl - 1.4 - 1.0;              // glass front 12.25, board back 9.85
win = [pic[0] + 0.4, pic[1] + 0.4];                                  // window in the lip: 0.2 round the picture
ty = [ob[0] - 1.2, ob[0] + 38 + 1.4, y_fi, -3.9];                    // tray inside x0, x1, y0, y1
z_tr = 8.65;                                                         // tray rim
lid_z = [7.4, 8.4];  lid_s = [[25.0, -14.6], [25.0, -6.8]];

echo(str("footprint ", 2*xo, " x ", y1 - y0, ", height with feet ", ZT - zb0 + foot_h - foot_rec, ", screws ", len(screws), ", feet ", len(feet)));

// ---------------------------------------------------------------------
module rr(a0, b0, a1, b1, r) translate([a0 + r, b0 + r]) offset(r) square([a1 - a0 - 2*r, b1 - b0 - 2*r]);
module body2d(o = 0) offset(o) rr(-xo, y0, xo, y1, r_body);
module plate2d() rr(-P/2, 0, P/2, P, PR);
module board2d() polygon([for (p = b_outline) wb(p)]);
module slab(z0, z1) translate([0, 0, z0]) linear_extrude(z1 - z0) children();
module box(a, b) translate(a) cube(b - a);
module yz(x0, x1) translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children();

// outside: rounded top edges, 0.5 chamfer below
module round_top(h, r) hull() { slab(-1, 0) body2d(); for (a = [0:15:90]) slab(h - r + r*sin(a) - 0.01, h - r + r*sin(a)) body2d(-r + r*cos(a)); }
module outer() intersection() {
    hull() { slab(-1, 0) body2d(-0.5); slab(0.5, 40) body2d(0.02); }
    union() {
        minkowski() { intersection() { box([-xo + 1, y0 + 1, -5], [xo - 1, -gap_f - 1, ZT - 1]); slab(-10, 40) body2d(-1); } sphere(r = 1, $fn = 24); }
        round_top(z_roof, 1.0);
        hull() { slab(5, z_roof) offset(2.2) bat2d(0.3); slab(5, z_hump) offset(1.3) bat2d(0.3); }                     // over the battery
        for (h = holes) translate([h[0], h[1], 5]) { cylinder(r = 3.3, h = z_roof - 5); translate([0, 0, z_roof - 5 - eps]) cylinder(r1 = 3.3, r2 = 2.45, h = z_hump - z_roof); }
    }
}
module bat2d(o = 0) translate([bat_p[0], bat_p[1]]) offset(delta = o) square([bat[0], bat[1]]);
module lev_env() { hull() { slab(zb1 - eps, zb1) body2d(-rim - led); slab(zb1 + led + 0.4, 40) body2d(-w_f); } }   // ledge, 45 deg
// inside, before the internals
module cavity() intersection() {
    union() {
        slab(zb1 - 1, z_ceil) intersection() { body2d(-w_s); translate([-100, y_pb - 1]) square(200); }
        slab(zb1 - 1, z_bat) bat2d(0.3);
        box([-xo + w_s, y_fi, zb1 - 1], [xo - w_s, y_pb, zf - 1.6]);
    }
    lev_env();
}
module cell_holes() seat() { hull() for (s = [-1, 1]) translate([hole_x27, cy27 + s*hole_dy, -3]) cylinder(d = 5.9, h = 3 + cap_ceil);
    for (s = [-1, 1]) translate([hole_x27, cy27 + s*hole_dy, -1]) cylinder(d = 3.3, h = 30); }
module collar2d(o = 0) projection() seat() hull() for (s = [-1, 1]) translate([hole_x27, cy27 + s*hole_dy, 0]) cylinder(r = 2.95 + 1.3 + o, h = 1);

module internals() {
    // screw bosses
    for (s = sc6) { slab(zb1, 9.2) translate([s[0], s[1]]) circle(r_b);
        slab(s[4], 9.2) hull() { translate([s[0], s[1]]) circle(0.9); translate([s[2], s[3]]) circle(0.9); } }
    for (s = sc4) hull() { slab(zb1, 5.5) translate(s) circle(r_b);                                                      // low boss, 45 deg to the side wall
        for (z = [zb1, 11]) translate([sign(s[0])*49 - 0.5, s[1] - r_b, z]) cube([1, 2*r_b, eps]); }
    for (f = posts) slab(zb1, 9.2) translate(f) circle(3.0);
    // board posts
    for (h = holes) slab(zk, 9.4) translate(h) circle(3.0);
    for (q = bpads) box([q[0], q[1], zk], [q[2], q[3], 9.4]);
    // load-cell trough (wet), closed towards the bay
    box([pock_x[0] - 1.4, ch_y0 - 1.4, zb1], [pock_x[1] + 1.4, pock_y[1] + 1.4, 9.4]);
    box([12.8, ch_y0 - 1.4, zb1], [pock_x[1] + 1.4, 58.3, 9.4]);
    seat() translate([fix_x0 - 4.5, cy27 - 8.5, zb1 + 0.3]) cube([cx1_27 + 3.0 - fix_x0 + 4.5, 17.0, base_t - zb1 - 0.3]);
    slab(z_rim, 4) translate(drain) circle(2.9);                                                                              // spout through the plate
    slab(zb0, 3) collar2d();                                                                                              // collar round the load-cell screws
    // battery ribs
    for (x = [6, 30]) { box([x, 1.1, 4.5], [x + 6, 2.5, 9.4]); box([x, 33.5, 4.5], [x + 6, 34.9, 9.4]); }
    box([42.4, 12, 4.5], [43.8, 24, 9.4]);
    // display tray
    difference() { box([ty[0] - 1.4, y_fi - 0.5, z_tr], [ty[1] + 1.4, -2.0, 11.6]); box([ty[0], y_fi - 1, 0], [ty[1], ty[3], 30]); }
    difference() { box([ty[0] - 1.4, y_fi - 0.5, 6.05], [ty[0], -13.7, z_tr + eps]); box([ty[0] - 2, y_fi + 0.1, 7.25], [ty[0] + 1, -15.0, 8.45]); }   // hook for the lid
    for (x = [ob[0] + 0.8, ob[0] + 35.7], r = [[y_fi - 0.5, ob[1] - 0.15], [ob[1] + 12.15, -3.5]]) box([x, r[0], 9.05], [x + 1.5, r[1], 11.6]);   // 0.15 play for the board
    for (y = [ob[1] + 0.8, ob[1] + 9.7], r = [[ty[0] - 0.5, ob[0] - 0.15], [ob[0] + 38.15, ty[1] + 0.5]]) box([r[0], y, 9.05], [r[1], y + 1.5, 11.6]);
    for (i = [0, 1]) let(s = lid_s[i]) { slab(z_tr, 11.6) translate(s) circle(2.3); slab(z_tr, 11.6) hull() { translate(s) circle(1); translate([s[0], i == 0 ? -18.5 : -2.2]) circle(1); } }
}
module cuts() {
    slab(-1, zb1) body2d(-rim);  // plate recess (the parts that pass through the plate are added again in shell())
}
module shell() difference() {
    union() {
        difference() { outer(); cavity(); cuts(); translate([0, 0, -10 + z_rim]) cube([300, 300, 20], center = true); }
        intersection() { internals(); union() { intersection() { outer(); slab(zb1, 40) body2d(); } slab(z_rim, zb1 + eps) offset(1) union() { translate(drain) circle(3); collar2d(); } } }
    }
    // pilots
    for (s = sc6) translate([s[0], s[1], 0]) cylinder(d = 1.6, h = 7.0);
    for (s = sc4) translate([s[0], s[1], 0]) cylinder(d = 1.6, h = 4.8);
    for (h = holes) translate([h[0], h[1], 0]) cylinder(d = 1.6, h = 10.3);
    for (s = lid_s) translate([s[0], s[1], 8]) cylinder(d = 1.6, h = 3.85);
    // room for the trimmed leads (J4, SW1: 1.0 above the board), also on the 6.0 way in
    box([-16.6, 33.8, 8], [-7.4, 39.2, 9.25]);  box([-47.7, 8.3, 8], [-38.6, 19.1, 9.25]);
    // load cell
    difference() { box([pock_x[0], pock_y[0], pock_z], [pock_x[1], pock_y[1], 40]);
                   seat() translate([fix_x0 - 2.0, cy27 - 9, 0]) cube([cx1_27 + 3.0 - fix_x0 + 2.0, 18, base_t]); }
    seat() translate([fix_x0 - 2.0 - eps, cy27 - 5.8, base_t - 0.4]) cube([2.0 + 2*eps, 11.6, 30]);
    box([pock_x[0], ch_y0, ch_z0], [ch_x1, pock_y[0] + 1, 40]);
    seat() translate([14.22 - seat_dx, ch_y0 - seat_dy, base_t]) cube([ch_x1 - 14.22, pock_y[0] - ch_y0 + 1, 30]);
    cell_holes();
    translate([cw[0], ch_y0 - 3, cw[1]]) rotate([-90, 0, 0]) cylinder(d = cw[2], h = 3 + eps);
    translate([drain[0], drain[1], -1]) cylinder(d = 3, h = 10);
    // left wall: plug pocket, socket, switch slot, shutter pocket, power icon
    box([-xo - 5, j1[0] - 6.5, j1[1] - 3.45], [-xo + 0.6, j1[0] + 6.5, j1[1] + 3.45]);
    box([-xo - 5, j1[0] - 4.72, j1[1] - 1.88], [-xo + w_s + 1, j1[0] + 4.72, j1[1] + 1.78]);
    box([-xo - 5, lev[0] - sl[0]/2, lev[1] - sl[1]/2], [-xo + w_s + 1, lev[0] + sl[0]/2, lev[1] + sl[1]/2]);
    box([-xo + w_s - shp[2], lev[0] - shp[0]/2, lev[1] - shp[1]/2], [-xo + w_s + 0.5, lev[0] + shp[0]/2, lev[1] + shp[1]/2]);
    translate([-xo - 0.5, lev[0] + 6.8, lev[1]]) rotate([90, 0, 90]) mirror([1, 0, 0]) linear_extrude(0.9) scale(0.65) pwr2d();
    // front tabs
    for (x = tabs_x) translate([0, y0 + rim, 0]) yz(x - tab_w/2 - 0.15, x + tab_w/2 + 0.15) polygon(slot_yz);
    // face: bezel recess, picture window, glass and pin room, key pockets
    slab(zf, 30) bz2d();
    slab(8, 30) win2d(0);
    box([gl[0] - 0.8, gl[1] - 0.8, 9], [gl[0] + 30.8, gl[1] + 12.3, z_gl]);
    box([ty[0], y_fi, 9], [gl[0] - 0.8 + eps, ty[3], z_gl - 0.4]);
    for (s = [-1, 1]) { box([s*key_c - key[0]/2 - 0.2, y_fi, 9], [s*key_c + key[0]/2 + 0.2, y_pb, z_key]);
        hull() { x = s*(key_c - key[0]/2 - 0.2);  box([x - 0.01, y_fi, 11], [x + 0.01, y_pb, z_key]); box([x - s*1.4 - 0.01, y_fi, 10], [x - s*1.4 + 0.01, y_pb, zf - 1.6]); } }   // slope for the last mm of the way in
}
// PETG block for the clamped end of the load cell (as v27, 1.2 higher): it sits in a closed PLA tub, so its joint opens
// only into the screw recess, i.e. to the outside
lcb_hw = hole_dy + 3.3/2 + 1.4;  lcb_x = [fix_x0 - 2.0, cx1_27 + 0.3];  lcb_ft = 3.6;  lcb_fx1 = lcb_x[1] + 1.25;
module block_vol() intersection() {
    seat() {
        translate([lcb_x[0], cy27 - lcb_hw, -5]) cube([fix_x0 - lcb_x[0], 2*lcb_hw, lcb_ft + 5]);
        hull() { translate([lcb_x[0] - 0.5, cy27 - 5.6, base_t - 1.9]) cube([fix_x0 - lcb_x[0] + 0.5 + eps, 11.2, 1.5]);
                 translate([lcb_x[0] - 0.5, cy27 - 5.3, base_t - 1.9]) cube([fix_x0 - lcb_x[0], 10.6, 2.0]); }
        translate([fix_x0, cy27 - lcb_hw, -5]) cube([lcb_x[1] - fix_x0, 2*lcb_hw, base_t + 5]);
        for (sy = [-1, 1]) translate([fix_x0 - 1.5, sy > 0 ? cy27 + lcb_hw : cy27 - lcb_hw - 1.45, -5]) cube([lcb_fx1 - fix_x0 + 1.5, 1.45, lcb_ft + 5]);
        translate([fix_x0, cy27 - lcb_hw - 1.45, -5]) cube([lcb_fx1 - fix_x0, 2*(lcb_hw + 1.45), lcb_ft + 5]);
    }
    box([-100, -100, 2.6], [200, 200, 50]);
}

// ---------------------------------------------------------------------
// bottom plate: flat on both sides but for the foot recesses; prints with its underside up, no supports
module bottom() difference() {
    slab(zb0, zb1) { body2d(-rim - fit); for (x = tabs_x) translate([x - tab_w/2, y0 + rim - 0.8]) square([tab_w, 3]); }
    for (x = tabs_x) translate([0, y0 + rim, 0]) yz(x - tab_w/2 - 1, x + tab_w/2 + 1) polygon([[0, zb0], [-0.8, zb0 + 0.8], [-2, zb0 + 0.8], [-2, zb0 - 1], [0, zb0 - 1]]);   // tabs: 45 deg below
    for (s = screws) translate([s[0], s[1], zb0 - eps]) { cylinder(d = 2.2, h = 5); cylinder(d = 4.2, h = 0.2 + eps); translate([0, 0, 0.2]) cylinder(d1 = 4.2, d2 = 2.2, h = 1.0); }
    for (f = feet) translate([f[0], f[1], zb0 - 1]) cylinder(d = foot_d, h = 1 + foot_rec);
    slab(-1, 5) { translate(drain) circle(2.9 + 0.2); collar2d(0.2); }
    for (x = cr_r) box([x - 0.8, cr[1] - 0.2, zb1 - 0.4], [x + 0.8, cr[3] + 0.2, 5]);   // grooves for the ribs of the USB cradle
}
module cradle() { box([cr[0], cr[1], cr_z[0]], [cr[2], cr[3], cr_z[1]]);  box([cr_w, cr[1], cr_z[0]], [cr[2], cr[3], cr_z[2]]);
    for (x = cr_r) box([x - 0.6, cr[1], zb1 - 0.3], [x + 0.6, cr[3], zb1 + 0.1]); }
// display lid: tongue at the left into the hook, two M2 x 4 countersunk at the right; two pads press on the free zones of
// the display board, the window lets surplus glue and the four wires out. Prints flat, pads up
module lid() difference() {
    union() {
        slab(lid_z[0], lid_z[1]) { translate([ob[0] - 0.6, -17.7]) square([28 - ob[0] + 0.6, 9.8]);
                                   translate([21, -17.7]) square([7, 14.0]);
                                   translate([ty[0] - 1.2, -17.6]) square([4, 2.4]); }
        for (x = [[3.6, 6.6], [28.4, 35.4]]) box([ob[0] + x[0], -16.4, lid_z[1] - eps], [ob[0] + x[1], -8.4, z_pcb - 0.05]);
    }
    box([-9, -14.8, 0], [8.6, -10.2, 20]);
    for (s = lid_s) translate([s[0], s[1], lid_z[0] - eps]) { cylinder(d = 2.2, h = 5); cylinder(d1 = 4.2, d2 = 2.2, h = 1.0); }
}
// switch shutter: pushed onto the lever before the board goes in, moves with it behind the wall
module shutter(d = 0) translate([-xo + w_s - shs[2] - 0.08, lev[0] + d, lev[1]]) difference() {
    box([0, -shs[0]/2, -shs[1]/2], [shs[2], shs[0]/2, shs[1]/2]);  box([-1, -1.0, -1.0], [2, 1.0, 1.0]); }

// ---------------------------------------------------------------------
// front face graphics (from the first design)
bean_s = 0.55;  lab_s = 0.6;  inl_d = 0.4;
txt_x = (win[0]/2 + 1 + key_c - bean_s*px_bean_size()[0]/2)/2;
module at2(sz) translate(-sz/2) children();
module face2d() {
    translate([-key_c, yc]) { difference() { circle(5.5, $fn = 96); circle(4.6, $fn = 96); }
        scale(0.75) { translate([-3.4, 1.9]) square([6.8, 1.3]); translate([-0.65, -3.8]) square([1.3, 5.7]); } }
    translate([key_c, yc]) scale(bean_s) at2(px_bean_size()) px_bean();
    dl = (px_grind_size()[1]*lab_s + 0.8)/2;
    if (layout == "right") { translate([txt_x, yc + dl]) scale(lab_s) at2(px_grind_size()) px_grind();
                             translate([txt_x, yc - dl]) scale(lab_s) at2(px_zero_size()) px_zero(); }
    else { translate([-txt_x, yc]) scale(lab_s) at2(px_grind_size()) px_grind();
           translate([txt_x, yc]) scale(lab_s) at2(px_zero_size()) px_zero(); }
}
module pwr2d() { difference() { circle(3.9, $fn = 96); circle(2.6, $fn = 96); polygon([[0, 0], [-4.5*tan(42), 4.5], [4.5*tan(42), 4.5]]); } translate([-0.65, -0.2]) square([1.3, 4.4]); }
module bz2d(o = 0) rr(-xo + rim_b + o, y_fi + o, xo - rim_b - o, y_pb - o, bz_rc - o);
module win2d(o) translate([-win[0]/2 - o, yc - win[1]/2 - o]) square([win[0] + 2*o, win[1] + 2*o]);
module inlay(o = 0) slab(ZT - inl_d, ZT + o) face2d();
module bezel() difference() { slab(ZT - bz, ZT) bz2d(bz_fit);
    slab(ZT - 5, ZT) win2d(0.2);  hull() { slab(ZT - 0.8, ZT - 0.79) win2d(0.2); slab(ZT, ZT + 0.01) win2d(1.0); }      // 45 deg bevel
    inlay(1); }
// the same bezel printed together with the shell (multi-colour print): it fills the recess exactly, 1.2 thick, no tape. The window
// is flush with the one in the lip and opens in one 45 deg bevel. Shell, bezel_mc and inlay stay three bodies: one colour each
module bezel_mc() difference() { slab(zf, ZT) bz2d();
    slab(zf - 1, ZT) win2d(0);  hull() { slab(ZT - 1.0, ZT - 0.99) win2d(0); slab(ZT, ZT + 0.01) win2d(1.0); }
    inlay(1); }

// ---------------------------------------------------------------------
// dummies
module d_board() { intersection() { translate([b_x, b_y, zc + 3.7]) rotate([0, 180, 0]) import("../tools/board_c_parts.stl"); box([-80, -80, -20], [80, 80, zk + 1.0]); }
                   difference() { slab(zc, zk) board2d(); for (h = holes) translate([h[0], h[1], 0]) cylinder(d = 2.2, h = 20); } }
module d_j4() box([-20.95, 33.55, zc - 4.85], [-13.35, 39.45, zc]);                                                     // battery plug socket (its mesh is open: drawn as a box)
module d_ant() box([ant[0][0], ant[0][1], zc - 0.8], [ant[1][0], ant[1][1], zc]);
module d_pads() for (p = [[-31.15, 37.7, 3, 3.5], [-35.65, 37.7, 3, 3.5], for (i = [0:3]) [-45.95, 20.89 + 2.54*i, 2, 1.5], for (i = [0:2]) [-13.76 - 2.54*i, 8.7, 1.5, 2],
        for (i = [0:2]) [-41.81 - 2.54*i, -5.85, 1.5, 2], for (i = [0:3]) [-10.8, 20.69 + 2.54*i, 2, 1.5]]) translate([p[0] - p[2]/2, p[1] - p[3]/2, zc - 0.15]) cube([p[2], p[3], 0.2]);
module d_batt() translate(bat_p) cube(bat);
module d_oled() { box([gl[0], gl[1], z_gl - 1.4], [gl[0] + 30, gl[1] + 11.5, z_gl]);  box([ob[0], ob[1], z_pcb], [ob[0] + 38, ob[1] + 12, z_pcb + 1.0]);
                  box([ob[0] + 8, ob[1] + 1, z_pcb - 1.2], [ob[0] + 28, ob[1] + 11, z_pcb]); }
module d_pic() slab(z_gl, z_gl + 0.02) translate([-pic[0]/2, yc - pic[1]/2]) square(pic);
module d_touch() for (s = [-1, 1]) translate([s*key_c - key[0]/2, yc - key[1]/2, z_key - key[2]]) cube(key);
module d_cell() box([cell_x[0], cell_y[0], cell_z[0]], [cell_x[1], cell_y[1], cell_z[1]]);
module d_plate() slab(z_pu, ZT) plate2d();
module d_hill() box([hill_x[0], hill_y[0], 10.8], [hill_x[1], hill_y[1], z_pu]);
module d_feet() { rs = 25/6; for (f = feet) translate([f[0], f[1], zb0 + foot_rec]) intersection() { translate([0, 0, -foot_h + rs]) sphere(r = rs); translate([-5, -5, -foot_h]) cube([10, 10, foot_h]); } }
module csk(l) { cylinder(d = 3.8, h = 0.3); translate([0, 0, 0.3]) cylinder(d1 = 3.8, d2 = 2, h = 0.9); cylinder(d = 2, h = l); }                                            // countersunk M2, length incl. head
module d_screws() { for (s = sc6) translate([s[0], s[1], zb0 + 0.05]) csk(6); for (s = sc4) translate([s[0], s[1], zb0 + 0.05]) csk(4); }
module d_bscrews() for (h = holes) translate([h[0], h[1], zc - 2]) { cylinder(d = 3.8, h = 2); cylinder(d = 2, h = 5); }  // M2 x 3 DIN 912
module d_lscrews() for (s = lid_s) translate([s[0], s[1], lid_z[0] - 0.15]) csk(4);
module d_cscrews() seat() for (s = [-1, 1]) translate([hole_x27, cy27 + s*hole_dy, cap_ceil - 3]) { cylinder(d = 5.5, h = 3); cylinder(d = 3, h = 9); }
module d_glue() difference() { box([ty[0], y_fi, z_pcb - 0.8], [ty[1], ty[3], 12.4]); shell(); d_oled(); lid(); slab(z_gl - 0.02, 30) win2d(1); slab(z_gl - 0.3, 30) win2d(2.5); }

// ---------------------------------------------------------------------
module cutter() { if (sec == "x") box([at - 0.3, -100, -20], [at + 0.3, 200, 60]); else if (sec == "y") box([-100, at - 0.3, -20], [100, at + 0.3, 60]); else box([-100, -100, -20], [100, 200, at]); }
module K(c, a = 1, on = true) if (on) color(c, a) if (part == "section") intersection() { children(); cutter(); } else children();
cS = "#4a5058";  cI = "#aab2bb";   // shell: outside views, inside views
 cB = "#a9b2bc"; cM = "#d9a441"; 
module inside(board = true, batt = true) { K("#e08a2c") intersection() { shell(); block_vol(); }
    if (board) { K("#1f6f3a") d_board(); K("#e04040") d_ant(); K("#f2f2ea") d_j4(); K("#ffd34d") d_pads(); K(cM) d_bscrews(); K("#ff7a1a") shutter(-1); if (part == "section") K("#c0392b") cradle(); }
    if (batt) K("#c9b458") d_batt();
    K("#7a5cc4") lid(); K(cM) d_lscrews(); K("#111111") d_oled(); K("#2f7fd0") d_touch(); K("#8f969e") d_cell(); K(cM) d_cscrews(); }
if (part == "assembly") { K(cS) difference() { shell(); block_vol(); } K(cB) bottom(); inside(); K("#2e5a7a") bezel(); K("#f0f0f0") inlay(); K("#66e0ff") d_pic(); K("#26292d") d_feet(); K(cM) d_screws(); K("#c8ccd2") { d_plate(); d_hill(); } }
else if (part == "section") { K(cS) difference() { shell(); block_vol(); } K(cB) bottom(); inside(); K("#f3e3b0") d_glue(); K("#2e5a7a") bezel(); K("#26292d") d_feet(); K(cM) d_screws(); K("#c8ccd2") { d_plate(); d_hill(); } }
else if (part == "open") { K(cI) difference() { shell(); block_vol(); } inside(); }
else if (part == "open_empty") { K(cI) difference() { shell(); block_vol(); } K("#e08a2c") intersection() { shell(); block_vol(); } }
else if (part == "tray0") K(cI) shell();
else if (part == "tray") { K(cI) shell(); K("#111111") d_oled(); }
else if (part == "tray_glue") { K(cI) shell(); K("#111111") d_oled(); K("#f3e3b0") d_glue(); }
else if (part == "tray_lid") { K(cI) shell(); K("#111111") d_oled(); K("#f3e3b0") d_glue(); K("#7a5cc4") lid(); K(cM) d_lscrews(); }
else if (part == "shell") shell();
else if (part == "shell_pla") difference() { shell(); block_vol(); }
else if (part == "block") intersection() { shell(); block_vol(); }
else if (part == "bottom") bottom();
else if (part == "lid") lid();
else if (part == "shutter") shutter(-1);
else if (part == "cradle") cradle();
else if (part == "usb_view") { K(cB) bottom(); K("#c0392b") cradle(); K("#1f6f3a") d_board(); K(cM) d_bscrews(); }
else if (part == "usb_view0") { K(cB) bottom(); K("#c0392b") cradle(); }
else if (part == "printing") { translate([0, 0, ZT]) rotate([180, 0, 0]) K(cI) shell(); translate([120, 0, zb1]) rotate([180, 0, 0]) K(cB) bottom(); translate([0, -120, 0]) { translate([-20, 0, -lid_z[0]]) K("#7a5cc4") lid(); translate([40, 0, 0]) rotate([0, -90, 0]) translate([xo - w_s + shs[2] + 0.08, -lev[0], -lev[1]]) K("#ff7a1a") shutter(); } }
else if (part == "bezel") bezel();
else if (part == "bezel_mc") bezel_mc();
else if (part == "inlay") inlay();
else if (part == "d_board") { d_board(); d_ant(); d_j4(); }
else if (part == "d_batt") d_batt();
else if (part == "d_oled") d_oled();
else if (part == "d_touch") d_touch();
else if (part == "d_cell") d_cell();
else if (part == "d_plate") { d_plate(); d_hill(); }
else if (part == "d_feet") d_feet();
else if (part == "d_screws") d_screws();
else if (part == "d_bscrews") d_bscrews();
else if (part == "d_lscrews") d_lscrews();
else if (part == "d_cscrews") d_cscrews();
