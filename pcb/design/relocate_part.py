"""Move one small two-pin part to the nearest free spot of the routed board and drop its old routing (stage 3).

Usage (KiCad's Python):  relocate_part.py REF NET_TO_RIP [x y]   (x, y in the enclosure frame, optional start point)
- removes all tracks/vias of NET_TO_RIP (the part's second net is re-routed afterwards with fix_route.py),
- searches (0.1 mm grid, rotations 0/90) the closest position to the start point where the part's pads keep
  >= 0.2 mm to all other copper on F.Cu (pads, tracks, vias) and its courtyard keeps 0.1 mm to other courtyards,
- moves the part there and saves. Prints the new position for gen_board.py.
"""
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "..", "kicad", "grindzero.kicad_pcb")
MM = pcbnew.FromMM


def mm(v):
    return pcbnew.ToMM(v)


def main(ref, rip, sx=None, sy=None):
    b = pcbnew.LoadBoard(BOARD_FILE)
    fp = b.FindFootprintByReference(ref)
    ripcode = b.FindNet(rip).GetNetCode()
    drop = [t for t in b.GetTracks() if t.GetNetCode() == ripcode]
    for t in drop:
        b.Remove(t)
    pcbnew.SaveBoard(BOARD_FILE, b)
    b = pcbnew.LoadBoard(BOARD_FILE)          # fresh wrappers after Remove()
    fp = b.FindFootprintByReference(ref)
    ep = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ep, True)
    if sx is None:
        sx, sy = mm(fp.GetPosition().x), 100 - mm(fp.GetPosition().y)
    others = []
    for o in b.GetFootprints():
        if o.GetReference() == ref or o.IsFlipped():
            continue
        cy = o.GetCourtyard(pcbnew.F_CrtYd)
        bb = cy.BBox() if cy.OutlineCount() else o.GetBoundingBox(False)
        others.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
    copper = []      # F.Cu obstacles as (kind, geom, halfwidth)
    for o in b.GetFootprints():
        if o.GetReference() == ref:
            continue
        for p in o.Pads():
            if p.IsOnLayer(pcbnew.F_Cu):
                bb = p.GetBoundingBox()
                copper.append(("rect", (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), 0))
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            copper.append(("pt", (mm(t.GetPosition().x), mm(t.GetPosition().y)), mm(t.GetWidth(pcbnew.F_Cu)) / 2))
        elif t.GetLayer() == pcbnew.F_Cu:
            copper.append(("seg", (mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)), mm(t.GetWidth()) / 2))

    def dist(px, py, kind, g):
        if kind == "rect":
            x0, y0, x1, y1 = g
            return math.hypot(max(x0 - px, 0, px - x1), max(y0 - py, 0, py - y1))
        if kind == "pt":
            return math.hypot(px - g[0], py - g[1])
        x0, y0, x1, y1 = g
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        u = 0 if L2 == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L2))
        return math.hypot(px - (x0 + u * dx), py - (y0 + u * dy))

    best = None
    for rot in (0, 90):
        hw, hh = (1.0, 0.55) if rot == 0 else (0.55, 1.0)       # 0402 courtyard half sizes
        pads = [(-0.51, 0), (0.51, 0)] if rot == 0 else [(0, -0.51), (0, 0.51)]
        for i in range(-60, 61):
            for j in range(-60, 61):
                x, ky = sx + i * 0.1, (100 - sy) + j * 0.1
                d0 = math.hypot(i, j) * 0.1
                if best and d0 >= best[0]:
                    continue
                if not all(ep.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(ky + dy))) for dx, dy in
                           ((hw + 0.3, 0), (-hw - 0.3, 0), (0, hh + 0.3), (0, -hh - 0.3))):
                    continue
                if any(not (x + hw + 0.1 < r[0] or x - hw - 0.1 > r[2] or ky + hh + 0.1 < r[1] or ky - hh - 0.1 > r[3]) for r in others):
                    continue
                okp = True
                for px, py in pads:
                    for kind, g, w in copper:
                        # pad 0.6 x 0.5 approximated by a 0.35 mm radius disc
                        if dist(x + px, ky + py, kind, g) - w < 0.35 + 0.2:
                            okp = False
                            break
                    if not okp:
                        break
                if okp:
                    best = (d0, x, 100 - ky, rot)
    if not best:
        raise SystemExit("no free spot")
    _, x, y, rot = best
    fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
    fp.SetOrientationDegrees(rot)
    pcbnew.SaveBoard(BOARD_FILE, b)
    print(f'{ref} -> ({x:.2f}, {y:.2f}, {rot})   [enclosure frame]')


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], *(float(v) for v in a[2:4])) if len(a) >= 4 else main(a[0], a[1])
