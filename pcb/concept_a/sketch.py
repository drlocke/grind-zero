"""GRIND ZERO - stage 1 concept: true-scale sketch of PCB, battery bay and pod interior.

All coordinates in mm, same system as cad/pod/grindzero_v23.scad:
x along the scale (plate left, pod right), y front (-0.7) to back (100.25), z from the table (base underside = 0).
Values marked ASSUMED are concept placeholders that stage 2/3 replaces with datasheet footprints.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch
from pathlib import Path

OUT = Path(__file__).parent

# ---- enclosure (from grindzero_v23.scad) ----
POD_O = (51.325, -0.7, 97.325, 100.25)
POD_I = (53.325, 1.3, 95.325, 98.25)
RING_W = 2.0                      # labyrinth upstand inside the lid walls, z 1.6 .. 4.6 (offset 0.15 .. 2.15 from the inner wall)
FLOOR, LID_IN, TOP = 1.6, 12.1, 13.7
DOMES = [(55.625, 3.6), (93.025, 3.6), (55.625, 96.0), (93.025, 96.0), (93.025, 58.0), (93.025, 80.5)]
WBOSS = [(55.725, 24.5), (55.725, 50.0)]
POST_D = 5.6                      # base posts under the lid domes, up to z 4.5
TOUCH = [(63.325, 17.0), (85.325, 17.0)]   # T, power
TP_OUT = (15.5, 19.5)             # touch pocket incl. walls, walls reach down to z 9.1
DISP_PCB = (57.825, 34.0, 95.825, 46.0)   # display PCB, z 10.3 .. 11.3
CLAMP = (60.3, 31.8, 92.7, 48.2)  # display clamp frame z 8.7 .. 10.3 (approx. from oled_clamp())
CLAMP_SCREWS = [(74.325, 30.2), (74.325, 49.8)]  # M2 DIN 912 heads hang down to z 6.7 (d 3.8)
CABLE_Y = 44.0                    # load-cell cable enters through the left pod wall
PLATE_X = 50.125
STRUTS = [(11.0, 58.5, "front strut, now ends x 58.5 z 4.2"), (38.5, 56.0, "middle strut, ends x 56.0 z 6.0"), (89.5, 54.0, "rear strut")]
STRUT_CUT = 55.4                  # concept: base struts end at the labyrinth ring (x <= 55.4) -> clear of the PCB
FEET = [(62.5, 6.8), (62.5, 50.125), (62.5, 93.4), (91.0, 11.5), (91.0, 38.0), (91.0, 89.0)]   # foot recesses d 8.4 on the underside
DISP_POCKET = (95.325, 33.7, 95.925, 46.3)   # pocket in the right wall for the display pin end, z 8.0 .. 11.6
PCB_SCREWS = [(58.3, 31.0), (90.2, 44.3), (90.2, 17.5)]   # 3x M2x3 DIN 912 into ring-tied posts (rev. C7)

# ---- proposed electronics (concept) ----
PCB_Z0, PCB_T = 3.2, 1.0          # PCB on 1.6 mm posts above the floor, 1.0 mm thick
PCB = [(56.1, 8.85), (92.5, 8.85),                                          # front edge = antenna start (antenna overhangs, no board below)
       (92.5, 20.5), (95.0, 20.5), (95.0, 36.0), (92.5, 36.0),            # tab for USB-C + side-view charge LED (ring cut there)
       (92.5, 46.5), (56.1, 46.5), (56.1, 27.7), (58.9, 27.7), (58.9, 21.3), (56.1, 21.3)]   # width 36.4 (review C: >= 0.6 mm to the ring)
MODULE = (66.6, 3.8, 82.0, 24.3)  # ESP32-S3-MINI-1-N8 15.4 x 20.5 x 2.4, antenna end at the front edge; MINI-1U (15.4 x 15.4) fits the same pads
ANT_LEN = 5.05                    # antenna area, MINI-1 datasheet v1.7 fig. 11-1; must overhang the board edge
USB = (88.975, 21.53, 96.325, 30.47)  # C2765186: 7.35 x 8.94 x 3.16, front 1.0 mm behind the outer face (x 96.325), y 26
JST = (79.0, 42.0, 87.5, 46.0)    # battery solder pads BAT+ / BAT- (JST-PH SMD is 5.5 mm tall -> does not fit under clamp/touch)
BLOCKS = {                        # rough placement zones, not footprints
    "Charger +\npower path": (79.5, 26.0, 88.3, 34.5),
    "Protection\n+ rev. pol.": (74.5, 37.5, 81.5, 41.5),
    "LDO": (66.6, 25.5, 72.0, 30.0),
    "Fuel\ngauge": (82.5, 35.2, 88.3, 41.5),
    "HX711 +\nAVDD": (60.0, 31.0, 70.0, 42.0),
}
PADS = {                          # hand-solder pad groups (>= 1.5 x 2 mm each)
    "LOAD CELL\nE+ E- A- A+": (56.4, 36.0, 59.5, 46.0),
    "TOUCH T\nV G IO": (60.0, 10.0, 65.5, 14.5),
    "TOUCH P\nV G IO": (84.0, 10.0, 89.0, 14.5),
    "OLED\nV G SDA SCL": (89.3, 32.5, 92.2, 41.5),
    "SW\nON C OFF": (70.5, 42.0, 77.5, 46.0),
    "NTC\n(opt.)": (60.5, 43.0, 64.5, 46.0),
    "UART +\nspare GPIO": (59.3, 15.5, 65.8, 20.8),
    "BOOT": (59.3, 21.6, 64.4, 26.7),
    "RESET": (72.6, 24.9, 77.7, 30.0),
}
BAY = (56.0, 52.9, 88.3, 98.0)    # battery bay 32.3 x 45.1, rear ring cut; rear corners limited by the corner domes (x 58.6..88.3 for y > 93)
CELL_803040 = (58.0, 53.0, 88.0, 93.0, "803040 body 30 x 40 x 8; PCM front: <= 4.8 mm tall, x > 59.2, else cell+PCM <= 40.5 mm")
CELL_ECIG = (63.6, 52.95, 80.6, 97.95, "current cell 17 x 45 x 7 incl. tabs")
SWITCH = (90.6, 64.95, 94.2, 73.55)  # SS12D00G2 lying, lever down through the floor (as today); pocket wall x 88.45..90.6 (bay edge 88.3)


def rect(ax, r, **kw):
    x0, y0, x1, y1 = r[:4]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **kw))


def top_view(ax):
    ax.set_title("Top view (lid removed)  -  scale 1:1 grid 5 mm", fontsize=11, loc="left")
    rect(ax, POD_O, fc="#d9d9d9", ec="k", lw=1.2)
    rect(ax, POD_I, fc="white", ec="k", lw=0.8)
    x0, y0, x1, y1 = POD_I
    ring = Polygon([(x0 + .15, y0 + .15), (x1 - .15, y0 + .15), (x1 - .15, y1 - .15), (x0 + .15, y1 - .15)], closed=True,
                   fill=False, ec="#9ab", lw=4.5, alpha=.6)
    ax.add_patch(ring)
    ax.axvline(PLATE_X, color="#888", ls="-", lw=2)
    ax.text(PLATE_X - 0.6, 60, "alu plate edge x 50.1", rotation=90, ha="right", va="center", fontsize=7, color="#555")
    ax.annotate("load-cell cable in", (53.3, CABLE_Y), (44.0, CABLE_Y + 7), fontsize=7, arrowprops=dict(arrowstyle="->"))
    for p in DOMES + WBOSS:
        ax.add_patch(Circle(p, POST_D / 2, fc="#bbb", ec="k", lw=.6))
    for y, xe, lab in STRUTS:
        rect(ax, (51.325, y - 1.0, xe, y + 1.0), fc="#e57373", ec="r", lw=.6, alpha=.5)
        rect(ax, (51.325, y - 1.0, min(xe, STRUT_CUT), y + 1.0), fc="#9e9e9e", ec="k", lw=.6)
    ax.text(44.0, 13.0, "struts: red part\nremoved (end at\nring x 55.4)", fontsize=6, color="r")
    for f in FEET:
        ax.add_patch(Circle(f, 4.2, fill=False, ec="#795548", ls=":", lw=1))
    ax.text(97.8, 38.0, "foot recesses\n(underside)", fontsize=6, color="#795548")
    rect(ax, DISP_POCKET, fc="#90caf9", ec="b", lw=.6)
    for p in PCB_SCREWS:
        ax.add_patch(Circle(p, 1.9, fc="#fff", ec="#1b5e20", lw=1.2))
        ax.add_patch(Circle(p, 0.6, fc="#1b5e20"))
    # battery bay and cells
    rect(ax, BAY, fc="#fff6d5", ec="#b8860b", lw=1, ls="--")
    rect(ax, CELL_803040, fc="none", ec="#b8860b", lw=1.4)
    rect(ax, CELL_ECIG, fc="none", ec="#d2691e", lw=1.4, ls=(0, (4, 2)))
    ax.text(74.5, 94.6, CELL_803040[4], ha="center", fontsize=6.5, color="#8b6508")
    ax.text(74.5, 56.0, CELL_ECIG[4], ha="center", fontsize=6.5, color="#a0522d")
    ax.text(74.5, 75, "BATTERY BAY\n32.3 x 45.1, free height 8.7\n(lid ribs at z >= 10.3\n+ foam pad)", ha="center", va="center", fontsize=8, color="#8b6508")
    rect(ax, SWITCH, fc="#cde", ec="k", lw=.8)
    ax.text(94.4, 75.3, "SS12D00G2\n(lever down)", fontsize=6, ha="right")
    # PCB
    ax.add_patch(Polygon(PCB, closed=True, fc="#2e7d32", ec="#1b5e20", lw=1.2, alpha=.35))
    ax.text(58.2, 16.0, "PCB 36.4 x 37.65 mm, 1.0 mm, z 3.2..4.2", fontsize=6.3, color="#1b5e20")
    rect(ax, MODULE, fc="#cfd8dc", ec="k", lw=1)
    rect(ax, (MODULE[0], MODULE[1], MODULE[2], MODULE[1] + ANT_LEN), fc="#ffcdd2", ec="r", lw=1, hatch="///")
    ax.text((MODULE[0] + MODULE[2]) / 2, MODULE[1] + ANT_LEN / 2, "antenna", ha="center", va="center", fontsize=7, color="r")
    ax.text((MODULE[0] + MODULE[2]) / 2, 16, "ESP32-S3\nMINI-1", ha="center", va="center", fontsize=8)
    rect(ax, USB, fc="#b0bec5", ec="k", lw=1)
    ax.text(92.65, 26, "USB-C", rotation=90, ha="center", va="center", fontsize=7)
    rect(ax, JST, fc="#fff", ec="k", lw=1)
    ax.text(83.5, 44.2, "BAT+  BAT-\npads", ha="center", va="center", fontsize=6.5)
    for name, r in BLOCKS.items():
        rect(ax, r, fc="#e8f5e9", ec="#2e7d32", lw=.8, ls=":")
        ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, name, ha="center", va="center", fontsize=6.3)
    for name, r in PADS.items():
        rect(ax, r, fc="#ffe082", ec="#c79100", lw=.8)
        ax.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, name, ha="center", va="center", fontsize=5.2)
    # things above the PCB (dashed outlines)
    for c in TOUCH:
        rect(ax, (c[0] - TP_OUT[0] / 2, c[1] - TP_OUT[1] / 2, c[0] + TP_OUT[0] / 2, c[1] + TP_OUT[1] / 2), fill=False, ec="m", ls="--", lw=1)
    ax.text(TOUCH[0][0], 25.3, "touch pocket z>=9.1", ha="center", fontsize=6, color="m")
    rect(ax, DISP_PCB, fill=False, ec="b", ls="--", lw=1)
    rect(ax, CLAMP, fill=False, ec="c", ls=":", lw=1)
    ax.text(DISP_PCB[2] - 0.5, DISP_PCB[3] + 0.5, "display PCB z 10.3 / clamp z>=8.7", ha="right", fontsize=6, color="b")
    for p in CLAMP_SCREWS:
        ax.add_patch(Circle(p, 1.9, fill=False, ec="c", lw=1.2))
    ax.text(76.6, 29.0, "M2 head\nz>=6.7", fontsize=5.5, color="teal")
    rect(ax, (93.6, 32.35, 94.7, 35.45), fc="r", ec="k", lw=.5)   # side-view LED land 3.10 x 1.10 (rotated), centre y 33.9
    ax.annotate("side-view charge LED -> light hole\nd 1.2 at y 33.9 (teardrop, stage 5)", (95.6, 33.9), (98.2, 40.5), fontsize=6, color="r", arrowprops=dict(arrowstyle="->", color="r"))
    ax.annotate("USB-C U-slot, y 26 (was 17)\nbase tongue closes it below", (97.3, 26), (98.3, 16), fontsize=7, arrowprops=dict(arrowstyle="->"))
    ax.annotate("antenna faces front wall", (74.3, 1.3), (60, -5.5), fontsize=7, color="r", arrowprops=dict(arrowstyle="->", color="r"))
    ax.set_xlim(42, 104)
    ax.set_ylim(-8, 102)
    ax.set_aspect("equal")
    ax.set_xticks(range(45, 101, 5))
    ax.set_yticks(range(0, 101, 5))
    ax.grid(alpha=.25)
    ax.set_xlabel("x [mm]")
    ax.set_ylabel("y [mm]  (front = 0)")


def section_y(ax):
    """Section along y at x = 74.3 (module, clamp screws, battery)."""
    ax.set_title("Schematic stack-up along y (not a true section; touch pocket shown for height only)", fontsize=10, loc="left")
    ax.add_patch(Rectangle((-0.7, 0), 100.95, FLOOR, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((-0.7, LID_IN), 100.95, TOP - LID_IN, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((-0.7, FLOOR), 2.0, LID_IN - FLOOR, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((98.25, FLOOR), 2.0, LID_IN - FLOOR, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((1.45, FLOOR), RING_W, 3.0, fc="#9ab", ec="k", lw=.5))
    ax.add_patch(Rectangle((8.85, PCB_Z0), 46.5 - 8.85, PCB_T, fc="#2e7d32", ec="k"))
    ax.add_patch(Rectangle((3.8, PCB_Z0 + PCB_T), 20.5, 2.4, fc="#cfd8dc", ec="k"))
    ax.add_patch(Rectangle((3.8, PCB_Z0 + PCB_T), ANT_LEN, 2.4, fc="#ffcdd2", ec="r", hatch="///"))
    for c in TOUCH[:1]:
        ax.add_patch(Rectangle((c[1] - TP_OUT[1] / 2, 9.1), TP_OUT[1], LID_IN - 9.1, fc="#f3d6f3", ec="m"))
    ax.add_patch(Rectangle((34.0, 10.3), 12.0, 1.0, fc="#90caf9", ec="b"))
    ax.add_patch(Rectangle((31.8, 8.7), 48.2 - 31.8, 1.6, fill=False, ec="c", ls=":"))
    for p in CLAMP_SCREWS:
        ax.add_patch(Rectangle((p[1] - 1.9, 6.7), 3.8, 2.0, fc="c", ec="k", lw=.5))
    ax.add_patch(Rectangle((53.0, FLOOR), 40.0, 8.0, fc="#fff6d5", ec="#b8860b", lw=1.2))
    ax.text(73, 5.6, "803040, 8 mm on the floor", ha="center", fontsize=7)
    ax.text(14, 7.2, "module 2.4", ha="center", fontsize=6.5)
    ax.text(40, 4.9, "PCB z 3.2..4.2", ha="center", fontsize=6.5, color="w")
    for z, lab in [(FLOOR, "floor 1.6"), (6.7, "clamp screw 6.7"), (8.7, "clamp 8.7"), (9.1, "touch 9.1"), (LID_IN, "lid 12.1")]:
        ax.axhline(z, color="#999", lw=.5, ls="--")
        ax.text(101, z, lab, fontsize=6, va="center")
    ax.set_xlim(-3, 113)
    ax.set_ylim(-0.5, 14.5)
    ax.set_aspect("equal")
    ax.set_xlabel("y [mm]")
    ax.set_ylabel("z")


def section_x(ax):
    """Section along x at y = 26 (USB-C receptacle)."""
    ax.set_title("Schematic stack-up along x at the USB-C (not a true section)", fontsize=10, loc="left")
    ax.add_patch(Rectangle((51.325, 0), 46, FLOOR, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((51.325, LID_IN), 46, TOP - LID_IN, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((51.325, FLOOR), 2.0, LID_IN - FLOOR, fc="#d9d9d9", ec="k"))
    zc = PCB_Z0 + PCB_T + 3.16 / 2
    ax.add_patch(Rectangle((95.325, FLOOR), 2.0, zc - 3.6 - FLOOR, fc="#bcaaa4", ec="k"))   # base tongue z 1.6-2.18 closes the U-slot below the TPU cap
    ax.text(98, 1.0, "base tongue z 1.6-2.18", fontsize=6)
    ax.add_patch(Rectangle((95.325, zc + 3.6), 2.0, LID_IN - zc - 3.6, fc="#d9d9d9", ec="k"))
    ax.add_patch(Rectangle((96.325, zc - 3.6), 1.0, 7.2, fc="#c5e1a5", ec="g", lw=.8))
    ax.text(98, zc, "TPU cap", fontsize=6, va="center")
    ax.add_patch(Rectangle((56.1, PCB_Z0), 95.0 - 56.1, PCB_T, fc="#2e7d32", ec="k"))
    ax.add_patch(Rectangle((88.975, PCB_Z0 + PCB_T), 7.35, 3.16, fc="#b0bec5", ec="k"))
    ax.add_patch(Rectangle((57.825, 10.3), 38.0, 1.0, fc="#90caf9", ec="b"))
    ax.add_patch(Rectangle((60.3, 8.7), 32.4, 1.6, fill=False, ec="c", ls=":"))
    ax.add_patch(Rectangle((60.0, PCB_Z0 + PCB_T), 10.0, 1.75, fc="#ddd", ec="k", lw=.5))
    ax.text(65, 6.6, "HX711", ha="center", fontsize=6.5)
    ax.text(92.6, 8.0, "USB-C", ha="center", fontsize=6.5)
    ax.text(77, 9.3, "display clamp", ha="center", fontsize=6.5, color="teal")
    ax.text(73, 11.4, "display PCB", ha="center", fontsize=6.5, color="b")
    ax.text(52, zc, f"opening centre z {zc:.2f}", fontsize=6.5, va="center")
    ax.set_xlim(50, 104)
    ax.set_ylim(-0.5, 14.5)
    ax.set_aspect("equal")
    ax.set_xlabel("x [mm]")


if __name__ == "__main__":
    fig = plt.figure(figsize=(13, 17))
    gs = fig.add_gridspec(3, 1, height_ratios=[7.4, 1.25, 1.25])
    top_view(fig.add_subplot(gs[0]))
    section_y(fig.add_subplot(gs[1]))
    section_x(fig.add_subplot(gs[2]))
    fig.suptitle("GRIND ZERO PCB concept (stage 1, rev. C10) - pod interior, true scale (ring drawn closed; cuts/lowered parts per REPORT section 5)", fontsize=13, x=0.02, y=0.995, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(OUT / "concept_layout.png", dpi=130)
    print("written", OUT / "concept_layout.png")
