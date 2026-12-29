#!/bin/zsh
# GRIND ZERO variant B, stage 3: footprints -> schematic/netlist -> board placement -> re-import the stored Freerouting
# session (route_work/board.ses) -> grid-router fixes for connections Freerouting left open -> power-track widening
# -> DRC with schematic parity -> power-path check.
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
# widen Freerouting's neck-downs on the Cell/Power nets, DRC-checked per segment (review B3-R2)
$KPY widen_power.py 2>&1 | grep -v $F
$KC pcb drc --severity-all --schematic-parity -o checks/stage3_drc.rpt ../kicad_b/grindzero_b.kicad_pcb 2>&1 | grep -v Fontconfig
ROOT=$(cd ../.. && pwd)
sed -i.bak "s|$ROOT/||g" checks/stage3_drc.rpt && rm -f checks/stage3_drc.rpt.bak
grep "Found" checks/stage3_drc.rpt || true
if grep -q '^\[' checks/stage3_drc.rpt; then echo "DRC findings, see checks/stage3_drc.rpt"; exit 1; fi
$KPY check_power_paths.py 2>&1 | grep -v $F | tail -1
echo "stage 3 board B: OK"
