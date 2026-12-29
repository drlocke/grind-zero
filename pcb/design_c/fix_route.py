"""Variant C copy of pcb/design_b/fix_route.py (2 layers, rule areas respected).
Grid maze router for the few connections Freerouting leaves open (stage 3).

Usage (KiCad's Python; the search itself is plain Python):
  .../python3 fix_route.py NET REF PAD [width_mm]
Routes from pad REF.PAD to the nearest copper of NET (with GOAL_PAD=REF.PAD in the environment: to that pad only) on
F.Cu / B.Cu with 0.6/0.3 mm vias. Obstacles: all copper of other nets inflated by clearance + half track width, board
edge 0.35 mm, NPTH/mounting holes, via hole-to-hole 0.55 mm, rule areas (keep-outs). Writes the tracks/vias into
pcb/kicad_c/grindzero_c.kicad_pcb and refills the zones; the KiCad DRC is the authority afterwards.
"""
import heapq
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "..", "kicad_c", "grindzero_c.kicad_pcb")
G = 0.05                 # grid mm
CL = 0.22                # clearance used for planning (net classes 0.2, DRC: 0.15)
EDGE = 0.35
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
VIA_D, VIA_DRILL, HOLE_GAP = 0.6, 0.3, 0.55
MM = pcbnew.FromMM


def mm(v):
    return pcbnew.ToMM(v)


def main(netname, ref, padnum, width):
    b = pcbnew.LoadBoard(BOARD_FILE)
    net = b.FindNet(netname)
    if net is None:          # short name without the sheet path ("GPIO13" -> "/ESP32-S3 SuperMini and pads/GPIO13")
        cands = [n for n in b.GetNetsByName().keys() if str(n).split("/")[-1] == netname]
        net = b.FindNet(str(cands[0])) if len(cands) == 1 else None
    if net is None:
        raise SystemExit(f"net {netname} not found")
    ep = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ep, True)
    bb = ep.BBox()
    x0, y0 = mm(bb.GetLeft()), mm(bb.GetTop())
    nx, ny = int((mm(bb.GetRight()) - x0) / G) + 1, int((mm(bb.GetBottom()) - y0) / G) + 1
    hw = width / 2
    blocked = {L: bytearray(nx * ny) for L in LAYERS}
    target = {L: bytearray(nx * ny) for L in LAYERS}
    viablock = bytearray(nx * ny)          # cells where a via centre is not allowed (any layer conflict / holes)
    goal_pad = os.environ.get("GOAL_PAD")   # e.g. "U6.4": only this pad ends the search (the net's other copper is passable)
    goal_only = {L: bytearray(nx * ny) for L in LAYERS}

    def mark(arr, cx, cy, rx, ry, shape="rect", val=1):
        i0, i1 = max(0, int((cx - rx - x0) / G)), min(nx - 1, int((cx + rx - x0) / G) + 1)
        j0, j1 = max(0, int((cy - ry - y0) / G)), min(ny - 1, int((cy + ry - y0) / G) + 1)
        for i in range(i0, i1 + 1):
            px = x0 + i * G
            for j in range(j0, j1 + 1):
                py = y0 + j * G
                if shape == "circ" and math.hypot(px - cx, py - cy) > rx:
                    continue
                arr[j * nx + i] = val

    def mark_seg(arr, xa, ya, xb, yb, r, val=1):
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(L / (G / 2)))
        for k in range(n + 1):
            t = k / n
            mark(arr, xa + (xb - xa) * t, ya + (yb - ya) * t, r, r, "circ", val)

    start_cells = []
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            box = pad.GetBoundingBox()
            cx, cy = mm(box.GetCenter().x), mm(box.GetCenter().y)
            rx, ry = mm(box.GetWidth()) / 2, mm(box.GetHeight()) / 2
            same = pad.GetNetCode() == net.GetNetCode()
            is_start = fp.GetReference() == ref and pad.GetNumber() == padnum
            if same and goal_pad and f"{fp.GetReference()}.{pad.GetNumber()}" == goal_pad:
                mark(goal_only[pad.GetLayer() if pad.GetLayer() in LAYERS else pcbnew.F_Cu], cx, cy, rx - 0.05, ry - 0.05)
            th = pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
            for L in LAYERS:
                if not (pad.IsOnLayer(L) or th):
                    continue
                if same:
                    mark(target[L], cx, cy, rx - 0.05, ry - 0.05)
                    if is_start:
                        mark(target[L], cx, cy, rx, ry, val=2)
                elif pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH or True:
                    mark(blocked[L], cx, cy, rx + CL + hw, ry + CL + hw)
            if th or pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                mark(viablock, cx, cy, rx + VIA_D / 2 + 0.25, ry + VIA_D / 2 + 0.25)
            elif not same:
                mark(viablock, cx, cy, rx + CL + VIA_D / 2, ry + CL + VIA_D / 2)
            else:
                mark(viablock, cx, cy, rx + VIA_D / 2 + 0.12, ry + VIA_D / 2 + 0.12)   # no via at/in own SMD pads
    for t in b.GetTracks():
        same = t.GetNetCode() == net.GetNetCode()
        if t.GetClass() == "PCB_VIA":
            cx, cy, r = mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetWidth(pcbnew.F_Cu)) / 2
            for L in LAYERS:
                if same:
                    mark(target[L], cx, cy, r, r, "circ")
                else:
                    mark(blocked[L], cx, cy, r + CL + hw, r + CL + hw, "circ")
            mark(viablock, cx, cy, VIA_DRILL + HOLE_GAP, VIA_DRILL + HOLE_GAP, "circ")   # hole-to-hole
            if not same:
                mark(viablock, cx, cy, r + CL + VIA_D / 2, r + CL + VIA_D / 2, "circ")
        else:
            L = t.GetLayer()
            if L not in LAYERS:
                continue
            xa, ya, xb, yb, w = mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth())
            if same:
                mark_seg(target[L], xa, ya, xb, yb, w / 2)
            else:
                mark_seg(blocked[L], xa, ya, xb, yb, w / 2 + CL + hw)
                mark_seg(viablock, xa, ya, xb, yb, w / 2 + CL + VIA_D / 2) if L in (pcbnew.F_Cu, pcbnew.B_Cu) else None
    # board edge, mounting holes
    for i in range(nx):
        for j in range(ny):
            px, py = x0 + i * G, y0 + j * G
            inside = all(ep.Contains(pcbnew.VECTOR2I(MM(px + dx), MM(py + dy)))
                         for dx, dy in ((EDGE + hw, 0), (-EDGE - hw, 0), (0, EDGE + hw), (0, -EDGE - hw)))
            if not inside:
                for L in LAYERS:
                    blocked[L][j * nx + i] = 1
            vin = all(ep.Contains(pcbnew.VECTOR2I(MM(px + dx), MM(py + dy)))
                      for dx, dy in ((0.65, 0), (-0.65, 0), (0, 0.65), (0, -0.65)))
            if not vin:
                viablock[j * nx + i] = 1
    # rule areas (keep-outs): block tracks / vias inside their outline on their layers
    for z in b.Zones():
        if not z.GetIsRuleArea():
            continue
        zb = z.GetBoundingBox()
        i0, i1 = max(0, int((mm(zb.GetLeft()) - hw - x0) / G)), min(nx - 1, int((mm(zb.GetRight()) + hw - x0) / G) + 1)
        j0, j1 = max(0, int((mm(zb.GetTop()) - hw - y0) / G)), min(ny - 1, int((mm(zb.GetBottom()) + hw - y0) / G) + 1)
        outline = z.Outline()
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                p = pcbnew.VECTOR2I(MM(x0 + i * G), MM(y0 + j * G))
                near = outline.Contains(p) or outline.SquaredDistance(p) <= MM(hw + 0.05) ** 2
                if not near:
                    continue
                if z.GetDoNotAllowTracks():
                    for L in LAYERS:
                        if z.IsOnLayer(L):
                            blocked[L][j * nx + i] = 1
                if z.GetDoNotAllowVias() and (outline.Contains(p) or outline.SquaredDistance(p) <= MM(VIA_D / 2 + 0.05) ** 2):
                    viablock[j * nx + i] = 1

    # start: the start pad's cells on its layer(s)
    starts = [(L, k) for L in LAYERS for k in range(nx * ny) if target[L][k] == 2]
    for L, k in starts:
        blocked[L][k] = 0
    # the rest of the net's own copper (target) is free to enter
    goal = {L: {k for k in range(nx * ny) if target[L][k] == 1} for L in LAYERS}
    if goal_pad:
        goal = {L: {k for k in range(nx * ny) if goal_only[L][k]} for L in LAYERS}
    for L in LAYERS:
        for k in goal[L]:
            blocked[L][k] = 0
    dist = {}
    prev = {}
    pq = []
    for L, k in starts:
        dist[(L, k)] = 0.0
        heapq.heappush(pq, (0.0, L, k))
    found = None
    VIA_COST = 1.5
    steps = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    while pq:
        d, L, k = heapq.heappop(pq)
        if d > dist.get((L, k), 1e18):
            continue
        if k in goal[L] and (L, k) not in [(a, c) for a, c in starts]:
            found = (L, k)
            break
        i, j = k % nx, k // nx
        for di, dj, c in steps:
            ii, jj = i + di, j + dj
            if not (0 <= ii < nx and 0 <= jj < ny):
                continue
            kk = jj * nx + ii
            if blocked[L][kk]:
                continue
            nd = d + c * G * (1.0 if L == pcbnew.F_Cu else 1.2)
            if nd < dist.get((L, kk), 1e18):
                dist[(L, kk)] = nd
                prev[(L, kk)] = (L, k)
                heapq.heappush(pq, (nd, L, kk))
        if not viablock[k]:
            for L2 in LAYERS:
                if L2 == L or blocked[L2][k]:
                    continue
                nd = d + VIA_COST
                if nd < dist.get((L2, k), 1e18):
                    dist[(L2, k)] = nd
                    prev[(L2, k)] = (L, k)
                    heapq.heappush(pq, (nd, L2, k))
    if not found:
        if os.environ.get("ROUTE_DEBUG"):
            import json
            (sL, sk) = starts[0]
            si, sj = sk % nx, sk // nx
            win = int(8 / G)
            cells = {"x0": x0 + (si - win) * G, "y0": y0 + (sj - win) * G, "G": G, "n": 2 * win + 1, "layers": {}}
            for L in LAYERS:
                rows = []
                for jj in range(sj - win, sj + win + 1):
                    row = ""
                    for ii in range(si - win, si + win + 1):
                        kk = jj * nx + ii
                        if not (0 <= ii < nx and 0 <= jj < ny):
                            row += "#"
                        elif (L, kk) in dist:
                            row += "o"
                        elif target[L][kk]:
                            row += "T"
                        elif blocked[L][kk]:
                            row += "#"
                        elif viablock[kk]:
                            row += "v"
                        else:
                            row += "."
                    rows.append(row)
                cells["layers"][pcbnew.LayerName(L)] = rows
            json.dump(cells, open(os.environ["ROUTE_DEBUG"], "w"))
        raise SystemExit("no path found")
    path = [found]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    path.reverse()
    # convert to segments / vias
    added_t, added_v = 0, 0
    run = [path[0]]

    def flush(run):
        nonlocal added_t
        if len(run) < 2:
            return
        L = run[0][0]
        pts = [(x0 + (k % nx) * G, y0 + (k // nx) * G) for _, k in run]
        # simplify collinear points
        simp = [pts[0]]
        for p in pts[1:-1]:
            a, c = simp[-1], p
            simp.append(c) if False else None
        keep = [pts[0]]
        for idx in range(1, len(pts) - 1):
            ax, ay = keep[-1]
            bx, by = pts[idx]
            cx, cy = pts[idx + 1]
            if abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) > 1e-9:
                keep.append(pts[idx])
        keep.append(pts[-1])
        for (xa, ya), (xb, yb) in zip(keep, keep[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(MM(xa), MM(ya)))
            t.SetEnd(pcbnew.VECTOR2I(MM(xb), MM(yb)))
            t.SetWidth(MM(width))
            t.SetLayer(L)
            t.SetNet(net)
            b.Add(t)
            added_t += 1

    # anchor both ends on real copper: the start pad centre and the nearest point of the reached same-net item
    start_pad = None
    anchors = []          # (layer, x, y) candidates of the net's copper
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetCode() != net.GetNetCode():
                continue
            pc = (mm(pad.GetPosition().x), mm(pad.GetPosition().y))
            if fp.GetReference() == ref and pad.GetNumber() == padnum:
                start_pad = pc
            else:
                for L in LAYERS:
                    if pad.IsOnLayer(L) or pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                        anchors.append((L, pc[0], pc[1], "pad"))
    for t in b.GetTracks():
        if t.GetNetCode() != net.GetNetCode():
            continue
        if t.GetClass() == "PCB_VIA":
            for L in LAYERS:
                anchors.append((L, mm(t.GetPosition().x), mm(t.GetPosition().y), "via"))
        elif t.GetLayer() in LAYERS:
            anchors.append((t.GetLayer(), ("seg", mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y)), None, "seg"))

    def nearest_anchor(L, px, py):
        best = None
        for a in anchors:
            if a[0] != L:
                continue
            if a[3] == "seg":
                _, xa, ya, xb, yb = a[1]
                dx, dy = xb - xa, yb - ya
                L2 = dx * dx + dy * dy
                u = 0 if L2 == 0 else max(0, min(1, ((px - xa) * dx + (py - ya) * dy) / L2))
                q = (xa + u * dx, ya + u * dy)
            else:
                q = (a[1], a[2])
            d = math.hypot(q[0] - px, q[1] - py)
            if best is None or d < best[0]:
                best = (d, q)
        return best[1] if best and best[0] < 1.5 else None

    def add_seg(L, p0, p1):
        nonlocal added_t
        if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 1e-4:
            return
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(MM(p0[0]), MM(p0[1])))
        t.SetEnd(pcbnew.VECTOR2I(MM(p1[0]), MM(p1[1])))
        t.SetWidth(MM(width))
        t.SetLayer(L)
        t.SetNet(net)
        b.Add(t)
        added_t += 1

    first_L, first_k = path[0]
    p_first = (x0 + (first_k % nx) * G, y0 + (first_k // nx) * G)
    if start_pad:
        add_seg(first_L, start_pad, p_first)
    last_L, last_k = path[-1]
    p_last = (x0 + (last_k % nx) * G, y0 + (last_k // nx) * G)
    q = nearest_anchor(last_L, *p_last)
    if q:
        add_seg(last_L, p_last, q)
    for a, c in zip(path, path[1:]):
        if a[0] != c[0]:
            flush(run)
            k = a[1]
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(pcbnew.VECTOR2I(MM(x0 + (k % nx) * G), MM(y0 + (k // nx) * G)))
            v.SetWidth(MM(VIA_D))
            v.SetDrill(MM(VIA_DRILL))
            v.SetNet(net)
            b.Add(v)
            added_v += 1
            run = [c]
        else:
            run.append(c)
    flush(run)
    filler = pcbnew.ZONE_FILLER(b)
    filler.Fill(b.Zones())
    pcbnew.SaveBoard(BOARD_FILE, b)
    print(f"{netname}: {ref}.{padnum} routed with {added_t} segments and {added_v} vias, length {dist[found]:.1f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], float(a[3]) if len(a) > 3 else 0.2)
