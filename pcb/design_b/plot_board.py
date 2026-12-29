"""Variant B copy of pcb/design/plot_board.py. Plot the stage 3 placement (courtyards, pads coloured by net class, ratsnest, keep-outs) from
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
POWER = {"GND", "VBUS", "SYS", "BPLUS", "3V3", "BAT_P", "BAT_N", "AVDD"}
SUPERMINI = (70.9, 17.0, 94.4, 35.0)          # SuperMini PCB outline (enclosure frame)
ANTENNA = (68.0, 22.5, 76.5, 33.2)             # copper keep-out around the SuperMini ceramic antenna (x 71-72.7, y 25.5-31 from the photo)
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
    x0, y0, x1, y1 = SUPERMINI
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#2e7d32", lw=1.6, ls="--"))
    ax.add_patch(plt.Rectangle((89.1, 21.5), 7.3, 9.0, fill=False, ec="#2e7d32", lw=1.0, ls=":"))   # USB-C body (approx.)
    x0, y0, x1, y1 = ANTENNA
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#ffcdd2", ec="r", hatch="///", alpha=.4))
    for bx0, by0, bx1, by1 in ((55.575, 7.25, 71.075, 26.75), (77.575, 7.25, 93.075, 26.75)):
        ax.add_patch(plt.Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fill=False, ec="#ff9800", lw=.8, ls="-."))  # touch pockets
    ax.add_patch(plt.Rectangle((60.3, 31.8), 32.4, 16.4, fill=False, ec="teal", lw=.8, ls="-."))           # display clamp frame
    for ref, x, y in D["holes"]:
        ax.add_patch(Circle((x, y), HEAD_R, fc="#ffe0b2", ec="#e65100", lw=1))
        ax.add_patch(Circle((x, y), 1.1, fc="w", ec="k"))
    ax.add_patch(Circle((74.325, 30.2), 1.9, fill=False, ec="teal", ls="--"))          # clamp screw head above (z >= 6.7)
    sm = [f for f in D["fps"] if f["ref"] == "U3"][0]
    for p in sm["pads"]:
        col = "#1565c0" if p["net"] == "GND" else ("#c62828" if p["net"] in POWER else "#f9a825")
        ax.add_patch(plt.Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fc=col, ec="k", lw=.3, alpha=.8))
        if p["net"]:
            nets.setdefault(p["net"], []).append((p["x"], p["y"]))
    polys, problems = {}, []
    for fp in D["fps"]:
        if fp["ref"].startswith("H"):
            continue
        poly = SPoly(fp["courtyard"]).buffer(0)
        for p in fp["pads"]:          # courtyard must cover the pads (some EasyEDA courtyards cover the body only)
            poly = poly.union(SPoly([(p["x"] - p["w"] / 2 - .1, p["y"] - p["h"] / 2 - .1), (p["x"] + p["w"] / 2 + .1, p["y"] - p["h"] / 2 - .1),
                                     (p["x"] + p["w"] / 2 + .1, p["y"] + p["h"] / 2 + .1), (p["x"] - p["w"] / 2 - .1, p["y"] + p["h"] / 2 + .1)]))
        if fp["ref"] == "U3":
            continue      # the SuperMini is drawn as its outline; its pads are wire-soldered from the top
        poly = poly.minimum_rotated_rectangle
        side = fp.get("side", "F")
        polys[fp["ref"]] = (poly, side)
        ax.add_patch(Polygon(list(poly.exterior.coords), closed=True, fill=False, ec="#555" if side == "F" else "#8e24aa",
                             lw=.6, ls="-" if side == "F" else "--"))
        ax.text(fp["x"], fp["y"], fp["ref"], ha="center", va="center", fontsize=6.5,
                color="#0d47a1" if side == "F" else "#8e24aa", weight="bold")
        if not poly.within(board.buffer(-0.2)):
            problems.append(f"{fp['ref']} courtyard closer than 0.2 mm to / outside the board edge")
        for ref, x, y in D["holes"]:
            if poly.intersects(Point(x, y).buffer(HEAD_R)):
                problems.append(f"{fp['ref']} in screw head keep-out {ref}")
        sx0, sy0, sx1, sy1 = SUPERMINI
        if side == "F" and poly.intersects(SPoly([(sx0 + 1.8, sy0 + 1.8), (sx1 - 1.8, sy0 + 1.8), (sx1 - 1.8, sy1 - 1.8), (sx0 + 1.8, sy1 - 1.8)])):
            problems.append(f"{fp['ref']} under the SuperMini (top side must stay free)")
        ax0, ay0, ax1, ay1 = ANTENNA
        if poly.intersects(SPoly([(ax0, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)])):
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
        ax.set_xlim(54, 98)
        ax.set_ylim(2, 49)
    ax.set_aspect("equal")
    ax.grid(alpha=.2)
    what = ("routing (red F.Cu, blue B.Cu, yellow vias)" if ROUTED
            else f"placement - ratsnest {total:.0f} mm without GND")
    ax.set_title(f"GRIND ZERO B stage 3 {what} (top view, enclosure frame), {len(problems)} placement problems",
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
