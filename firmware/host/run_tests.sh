#!/bin/sh
# All PC tests of the firmware: sh host/run_tests.sh [work dir]   (from any directory; needs a C++20 compiler and git)
# The independent parts run at the same time.
set -u
cd "$(dirname "$0")/.." || exit 1
W=${1:-$(mktemp -d)}; mkdir -p "$W"
CXX=${CXX:-c++}; SAN="-g -fsanitize=address,undefined -fno-sanitize-recover=undefined"

# The Bluetooth objects of the stand-in stack live until the restart, as on the chip: no leak report at the end (only Linux has one).
export ASAN_OPTIONS=detect_leaks=0

simple() {  # name, extra sources and arguments of the program
    $CXX -std=c++17 -O2 -Iinclude "host/$1.cpp" $2 -o "$W/$1" && "$W/$1" ${3:-} > "$W/$1.log" 2>&1
}
driver() {  # name, repository, version
    [ -d "$W/$1" ] || git clone -q "$2" "$W/$1" || return 1
    git -C "$W/$1" checkout -q "$3" || return 1
    L="$W/$1/src"
    $CXX -std=c++20 -DARDUINO=1 -w $SAN -Ihost/fake -Iinclude -I"$L" host/ble_driver_test.cpp src/BleScale.cpp \
        "$L/remote_scales.cpp" "$L/remote_scales_plugin_registry.cpp" "$L/scales/weighmybru.cpp" -o "$W/driver_$1" &&
        "$W/driver_$1" > "$W/driver_$1.log" 2>&1
}
simulation() {
    $CXX -std=c++20 -O1 -w $SAN -DARDUINO=1 -DGZ_BOARD_C=1 -Ihost/sim -Ihost/fake -Iinclude host/sim.cpp src/BleScale.cpp \
        src/Buttons.cpp src/Ui.cpp src/WeightFilter.cpp -o "$W/sim" || return 1
    for seed in 1 2 3 4 5 6 7 8; do  # different noise
        "$W/sim" $seed > "$W/sim_screens_$seed.txt" 2> "$W/simulation_$seed.log" &
    done
    wait
    cat "$W"/simulation_?.log > "$W/simulation.log"
    [ "$(grep -c 'ALL PASS' "$W/simulation.log")" = 8 ]
}
run() { n=$1; shift; if "$@" 2> "$W/$n.err"; then echo "PASS  $n"; else echo "FAIL  $n"; echo "$n" >> "$W/failed"; fi; }

rm -f "$W/failed"
run filter_test simple filter_test src/WeightFilter.cpp &
run display_test simple display_test src/WeightFilter.cpp &
run replay_quiet simple replay_test src/WeightFilter.cpp host/data/board_c_raw_90sps_quiet.txt &
run shot_test simple shot_test src/WeightFilter.cpp &
run simulation simulation &
run driver_gaggimate driver gaggimate https://github.com/gaggimate/esp-arduino-ble-scales v1.0.7 &
run driver_gaggiuino driver gaggiuino https://github.com/Zer0-bit/esp-arduino-ble-scales ee17c40 &
wait
if [ -f "$W/failed" ]; then
    while read -r n; do echo "== $n"; cat "$W/$n.err"; grep -aE "FAIL|ERROR|runtime error" "$W/$n.log"; tail -30 "$W/$n.log" 2>/dev/null; done < "$W/failed"; exit 1
fi
echo "ALL PASS (logs in $W)"
