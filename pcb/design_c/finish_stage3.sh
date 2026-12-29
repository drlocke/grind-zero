#!/bin/zsh
# GRIND ZERO variant C, stage 3: footprints -> schematic/netlist -> board placement -> re-import the stored Freerouting
# session (route_work/board.ses) -> grid-router fixes for connections Freerouting left open -> power-track widening
# -> via nudging -> power-trunk widening -> GND island bridges -> DRC with schematic parity -> power-path check -> silkscreen check -> 3D model placement.
set -e
setopt pipefail
cd "$(dirname "$0")"
KPY=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}
KC=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
F="stdpbase\|memory leak\|Debug\|wxApp\|Fontconfig"
./build_stage2.sh | tail -2
$KPY gen_board.py 2>&1 | grep -v $F
$KPY route_board.py --reimport 2>&1 | grep -v $F
# connections Freerouting left open in the stored session (see STAGE3_REPORT.md)
for spec in ${(f)"$(cat fixes.txt 2>/dev/null | grep -v '^#')"}; do
  if [[ $spec == rip\ * ]]; then
    $KPY rip_net.py "${spec#rip }" 2>&1 | grep -v $F || true
  else
    $KPY fix_route.py ${=spec} 2>&1 | grep -v $F || true
  fi
done
# hand edits on the imported session (see the header of post_edits.py)
$KPY post_edits.py 2>&1 | grep -v $F
# widen Freerouting's neck-downs on the Cell/Power nets, DRC-checked per segment 
$KPY widen_power.py 2>&1 | grep -v $F
# move fan-out vias that touch SMD pads of their own net to >= 0.2 mm, DRC-checked per via
$KPY nudge_vias.py 2>&1 | grep -v $F
# widen the trunk of every power path that misses its drop limit, DRC-checked per segment
$KPY widen_trunk.py 2>&1 | grep -v $F
# pour islands cut off by the moved vias / wider tracks: one GND via each
$KPY bridge_gnd.py 2>&1 | grep -v $F
$KC pcb drc --severity-all --schematic-parity -o checks/stage3_drc.rpt ../kicad_c/grindzero_c.kicad_pcb 2>&1 | grep -v Fontconfig
ROOT=$(cd ../.. && pwd)
sed -i.bak "s|$ROOT/||g" checks/stage3_drc.rpt && rm -f checks/stage3_drc.rpt.bak
grep "Found" checks/stage3_drc.rpt || true
if grep -q '^\[' checks/stage3_drc.rpt; then echo "DRC findings, see checks/stage3_drc.rpt"; exit 1; fi
$KPY check_power_paths.py 2>&1 | grep -v $F | tail -1
# silkscreen rules the KiCad DRC does not cover (JLC clearances, label ownership, side)
$KPY dump_silk.py 2>&1 | grep -v $F
${VENV_PY:-../../.venv/bin/python} check_silk.py | tail -1
# 3D models on their footprints (renders and the enclosure height check use them)
$KPY check_models.py 2>&1 | grep -v $F | tail -1
echo "stage 3 board C: OK"
