// GRIND ZERO flat2 - flat TPU slider for the on/off switch. By DrLocke.
// A small plate with a tight hole, pushed over the lever until it meets the wall. It moves with the lever and covers the slot in
// both positions; the lever itself stays free. Replaces the higher cap of ../port_cover. Prints wall side down, no supports.
lev_w = 1.8;            // hole for the 2.0 lever, tight because the grip is only 0.8 long. Test set 1.7 / 1.8 / 1.9
size = [7.0, 4.2];      // along the slot (4.4 long + 2.0 travel + 0.3 overlap at each end), across it (slot 2.6)
t = 0.8;  ch = 0.3;     // thickness, bevel of the outer edge
$fn = 48;
module rr(o) offset(1.0 + o) square([size[0] - 2, size[1] - 2], center = true);
difference() {
    union() { linear_extrude(t - ch) rr(0);  hull() { translate([0, 0, t - ch - 0.01]) linear_extrude(0.01) rr(0);  translate([0, 0, t - 0.01]) linear_extrude(0.01) rr(-ch); } }
    translate([0, 0, -1]) linear_extrude(t + 2) square(lev_w, center = true);
    hull() { translate([0, 0, -0.01]) linear_extrude(0.01) square(lev_w + 0.3, center = true);  translate([0, 0, 0.15]) linear_extrude(0.01) square(lev_w, center = true); }   // lead-in
}
