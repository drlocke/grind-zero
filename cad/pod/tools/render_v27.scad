// Views of v27 (no skirt, PETG load-cell block, battery options) from 3MF exports (cad/pod/tools/export_parts.sh).
// openscad --render --backend Manifold -D 'dir="<exports>"' -D 'view="..."' [-D cut=..] --camera ... -o x.png render_v27.scad
dir = "";
view = "closed";    // closed | top | reveal | under | sec_x | sec_y
cut = 0;  slab = 5;
plate = true;       // show the alu plate
c_base = "#3a3e44";  c_petg = "#e08a2c";  c_lid = "#6a7079";
module clipper() {
    if (view == "sec_x") translate([cut - slab, -5, -40]) cube([slab, 110, 80]);
    else if (view == "sec_y") translate([-60, cut, -40]) cube([170, slab, 80]);
    else translate([-60, -5, -40]) cube([170, 110, 80]);
}
function f(n) = str(dir, "/", n, ".3mf");
module S(n, c, dz = 0) { color(c) translate([0, 0, dz]) intersection() { import(f(n)); clipper(); } }
module base_reveal() { color(c_base) difference() { import(f("base_pla"));
    translate([-12, 54, 9.1]) cube([62, 50, 10]);          // hump top off: cell visible
    translate([45.2, 40, 3.1]) cube([6.3, 24, 10]); } color(c_petg) import(f("base_petg")); }    // bridge top off over the wire tunnel
module board() { S("d_pcb", "#1f6f3a"); color("#c9b37a") intersection() { translate([0, 0, 0.1]) import("../../tools/board_c_parts.stl"); clipper(); translate([50, -5, 1.7]) cube([60, 110, 30]); } }
module pod() { board(); S("d_touch", "#d02020"); S("d_oled", "#111111"); S("frames_inplace", "#8a8f94"); S("clamp_inplace", "#8a8f94"); }
module plt(dz = 0) { if (plate) { S("plate_dummy", "#cfd2d6", dz); } }

if (view == "closed") { S("base_pla", c_base); S("base_petg", c_petg); S("lid_inplace", c_lid); S("inlays_inplace", "#39ff7a"); S("d_cell", "silver"); plt(); }
else if (view == "top") { S("base_pla", c_base); S("base_petg", c_petg); S("d_cell", "silver"); S("lid_inplace", c_lid); plt(); }
else if (view == "reveal") { base_reveal(); S("bp_tunnel", "#e04040"); S("d_batt", "orange"); S("d_cell", "silver"); board(); }
else if (view == "under") { S("base_pla", "#5a6068"); S("base_petg", c_petg); S("d_batt", "orange", -12); S("bp_gasket_inplace", "#2b6cb0", -20); S("bp_cover", "#9aa3ad", -28); }
else { S("base_pla", c_base); S("base_petg", c_petg); S("lid_inplace", c_lid); S("d_batt", "orange"); S("bp_cover", "#9aa3ad"); S("bp_gasket_inplace", "#2b6cb0");
       S("bp_tunnel", "#e04040"); S("d_cell", "silver"); plt(); pod(); }
