"""Block diagram of PCB variant C (concept). Run from the repo root: .venv/bin/python docs/img/variant_c_blocks.py"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(15, 8.6), dpi=130)
ax.set_xlim(0, 150); ax.set_ylim(0, 86); ax.axis("off")
def box(x, y, w, h, title, sub, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", fc=fc, ec="#333", lw=1.4))
    ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=10.5, weight="bold")
    ax.text(x + w / 2, y + h - 6.6, sub, ha="center", va="top", fontsize=8, color="#333", linespacing=1.35)
def arrow(x0, y0, x1, y1, label="", c="#333"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=c, lw=1.6))
    if label: ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 1.2, label, ha="center", fontsize=7.8, color=c)

box(2, 60, 22, 20, "USB-C", "C2765186, CC 2× 5.1k\nUSBLC6-2SC6 ESD\n(D+/D- to the C3)", "#e8e8ff")
box(32, 56, 30, 28, "Charger + power path", "BQ24073 (as variant A)\n270 mA (459 jumper), NTC on TS\ncharges also when OFF\nCE <- GPIO20, CHG -> LED + GPIO10\nUSB_PRESENT 10k/33k -> GPIO5", "#fde2e2")
box(70, 64, 22, 16, "LDO 3.3 V", "RT9080-33\n2 uA quiescent\n600 mA", "#fff4d6")
box(100, 52, 46, 32, "ESP32-C3-WROOM-02-N4", "Economic PCBA (no X-ray)\nBLE 5, USB Serial/JTAG\n32.768 kHz crystal (basic) GPIO0/1\nantenna at a plastic edge\nno buttons: BOOT/EN test pads\nfirmware: light sleep", "#e2f5e2")
box(32, 24, 30, 24, "Cell input", "XB5353A protection\n(2.8 uA, works with or\nwithout cell PCM)\nreverse-polarity FETs\nJST-PH 2.0 side entry + pads", "#fff4d6")
box(2, 26, 22, 18, "LiPo", "803040 / 903040\n1000-1200 mAh\nwith or without PCM", "#ffd6a6")
box(70, 30, 24, 18, "Fuel gauge", "MAX17048 (as variant A)\n% and remaining time\nI2C, 3 uA", "#e8f4ff")
box(100, 20, 46, 24, "Front end + I/O", "HX711 (80 SPS, RATE GPIO2)\nload cell pads\nOLED pads (I2C GPIO8/9)\n2 touch pads (GPIO3/4, wake)\nright-angle slide switch at the\nboard edge (sense -> GPIO21)", "#f4f4f4")
box(70, 4, 24, 14, "Charge LED", "red 0603 (basic)\nlit by CHG (3V3 is on\nwhenever USB is present)", "#ffe0e0")

arrow(24, 70, 32, 70, "VBUS")
arrow(62, 72, 70, 72, "OUT/SYS")
arrow(92, 72, 100, 72, "3V3")
arrow(47, 48, 47, 56, "BAT")
arrow(24, 35, 32, 35, "cell")
arrow(62, 39, 70, 39, "BAT sense")
arrow(94, 39, 100, 39, "I2C")
ax.text(122, 8, "LDO enable = switch ON or USB present (PGOOD -> P-FET, BAV70 OR, as variant A).\n"
        "Switch OFF: 3.3 V system off, the cell still charges; USB plugged in = auto-on.\n"
        "Quiescent current OFF: about 15-25 uA (protection, gauge, charger, gate pull-ups).", ha="center", fontsize=8.5, color="#444")
ax.set_title("GRIND ZERO PCB variant C (concept rev. C8, schematic C-S2-1) – 2 layers, single board, JLC Economic PCBA", fontsize=12)
fig.tight_layout(); fig.savefig("docs/img/variant_c_blocks.png"); print("ok")
