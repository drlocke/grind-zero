#!/usr/bin/env python3
"""Turn the output of host/record.cpp into docs/img/display/<clip>.gif and web/media/display.json: tools/render_anims.py frames.txt

display.json: {clip: {"t": [ms of each frame], "f": base64 of all frames, each one XOR the frame before it (512 bytes)}}"""
import base64, json, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]; S = 4        # screen pixel -> image pixels
HOLD = {"boot": 1200, "shot": 1500, "beans": 1200, "menu": 700, "timer": 1200, "sleep": 1200}   # last frame, ms
PAL = [0, 0, 0, 14, 16, 20, 223, 241, 255]
clips = {}
for l in open(sys.argv[1]):
    n, ms, h = l.split(); c = clips.setdefault(n, []); b = bytes.fromhex(h)
    if not c or c[-1][1] != b: c.append((int(ms), b))

def image(b):
    im = Image.new("P", (130*S, 34*S), 0); im.putpalette(PAL); p = im.load()
    for x in range(128):
        for y in range(32):
            v = 2 if b[x + (y//8)*128] >> (y % 8) & 1 else 1
            for i in range(S - 1):
                for j in range(S - 1): p[S + x*S + i, S + y*S + j] = v
    return im
gif, web = ROOT/"docs/img/display", ROOT/"web/media"; gif.mkdir(parents=True, exist_ok=True); web.mkdir(parents=True, exist_ok=True)
data = {}
for n, c in clips.items():
    t0 = c[0][0]; T = [ms - t0 for ms, _ in c]; end = T[-1] + HOLD[n]
    keep = [0]                                         # GIF: at least 40 ms per frame
    for i in range(1, len(c)):
        if T[i] - T[keep[-1]] >= 40 or i == len(c) - 1: keep.append(i)
    im = [image(c[i][1]) for i in keep]; D = [round((b - a)/10)*10 for a, b in zip([T[i] for i in keep], [T[i] for i in keep[1:]] + [end])]
    im[0].save(gif/f"{n}.gif", save_all=True, append_images=im[1:], duration=[max(20, d) for d in D], loop=0, optimize=False)
    raw, last = b"", bytes(512)
    for _, b in c: raw += bytes(p ^ q for p, q in zip(b, last)); last = b
    data[n] = {"t": T + [end], "f": base64.b64encode(raw).decode()}
    print(f"{n:6} {len(c):4} frames, {end/1000:.1f} s, GIF {(gif/f'{n}.gif').stat().st_size//1024} kB")
(web/"display.json").write_text(json.dumps(data, separators=(",", ":"))); import gzip
print("display.json", (web/"display.json").stat().st_size//1024, "kB, packed", len(gzip.compress((web/"display.json").read_bytes()))//1024, "kB")
