// GRIND ZERO - two small TPU covers for the right wall of the flat PoC scale. By DrLocke.
// Coordinates as flat1.scad (flat). No glue, no supports.
//   usb     stopper: fills the plug pocket, held by a hollow plug in the socket (slot for the centre tongue)
//   switch  cap pushed onto the lever; its flange slides along with it and covers the slot in both positions
part = "both";                         // [both, usb, switch, usb_print, switch_print]
plug_h = 2.5;                          // USB plug height; socket 2.56. Test set 2.4 / 2.5 / 2.6
lev_w = 1.9;                           // pocket for the 2.0 lever. Test set 1.8 / 1.9 / 2.0
marks = 0;                             // dots to tell the test set apart
lev_y = 12.7;                          // lever centre: 12.7 front, 14.7 rear position
$fn = 48;

// --- scale, measured on the exported model ---
xf = 50.43;                            // outer face of the right wall
pk = [-3.3, 9.7, 3.03, 9.93];  pk_x = 49.83;      // USB pocket y0, y1, z0, z1, floor
j1 = [3.2, 6.42];  j1_x = 49.43;       // socket centre (y, z), mouth
lev_z = 6.7;  lev_x = 53.1;            // lever centre height, tip

// --- USB stopper ---
u_out = xf + 1.0;  u_y1 = 8.9;         // ends before the switch flange
lip = 2.0;  lip_t = 0.8;  plug_in = 3.0;  plug_w = 8.3;  slot_w = 7.0;  slot_h = 1.0;
// --- switch cap ---
fl = [3.5, 2.4];  fl_t = 0.8;  s_gap = 0.1;  wall = 0.8;   // half flange (y, z), thickness, gap to the wall

module on_yz(x0, x1) { translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children(); }   // 2D (y, z)
module rr(y0, y1, z0, z1, r) translate([y0 + r, z0 + r]) offset(r) square([y1 - y0 - 2*r, z1 - z0 - 2*r]);
module stadium(w, h) translate(j1) hull() for (s = [-1, 1]) translate([s*(w - h)/2, 0]) circle(d = h);

module usb() difference() {
    union() {
        on_yz(pk_x, u_out) rr(pk[0] + 0.25, u_y1, pk[2] + 0.25, pk[3] - 0.25, 1.0);                        // in the pocket
        on_yz(u_out - lip_t, u_out) rr(pk[0] - lip, 4, pk[2] + 0.25, pk[3] - 0.25, 1.0);                   // fingernail lip
        hull() { on_yz(j1_x - plug_in + 0.4, pk_x + 0.1) stadium(plug_w, plug_h);  on_yz(j1_x - plug_in, pk_x) stadium(plug_w - 0.6, plug_h - 0.6); }
    }
    on_yz(j1_x - plug_in - 1, j1_x + 0.2) translate(j1) square([slot_w, slot_h], center = true);           // centre tongue
    for (i = [0:1:marks - 1]) on_yz(u_out - 0.4, u_out + 1) translate([3 + (i - (marks - 1)/2)*2, j1[1]]) circle(0.6);
}

module switch() translate([0, lev_y, lev_z]) difference() {
    o = lev_w/2 + wall;  xb = xf + s_gap;  xt = lev_x + 0.1;
    union() {
        on_yz(xb, xb + fl_t) rr(-fl[0], fl[0], -fl[1], fl[1], 1.0);
        hull() { on_yz(xb, xt + wall - 0.4) rr(-o, o, -o, o, 0.8);  on_yz(xb, xt + wall) rr(-o + 0.4, o - 0.4, -o + 0.4, o - 0.4, 0.5); }
    }
    on_yz(xb - 1, xt) square(lev_w, center = true);
    hull() { on_yz(xb - 0.01, xb) square(lev_w + 0.6, center = true);  on_yz(xb + 0.3, xb + 0.31) square(lev_w, center = true); }
    for (i = [0:1:marks - 1]) on_yz(xb + fl_t - 0.4, xb + 5) translate([-2.65, (i - (marks - 1)/2)*1.5]) circle(0.45);
}

if (part == "usb" || part == "both") usb();
if (part == "switch" || part == "both") switch();
if (part == "usb_print") rotate([0, 90, 0]) translate([-u_out, 0, 0]) usb();              // outer face down
if (part == "switch_print") rotate([0, -90, 0]) translate([-xf - s_gap, 0, 0]) switch();  // flange down
