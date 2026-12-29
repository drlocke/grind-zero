"""Variant C, stage 4: plot the CPL (JLC placement file) over the pads -> img/stage4_cpl_check.png.

Each assembled part: pads (pin 1 red), the CPL centre (cross) and an arrow for the CPL rotation (0 deg = +X, CCW).
The table below the plot lists the polarised parts with the net on pin 1, for the check in the JLC preview
(JLC's library parts may have another zero orientation than KiCad's footprints).
Frames: CPL Mid X/Y = KiCad page mm with Y up; the plot uses the enclosure frame (y = 100 + CPL Y).
"""
import csv
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FAB = os.path.join(HERE, "..", "fab_c")
POLAR = ["U1", "U2", "U3", "U4", "U5", "U6", "U7", "Q1", "Q2", "Q3", "Q4", "Q5", "D1", "D2", "D3"]


def main():
    D = json.load(open(os.path.join(HERE, "checks", "stage3_placement.json")))
    fps = {f["ref"]: f for f in D["fps"]}
    cpl = list(csv.DictReader(open(os.path.join(FAB, "grindzero_c_cpl_jlc.csv"))))
    fig, ax = plt.subplots(figsize=(12, 15))
    ax.add_patch(Polygon(D["outline"], closed=True, fc="#e8f5e9", ec="k", lw=1.2))
    for f in D["fps"]:
        for p in f.get("pads", []):
            if p["layer"] not in ("F", "*"):
                continue
            ax.add_patch(Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"], fc="#cfd8dc", ec="none"))
    lines = []
    for r in cpl:
        ref = r["Designator"]
        x, y, rot = float(r["Mid X"][:-2]), 100 + float(r["Mid Y"][:-2]), float(r["Rotation"])
        f = fps[ref]
        for p in f["pads"]:
            ax.add_patch(Rectangle((p["x"] - p["w"] / 2, p["y"] - p["h"] / 2), p["w"], p["h"],
                                   fc="#d32f2f" if p["num"] == "1" else "#ffb300", ec="k", lw=.3))
        ax.plot(x, y, "+", color="#1a237e", ms=7, mew=1.2)
        a = math.radians(rot)
        ax.annotate("", xy=(x + 1.3 * math.cos(a), y + 1.3 * math.sin(a)), xytext=(x, y),
                    arrowprops=dict(arrowstyle="->", color="#1a237e", lw=1))
        ax.text(x, y - 1.0, ref, fontsize=6.5, ha="center", va="top", color="#1a237e", weight="bold")
        if abs(x - f["x"]) > 0.01 or abs(y - f["y"]) > 0.01:
            lines.append(f"{ref}: CPL ({x:.2f}, {y:.2f}) vs board ({f['x']:.2f}, {f['y']:.2f}) MISMATCH")
        if ref in POLAR:
            p1 = [p for p in f["pads"] if p["num"] == "1"][0]
            side = ("left" if p1["x"] < f["x"] - 0.2 else "right" if p1["x"] > f["x"] + 0.2 else "") + \
                   (" bottom" if p1["y"] < f["y"] - 0.2 else " top" if p1["y"] > f["y"] + 0.2 else "")
            lines.append(f"{ref:3s} rot {rot:5.1f}  pin 1 = {p1['net']:8s} at {side.strip() or 'centre'} of the part "
                         f"(top view)")
    ax.set_xlim(54, 98)
    ax.set_ylim(1, 58)
    ax.set_aspect("equal")
    ax.grid(alpha=.2)
    ax.set_title("GRIND ZERO C stage 4 - CPL check (top view, enclosure frame): pin 1 red, + = CPL centre, "
                 "arrow = CPL rotation", fontsize=10, loc="left")
    fig.text(0.02, 0.01, "\n".join(lines), family="monospace", fontsize=8, va="bottom")
    fig.subplots_adjust(bottom=0.17)
    fig.savefig(os.path.join(HERE, "img", "stage4_cpl_check.png"), dpi=110, bbox_inches="tight")
    print("\n".join(lines))
    if any("MISMATCH" in s for s in lines):
        raise SystemExit("CPL position mismatch")


if __name__ == "__main__":
    main()
