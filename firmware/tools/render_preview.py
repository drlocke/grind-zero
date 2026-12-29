#!/usr/bin/env python3
"""Turn host/preview output into PNG screenshots and GIF animations (OLED look).
Usage: host_preview_binary | python3 tools/render_preview.py <outdir>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

S = 6  # screen pixel -> image pixels
ON, OFF, BG = (235, 245, 255), (14, 16, 20), (0, 0, 0)

def frame(hexbuf):
    b = bytes.fromhex(hexbuf)
    img = Image.new("RGB", (128 * S + 2 * S, 32 * S + 2 * S), BG)
    d = ImageDraw.Draw(img)
    for x in range(128):
        for y in range(32):
            on = b[x + (y // 8) * 128] >> (y % 8) & 1
            x0, y0 = S + x * S, S + y * S
            d.rectangle([x0, y0, x0 + S - 2, y0 + S - 2], fill=ON if on else OFF)
    return img

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
anims = {}
for line in sys.stdin:
    name, hx = line.split()
    img = frame(hx)
    prefix = name.split("_")[0]
    if prefix in ("boot", "sleep"):
        anims.setdefault(prefix, []).append((name, img))
    else:
        img.save(out / f"{name}.png")
for prefix, frames in anims.items():
    imgs = [f for _, f in frames]
    imgs[0].save(out / f"anim_{prefix}.gif", save_all=True, append_images=imgs[1:] + [imgs[-1]] * 25,
                 duration=20, loop=0)
    # contact sheet of selected frames
    pick = imgs[::max(1, len(imgs) // 8)][:8]
    sheet = Image.new("RGB", (pick[0].width * 2, pick[0].height * ((len(pick) + 1) // 2)), BG)
    for i, im in enumerate(pick):
        sheet.paste(im, ((i % 2) * im.width, (i // 2) * im.height))
    sheet.save(out / f"anim_{prefix}_frames.png")
print("ok", out)
