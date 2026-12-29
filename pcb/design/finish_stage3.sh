#!/bin/sh
# Rebuild the routed board from the sources without re-running the autorouter:
# footprints -> schematic/netlist -> board placement -> re-import the last Freerouting session (route_work/board.ses)
# -> the hand fixes that Freerouting could not route (fix_route.py) -> DRC with schematic parity.
set -e
cd "$(dirname "$0")"
KPY=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}
KC=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
PY=${PYTHON:-python3}
$PY gen_footprints.py
PYTHON=$PY ./build_stage2.sh
$KPY gen_board.py 2>&1 | grep -v "stdpbase\|memory leak"
$KPY route_board.py --reimport 2>&1 | grep -v "stdpbase\|memory leak"
$KPY nudge_vias.py 2>&1 | grep -v "stdpbase\|memory leak\|Debug"
# connections left open by Freerouting in the stored session (see STAGE3_REPORT.md):
# R31 was moved after routing (its old spot was boxed in); its VBE_J route from the session is dropped and both
# of its nets are routed by the grid router, then the JP4 output stub.
$KPY rip_net.py "/Battery, protection and fuel gauge/VBE_J" 2>&1 | grep -v "stdpbase\|memory leak\|Debug"
$KPY fix_route.py 3V3 R31 1 0.25 2>&1 | grep -v "stdpbase\|memory leak\|Debug"
$KPY fix_route.py "/Battery, protection and fuel gauge/VBE_J" R31 2 0.15 2>&1 | grep -v "stdpbase\|memory leak\|Debug"
$KPY fix_route.py 3V3 JP4 2 0.3 2>&1 | grep -v "stdpbase\|memory leak\|Debug" || true
$KPY nudge_vias.py 2>&1 | grep -v "stdpbase\|memory leak"
$KC pcb drc --severity-all --schematic-parity -o checks/stage3_drc.rpt ../kicad/grindzero.kicad_pcb 2>&1 | grep -v Fontconfig
ROOT=$(cd ../.. && pwd)
sed -i.bak "s|$ROOT/||g" checks/stage3_drc.rpt && rm -f checks/stage3_drc.rpt.bak
if grep -q '^\[' checks/stage3_drc.rpt; then echo "DRC violations, see checks/stage3_drc.rpt"; exit 1; fi
echo "stage 3 board: OK"
