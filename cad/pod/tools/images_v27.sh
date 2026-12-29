#!/bin/sh
# Render the v27 images (cad/pod/img/v27_*.png) from fresh exports.
# Usage (from cad/): sh tools/images_v27.sh <work dir>
#   v27_lip.png            flat-printed TPU lip ring: as printed, laid into the groove, TPU block at the switch lever
#   v27_lip_sections.png   sections through the seam (plate side, gates, front wall, USB-C, switch lever)
#   v27_petg_block.png     PETG load-cell block in the PLA base: cut-away view and sections through the screws
#   v27_details.png        underside (feet, screw heads, roll stops), roll stop section, switch cap, plate edge without skirt
#   v27_print_parts.png    printed parts of A and B in print orientation
#   v27_battery_plate.png  option B: cell pocket, cover, gasket, tunnel
#   v27_supports.png       built-in supports (PLA bodies + PETG interface): underside, foot recess, head recess, B pocket
set -e
W="$1"; [ -n "$W" ] || { echo "usage: $0 <work dir>"; exit 1; }
CAD="$(cd "$(dirname "$0")/.." && pwd)"; cd "$CAD"
PY="$CAD/../../.venv/bin/python"
I="$W/img"; mkdir -p "$I"
EA="$W/a"; EB="$W/b"
COMMON="base_pla base_petg base_sign lid_inplace inlays_inplace led_pipe_inplace usb_cover_inplace frames_inplace clamp_inplace d_pcb d_oled d_touch
  plate_dummy d_cell seal_lip seal_lip_inplace gate_grommet_inplace d_fasteners d_cellheads switch_cap_29 d_batt
  lid inlays led_pipe gate_grommet usb_cover oled_clamp touch_frame switch_cap sup_pla sup_petg"
tools/export_parts.sh grindzero_v27_battery_pod.scad "$EA" $COMMON pouch_tray
tools/export_parts.sh grindzero_v27_battery_plate.scad "$EB" $COMMON bp_cover bp_gasket_inplace bp_tunnel

cat > "$W/sec.scad" <<'EOF'
d = "";  ax = "y";  at = 30;  w = 0.6;
module cl() { if (ax == "y") translate([-200, at - w/2, -5]) cube([400, w, 40]); else translate([at - w/2, -200, -5]) cube([w, 400, 40]); }
module P(f, c) { color(c) intersection() { import(str(d, "/", f, ".3mf")); cl(); } }
P("base_pla", "#3a3e44"); P("base_petg", "#e08a2c"); P("lid_inplace", "#9aa0a8"); P("seal_lip_inplace", "#e03030"); P("gate_grommet_inplace", "#2f7fd0");
P("plate_dummy", "#d8dadd"); P("usb_cover_inplace", "#2f7fd0"); P("d_pcb", "#1f6f3a"); P("d_fasteners", "#c8a040");
P("switch_cap_29", "#2f7fd0"); P("d_cell", "#b8bcc2"); P("d_cellheads", "#c8a040");
EOF
cat > "$W/ov.scad" <<'EOF'
d = "";
module P(f, c) { color(c) import(str(d, "/", f, ".3mf")); }
P("base_pla", "#3a3e44"); P("base_petg", "#e08a2c"); P("seal_lip_inplace", "#e03030"); P("gate_grommet_inplace", "#2f7fd0"); P("usb_cover_inplace", "#2f7fd0");
EOF
cat > "$W/flat.scad" <<'EOF'
d = "";
color("#e03030") import(str(d, "/seal_lip.3mf"));
EOF
cat > "$W/petg.scad" <<'EOF'
d = "";  cy = 46.4;
module P(f, c) { color(c) import(str(d, "/", f, ".3mf")); }
color("#3a3e44") difference() { import(str(d, "/base_pla.3mf")); translate([-60, -5, -1]) cube([170, cy + 5, 30]); }
color("#e08a2c") difference() { import(str(d, "/base_petg.3mf")); translate([-60, -5, -1]) cube([170, cy + 5, 30]); }
color("#c8a040") difference() { import(str(d, "/d_cellheads.3mf")); translate([-60, -5, -1]) cube([170, cy + 5, 30]); }   // load-cell screw heads
color("#b8bcc2") difference() { import(str(d, "/d_cell.3mf")); translate([-60, -5, -1]) cube([170, cy + 5, 30]); }
EOF
cat > "$W/under.scad" <<'EOF'
d = "";  b = false;
module P(f, c) { color(c) import(str(d, "/", f, ".3mf")); }
P("base_pla", "#5a6068"); P("base_petg", "#e08a2c"); P("base_sign", "#39ff7a"); P("d_fasteners", "#c8a040"); P("d_cellheads", "#c8a040"); if (b) P("bp_cover", "#9aa3ad");
EOF
cat > "$W/sup.scad" <<'EOF'
d = "";  ax = "y";  at = 30;  w = 0.6;
module cl() { if (ax == "y") translate([-200, at - w/2, -5]) cube([400, w, 40]); else translate([at - w/2, -200, -5]) cube([w, 400, 40]); }
module P(f, c) { color(c) intersection() { import(str(d, "/", f, ".3mf")); cl(); } }
P("base_pla", "#3a3e44"); P("base_petg", "#e08a2c"); P("sup_pla", "#6fcf6f"); P("sup_petg", "#ffd23f");
EOF
cat > "$W/supu.scad" <<'EOF'
d = "";  dz = -8;
module P(f, c, z = 0) { color(c) translate([0, 0, z]) import(str(d, "/", f, ".3mf")); }
P("base_pla", "#5a6068"); P("base_petg", "#e08a2c"); P("base_sign", "#39ff7a"); P("sup_pla", "#6fcf6f", dz); P("sup_petg", "#ffd23f", dz);
EOF
cat > "$W/cap.scad" <<'EOF'
d = "";
module P(f, c) { color(c) import(str(d, "/", f, ".3mf")); }
P("base_pla", "#3a3e44"); P("lid_inplace", "#9aa0a8"); P("switch_cap_29", "#2f7fd0"); P("usb_cover_inplace", "#2f7fd0"); P("seal_lip_inplace", "#e03030");
EOF
os="--render --backend Manifold --colorscheme=Tomorrow"
r() { openscad $os --projection=o --imgsize=900,600 -D "d=\"$1\"" -D "ax=\"$2\"" -D "at=$3" --camera=$4 -o "$I/$5.png" "$W/sec.scad" 2>&1 | grep -i " error" || true; }
o() { openscad $os --imgsize=$5 -D "d=\"$1\"" --camera=$2 -o "$I/$3.png" "$W/$4.scad" $6 2>&1 | grep -i " error" || true; }
rs() { openscad $os --projection=o --imgsize=900,600 -D "d=\"$1\"" -D "ax=\"$2\"" -D "at=$3" --camera=$4 -o "$I/$5.png" "$W/sup.scad" 2>&1 | grep -i " error" || true; }
v() { openscad $os --imgsize=$4 -D "dir=\"$1\"" $5 --camera=$2 -o "$I/$3.png" tools/render_v27.scad 2>&1 | grep -i " error" || true; }
r "$EA" y 30 "53,10,5,53,30,5" sA_y30 &
r "$EA" y 44 "53,24,6,53,44,6" sA_y44 &
r "$EB" y 39.3 "50,19.3,6,50,39.3,6" sB_y39 &
r "$EA" x 52.5 "72.5,8,3.5,52.5,8,3.5" sA_x52_front &
r "$EA" x 96.2 "116.2,19.5,4,96.2,19.5,4" sA_x96_usb &
r "$EA" x 75 "95,3,4,75,3,4" sA_x75_front &
r "$EA" x 75 "95,97.5,4,75,97.5,4" sA_x75_back &
wait
r "$EA" x -30 "15,8,6,-30,8,6" sA_roll &
r "$EA" y 29 "93,-6,6,93,29,6" sA_cap &
r "$EA" x 96.6 "116.6,30,4,96.6,30,4" sA_x96_lever &
r "$EA" y 46.4 "20,16.4,4,20,46.4,4" sA_petg_y &
r "$EA" x 19.7 "49.7,49.5,4,19.7,49.5,4" sA_petg_x &
r "$EB" y 46.4 "20,16.4,4,20,46.4,4" sB_petg_y &
wait
r "$EB" x 19.7 "49.7,50,4,19.7,50,4" sB_petg_x &
o "$EA" "70,50,0,45,0,15,230" ov_A_pod ov 1400,1000 &
o "$EA" "75,50,0,35,0,25,200" flat_lip flat 1400,1000 &
o "$EA" "95,30,3,55,0,-60,32" ov_A_lever ov 1000,800 &
o "$EA" "52,44,5,55,0,-55,45" ov_A_gate ov 1000,800 &
o "$EA" "20,49,3,60,0,-20,70" petg_A petg 1200,900 &
wait
o "$EB" "20,49,3,60,0,-20,70" petg_B petg 1200,900 &
o "$EA" "0,50,0,180,0,0,330" under_A under 1400,1000 "--viewall --autocenter" &
o "$EB" "0,50,0,180,0,0,330" under_B under 1400,1000 "-D b=true --viewall --autocenter" &
o "$EA" "97,25,6,70,0,60,45" cap_A cap 1000,800 &
v "$EB" "20,75,0,55,0,25,190" B_reveal 1200,900 '-D view="reveal"' &
v "$EB" "20,75,-12,125,0,25,210" B_under 1200,900 '-D view="under"' &
wait
v "$EB" "20,0,4,90,0,0,140" B_sec_y57 1400,500 '-D view="sec_y" -D cut=57.0 -D slab=1 --projection=o' &
v "$EB" "16,77,4,90,0,90,140" B_sec_x16 1400,500 '-D view="sec_x" -D cut=16.5 -D slab=1 --projection=o' &
v "$EA" "-50,0,8,90,0,0,60" edge_sec_y50 1000,600 '-D view="sec_y" -D cut=50 -D slab=1 --projection=o' &
v "$EA" "20,50,0,55,0,30,330" closed_A 1400,1000 '-D view="closed"' &
wait
o "$EA" "20,50,0,150,0,20,360" supu_A supu 1400,1000 "-D dz=-14" &
o "$EB" "20,50,0,150,0,20,360" supu_B supu 1400,1000 "-D dz=-14" &
rs "$EA" y 6.8 "62.5,-8,1.5,62.5,6.8,1.5" sup_foot &
rs "$EA" y 46.4 "20,26.4,2,20,46.4,2" sup_head &
rs "$EB" x 30 "140,80,5,30,80,5" sup_pocket &
wait

# print layouts: base (PLA) + load-cell block (PETG) + signature, lid + inlays + light pipe, small parts in a row below
$PY - "$EA" "$EB" "$W" <<'PYEOF'
import sys, trimesh
EA, EB, W = sys.argv[1:4]
def bb(f):
    return trimesh.load(f, force="mesh", process=False).bounds
lay = {"A": (EA, ["seal_lip", "gate_grommet", "usb_cover", "switch_cap", "oled_clamp", "touch_frame", "touch_frame", "pouch_tray"]),
       "B": (EB, ["seal_lip", "gate_grommet", "usb_cover", "switch_cap", "oled_clamp", "touch_frame", "touch_frame", "bp_cover"])}
col = {"seal_lip": "#e03030", "gate_grommet": "#2f7fd0", "usb_cover": "#2f7fd0", "switch_cap": "#2f7fd0", "bp_cover": "#9aa3ad"}
for k, (D, small) in lay.items():
    f = lambda n: f"{D}/{n}.3mf"
    out = []
    b0 = bb(f("base_pla"))
    out.append(f'translate([{-b0[0][0]},{-b0[0][1]},0]) {{ color("#3a3e44") import("{f("base_pla")}"); color("#e08a2c") import("{f("base_petg")}"); color("#39ff7a") import("{f("base_sign")}"); color("#6fcf6f") import("{f("sup_pla")}"); color("#ffd23f") import("{f("sup_petg")}"); }}')
    bl = bb(f("lid"))
    x = b0[1][0] - b0[0][0] + 8
    out.append(f'translate([{x - bl[0][0]},{-bl[0][1]},0]) {{ color("#5a5f66") import("{f("lid")}"); color("#39ff7a") import("{f("inlays")}"); color("#ff5a3c") import("{f("led_pipe")}"); }}')
    x, y = 0, -12
    for n in small:
        b = bb(f(n))
        w, h = b[1][0] - b[0][0], b[1][1] - b[0][1]
        if n == "seal_lip":       # the ring is as long as the pod: its own row
            out.append(f'translate([{x - b[0][0]},{y - h - b[0][1]},{-b[0][2]}]) color("{col[n]}") import("{f(n)}");')
            y -= h + 6
            continue
        out.append(f'translate([{x - b[0][0]},{y - h - b[0][1]},{-b[0][2]}]) color("{col.get(n, "#8a8f94")}") import("{f(n)}");')
        x += w + 6
    open(f"{W}/layout_{k}.scad", "w").write("\n".join(out))
PYEOF
for k in A B; do openscad $os --imgsize=1600,1100 --viewall --autocenter --camera=0,0,0,35,0,0,0 -o "$I/layout_$k.png" "$W/layout_$k.scad" 2>&1 | grep -i " error" & done; wait

$PY - "$I" "$CAD/img" <<'PYEOF'
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
I, O = sys.argv[1:3]
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26); fb = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
def crop(im, pad=20):
    bg = Image.new(im.mode, im.size, im.getpixel((0, 0)))
    b = ImageChops.difference(im, bg).getbbox()
    return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(im.width, b[2] + pad), min(im.height, b[3] + pad))) if b else im
def sheet(items, cols, W, H, title, out):
    rows = (len(items) + cols - 1) // cols
    o = Image.new("RGB", (cols * W, rows * (H + 44) + 56), "white"); d = ImageDraw.Draw(o)
    d.text((14, 10), title, fill="black", font=fb)
    for k, (im, t) in enumerate(items):
        x, y = (k % cols) * W, 56 + (k // cols) * (H + 44)
        im = im.copy(); im.thumbnail((W - 10, H))
        o.paste(im, (x + (W - im.width) // 2, y + 40)); d.text((x + 12, y + 6), t, fill="black", font=f)
    o.save(f"{O}/{out}"); print(out, o.size)
L = lambda n: Image.open(f"{I}/{n}.png").convert("RGB")
sheet([(crop(L("flat_lip")), "As printed: flat ring, one height on the bed, fin leans 25° inward"),
       (L("ov_A_pod"), "Laid into the groove (lid hidden): the ring follows the 45° rise and the USB-C dip"),
       (crop(L("ov_A_lever")), "Switch lever: TPU block on the ring fills the opening under the lever"),
       (L("ov_A_gate"), "A: cable gate, the grommet presses the fin like the lid")],
      2, 1000, 720, "GRIND ZERO v27 – TPU lip ring (printed flat, laid in)", "v27_lip.png")
sheet([(L("sA_y30"), "Plate side, y 30: lid presses the fin, inner sill 0.4 higher (rise 4.6)"),
       (L("sA_x75_front"), "Front wall x 75: lid stepped back over the raised inner sill"),
       (L("sA_x75_back"), "A, back wall x 75: no raised sill between the rear domes (cell end)"),
       (L("sA_x52_front"), "Plate side along x 52.5, front: lip on the 45° ramp"),
       (L("sA_y44"), "A: cable gate y 44, grommet presses the fin, 45° step over the sill"),
       (L("sB_y39"), "B: gate y 39.3, battery tunnel ends at the grommet"),
       (L("sA_x96_usb"), "USB-C opening (x 96.2): the cover presses the fin in the dip"),
       (L("sA_x96_lever"), "Switch opening (x 96.6): TPU block 0.4 under the lever")],
      2, 900, 600, "GRIND ZERO v27 – seam sections (grey lid, dark base, red TPU lip drawn unbent: its fin top overlaps the lid)", "v27_lip_sections.png")
sheet([(crop(L("petg_A")), "A: cut at the first screw, PETG block (orange) carries head and cell"),
       (crop(L("petg_B")), "B: same block, +y side runs on to the battery cover recess"),
       (L("sA_petg_y"), "A: section y 46.4 through a screw: PETG from the head to the cell"),
       (L("sA_petg_x"), "A: section x 19.7 (screw axes): PLA walls stand on the block edge, PLA floor below"),
       (L("sB_petg_y"), "B: section y 46.4"),
       (L("sB_petg_x"), "B: section x 19.7 (screw axes)")],
      2, 1000, 640, "GRIND ZERO v27 – PETG load-cell block in the PLA base (one job, two nozzles)", "v27_petg_block.png")
sheet([(crop(L("under_A")), "Underside A: 14 feet, pod screw heads, roll stops, PETG block (orange)"),
       (crop(L("under_B")), "Underside B: 13 feet, battery cover with 7 screws"),
       (L("sA_roll"), "Roll stop x -30: M3 x 10 set screw, tip 0.5 under the plate"),
       (L("edge_sec_y50"), "No drip skirt: plate edge 2.0 above the rim"),
       (crop(L("cap_A")), "TPU cap on the switch lever"),
       (L("sA_cap"), "Switch lever y 29: cap in place, TPU block of the lip under the lever")],
      2, 900, 640, "GRIND ZERO v27 – feet, screws, roll stops, plate edge, switch cap", "v27_details.png")
sheet([(crop(L("layout_A")), "Option A: base (PLA + PETG block + built-in supports), lid, TPU lip ring, grommet, USB cover, switch cap, clamp, touch frames, pouch tray"),
       (crop(L("layout_B")), "Option B: as A, grommet with 2 holes, battery cover instead of the pouch tray")],
      1, 1700, 900, "GRIND ZERO v27 – printed parts in print orientation", "v27_print_parts.png")
sheet([(crop(L("B_reveal")), "Cell (orange) under the plate, wire tunnel (red) to the grommet"),
       (crop(L("B_under")), "From below: pocket, gasket (blue), cover"),
       (L("B_sec_y57"), "Section y 57"), (L("B_sec_x16"), "Section x 16.5: 0.4 air above the cell, 1.4 skin")],
      2, 1000, 720, "GRIND ZERO v27 – option B: 803450 cell under the plate", "v27_battery_plate.png")
sheet([(crop(L("supu_A")), "A from below, supports drawn 14 mm lower: PLA green, PETG yellow"),
       (crop(L("supu_B")), "B: plus battery cover recess and pocket"),
       (L("sup_foot"), "Foot recess (pod, y 6.8): 1 layer PLA + 2 layers PETG under the 1.0 mm skin"),
       (L("sup_head"), "Head recess y 46.4: PLA support up to the PETG ceiling, 0.3 / 0.2 from the walls"),
       (L("sup_pocket"), "B, section x 30: PETG ring under the cover land (z 2.0) and PETG under the pocket ceiling (z 9.8)")],
      2, 1000, 640, "GRIND ZERO v27 – built-in supports (slicer supports off; each part gets its own filament)", "v27_supports.png")
PYEOF
