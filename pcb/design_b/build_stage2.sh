#!/bin/sh
# Rebuild and check the GRIND ZERO variant B schematic (stage 2) from pcb/design_b/circuit.py.
# Steps: self-check -> footprints -> schematic -> ERC (all severities, must be 0) -> netlist -> netlist/datasheet check -> PDF.
set -e
cd "$(dirname "$0")"
KC=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
PY=${PYTHON:-python3}
K=../kicad_b

$PY circuit.py
$PY gen_footprints_b.py
$PY gen_schematic.py
"$KC" sch erc --severity-all -o checks/stage2_erc.rpt "$K/grindzero_b.kicad_sch" 2>&1 | grep -v Fontconfig
# the pipe above hides kicad-cli's exit code, so fail on the report content instead
if grep -q '^\[' checks/stage2_erc.rpt; then echo "ERC violations, see checks/stage2_erc.rpt"; exit 1; fi
"$KC" sch export netlist --format kicadxml -o "$K/grindzero_b.net.xml" "$K/grindzero_b.kicad_sch" 2>&1 | grep -v Fontconfig || true
# keep local absolute paths (user name) out of versioned files
ROOT=$(cd ../.. && pwd)
sed -i.bak "s|$ROOT/||g" "$K/grindzero_b.net.xml" checks/stage2_erc.rpt && rm -f "$K/grindzero_b.net.xml.bak" checks/stage2_erc.rpt.bak
$PY check_netlist.py
"$KC" sch export pdf -o "$K/grindzero_b_schematic.pdf" "$K/grindzero_b.kicad_sch" 2>&1 | grep -v Fontconfig | tail -1
echo "stage 2 build: OK"
