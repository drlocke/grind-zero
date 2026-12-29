"""Collect the built firmware for a release: tools/package_release.py <out dir> [--build-dir .pio/build] [--tag v1.2.0]

One zip per board and key wiring ("_swapped" = the two keys exchanged) with everything a chip needs, for the web flasher and for esptool. The parts stay separate (no merged image):
the storage area at 0x9000 between them holds the calibration and is not touched by an update.
"""
import argparse, hashlib, json, os, re, sys, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# chip, GPIO of the keys T and P
BOARDS = {"board_c": ("ESP32-C3", 4, 3), "supermini": ("ESP32-S3", 4, 3), "xiao": ("ESP32-S3", 4, 3)}
BOARDS |= {b + "_swapped": (chip, p, t) for b, (chip, t, p) in BOARDS.items()}
OFFSETS = {"bootloader.bin": 0x0, "partitions.bin": 0x8000, "boot_app0.bin": 0xE000, "firmware.bin": 0x10000}
NVS = (0x9000, 0xE000)  # calibration and settings

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--build-dir", default=os.path.join(ROOT, ".pio", "build")); ap.add_argument("--tag")
ap.add_argument("--boot-app0", default=os.path.expanduser("~/.platformio/packages/framework-arduinoespressif32/tools/partitions/boot_app0.bin"))
a = ap.parse_args()
version = re.search(r'GZ_FW_VERSION "([^"]+)"', open(os.path.join(ROOT, "include", "Config.h")).read()).group(1)
if a.tag and a.tag != "v" + version:
    sys.exit(f"tag {a.tag} does not fit the version {version} in include/Config.h")
os.makedirs(a.out, exist_ok=True)
sums = []
for board, (chip, key_t, key_p) in BOARDS.items():
    src = {n: a.boot_app0 if n == "boot_app0.bin" else os.path.join(a.build_dir, board, n) for n in OFFSETS}
    data = {n: open(p, "rb").read() for n, p in src.items()}
    for n, o in OFFSETS.items():
        assert o + len(data[n]) <= NVS[0] or o >= NVS[1], f"{board}/{n} would overwrite the calibration"
    assert data["bootloader.bin"][0] == data["firmware.bin"][0] == 0xE9, f"{board}: not an ESP image"
    assert version.encode() in data["firmware.bin"], f"{board}: the firmware does not contain version {version}"
    assert f"keys: T=GPIO{key_t} P=GPIO{key_p}".encode() in data["firmware.bin"], f"{board}: wrong key pins"
    info = {"name": "Grind Zero", "version": version, "board": board, "chipFamily": chip,
            "parts": [{"path": n, "offset": o} for n, o in OFFSETS.items()]}
    name = f"grind-zero-{version}-{board}.zip"
    with zipfile.ZipFile(os.path.join(a.out, name), "w", zipfile.ZIP_DEFLATED) as z:
        for n in OFFSETS: z.writestr(n, data[n])
        z.writestr("info.json", json.dumps(info, indent=2) + "\n")
        z.writestr("FLASH.txt", f"Grind Zero {version} for {board} ({chip})\n\nIn the browser: https://drlocke.github.io/grind-zero/\n\nWith esptool:\n"
                   f"esptool --chip {chip.lower().replace('-', '')} --baud 921600 write_flash " + " ".join(f"{o:#x} {n}" for n, o in OFFSETS.items()) + "\n")
        z.write(os.path.join(ROOT, "LICENSE"), "LICENSE.txt")
    sums.append(hashlib.sha256(open(os.path.join(a.out, name), "rb").read()).hexdigest() + "  " + name); print(sums[-1])
open(os.path.join(a.out, "SHA256SUMS.txt"), "w").write("\n".join(sums) + "\n")
