"""Silkscreen rule check for variant C (run with the project venv after dump_silk.py; the KiCad DRC does not cover these:
the board's min_silk_clearance is 0 and its silk rule only checks silk against silk).

Rules (JLC capabilities, layout reviews of stage 3):
  S1  line / text stroke >= 0.153 mm (filled shapes: smallest size >= 0.153 mm); text height >= 1.0 mm
  S2  silk >= 0.15 mm from every solder-mask opening on the same side (JLC clips silk on pads)
  S3  silk >= 0.15 mm from every drill hole (vias included)
  S4  silk inside the board, >= 0.15 mm from the edge
  S5  silk of different owners, and a text with any other silk, does not touch (>= 0.1 mm)
  S6  silk of a footprint (or a board text) is not inside the courtyard of another footprint on the same side
      (hidden under or mistaken for that part)
  S7  a text owned by a footprint with pads: the nearest pad on the text's side is one of the owner's pads,
      and the text is on the side where the owner's pads can be soldered (SMD pads: their side)
  S9  two texts on the same side and on one line (same angle, overlapping across the reading direction) are at least
      twice as far apart as the widest letter gap inside either of them (stage 3 review round 4: "BAT+" and "VSYS"
      0.51 mm apart, "B"-"A" 0.34 mm inside, read as one word); stacked lines >= 0.3 mm apart
  S8  gap between neighbouring letters of a text >= 0.10 mm (stage 3 review round 3: narrow stroke-font text such
      as "3V3" at width 0.7 left 0.007 mm between "V" and "3", which ink spread closes)
Writes checks/stage3_silk.md; exit code 1 on a finding.
"""
import json
import os
import sys

from shapely.geometry import Point, Polygon
from shapely.affinity import rotate
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "route_work", "silk.json")))


def geom(polys):
    return unary_union([Polygon(p).buffer(0) for p in polys if len(p) >= 3])


def fr(x, y):
    return f"({x:.2f} | {100 - y:.2f})"


def one_line(s, g, t, h):
    """True if both texts have the same angle and overlap by more than half their height across the reading
    direction (they read as one line of words)."""
    if abs((s["angle"] - t["angle"]) % 180) > 1e-3:
        return False
    a, b = rotate(g, -s["angle"], origin=(0, 0)), rotate(h, -s["angle"], origin=(0, 0))
    lo, hi = max(a.bounds[1], b.bounds[1]), min(a.bounds[3], b.bounds[3])
    return hi - lo > 0.5 * min(a.bounds[3] - a.bounds[1], b.bounds[3] - b.bounds[1])


def main():
    edge = geom(D["edge"])
    masks = [(m, geom(m["polys"])) for m in D["masks"]]
    holes = [(h, Point(h["x"], h["y"]).buffer(h["r"])) for h in D["holes"]]
    court = [(c, geom(c["polys"])) for c in D["courtyards"]]
    silk = []
    for s in D["silk"]:
        g = geom(s["polys"])
        if not g.is_empty:
            silk.append((s, g))
    find = []

    def name(s):
        what = f"'{s['text']}'" if s["kind"] == "text" else "graphic"
        return f"{s['owner'] or 'board'} {what} {s['side']}.Silk at {fr(*s['pos'])}"

    letter_gap = {}
    for s, g in silk:
        if s["kind"] == "text":
            if s["w"] < 0.153:
                find.append(f"S1 {name(s)}: stroke {s['w']:.3f} mm")
            if s["h"] < 1.0:
                find.append(f"S1 {name(s)}: height {s['h']:.2f} mm")
            pre = [geom(p) for p in s["prefixes"]]
            gaps = []
            for i in range(1, len(s["text"])):
                if " " in s["text"][i - 1:i + 1]:
                    continue
                ch = pre[i + 1].difference(pre[i])
                if ch.is_empty:
                    continue
                gaps.append(pre[i].distance(ch))
                if gaps[-1] < 0.10 - 1e-6:
                    find.append(f"S8 {name(s)}: {gaps[-1]:.3f} mm between '{s['text'][i - 1]}' and "
                                f"'{s['text'][i]}'")
            letter_gap[id(s)] = max(gaps, default=0.0)
        elif s.get("filled"):
            x0, y0, x1, y1 = g.bounds
            if min(x1 - x0, y1 - y0) < 0.153:
                find.append(f"S1 {name(s)}: filled shape {min(x1 - x0, y1 - y0):.3f} mm")
        elif s["w"] < 0.153:
            find.append(f"S1 {name(s)}: line width {s['w']:.3f} mm")
        for m, mg in masks:
            if m["side"] == s["side"] and g.distance(mg) < 0.15 - 1e-6:
                find.append(f"S2 {name(s)}: {g.distance(mg):.2f} mm from pad {m['ref']}.{m['pad']} ({m['net']})")
        for h, hg in holes:
            if g.distance(hg) < 0.15 - 1e-6:
                find.append(f"S3 {name(s)}: {g.distance(hg):.2f} mm from hole {h['what']} {fr(h['x'], h['y'])}")
        if not g.within(edge) or g.distance(edge.exterior) < 0.15 - 1e-6:
            find.append(f"S4 {name(s)}: outside or {g.distance(edge.exterior):.2f} mm from the board edge")
        for c, cg in court:
            if c["side"] == s["side"] and c["ref"] != s["owner"] and g.intersects(cg) \
                    and g.intersection(cg).area > 0.02 * g.area:
                find.append(f"S6 {name(s)}: inside the courtyard of {c['ref']}")
        if s["kind"] == "text" and s["owner"]:
            own = [(m, mg) for m, mg in masks if m["ref"] == s["owner"]]
            if own:
                near = min([mm_ for mm_ in masks if mm_[0]["side"] == s["side"]], key=lambda mm_: g.distance(mm_[1]))[0]
                if near["ref"] != s["owner"]:
                    find.append(f"S7 {name(s)}: nearest pad is {near['ref']}.{near['pad']} ({near['net']}), "
                                f"not a pad of {s['owner']}")
                if s["side"] not in {m["side"] for m, _ in own}:
                    find.append(f"S7 {name(s)}: the pads of {s['owner']} are not on this side")
    for i, (s, g) in enumerate(silk):
        for t, h in silk[i + 1:]:
            other = s["owner"] != t["owner"] or not s["owner"] or "text" in (s["kind"], t["kind"])
            if s["side"] == t["side"] and other and g.distance(h) < 0.1:
                find.append(f"S5 {name(s)} touches {name(t)}")
            if s["side"] == t["side"] and s["kind"] == t["kind"] == "text":
                if one_line(s, g, t, h):
                    need = 2 * max(letter_gap[id(s)], letter_gap[id(t)])
                    if g.distance(h) < need - 1e-6:
                        find.append(f"S9 {name(s)} and {name(t)}: {g.distance(h):.2f} mm apart, less than twice the "
                                    f"widest letter gap ({need / 2:.2f} mm)")
                elif g.distance(h) < 0.3 - 1e-6:
                    find.append(f"S9 {name(s)} and {name(t)}: stacked lines {g.distance(h):.2f} mm apart")
    out = ["# Stage 3 variant C – silkscreen check", "",
           "Generated by `check_silk.py` from `route_work/silk.json` (`dump_silk.py`). Rules: see the script header. "
           "Coordinates in the enclosure frame (x | 100 − KiCad y).", "",
           f"{len(silk)} silk items checked: {sum(1 for s, _ in silk if s['kind'] == 'text')} texts, "
           f"{sum(1 for s, _ in silk if s['kind'] != 'text')} graphics.", ""]
    out += [f"- {f}" for f in find] or ["No findings."]
    out += ["", "PASS" if not find else f"{len(find)} FINDINGS"]
    open(os.path.join(HERE, "checks", "stage3_silk.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out[6:]))
    sys.exit(1 if find else 0)


if __name__ == "__main__":
    main()
