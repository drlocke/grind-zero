#!/bin/zsh
# Stage 4: production panel -> panel DRC -> Gerber/drill -> BOM/CPL/zip -> Gerber renders.
# Input: the routed board pcb/kicad/grindzero.kicad_pcb (finish_stage3.sh). Writes pcb/kicad/grindzero_panel.*,
# pcb/fab/ and the stage 4 images. Fails on panel DRC violations or a BOM/CPL mismatch.
set -e
setopt pipefail
cd "$(dirname "$0")"
HERE=$PWD
KPY=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}
KC=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
PANEL=../kicad/grindzero_panel.kicad_pcb
G=../fab/gerber
$KPY gen_panel.py 2>&1 | grep -v "stdpbase\|memory leak\|Debug\|wxApp"
$KC pcb drc --severity-all -o checks/stage4_panel_drc.rpt $PANEL 2>&1 | grep -v Fontconfig
ROOT=$(cd ../.. && pwd)
sed -i.bak "s|$ROOT/||g" checks/stage4_panel_drc.rpt && rm -f checks/stage4_panel_drc.rpt.bak
if grep -q '^\[' checks/stage4_panel_drc.rpt; then echo "panel DRC violations, see checks/stage4_panel_drc.rpt"; exit 1; fi
mkdir -p $G
find $G -maxdepth 1 -type f -name 'grindzero_panel*' -delete
$KC pcb export gerbers -l "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" \
  --subtract-soldermask --check-zones -o $G/ $PANEL 2>&1 | grep -v Fontconfig | tail -1
$KC pcb export drill --format excellon --excellon-units mm --excellon-separate-th --generate-map --map-format gerberx2 \
  -o $G/ $PANEL 2>&1 | grep -v Fontconfig | tail -1
if grep -rl "$ROOT\|/Users/" $G >/dev/null; then echo "local path found in the fab files"; exit 1; fi
$KPY gen_fab.py 2>&1 | grep -v "stdpbase\|memory leak\|Debug\|wxApp\|kimathLogOverflow\|Overflow converting\|^$"
O=$PWD/img
cd $G
P=grindzero_panel
gerbv -x png 2>/dev/null -D 600 -B 0 -o $O/stage4_gerber_top.png --foreground=#2e2e2eFF $P-Edge_Cuts.gm1 --foreground=#c8a000C0 $P-F_Cu.gtl \
  --foreground=#00a000A0 $P-F_Mask.gts --foreground=#ffffffFF $P-F_Silkscreen.gto --foreground=#ff0000FF $P-PTH.drl --foreground=#0000ffFF $P-NPTH.drl
gerbv -x png 2>/dev/null -D 600 -B 0 -o $O/stage4_gerber_in1.png --foreground=#2e2e2eFF $P-Edge_Cuts.gm1 --foreground=#c8a000C0 $P-In1_Cu.g1 \
  --foreground=#ff0000FF $P-PTH.drl --foreground=#0000ffFF $P-NPTH.drl
gerbv -x png 2>/dev/null -D 600 -B 0 -o $O/stage4_gerber_bottom.png --foreground=#2e2e2eFF $P-Edge_Cuts.gm1 --foreground=#c8a000C0 $P-B_Cu.gbl \
  --foreground=#00a000A0 $P-B_Mask.gbs --foreground=#ffffffFF $P-B_Silkscreen.gbo --foreground=#ff0000FF $P-PTH.drl --foreground=#0000ffFF $P-NPTH.drl
cd $HERE/../kicad
$KC pcb render --side top --quality high --background opaque -w 1600 -h 1600 -o $O/stage4_panel_top.png grindzero_panel.kicad_pcb 2>&1 | grep -v Fontconfig | tail -1
echo "stage 4 fab data: OK"
