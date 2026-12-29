#!/bin/sh
# Export the flat2 parts for the checks: tools/export.sh <dir>   (run from cad/flat2)
W="$1"; [ -n "$W" ] || { echo "usage: $0 <dir>"; exit 1; }
mkdir -p "$W"
for p in shell shell_pla block bottom lid shutter cradle bezel bezel_mc inlay d_board d_batt d_oled d_touch d_cell d_plate d_feet d_screws d_bscrews d_lscrews d_cscrews; do
  openscad --backend manifold --export-format off -o "$W/$p.off" -D "part=\"$p\"" flat2.scad > "$W/$p.log" 2>&1 &
done
wait
grep -l "^ERROR\|^WARNING" "$W"/*.log && exit 1
echo exported
