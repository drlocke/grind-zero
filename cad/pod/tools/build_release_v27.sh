#!/bin/sh
# Build the v27 print files for both battery options (STL, multi-part 3MF for base (PLA + PETG block) and lid, gasket template SVG).
# Usage (from the repo root): sh cad/pod/tools/build_release_v27.sh <work dir>
# Writes <work dir>/grindzero_v27_A_cell_in_pod/ and <work dir>/grindzero_v27_B_cell_under_plate/ with README
# (cad/pod/release_v27/), images (cad/pod/img/v27_*.png), sources (src/) and a zip of each next to them.
set -e
W="$1"; [ -n "$W" ] || { echo "usage: $0 <work dir>"; exit 1; }
CAD="$(cd "$(dirname "$0")/.." && pwd)"
PY="$CAD/../../.venv/bin/python"
A="$CAD/grindzero_v27_battery_pod.scad"; B="$CAD/grindzero_v27_battery_plate.scad"
RA="$W/grindzero_v27_A_cell_in_pod"; RB="$W/grindzero_v27_B_cell_under_plate"
T="$W/tmp"; mkdir -p "$T/a" "$T/a9" "$T/b" "$RA" "$RB"

ex() {  # ex <scad> <dir> <part> [defs...]   base and lid as 3MF (see make_3mf.py), the rest as binary STL
  s="$1"; d="$2"; p="$3"; shift 3
  case $p in base_pla|lid) f=3mf; x=3mf;; *) f=binstl; x=stl;; esac
  openscad --backend Manifold --export-format $f -o "$d/$p.$x" -D "part=\"$p\"" "$@" "$s" > "$d/$p.log" 2>&1
}
for p in base_pla base_petg base_sign sup_pla sup_petg lid inlays led_pipe gate_grommet seal_lip oled_clamp touch_frame usb_cover usb_cover_tight usb_cover_loose switch_cap pouch_tray; do
  ex "$A" "$T/a" $p &
done
ex "$A" "$T/a9" lid -D 'cell_type="903040"' &
for p in base_pla base_petg sup_pla sup_petg lid gate_grommet bp_cover; do ex "$B" "$T/b" $p & done
openscad -o "$T/b/bp_gasket_2d.svg" -D 'part="bp_gasket_2d"' "$B" > "$T/b/bp_gasket_2d.log" 2>&1 &
wait
if grep -l -i -E "warning|error:" "$T"/*/*.log; then echo "OpenSCAD warnings, see logs above"; exit 1; fi

# single-material parts
cp "$T/a/seal_lip.stl"        "$RA/grindzero_v27_seal_lip_tpu.stl"
cp "$T/a/oled_clamp.stl"      "$RA/grindzero_v27_display_clamp.stl"
cp "$T/a/touch_frame.stl"     "$RA/grindzero_v27_touch_frame.stl"
cp "$T/a/usb_cover.stl"       "$RA/grindzero_v27_usb_cover_tpu_normal.stl"
cp "$T/a/usb_cover_tight.stl" "$RA/grindzero_v27_usb_cover_tpu_tight.stl"
cp "$T/a/usb_cover_loose.stl" "$RA/grindzero_v27_usb_cover_tpu_loose.stl"
cp "$T/a/switch_cap.stl"      "$RA/grindzero_v27_switch_cap_tpu.stl"
for f in seal_lip_tpu display_clamp touch_frame usb_cover_tpu_normal usb_cover_tpu_tight usb_cover_tpu_loose switch_cap_tpu; do
  cp "$RA/grindzero_v27_$f.stl" "$RB/"
done
cp "$T/a/gate_grommet.stl"    "$RA/grindzero_v27_A_gate_grommet_tpu.stl"
cp "$T/a/pouch_tray.stl"      "$RA/grindzero_v27_A_pouch_tray.stl"
cp "$T/b/gate_grommet.stl"    "$RB/grindzero_v27_B_gate_grommet_tpu.stl"
cp "$T/b/bp_cover.stl"        "$RB/grindzero_v27_B_battery_cover.stl"
cp "$T/b/bp_gasket_2d.svg"    "$RB/grindzero_v27_B_battery_gasket_template_1to1.svg"

# multi-part 3MF files: objects made of parts (Base = PLA + PETG block + signature, Supports = PLA + PETG interface;
# Lid = lid + inlays + light pipe); each object starts at z 0, the parts keep their positions
M="$PY $CAD/../tools/make_3mf.py"
$M "$RA/grindzero_v27_A_base.3mf" @Base Base_PLA="$T/a/base_pla.3mf" Load_cell_block_PETG="$T/a/base_petg.stl" Signature="$T/a/base_sign.stl" @Supports Support_PLA="$T/a/sup_pla.stl" Support_interface_PETG="$T/a/sup_petg.stl"
$M "$RB/grindzero_v27_B_base.3mf" @Base Base_PLA="$T/b/base_pla.3mf" Load_cell_block_PETG="$T/b/base_petg.stl" Signature="$T/a/base_sign.stl" @Supports Support_PLA="$T/b/sup_pla.stl" Support_interface_PETG="$T/b/sup_petg.stl"
$M "$RA/grindzero_v27_A_lid_803040.3mf" @Lid Lid="$T/a/lid.3mf" Logo_buttons="$T/a/inlays.stl" Light_pipe="$T/a/led_pipe.stl"
$M "$RA/grindzero_v27_A_lid_903040.3mf" @Lid Lid="$T/a9/lid.3mf" Logo_buttons="$T/a/inlays.stl" Light_pipe="$T/a/led_pipe.stl"
$M "$RB/grindzero_v27_B_lid.3mf" @Lid Lid="$T/b/lid.3mf" Logo_buttons="$T/a/inlays.stl" Light_pipe="$T/a/led_pipe.stl"
# README, images, sources, zip
for k in A_cell_in_pod B_cell_under_plate; do
  D="$W/grindzero_v27_$k"
  cp "$CAD/release_v27/README_$k.md" "$D/README.md"
  mkdir -p "$D/images" "$D/src/tools"
  cp "$CAD/img/v27_lip.png" "$CAD/img/v27_lip_sections.png" "$CAD/img/v27_petg_block.png" "$CAD/img/v27_print_parts.png" "$CAD/img/v27_details.png" "$CAD/img/v27_supports.png" "$CAD/img/v27_countersinks.png" "$D/images/"
  cp "$CAD/grindzero_v27.scad" "$CAD/grindzero_v27_battery_pod.scad" "$CAD/grindzero_v27_battery_plate.scad" "$CAD/../grindzero_pixels.scad" "$D/src/"
  sed -i.bak 's|\.\./||' "$D"/src/*.scad \&\& rm "$D"/src/*.bak   # flat folder in the package
  cp "$CAD/../tools/board_c_parts.stl" "$D/src/tools/"
done
cp "$CAD/img/v27_battery_plate.png" "$RB/images/"
(cd "$W" && rm -f grindzero_v27_A_cell_in_pod.zip grindzero_v27_B_cell_under_plate.zip &&
  zip -qr grindzero_v27_A_cell_in_pod.zip grindzero_v27_A_cell_in_pod -x '.*' &&
  zip -qr grindzero_v27_B_cell_under_plate.zip grindzero_v27_B_cell_under_plate -x '.*')
# every shipped STL must be one closed body
$PY - "$RA" "$RB" <<'PYEOF' || exit 1
import glob, sys, trimesh
bad = [f for d in sys.argv[1:] for f in glob.glob(d + "/*.stl")
       if not (lambda m: m.is_watertight and len(m.split(only_watertight=False)) == 1)(trimesh.load(f, force="mesh"))]
print("STL not watertight / not one body:", bad) if bad else None
sys.exit(1 if bad else 0)
PYEOF
echo "done: $RA $RB"
