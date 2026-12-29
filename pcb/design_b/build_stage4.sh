#!/bin/zsh
# Variant B, stage 4: Gerber/drill -> BOM/CPL/zip (with checks) -> Gerber renders -> CPL overlay.
# Input: the routed single board pcb/kicad_b/grindzero_b.kicad_pcb (finish_stage3.sh). Writes pcb/fab_b/ and the
# stage 4 images. Fails on DRC findings, a local path in the fab files or a BOM/CPL mismatch.
set -e
setopt pipefail
cd "$(dirname "$0")"
HERE=$PWD
KPY=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}
KC=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
PCB=../kicad_b/grindzero_b.kicad_pcb
G=../fab_b/gerber
F="stdpbase\|memory leak\|Debug\|wxApp\|kimathLogOverflow\|Overflow converting\|Fontconfig\|^$"
$KC pcb drc --severity-all --schematic-parity -o checks/stage4_drc.rpt $PCB 2>&1 | grep -v Fontconfig | grep Found
ROOT=$(cd ../.. && pwd)
sed -i.bak "s|$ROOT/||g" checks/stage4_drc.rpt && rm -f checks/stage4_drc.rpt.bak
if grep -q '^\[' checks/stage4_drc.rpt; then echo "DRC findings, see checks/stage4_drc.rpt"; exit 1; fi
mkdir -p $G
find $G -maxdepth 1 -type f -delete
$KC pcb export gerbers -l "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" \
  --subtract-soldermask --check-zones -o $G/ $PCB 2>&1 | grep -v Fontconfig | tail -1
$KC pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format gerberx2 \
  -o $G/ $PCB 2>&1 | grep -v Fontconfig | tail -1
if grep -rl "$ROOT\|/Users/" $G >/dev/null; then echo "local path found in the fab files"; exit 1; fi
$KPY gen_fab_b.py 2>&1 | grep -v $F
O=$PWD/img
cd $G
P=grindzero_b
gerbv -x png 2>/dev/null -D 800 -B 0 -o $O/stage4_gerber_top.png --foreground=#2e2e2eFF $P-Edge_Cuts.gm1 --foreground=#c8a000C0 $P-F_Cu.gtl \
  --foreground=#00a000A0 $P-F_Mask.gts --foreground=#ffffffFF $P-F_Silkscreen.gto --foreground=#ff0000FF $P-PTH.drl --foreground=#0000ffFF $P-NPTH.drl
gerbv -x png 2>/dev/null -D 800 -B 0 -o $O/stage4_gerber_bottom.png --foreground=#2e2e2eFF $P-Edge_Cuts.gm1 --foreground=#c8a000C0 $P-B_Cu.gbl \
  --foreground=#00a000A0 $P-B_Mask.gbs --foreground=#ffffffFF $P-B_Silkscreen.gbo --foreground=#ff0000FF $P-PTH.drl --foreground=#0000ffFF $P-NPTH.drl
cd $HERE
../../.venv/bin/python plot_cpl_b.py
echo "stage 4 fab data B: OK"
