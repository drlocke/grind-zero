"""Remove small courtyard overlaps from the hand placement in gen_board.py.

Reads checks/stage3_placement.json (written by gen_board.py), pushes movable parts apart along the axis of
least overlap, keeps them 0.25 mm inside the board edge and out of the screw-head keep-outs, snaps moves to
0.05 mm, and writes the new coordinates back into the PLACE table of gen_board.py (the table stays the single
source of truth). Large parts and parts fixed by the enclosure never move.

Run with the project venv; then re-run gen_board.py and plot_board.py.
"""
import json
import os
import re

from shapely.affinity import translate
from shapely.geometry import Point, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
FIXED = {"U6", "J1", "D2", "J5", "J3", "J4", "J2", "J10", "J6", "J7", "J8", "J9", "SW1", "SW2", "U7", "Q9", "R19", "Q8", "R15", "Q7", "R27", "Q6", "Q4", "R24", "R23", "R22", "Q3", "R21", "Q5", "U3", "C7", "C24", "R26", "TP1", "TP2", "TP3", "TP4", "TP5", "JP1", "JP2", "JP3", "JP4", "JP5", "D1", "R1", "U1", "C23", "R2", "U2", "C1", "C22", "R7", "R4", "R5", "Q1", "R6", "C2", "R3", "C3", "C4", "Q2", "C5", "C6", "R12", "R11", "R20", "H1", "H2", "H3"}
GAP = 0.08          # extra clearance between courtyards
EDGE = 0.25
HEAD_R = 2.2


def load():
    d = json.load(open(os.path.join(HERE, "checks", "stage3_placement.json")))
    board = Polygon(d["outline"])
    parts = {}
    for fp in d["fps"]:
        if fp["ref"].startswith("H"):
            continue
        poly = Polygon(fp["courtyard"]).buffer(0)
        for p in fp["pads"]:
            poly = poly.union(Polygon([(p["x"] - p["w"] / 2 - .1, p["y"] - p["h"] / 2 - .1), (p["x"] + p["w"] / 2 + .1, p["y"] - p["h"] / 2 - .1),
                                       (p["x"] + p["w"] / 2 + .1, p["y"] + p["h"] / 2 + .1), (p["x"] - p["w"] / 2 - .1, p["y"] + p["h"] / 2 + .1)]))
        if fp["ref"] not in ("U6", "J1"):
            poly = poly.minimum_rotated_rectangle
        parts[fp["ref"]] = dict(poly=poly, side=fp.get("side", "F"), dx=0.0, dy=0.0)
    return d, board, parts


def run(iters=150):
    d, board, parts = load()
    inner = board.buffer(-EDGE)
    heads = [Point(x, y).buffer(HEAD_R) for _, x, y in d["holes"]]
    refs = list(parts)

    def cur(r):
        return translate(parts[r]["poly"], parts[r]["dx"], parts[r]["dy"])

    for it in range(iters):
        moved = 0
        for i, a in enumerate(refs):
            for b in refs[i + 1:]:
                if parts[a]["side"] != parts[b]["side"]:
                    continue      # top and bottom parts never collide
                pa, pb = cur(a).buffer(GAP / 2), cur(b).buffer(GAP / 2)
                if not pa.intersects(pb) or pa.intersection(pb).area < 1e-4:
                    continue
                ax0, ay0, ax1, ay1 = pa.bounds
                bx0, by0, bx1, by1 = pb.bounds
                ox, oy = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
                ca, cb = pa.centroid, pb.centroid
                fa, fb = a in FIXED, b in FIXED
                if fa and fb:
                    continue
                wa, wb = (0, 1) if fa else ((1, 0) if fb else (0.5, 0.5))
                if ox < oy:
                    s = 1 if ca.x >= cb.x else -1
                    step = ox + 0.01
                    parts[a]["dx"] += s * step * wa
                    parts[b]["dx"] -= s * step * wb
                else:
                    s = 1 if ca.y >= cb.y else -1
                    step = oy + 0.01
                    parts[a]["dy"] += s * step * wa
                    parts[b]["dy"] -= s * step * wb
                moved += 1
        for r in refs:
            if r in FIXED:
                continue
            p = cur(r)
            if not p.within(inner):
                c = p.centroid
                q = inner.exterior.interpolate(inner.exterior.project(c)) if not inner.contains(c) else c
                vx, vy = inner.centroid.x - c.x, inner.centroid.y - c.y
                n = max((vx * vx + vy * vy) ** .5, 1e-6)
                parts[r]["dx"] += 0.05 * vx / n
                parts[r]["dy"] += 0.05 * vy / n
                moved += 1
            if parts[r]["side"] == "F":
                for h in heads:
                    if p.intersects(h):
                        c, hc = p.centroid, h.centroid
                        vx, vy = c.x - hc.x, c.y - hc.y
                        n = max((vx * vx + vy * vy) ** .5, 1e-6)
                        parts[r]["dx"] += 0.05 * vx / n
                        parts[r]["dy"] += 0.05 * vy / n
                        moved += 1
        if moved == 0:
            break
    return parts, it, moved


def write_back(parts):
    path = os.path.join(HERE, "gen_board.py")
    s = open(path).read()
    changed = 0
    for r, p in parts.items():
        if abs(p["dx"]) < 0.025 and abs(p["dy"]) < 0.025:
            continue
        m = re.search(rf'"{r}": \(([-0-9.]+), ([-0-9.]+), ([-0-9.]+)\)', s)
        if not m:
            continue
        x = round((float(m.group(1)) + p["dx"]) / 0.05) * 0.05
        y = round((float(m.group(2)) + p["dy"]) / 0.05) * 0.05
        s = s[:m.start()] + f'"{r}": ({x:.2f}, {y:.2f}, {m.group(3)})' + s[m.end():]
        changed += 1
    open(path, "w").write(s)
    return changed


if __name__ == "__main__":
    parts, it, moved = run()
    n = write_back(parts)
    print(f"iterations {it + 1}, unresolved moves in last pass {moved}, parts moved {n}")
