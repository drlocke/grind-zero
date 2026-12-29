#!/bin/sh
# Animations of the display for the README and the web page: sh host/record.sh   (C++20 compiler, python3 with Pillow)
set -eu
cd "$(dirname "$0")/.."
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
${CXX:-c++} -std=c++20 -O2 -w -DARDUINO=1 -DGZ_BOARD_C=1 -Ihost/sim -Ihost/fake -Iinclude host/record.cpp src/BleScale.cpp \
    src/Buttons.cpp src/Ui.cpp src/WeightFilter.cpp -o "$W/record"
"$W/record" > "$W/frames.txt"
python3 tools/render_anims.py "$W/frames.txt"
