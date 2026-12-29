#!/bin/sh
# Render the PoC images (cad/flat1/img/*.png): sh tools/images.sh <work dir>   (from cad/flat1)
# <work dir> must hold the exports of tools/export.sh (angled/, flat/) for the footprint plot.
#   flat1_overview.png    v27 (pod beside the plate) next to the PoC variants angled and flat, same scale
#   flat1_inside.png      angled: inside (cut under the plate), exploded view, underside with cover and feet, right side
#   flat1_sections.png    y-z sections through display, touch key and antenna, both variants
#   flat1_slide_in.png    angled, from below: board + sled going up, slid back, slid right into place, cover on
#   flat1_cover.png       angled: underside (countersunk screws, front tabs, 7 feet), cover off, sections through tab and lip
#   flat1_panel.png       front panel: angled and flat with key ring, logo and lettering (inlays), display clamps
#   flat1_bezel.png       bezel: lifted off its recess, sections
#   flat1_edges.png       rounded shell edges
#   flat1_cable.png       load-cell cable: channel along the cell's front side, hole into the bay
#   flat1_footprint.png   outlines from above: v27 against the PoC
set -e
W="$1"; [ -n "$W" ] || { echo "usage: $0 <work dir>"; exit 1; }
HERE="$(cd "$(dirname "$0")/.." && pwd)"; cd "$HERE"
PY="$HERE/../../.venv/bin/python"
I="$W/img"; mkdir -p "$I"
os="--render --backend Manifold --colorscheme=Tomorrow"
p() { openscad $os --imgsize=$4 -D "variant=\"$1\"" -D "part=\"$2\"" $6 --camera=$3 -o "$I/$5.png" flat1.scad 2>&1 | grep -i " error" || true; }
s() { openscad $os --projection=o --imgsize=900,560 -D "variant=\"$1\"" -D 'part="section"' -D "sec_x=$2" --camera=$(($2 + 80)),4,6,$2,4,6 -o "$I/sec_$1_$3.png" flat1.scad 2>&1 | grep -i " error" || true; }
ISO="-2,42,4,58,0,-32,330"
p angled assembly "$ISO" 1200,900 ov_angled &
p flat assembly "$ISO" 1200,900 ov_flat &
openscad $os --imgsize=1200,900 -D 'part="assembly"' --camera=22,42,4,58,0,-32,400 -o "$I/ov_v27.png" ../pod/grindzero_v27_battery_pod.scad 2>&1 | grep -i " error" || true &
wait
p angled interior "0,40,0,42,0,-28,290" 1200,900 in_top &
p angled exploded "0,40,0,68,0,-30,380" 1200,900 in_expl &
p angled assembly "0,40,0,232,0,-28,300" 1200,900 in_under &
p angled assembly "40,10,6,70,0,60,170" 1200,900 in_right &
wait
for v in angled flat; do s $v -28 disp & s $v 1 key & s $v 28 ant & done
wait
UND="24,16,2,212,0,-38,230"
p angled insert "$UND" 1200,900 sl_insert &
p angled slid "$UND" 1200,900 sl_slid &
p angled open "$UND" 1200,900 sl_open &
p angled assembly "$UND" 1200,900 sl_closed &
wait
p angled assembly "4,40,0,180,0,-90,250" 1200,900 cv_under &
p angled open "4,40,0,180,0,-90,250" 1200,900 cv_open &
z() { openscad $os --projection=o --imgsize=900,700 -D "variant=\"$1\"" -D 'part="section"' -D "sec_x=$2" --camera=$(($2 + 40)),$3,2.5,$2,$3,2.5 -o "$I/$4.png" flat1.scad 2>&1 | grep -i " error" || true; }
z angled -14 -18 cv_sec_tab &
z angled 22 92 cv_sec_back &
wait
p angled assembly "0,-12,8,62,0,-8,190" 1400,800 pn_angled &
p flat assembly "0,-12,8,48,0,-8,190" 1400,800 pn_flat &
openscad $os --projection=o --imgsize=900,700 -D 'variant="angled"' -D 'part="section"' -D 'sec_x=11.4' --camera=51.4,-17,7,11.4,-17,7 -o "$I/pn_sec.png" flat1.scad 2>&1 | grep -i " error" || true &
p angled open "-2,-16,6,215,0,-40,140" 1200,900 pn_clamps &
p angled interior "-2,44,4,25,0,0,140" 1200,900 cb_top &
p angled assembly "30,-20,6,62,0,-35,110" 1300,800 ed_angled &
p flat assembly "30,-12,8,50,0,-35,110" 1300,800 ed_flat &
p angled assembly "45,60,6,78,0,60,110" 1300,800 ed_right &
openscad $os --projection=o --imgsize=900,700 -D 'variant="flat"' -D 'part="section"' -D 'sec_x=-46.5' --camera=-6.5,-11,7,-46.5,-11,7 -o "$I/ed_sec_flat.png" flat1.scad 2>&1 | grep -i " error" || true &
p angled bezel_off "0,-22,10,62,0,-12,200" 1400,800 bz_off_angled &
p flat bezel_off "0,-12,12,50,0,-12,200" 1400,800 bz_off_flat &
openscad $os --projection=o --imgsize=900,700 -D 'variant="angled"' -D 'part="section"' -D 'sec_x=24' --camera=64,-20,7,24,-20,7 -o "$I/bz_sec_angled.png" flat1.scad 2>&1 | grep -i " error" || true &
openscad $os --projection=o --imgsize=900,700 -D 'variant="flat"' -D 'part="section"' -D 'sec_x=24' --camera=64,-11,7,24,-11,7 -o "$I/bz_sec_flat.png" flat1.scad 2>&1 | grep -i " error" || true &
openscad $os --projection=o --imgsize=900,700 -D 'variant="angled"' -D 'part="section"' -D 'sec_x=23' --camera=63,44,6,23,44,6 -o "$I/cb_sec.png" flat1.scad 2>&1 | grep -i " error" || true &
wait
"$PY" - "$I" "$HERE/img" <<'EOF'
import sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.image as mi
I, O = sys.argv[1], sys.argv[2]
def sheet(cells, cols, title, out, w=7.2, h=5.2):
    rows = (len(cells) + cols - 1) // cols
    f, ax = plt.subplots(rows, cols, figsize=(w*cols, h*rows))
    ax = ax.flatten() if rows*cols > 1 else [ax]
    for a in ax: a.axis("off")
    for a, (img, t) in zip(ax, cells):
        a.imshow(mi.imread(f"{I}/{img}.png")); a.set_title(t, fontsize=13, loc="left")
    f.suptitle(title, fontsize=16, x=0.01, ha="left"); plt.tight_layout(rect=(0, 0, 1, 0.96)); plt.savefig(f"{O}/{out}", dpi=80); plt.close(f)
sheet([("ov_v27", "v27 today: pod beside the plate, 147.75 x 100.95 mm"),
       ("ov_angled", "PoC angled: 45° front panel, 100.85 x 128.7 mm (-13 %)"),
       ("ov_flat", "PoC flat: front strip flush with the plate, 100.85 x 119.8 mm (-19 %)")], 3,
      "GRIND ZERO PoC – board and battery under the plate, display and key in front (same scale; plate transparent)", "flat1_overview.png")
sheet([("in_top", "Inside (cut z 9.3): board front right, battery back right"),
       ("in_expl", "Exploded: plate, shell (one part), board on its sled, cover"),
       ("in_under", "Underside: one cover + 7 feet 8 x 3 in 1.2 recesses"),
       ("in_right", "Right side: USB-C and switch lever (caps not shown)")], 2,
      "GRIND ZERO PoC angled – inside, exploded, underside, right side", "flat1_inside.png")
cells = []
for v in ("angled", "flat"):
    cells += [(f"sec_{v}_disp", f"{v}: section x -28 (display)"), (f"sec_{v}_key", f"{v}: section x 1 (touch key)"), (f"sec_{v}_ant", f"{v}: section x 28 (antenna, board)")]
sheet([("sl_insert", "1  Board screwed to the PETG sled (H1, H3) goes up\n    6.1 left, 1.5 forward and 0.2 under its place"),
       ("sl_slid", "2  ... 1.5 back (held flat by hand)"),
       ("sl_open", "3  ... 6.1 right: J1 into its hole, lever through its slot;\n    M2 x 5 from below through H2 pulls it 0.2 up to the post"),
       ("sl_closed", "4  Cover with TPU lip frame, front tabs, 14 countersunk M2 x 6;\n    two ribs back up the sled")], 2,
      "GRIND ZERO PoC angled – board assembly from below (slide-in, board screwed at H1, H2, H3)", "flat1_slide_in.png")
sheet([("cv_under", "Underside: cover flush, 14 countersunk M2 x 6 (0.2 inside),\n7 feet 1.8 proud"),
       ("cv_open", "Cover off: recess with lip groove, screw bosses, tab slots at the front"),
       ("cv_sec_tab", "Section x -14 (front tab): tab in its slot, TPU lip on the wall"),
       ("cv_sec_back", "Section x 22 (back): ear boss, TPU lip against the recess wall")], 2,
      "GRIND ZERO PoC angled – cover: radial TPU lip seal (frame glued on), front tabs, countersunk screws", "flat1_cover.png")
sheet([("pn_angled", "Angled (front 8 mm forward): T | display centred | GRIND ZERO 60 % | bean = P,\non a 1.0 bezel (blue) in a 1.6 rim"),
       ("pn_flat", "Flat: same layout on the top strip (keys turned 90°)"),
       ("pn_sec", "Section x 11.4 (angled): bezel, display behind the 0.8 lip, clamp pad\nscrewed from below (M2 x 4) into a boss under the panel top"),
       ("pn_clamps", "From below, cover off: two display clamps (purple),\nkey modules behind the 0.6 skins (blue)")], 2,
      "GRIND ZERO PoC – front panel, layout D: keys, display, lettering, display clamps", "flat1_panel.png")
sheet([("bz_off_angled", "Angled: bezel lifted off its 1.1 recess; 1.6 rim all round"),
       ("bz_off_flat", "Flat: the same on the top strip"),
       ("bz_sec_angled", "Section x 24 (angled, lettering): bezel 1.0 + 0.1 tape in the recess,\nface wall 1.6 behind it"),
       ("bz_sec_flat", "Section x 24 (flat)")], 2,
      "GRIND ZERO PoC – bezel (own colour, printed face down, glued with thin double-sided tape)", "flat1_bezel.png")
sheet([("cb_top", "From above (cut z 9.3): 2.5 mm channel along the whole front long side\nup to past the clamped end, open to the trough; hole x 23 into the bay"),
       ("cb_sec", "Section x 23: cell (grey), channel, 3.4 mm hole at z 7 through the\n1.4 mm bay wall (hot glue from the trough side)")], 2,
      "GRIND ZERO PoC – load-cell cable (it leaves the cell from the glue on the front long side)", "flat1_cable.png")
sheet([("ed_angled", "Angled: r 1.0 on every outer edge of the panel, 0.5 x 45° chamfer\nround the underside; bezel recess edges stay sharp"),
       ("ed_flat", "Flat: the same; 0.6 of the 1.6 rim stays flat beside the bezel"),
       ("ed_right", "Right side from behind: wall top r 1.0 under the plate, back corner"),
       ("ed_sec_flat", "Section x -46.5 (flat): front-top edge r 1.0, bottom chamfer, bezel")], 2,
      "GRIND ZERO PoC – rounded shell edges", "flat1_edges.png")
sheet(cells, 3, "GRIND ZERO PoC – sections (front left; plate light grey, display black, key blue, antenna red, board green, cover grey)", "flat1_sections.png", 6.5, 4.3)
EOF
"$PY" "$HERE/tools/footprint.py" "$W" "$HERE/img/flat1_footprint.png"
echo images done
