#!/bin/sh
# Images of the flat variant with its PETG block and designed-in supports: tools/images_flat.sh <work dir>
# (needs <work dir>/flat/*.stl from export.sh and make_supports.py) -> img/flat1_flat_block_support.png, img/flat1_flat_rim.png
W="$1"; I="$W/img_flat"; mkdir -p "$I"; HERE=$(cd "$(dirname "$0")/.." && pwd); PY="$HERE/../../.venv/bin/python"
F="$W/flat"; os="--render --backend Manifold --colorscheme=Tomorrow --imgsize=1200,800"
r() { openscad $os -D "W=\"$F\"" -D "view=\"$1\"" -D "c=$2" $3 --camera=$4 -o "$I/$5.png" "$HERE/tools/render_flat.scad" 2>&1 | grep -i " error" || true; }
r under 0 "" "0,40,0,135,0,25,260" su_under &
r sec_x 19.7 "--projection=o" "60,49,5,19.7,49,5" su_sec_head &
r sec_y 49.5 "--projection=o" "18,9.5,5,18,49.5,5" su_sec_cell &
r sec_x 30 "--projection=o" "70,-6,8,30,-6,8" su_sec_front &
r sec_y 20 "--projection=o -D sup=false" "40,-20,9,40,20,9" rim_sec_right &
r sec_x 40 "--projection=o -D sup=false" "80,10,8,40,10,8" rim_sec_front &
wait
openscad $os -D 'variant="flat"' -D 'part="assembly"' --camera=45,60,6,78,0,60,110 -o "$I/rim_side.png" "$HERE/flat1.scad" 2>&1 | grep -i " error" || true
"$PY" - "$I" "$HERE/img" <<'PYEOF'
import sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.image as mi
I, O = sys.argv[1], sys.argv[2]
def sheet(cells, cols, title, out, w=7.2, h=5.0):
    rows = (len(cells) + cols - 1) // cols
    f, ax = plt.subplots(rows, cols, figsize=(w*cols, h*rows)); ax = ax.flatten()
    for a in ax: a.axis("off")
    for a, (img, t) in zip(ax, cells): a.imshow(mi.imread(f"{I}/{img}.png")); a.set_title(t, fontsize=13, loc="left")
    f.suptitle(title, fontsize=16, x=0.01, ha="left"); plt.tight_layout(rect=(0, 0, 1, 0.96)); plt.savefig(f"{O}/{out}", dpi=80); plt.close(f)
sheet([("su_under", "From below: PLA shell (grey), PETG block (orange), support PLA (light),\nPETG interface (yellow) - one object, four filaments/parts"),
       ("su_sec_head", "Section x 19.7 (screw axes): head recess with its PLA support,\n1.4 PETG clamp layer, flanges under the PLA seat"),
       ("su_sec_cell", "Section y 49.5 (along the cell): seat face, 0.4 step at the clamp edge,\nfree end over the trough (v27 seat frame, tilted 0.34°)"),
       ("su_sec_front", "Section x 30: strip ceiling and bay ceiling on PLA bodies with\n2 layers of PETG under the ceilings")], 2,
      "GRIND ZERO PoC flat - v27 load-cell clamp (PETG block) and designed-in supports", "flat1_flat_block_support.png")
sheet([("rim_side", "Right side from behind: the wall top is even (z 10.35) all along"),
       ("rim_sec_right", "Section y 20 (right wall): 2.0 under the plate edge, hump rises 45°\ninside the plate's outer 1.0 mm; bay ceiling 1.4 below, falling to 8.95"),
       ("rim_sec_front", "Section x 40 (plate front edge): the same at the front:\n2.0 under the edge, ceiling 8.95 over the board front (parts <= 8.0)")], 2,
      "GRIND ZERO PoC flat - even wall top, 2.0 mm air under the plate edge", "flat1_flat_rim.png")
PYEOF
echo images done
