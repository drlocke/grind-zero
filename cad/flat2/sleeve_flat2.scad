// GRIND ZERO - protective sleeve for flat2 (from ../sleeve/sleeve.scad, which fits the first design). By DrLocke.
// Coordinates as flat2.scad: x 0 = plate centre, y 0 = plate front edge, z 0.05 = underside of the rim.
// Other than the first sleeve: lane for USB-C stopper and switch on the LEFT, rails between the lanes of the ten feet (three
// lanes: left, middle, right), catch split in two because feet run through the middle.
// The scale slides in REAR END FIRST (towards +y). Every section across y is nearly the same, so the sleeve prints
// standing on its closed end, without supports.
//   floor     four rails carry the rim of the scale; the rubber feet hang free in the lanes beside them
//   side fins reach into the gap between base rim and weighing plate: the scale is held down by its base, never by the
//             plate (500 g load cell), also upside down
//   ceiling   stands clear of plate and display
//   catch     a tongue in the floor clicks up in front of the scale
include <../grindzero_pixels.scad>
part = "sleeve";                       // [sleeve, print, test, test_print]
$fn = 64;

// --- scale, measured on the exported model ---
sc_x = 50.43;  sc_y0 = -19.59;  sc_y1 = 100.25;  plate_top = 14.05;
rim_top = 10.25;  plate_bot = 12.35;  foot_z = -2.15;
pc_x = 53.1;  pc_y = 18.2;  pc_z = [2.0, 8.5];         // left wall: lever tip, rear end of the switch slider, height of the USB stopper

// --- fit ---
gap_side = 0.4;                        // each side
gap_top = 1.5;                         // plate to ceiling
gap_foot = 0.7;                        // under the feet
gap_end = 0.15;                         // play between back pads and catch
fin_z = [10.6, 11.7];  fin_x = 49.3;   // 0.35 above the roof, 0.65 below the plate

// --- walls ---
t_floor = 2.4;  t_top = 3.0;  t_side = 2.4;  t_back = 2.4;  t_lane = 1.8;
pad = 1.0;                             // back pads: only the base touches the back wall
xi = sc_x + gap_side;                  // inner half width
x0 = -pc_x - 0.6 - t_lane;  x1 = xi + t_side;
z_in0 = foot_z - gap_foot;  z_in1 = plate_top + gap_top;
z0 = z_in0 - t_floor;  z1 = z_in1 + t_top;
y_in = sc_y1 + pad;  y_out = y_in + t_back;
y_m = sc_y0 - 5.0;                     // mouth
r_o = 5.0;

rail_x = [-28.0, -17.0, 17.0, 28.0];  rail_w = 3.0;   // feet run at |x| < 4 and 32.4 < |x| < 47

// --- catch ---
tg_w = 25.0;  tg_l = 38.0;  tg_s = 1.0;  bump_h = 1.2;  bump_x = [5.2, 11.5];   // two bumps, the middle feet pass between them

module along_y(y0, y1) { translate([0, y1, 0]) rotate([90, 0, 0]) linear_extrude(y1 - y0) children(); }   // 2D (x, z)
module outer2d(o = 0) offset(r_o - o) offset(-r_o) translate([x0, z0]) square([x1 - x0, z1 - z0]);

module body() {
    ch = 1.6;   // 45° chamfer round the closed end (first layers), 0.6 round the mouth
    hull() { along_y(y_m, y_m + 0.01) outer2d(0.6);  along_y(y_m + 0.6, y_out - ch) outer2d();  along_y(y_out - 0.01, y_out) outer2d(ch); }
}

module cavity2d() {
    difference() {
        offset(1.0) offset(-1.0) translate([-xi, z_in0]) square([2*xi, z_in1 - z_in0]);
        for (x = rail_x) translate([x, z_in0]) {   // rails, round tops
            translate([-rail_w/2, -1]) square([rail_w, 1 - z_in0 - 0.7]);
            translate([0, -z_in0 - 0.7]) scale([1, 0.7/1.5]) circle(rail_w/2);
        }
    }
}

module fin2d() for (s = [-1, 1]) scale([s, 1])   // 1.1 at the tip, thicker towards the wall outside the plate edge
    polygon([[fin_x, fin_z[0] + 0.2], [fin_x + 0.2, fin_z[0]], [xi + 0.5, fin_z[0]], [xi + 0.5, fin_z[1] + 0.5],
             [xi, fin_z[1] + 0.5], [xi - 0.5, fin_z[1]], [fin_x + 0.2, fin_z[1]], [fin_x, fin_z[1] - 0.2]]);

module fins() difference() {
    along_y(1.0, y_in + 0.5) fin2d();
    // pointed front ends: they find the gap, and 45° in the print direction is not needed (ends grow thinner upwards)
    for (s = [-1, 1]) translate([s*fin_x, 1.0, fin_z[0] - 1]) linear_extrude(4) rotate(45) square(3.6, center = true);
}

module port_lane() {   // room for the USB-C stopper and the lever on the left wall, open to the mouth
    mirror([1, 0, 0]) along_y(y_m - 1, pc_y + 1.0) translate([xi - 1, pc_z[0] - 0.7]) offset(0.6) offset(-0.6)
        square([pc_x + 0.6 - xi + 1, fin_z[0] - pc_z[0] + 0.7]);
}

module finger_cut() {   // both sides of the mouth: thumb and finger hold the solid front of the base
    h = z_in1 - z_in0 - 1.0;  zc = (z_in1 + z_in0)/2;  y_e = 1.0;  r = 6;
    for (s = [-1, 1]) hull() {
        translate([s*(xi + 5) - 6, y_m - 2, zc - h/2]) cube([12, 1, h]);
        for (z = [zc - h/2 + r, zc + h/2 - r]) translate([s*(xi + 5) - 6, y_e - r, z]) rotate([0, 90, 0]) cylinder(r = r, h = 12);
    }
}

module mouth_flare() hull() {   // 45° lead-in inside the mouth
    along_y(y_m - 0.8, y_m - 0.79) offset(1.5) translate([-xi, z_in0]) square([2*xi, z_in1 - z_in0]);
    along_y(y_m + 0.7, y_m + 0.71) translate([-xi, z_in0]) square([2*xi, z_in1 - z_in0]);
}

module rail_ramps() translate([-xi, y_m, 0]) rotate([90, 0, 90]) linear_extrude(2*xi)   // rails rise from the mouth
    polygon([[-1, z_in0 + 0.3], [0.8, z_in0 + 0.3], [0.8 + 4.5, 0.05], [0.8 + 4.5, 0.1], [-1, 0.1]]);

module tongue_slots() for (s = [-1, 1]) hull() {
    translate([s*(tg_w + tg_s)/2, y_m - 1, z0 - 1]) cylinder(d = tg_s, h = t_floor + 2);
    translate([s*(tg_w + tg_s)/2, y_m + tg_l, z0 - 1]) cylinder(d = tg_s, h = t_floor + 2);
}
module slot_ends() for (s = [-1, 1]) translate([s*(tg_w + tg_s)/2, y_m + tg_l, z0 - 1]) cylinder(d = 2.4, h = t_floor + 2);   // against cracks

module bump() {   // 45° towards the scale, flat ramp towards the mouth
    yb = sc_y0 - gap_end;  h = bump_h;  zf = z_in0 - 0.3;
    for (x = [-bump_x[1], bump_x[0]]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(bump_x[1] - bump_x[0])
        polygon([[yb - zf, zf], [yb + 0.35, -0.35], [yb, 0], [yb - h/tan(45), h - 0.1], [yb - h/tan(45) - 0.5, h], [yb - h/tan(45) - 0.9, h - 0.1],
                 [y_m + 0.6, z_in0 + 1.2], [y_m + 0.6, zf]]);
}

module back_pads() for (x = [-32, 26]) translate([x - 7, sc_y1, 1.2]) cube([14, pad + 0.5, 7.3]);

module artwork() {   // engraved in the ceiling, 0.4 deep; readable with the mouth towards you
    k = 1.6;  g = px_grind_size();  z = px_zero_size();  b = px_bean_size();  w = g[0] + 5 + z[0];
    translate([(x0 + x1)/2, 28, z1 - 0.4]) linear_extrude(2) {
        scale(k) translate([-w/2, 0]) { px_grind();  translate([g[0] + 5, 0]) px_zero(); }
        translate([-b[0]*1.7/2, 24]) scale(1.7) px_bean();
    }
}

module sleeve() difference() {
    union() {
        difference() {
            body();
            along_y(y_m - 1, y_in) cavity2d();
            port_lane();  mouth_flare();  rail_ramps();
        }
        fins();
        intersection() { back_pads(); translate([-xi - 0.5, 0, z_in0]) cube([2*xi + 1, 200, 40]); }
        bump();
    }
    finger_cut();  tongue_slots();  slot_ends();  artwork();
}

module test() intersection() { sleeve(); translate([-100, -100, -50]) cube([200, 100 + y_t, 100]); }   // mouth end only: fit, catch, lane for USB-C and switch
y_t = 22;   // 8 mm behind the root of the tongue
module stand(yb) translate([0, 0, yb]) rotate([-90, 0, 0]) children();   // closed end down

if (part == "sleeve") sleeve();
if (part == "print") stand(y_out) sleeve();
if (part == "test") test();
if (part == "test_print") stand(y_t) test();
