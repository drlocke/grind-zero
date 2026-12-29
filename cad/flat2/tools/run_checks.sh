#!/bin/sh
# All checks side by side: tools/run_checks.sh <dir>   (needs ../../.venv; writes check_flat2.md)
W="$1"; PY=../../.venv/bin/python
sh tools/export.sh "$W" || exit 1
L="bodies places paths tight thin screws grid printing"
for k in $L; do $PY -W ignore tools/check_flat2.py "$W" $k > "$W/c_$k.txt" 2>&1 & done; wait
{ echo "# Checks of the flat2 concept"; echo; echo '```'; for k in $L; do grep -v "^$" "$W/c_$k.txt" | sed "s/^RESULT:/-> $k:/"; done; echo '```'; } > check_flat2.md
grep -c "PASS" check_flat2.md; grep "FAIL\|Error" check_flat2.md
