#!/bin/zsh
# Stage 3 variant C images: placement/routing plots, routing dump, enclosure height check, 3D renders.
setopt errexit pipefail
cd "${0:A:h}"
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
VPY=../../.venv/bin/python
$KPY dump_routing.py 2>&1 | grep -v "Fontconfig\|wxApp\|stdpbase" || true
$VPY plot_board.py | tail -2
$VPY plot_board.py --routed img/stage3_routing.png | tail -1
$VPY check_heights.py | tail -4
cd ../kicad_c
for v in top bottom; do
  $KC pcb render --side $v --quality high --background opaque -w 1600 -h 1400 -o ../design_c/img/stage3_render_$v.png grindzero_c.kicad_pcb 2>&1 | grep -v Fontconfig | tail -1
done
$KC pcb render --side top --rotate "-45,0,-30" --quality high --background opaque -w 1600 -h 1200 -o ../design_c/img/stage3_render_iso.png grindzero_c.kicad_pcb 2>&1 | grep -v Fontconfig | tail -1
