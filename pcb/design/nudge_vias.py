"""Move vias that sit too close to SMD pads (stage 3 review L2-M2).

Freerouting keeps different-net clearances but places same-net vias right against pads (ring-to-pad 0-0.1 mm):
the solder-mask web between them falls below JLCPCB's 0.1 mm and the tented via can wick solder from the joint.
For every via whose ring is closer than MIN_GAP to any SMD pad, this script searches the nearest position
(0.05 mm grid, up to 1.0 mm away) where
  - the ring is >= MIN_GAP from every SMD pad (any net) and >= 0.55 mm hole-to-hole from other vias,
  - the via is >= CL from other-net copper on all layers and inside the board (0.65 mm from the edge),
  - the tracks attached to the via, re-ended at the new position, keep >= CL to other-net copper on their layer,
and moves the via together with the attached track ends. Zones are refilled afterwards.
Run with KiCad's Python. The KiCad DRC remains the authority.
"""
import math
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "..", "kicad", "grindzero.kicad_pcb")
MIN_GAP = 0.12
CL = 0.16
MM = pcbnew.FromMM


def mm(v):
    return pcbnew.ToMM(v)


def seg_point(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    u = 0 if L2 == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L2))
    return math.hypot(px - (x0 + u * dx), py - (y0 + u * dy))


def seg_seg(a, b):
    (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = a, b
    return min(seg_point(ax0, ay0, *b), seg_point(ax1, ay1, *b), seg_point(bx0, by0, *a), seg_point(bx1, by1, *a))


def seg_rect(seg, r):
    x0, y0, x1, y1 = r
    if x0 <= seg[0] <= x1 and y0 <= seg[1] <= y1:
        return 0.0
    edges = [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
    return min(seg_seg(seg, e) for e in edges)


def main():
    b = pcbnew.LoadBoard(BOARD_FILE)
    ep = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ep, True)
    layers = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
    pads = []   # (rect, net, layerset, smd)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            rect = (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))
            th = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
            pads.append((rect, p.GetNetCode(), [L for L in layers if th or p.IsOnLayer(L)], p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD))
    tracks = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    seginfo = {id(t): (mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)) for t in tracks}

    def ring_gap_to_pads(x, y, r):
        g = 99
        for rect, net, ls, smd in pads:
            if not smd:
                continue
            x0, y0, x1, y1 = rect
            g = min(g, math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) - r)
        return g

    def ok_position(v, x, y, attached):
        r = mm(v.GetWidth(pcbnew.F_Cu)) / 2
        net = v.GetNetCode()
        for dx, dy in ((0.65, 0), (-0.65, 0), (0, 0.65), (0, -0.65)):
            if not ep.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(y + dy))):
                return False
        if ring_gap_to_pads(x, y, r) < MIN_GAP:
            return False
        for rect, pnet, ls, smd in pads:
            if pnet != net:
                x0, y0, x1, y1 = rect
                if math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) - r < CL:
                    return False
        for o in vias:
            if o is v:
                continue
            ox, oy = mm(o.GetPosition().x), mm(o.GetPosition().y)
            d = math.hypot(ox - x, oy - y)
            if d - 0.3 < 0.55 or (o.GetNetCode() != net and d - r - mm(o.GetWidth(pcbnew.F_Cu)) / 2 < CL):
                return False
        for t in tracks:
            if t.GetNetCode() == net:
                continue
            if seg_point(x, y, *seginfo[id(t)]) - r - mm(t.GetWidth()) / 2 < CL:
                return False
        # attached tracks re-ended at (x, y)
        for t, end in attached:
            s = list(seginfo[id(t)])
            if end == 0:
                s[0], s[1] = x, y
            else:
                s[2], s[3] = x, y
            w = mm(t.GetWidth()) / 2
            L = t.GetLayer()
            for o in tracks:
                if o.GetNetCode() == net or o.GetLayer() != L:
                    continue
                if seg_seg(s, seginfo[id(o)]) - w - mm(o.GetWidth()) / 2 < CL:
                    return False
            for rect, pnet, ls, smd in pads:
                if pnet != net and L in ls and seg_rect(s, rect) - w < CL:
                    return False
            for o in vias:
                if o is v or o.GetNetCode() == net:
                    continue
                if seg_point(mm(o.GetPosition().x), mm(o.GetPosition().y), *s) - w - mm(o.GetWidth(pcbnew.F_Cu)) / 2 < CL:
                    return False
        return True

    moved, stuck = 0, []
    for v in vias:
        x, y = mm(v.GetPosition().x), mm(v.GetPosition().y)
        r = mm(v.GetWidth(pcbnew.F_Cu)) / 2
        if r < 0.25:
            continue                     # BQ24073 thermal vias are in the pad on purpose
        if ring_gap_to_pads(x, y, r) >= MIN_GAP:
            continue
        attached = []
        for t in tracks:
            if t.GetNetCode() != v.GetNetCode():
                continue
            s = seginfo[id(t)]
            if math.hypot(s[0] - x, s[1] - y) < 0.01:
                attached.append((t, 0))
            elif math.hypot(s[2] - x, s[3] - y) < 0.01:
                attached.append((t, 1))
        cands = []
        for i in range(-20, 21):
            for j in range(-20, 21):
                d = math.hypot(i, j) * 0.05
                if 0 < d <= 1.0:
                    cands.append((d, x + i * 0.05, y + j * 0.05))
        cands.sort()
        for d, cx, cy in cands:
            if ok_position(v, cx, cy, attached):
                v.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cy)))
                for t, end in attached:
                    if end == 0:
                        t.SetStart(pcbnew.VECTOR2I(MM(cx), MM(cy)))
                    else:
                        t.SetEnd(pcbnew.VECTOR2I(MM(cx), MM(cy)))
                    seginfo[id(t)] = (mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y))
                moved += 1
                break
        else:
            stuck.append((round(x, 2), round(100 - y, 2), v.GetNetname()))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(BOARD_FILE, b)
    print(f"vias moved: {moved}; not movable: {len(stuck)} {stuck}")


if __name__ == "__main__":
    main()
