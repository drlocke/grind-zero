#!/bin/sh
# Export parts of an enclosure version as 3MF (Manifold backend, fast) for checks and renders.
# Usage: [DEFS="-D cell_type=\"pouch\""] cad/pod/tools/export_parts.sh <scad file> <out dir> [part ...]
set -e
SCAD="$1"; OUT="$2"; shift 2
PARTS="${*:-base lid_inplace led_pipe_inplace usb_cover_inplace frames_inplace clamp_inplace inlays_inplace d_pcb d_switch d_screws d_batt d_oled d_touch}"
mkdir -p "$OUT"
for p in $PARTS; do
  openscad --backend Manifold -o "$OUT/$p.3mf" -D "part=\"$p\"" $DEFS "$SCAD" > "$OUT/$p.log" 2>&1 &
done
wait
grep -l -i -E "warning|error:" "$OUT"/*.log || true
