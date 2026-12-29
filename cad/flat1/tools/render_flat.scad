// Views of the exported flat PoC parts (tools/images_flat.sh): shell as printed with its PETG block and the designed-in
// supports, and sections. W = export dir of the flat variant, view = under | sec_x | sec_y, c = cut position,
// sup = show the supports
W = "";  view = "under";  c = 0;  sup = true;
module cut() { if (view == "sec_y") intersection() { children(); translate([-100, c - 0.3, -10]) cube([200, 0.6, 40]); }
               else if (view == "sec_x") intersection() { children(); translate([c - 0.3, -100, -10]) cube([0.6, 300, 40]); }
               else children(); }
module S(n, col) { color(col) cut() import(str(W, "/", n, ".stl")); }
S("shell_pla", "#5a6068"); S("block", "#e07b00");
if (sup) { S("sup_pla", "#c9d1d9"); S("sup_petg", "#ffd400"); }
if (view != "under") { S("plate", [0.75, 0.78, 0.82]); S("d_board", "#1f7a3a"); S("d_cell", "silver"); S("d_batt", "#c08a30"); }
