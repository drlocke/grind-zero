"""Variant C copy of pcb/design_b/plot_board.py. Plot the stage 3 placement (courtyards, pads coloured by net class, ratsnest, keep-outs) from
checks/stage3_placement.json, in the enclosure frame (top view). Also reports courtyard overlaps and
parts outside the board outline. Run with the project venv (.venv/bin/python plot_board.py [out.png]).
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Circle, Polygon        # noqa: E402
from shapely.geometry import Point, Polygon as SPoly  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "checks", "stage3_placement.json")))
POWER = {"GND", "VBUS", "VSYS", "BPLUS", "3V3", "V3V3_LDO", "BAT_P", "BAT_N", "AVDD"}
ANTENNA = (65.5, 2.4, 84.5, 9.0)               # WROOM-02 antenna (x 66-84, y 2.9-9.0, beyond the board edge) + 0.5 mm
DOMES = [(55.625, 3.6), (93.025, 3.6), (55.625, 96.0), (93.025, 96.0), (93.025, 58.0), (93.025, 80.5)]   # lid screw domes d 5.2
WBOSS = [(55.725, 24.5), (55.725, 50.0)]       # wall bosses d 5.2 (lid, z >= 4.8); base posts below them d 5.6 up to z 4.5
POST_R, COLLAR_R, POST_GAP = 2.8, 3.2, 0.3     # base post, counterbore collar d 6.4 up to z 2.8 (PCB underside z 2.7)
BATTERY = (56.825, 57.7, 86.825, 97.7)         # 803040 cell moved to the back (stage 5)
HEAD_R = 1.9 + 0.3     # DIN 912 head radius + clearance (keep-out for parts, not for traces)


def mst(points):
    """Prim's MST over pad positions -> list of segments."""
    if len(points) < 2:
        return []
    inside, rest, segs = [points[0]], points[1:], []
    while rest:
        best = None
        for a in inside:
            for b in rest:
                d = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                if best is None or d < best[0]:
                    best = (d, a, b)
        segs.append((best[1], best[2]))
        inside.append(best[2])
        rest.remove(best[2])
    return segs


def main(out):
    board = SPoly(D["outline"])
    nets = {}
    fig, ax = plt.subplots(figsize=(15, 15))
    ax.add_patch(Polygon(D["outline"], closed=True, fc="#e8f5e9", ec="k", lw=1.5))
    x0, y0, x1, y1 = ANTENNA
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#ffcdd2", ec="r", hatch="///", alpha=.4))
    ax.plot([54, 98], [1.3, 1.3], color="#795548", lw=2)                                       # front wall (inner)
    ax.plot([95.325, 95.325], [1.3, 60], color="#795548", lw=2)                                # right wall (inner)
    ax.plot([97.325, 97.325], [1.3, 60], color="#795548", lw=1, ls=":")                        # right wall (outer)
    ax.add_patch(plt.Rectangle((94.325, 33.7), 1.6, 12.6, fc="#b0bec5", ec="#455a64", alpha=.6))  # OLED pin-end pocket, z 8.0-11.6
    ax.add_patch(plt.Rectangle((95.325, 13.25), 2.0, 12.5, fc="none", ec="#2e7d32", lw=1.2))     # USB-C opening (stage 5)
    ax.add_patch(plt.Rectangle((95.325, 27.7), 2.0, 4.6, fc="none", ec="#6a1b9a", lw=1.2))       # switch lever slot (stage 5)
    for c in DOMES + WBOSS:
        ax.add_patch(Circle(c, 2.6, fc="#d7ccc8", ec="#5d4037", lw=.8))
    for c in WBOSS:
        ax.add_patch(Circle(c, COLLAR_R, fill=False, ec="#5d4037", lw=.8, ls="--"))
    x0, y0, x1, y1 = BATTERY
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#ffe0b2", ec="#ef6c00", lw=1, alpha=.5))
    ax.text(72, 59.2, "cell 803040 (moved back, stage 5)", ha="center", fontsize=8, color="#ef6c00", clip_on=True)
    for bx0, by0, bx1, by1 in ((55.575, 7.25, 71.075, 26.75), (77.575, 7.25, 93.075, 26.75)):
        ax.add_patch(plt.Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fill=False, ec="#ff9800", lw=.8, ls="-."))  # touch pockets
    ax.add_patch(plt.Rectangle((60.3, 31.8), 32.4, 16.4, fill=False, ec="teal", lw=.8, ls="-."))           # display clamp frame
    for ref, x, y in D["holes"]:
        ax.add_patch(Circle((x, y), HEAD_R, fc="#ffe0b2", ec="#e65100", lw=1))
        ax.add_patch(Circle((x, y), 1.1, fc="w", ec="k"))
    for cy in (30.2, 49.8):
        ax.add_patch(Circle((74.325, cy), 1.9, fill=False, ec="teal", ls="--"))        # clamp screw heads above (z >= 6.7)
    polys, problems = {}, []
    for c in WBOSS:
        d = board.exterior.distance(Point(c))
        print(f"wall post {c}: board edge {d:.2f} mm from the centre (collar r {COLLAR_R} + {POST_GAP} required)")
        if d < COLLAR_R + POST_GAP - 1e-6:
            problems.append(f"board edge {d:.2f} mm from wall post {c}")
    for fp in D["fps"]:
        if fp["ref"].startswith("H"):
            continue
        poly = SPoly(fp["courtyard"]).buffer(0)
        for p in fp["pads"]:          # courtyard must cover the pads (some EasyEDA courtyards cover the body only)
            poly = poly.union(SPoly([(p["x"] - p["w"] / 2 - .1, p["y"] - p["h"] / 2 - .1), (p["x"] + p["w"] / 2 + .1, p["y"] - p["h"] / 2 - .1),
                                     (p["x"] + p["w"] / 2 + .1, p["y"] + p["h"] / 2 + .1), (p["x"] - p["w"] / 2 - .1, p["y"] + p["h"] / 2 + .1)]))
        poly = poly.minimum_rotated_rectangle
        side = fp.get("side", "F")
        polys[fp["ref"]] = (poly, side)
        ax.add_patch(Polygon(list(poly.exterior.coords), closed=True, fill=False, ec="#555" if side == "F" else "#8e24aa",
                             lw=.6, ls="-" if side == "F" else "--"))
        ax.text(fp["x"], fp["y"], fp["ref"], ha="center", va="center", fontsize=6.5, clip_on=True,
                color="#0d47a1" if side == "F" else "#8e24aa", weight="bold")
        if fp["ref"] == "U6":
            if not poly.difference(SPoly([(60, 0), (90, 0), (90, 9.25), (60, 9.25)])).within(board.buffer(-0.2)):
                problems.append("U6 body (without antenna) outside the board")
        elif not poly.within(board.buffer(-0.2)) and fp["ref"] not in ("J1", "SW1"):
            problems.append(f"{fp['ref']} courtyard closer than 0.2 mm to / outside the board edge")
        for ref, x, y in D["holes"]:
            if poly.intersects(Point(x, y).buffer(HEAD_R)):
                problems.append(f"{fp['ref']} in screw head keep-out {ref}")
        ax0, ay0, ax1, ay1 = ANTENNA
        if fp["ref"] != "U6" and poly.intersects(SPoly([(ax0, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)])):
            problems.append(f"{fp['ref']} in the antenna keep-out")
        for p in fp["pads"]:
            if side == "B":
                ax.add_patch(plt.Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fill=False, ec="#8e24aa", ls="--"))
                if p["net"]:
                    nets.setdefault(p["net"], []).append((p["x"], p["y"]))
                continue
            col = "#c62828" if p["net"] in POWER else ("#333" if p["net"] == "" else "#f9a825")
            if p["net"] == "GND":
                col = "#1565c0"
            ax.add_patch(plt.Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fc=col, ec="none", alpha=.85))
            if p["net"]:
                nets.setdefault(p["net"], []).append((p["x"], p["y"]))
    refs = list(polys)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if polys[a][1] != polys[b][1]:
                continue      # top and bottom side do not collide (bottom pads under the module are intended)
            inter = polys[a][0].intersection(polys[b][0]).area
            if inter > 0.01:
                problems.append(f"courtyard overlap {a}/{b} {inter:.2f} mm2")
    total = 0.0
    for n, pts in nets.items():
        if n == "GND" or ROUTED:
            continue                 # GND by pour/vias, not drawn
        for a, b in mst(pts):
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#7b1fa2" if n not in POWER else "#c62828", lw=.5, alpha=.7)
            total += ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
    rpath = os.path.join(HERE, "checks", "stage3_routing.json")
    if ROUTED and os.path.exists(rpath):
        R = json.load(open(rpath))
        col = {"F": "#d32f2f", "In1": "#9e9e9e", "In2": "#2e7d32", "B": "#1976d2"}
        for x0, y0, x1, y1, w, layer, net in R["tracks"]:
            ax.plot([x0, x1], [y0, y1], color=col.get(layer, "k"), lw=w * 7.5, alpha=.65, solid_capstyle="round")
        for x, y, net in R["vias"]:
            ax.add_patch(Circle((x, y), 0.3, fc="#ffd54f", ec="k", lw=.3))
    if ZOOM:
        ax.set_xlim(ZOOM[0], ZOOM[2])
        ax.set_ylim(ZOOM[1], ZOOM[3])
    else:
        ax.set_xlim(53, 99)
        ax.set_ylim(0, 61)
    ax.set_aspect("equal")
    ax.grid(alpha=.2)
    what = ("routing (red F.Cu, blue B.Cu, yellow vias)" if ROUTED
            else f"placement - ratsnest {total:.0f} mm without GND")
    ax.set_title(f"GRIND ZERO C stage 3 {what} (top view, enclosure frame), {len(problems)} placement problems",
                 fontsize=10, loc="left")
    fig.savefig(out, dpi=110, bbox_inches="tight")
    print("\n".join(problems) if problems else "no placement problems")
    print(f"ratsnest length (no GND): {total:.0f} mm")


ZOOM = None
for a in list(sys.argv):
    if a.startswith("--zoom="):
        ZOOM = [float(v) for v in a[7:].split(",")]
        sys.argv.remove(a)
ROUTED = "--routed" in sys.argv
if ROUTED:
    sys.argv.remove("--routed")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "img", "stage3_placement.png"))
