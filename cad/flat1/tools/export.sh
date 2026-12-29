#!/bin/sh
# Export the PoC parts of both variants for the checks: [VARIANTS=flat] tools/export.sh <work dir>
# (run from cad/flat1; writes <work dir>/<variant>/<part>.stl)
W="$1"; [ -n "$W" ] || { echo "usage: $0 <work dir>"; exit 1; }
PARTS="shell shell_pla block recess bezel bezel_print inlay_print cover sled seal seal_pressed clamps clamp_print inlay bay d_board d_batt d_oled d_touch d_cell d_block d_hill plate d_feet d_antenna"
for v in ${VARIANTS:-angled flat}; do
  mkdir -p "$W/$v"
  for p in $PARTS; do
    openscad -o "$W/$v/$p.stl" -D "variant=\"$v\"" -D "part=\"$p\"" flat1.scad > "$W/$v/$p.log" 2>&1 &
  done
  wait
done
grep -l "^ERROR\|^WARNING" "$W"/*/*.log && exit 1
echo done
