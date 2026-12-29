"""Block diagram of the GRIND ZERO variant B power path (stage 2) -> img/stage2_block_diagram.png."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RED, BLU, BLK = "#c62828", "#1f5fa8", "#333333"
fig, ax = plt.subplots(figsize=(16, 8.8), dpi=130)
ax.set_xlim(0, 162); ax.set_ylim(0, 88); ax.axis("off")


def box(x0, y0, w, h, title, lines=(), fc="#eef", ls="-"):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.4", fc=fc, ec="#333", lw=1.5, ls=ls))
    ax.text(x0 + w / 2, y0 + h - 1.5, title, ha="center", va="top", fontsize=10, weight="bold")
    for i, t in enumerate(lines):
        ax.text(x0 + w / 2, y0 + h - 5.2 - i * 3.0, t, ha="center", va="top", fontsize=8, color="#333")


def arrow(p0, p1, c=RED, lw=2.2):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw))


def line(pts, c=RED, lw=2.2):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw)


def label(x, y, t, c=RED, **kw):
    ax.text(x, y, t, fontsize=8.2, color=c, weight="bold", ha=kw.get("ha", "center"), va=kw.get("va", "bottom"),
            rotation=kw.get("rot", 0))


ax.text(81, 87, "GRIND ZERO variant B – power path (stage 2)", ha="center", va="top", fontsize=14, weight="bold")
ax.text(81, 83.3, "red = power, black = ground, blue = signals; dashed box = parts on the hand-soldered SuperMini",
        ha="center", va="top", fontsize=9, color="#555")

# ---- our board, left ----
box(2, 46, 15, 14, "LiPo cell", ["1 cell", "BAT+/BAT− pads"], "#fff4d6")
box(23, 46, 17, 14, "Q1 AO3401A", ["reverse-polarity", "P-FET"], "#fde2e2")
box(23, 20, 17, 14, "U1 XB5353A", ["protection (− path)", "4.30/2.40 V, 3 A"], "#fde2e2")
box(48, 62, 18, 14, "U2 TP4056", ["charger 130 mA,", "380 mA (jumper)"], "#e2f5e2")
box(48, 42, 16, 14, "Q2 AO3401A", ["load switch"], "#e8e8ff")
box(44, 4, 24, 12, "Slide switch", ["ON: Q2 on, OFF: sense"], "#e8e8ff")
box(70, 52, 9, 8, "D1", ["SS34"], "#fde2e2")
arrow((17, 53), (23, 53)); label(20, 53.6, "BAT+")
line([(40, 53), (44, 53)]); arrow((44, 53), (48, 49)); label(45.5, 54, "BPLUS")
arrow((44, 53), (52, 62)); label(45, 58.5, "charge", rot=48)
line([(9.5, 46), (9.5, 27)], BLK); arrow((9.5, 27), (23, 27), BLK); label(13, 27.5, "cell −", BLK)
# system GND
line([(40, 27), (100, 27)], BLK, 1.6); label(62, 27.6, "system GND (VM)", BLK)
arrow((56, 16), (56, 42), BLU, 1.6); label(57, 30, "gate", BLU, ha="left")
# SYS and D1
line([(64, 49), (88, 49)]); label(76, 46.3, "SYS", va="top")
arrow((74.5, 49), (74.5, 52), RED, 1.6)
line([(74.5, 60), (74.5, 70)], RED, 1.6)
line([(66, 70), (88, 70)]); label(80, 70.6, "5V pin")
arrow((88, 70), (66, 70))

# ---- SuperMini ----
ax.add_patch(FancyBboxPatch((86, 14), 50, 66, boxstyle="round,pad=0.6", fc="#f4fbf4", ec="#2a6a2a", lw=1.6, ls="--"))
ax.text(111, 79.2, "ESP32-S3 SuperMini (hand-soldered)", ha="center", va="top", fontsize=10.5, weight="bold", color="#2a6a2a")
box(90, 65, 14, 9, "USB-C", ["5 V in"], "#ffffff")
box(108, 65, 14, 9, "TP4054", ["100 mA"], "#ffffff")
box(90, 44, 14, 9, "B+ pad", ["= SYS"], "#ffffff")
box(108, 44, 14, 9, "BAT60B", ["B+ -> VBUS"], "#ffffff")
box(124, 44, 10, 9, "ME6217", ["LDO"], "#ffffff")
box(102, 18, 26, 10, "ESP32-S3", ["GPIO 1-13, TX/RX"], "#ffffff")
line([(97, 60), (129, 60)]); label(131, 59.3, "VBUS", ha="left", va="bottom")
arrow((97, 65), (97, 60.4)); line([(88, 70), (90, 70)])
arrow((115, 60), (115, 65))
arrow((108, 68), (101, 53), RED, 1.8); label(102.5, 59.6, "charges", rot=64)
arrow((104, 48.5), (108, 48.5))
arrow((115, 53), (115, 59.6))
arrow((129, 60), (129, 53))
arrow((129, 44), (122, 28)); label(127.5, 34, "3V3", ha="left")
arrow((88, 49), (90, 49))
line([(100, 27), (102, 23)], BLK, 1.6)

# ---- right side ----
box(140, 52, 20, 22, "HX711 + pads", ["load cell, OLED,", "touch x2, spare"], "#eef")
box(140, 18, 20, 26, "GPIO signals", ["VBAT -> IO7", "USB sense -> IO3", "CHRG -> IO2", "STDBY -> IO10", "switch -> IO12"], "#eef")
arrow((134, 50), (140, 62)); label(137, 57.5, "3V3", ha="right")
arrow((128, 23), (140, 30), BLU, 1.6)

ax.text(81, 1.0, "Switch OFF: cell isolated from the SuperMini (≈ 7 µA), U2 still charges from USB.   Switch ON: both chargers in "
        "parallel (230 / 480 mA).   On battery: cell -> Q1 -> Q2 -> B+ -> BAT60B ∥ SS34 -> VBUS -> LDO -> 3V3.",
        ha="center", fontsize=8.4, color="#a00")
plt.savefig("img/stage2_block_diagram.png", bbox_inches="tight", facecolor="white")
print("ok")
