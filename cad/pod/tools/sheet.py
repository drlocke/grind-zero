"""Compose labelled image sheets from rendered PNGs.  Usage: sheet.py <out.png> <title> <cols> <png>=<caption> ..."""
import sys

from PIL import Image, ImageDraw, ImageFont

out, title, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
items = [a.split("=", 1) for a in sys.argv[4:]]
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
f_t, f_c = ImageFont.truetype(FONT, 40), ImageFont.truetype(FONT, 28)


def trim(im, pad=12):
    bg = Image.new(im.mode, im.size, im.getpixel((0, 0)))
    from PIL import ImageChops
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))) if box else im


ims = [(trim(Image.open(p).convert("RGB")), c) for p, c in items]
W = 1700 // cols * cols
cw = W // cols
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
tiles = []
for r in rows:
    sc = [min((cw - 30) / im.width, 1.6) for im, _ in r]
    h = max(int(im.height * s) for (im, _), s in zip(r, sc)) + 90
    tiles.append((r, sc, h))
H = 300 + sum(t[2] + 32 * (max(len(c.split('|')) for _, c in t[0]) - 1) for t in tiles)
sheet = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(sheet)
d.text((20, 22), title, font=f_t, fill="black")
y = 90
for r, sc, h in tiles:
    for i, ((im, cap), s) in enumerate(zip(r, sc)):
        im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        x = i * cw + (cw - im2.width) // 2
        sheet.paste(im2, (x, y))
        lines = cap.split("|")
        for k, ln in enumerate(lines):
            d.text((i * cw + 20, y + im2.height + 8 + 32 * k), ln, font=f_c, fill="#222")
    y += h + 32 * (max(len(c.split("|")) for _, c in r) - 1)
sheet = sheet.crop((0, 0, W, y + 10))
sheet.save(out)
print(out, sheet.size)
