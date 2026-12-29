"""Check the current-carrying paths of the power nets on pcb/kicad_c/grindzero_c.kicad_pcb (run with KiCad's Python).

For every pad pair that carries real current (cell, load, charger), find the path with the widest bottleneck
(max-min track width) and report the bottleneck, the track length narrower than the class width on that path, its
resistance (1 oz = 35 um copper, rho 1.72e-8 Ohm m at 20 C) and the drop at the stated maximum current, and the
temperature rise of the narrowest segment (IPC-2221 external layer: I = 0.048 dT^0.44 A^0.725, A in mil^2).
A path passes if its neck-down is <= NECK_MAX mm, or if the drop (DC resistance of the whole track network between the
two pads, nodal analysis) is <= DROP_MAX and the rise <= DT_MAX (accepted), or if it is listed in JUSTIFIED with a reason
and stays within that budget.
Signal branches (dividers, gate resistors, bypass caps, test pads) are not checked: they carry uA to mA.
Writes checks/stage3_power_paths.md; exit code 1 on a failing path.
"""
import heapq
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, NECK_MAX = 0.5, 1.5   # class width of Cell/Power nets; allowed neck-down length per path (SOT-23 / SOD-123 pins)
DROP_MAX, DT_MAX = 0.010, 2.0   # accepted otherwise: <= 10 mV at the maximum current, <= 2 K rise
RHO, CU = 1.72e-8, 35e-6
PATHS = [   # (net, from (ref, pad), to (ref, pad), current text, why, maximum current in A[, class width, max drop])
    ("BAT_P", ("J4", "1"), ("Q2", "3"), "≤ 0.5 A", "JST-PH cell + to the reverse-polarity FET", 0.5),
    ("BAT_P", ("J3", "1"), ("Q2", "3"), "≤ 0.5 A", "cell pad + to the reverse-polarity FET", 0.5),
    ("BAT_N", ("J4", "2"), ("U3", "2"), "≤ 0.5 A", "JST-PH cell − to the protection IC (internal FET)", 0.5),
    ("BAT_N", ("J3", "2"), ("U3", "2"), "≤ 0.5 A", "cell pad − to the protection IC (internal FET)", 0.5),
    ("BPLUS", ("Q2", "2"), ("U2", "2"), "≤ 0.46 A", "battery to charger BAT (charge / power-path supply)", 0.46),
    ("BPLUS", ("Q2", "2"), ("U2", "3"), "≤ 0.46 A", "battery to charger BAT (second pin)", 0.46),
    ("VBUS", ("J1", "A4B9"), ("U2", "13"), "≤ 0.5 A", "USB 5 V to charger IN", 0.5),
    ("VBUS", ("J1", "B4A9"), ("U2", "13"), "≤ 0.5 A", "USB 5 V (other row) to charger IN", 0.5),
    ("VSYS", ("U2", "10"), ("U5", "1"), "≤ 0.35 A", "charger OUT to the LDO input", 0.35),
    ("V3V3_LDO", ("U5", "5"), ("JP3", "1"), "≤ 0.35 A", "LDO output to the measurement jumper", 0.35, 0.4, 0.015),
    ("3V3", ("JP3", "2"), ("U6", "1"), "≤ 0.35 A (TX peaks)", "3.3 V to the ESP32-C3 module", 0.35, 0.4, 0.030),
]

# paths accepted above their drop limit after the trunk widening (stage 3 rev. C-S3-3), with the reason; needs the
# user's approval
JUSTIFIED = {
    ("BPLUS", "Q2.2", "U2.2"): (0.015, "BPLUS: the charger regulates the cell voltage at its BAT pins, so the drop only "
                                "delays the change from constant current to constant voltage; at the termination current "
                                "(10 % of 459 mA ≈ 46 mA) it is ≈ 1.3 mV. Discharging (≤ 0.35 A) it is ≈ 10 mV, inside the "
                                "brown-out budget of the 3.45–3.5 V firmware cut-off (concept §7 #7)."),
    ("3V3", "JP3.2", "U6.1"): (0.035, "3V3: 32 mV at the 0.35 A TX peaks (they last microseconds to milliseconds; "
                                "average ≈ 0.1 A, ≈ 9 mV). The module then still sees ≥ 3.20 V from the RT9080 "
                                "(3.3 V ± 2 %), far above the ESP32-C3 minimum of 3.0 V. The route runs around SW1 "
                                "(fresh session after the label rework); its 0.35 mm segments fail the DRC at 0.4 mm (SW1, C3, VSYS, SW_COM)."),
}
JUSTIFIED[("BPLUS", "Q2.2", "U2.3")] = JUSTIFIED[("BPLUS", "Q2.2", "U2.2")]


def mm(v):
    return pcbnew.ToMM(v)


def seg_dist(p, a, b):
    ax, ay, bx, by, px, py = *a, *b, *p
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


VIA_R = RHO * 1.0e-3 / (math.pi * 0.3e-3 * 25e-6)   # 0.3 mm drill, 25 um plating, 1.0 mm board


def network_res(segs, vias, pads, src, dst):
    """DC resistance between two pads of the whole track network of a net (parallel branches included): every track is
    split at the track ends and vias that touch it, vias add VIA_R between the layers, pads join the points inside them.
    Solved by nodal analysis (1 A into src, dst grounded)."""
    def key(q, ly):
        return (round(q[0], 3), round(q[1], 3), ly)

    edges, pts = [], {}
    for a, e, w, ly in segs:
        pts.setdefault(ly, []).extend([a, e])
    for c, r in vias:
        for ly in pts:
            pts[ly].append(c)
        lys = list(pts)
        for i in range(len(lys) - 1):
            edges.append((key(c, lys[i]), key(c, lys[i + 1]), VIA_R))
    for a, e, w, ly in segs:
        on = [q for q in pts[ly] if seg_dist(q, a, e) < 0.01]
        for c, r in vias:                                   # track ends inside a via annulus belong to the via
            on = [c if math.dist(q, c) < r and q in (a, e) else q for q in on]
        on = sorted(set(on), key=lambda q: math.dist(q, a))
        for q1, q2 in zip(on, on[1:]):
            if math.dist(q1, q2) > 1e-6:
                edges.append((key(q1, ly), key(q2, ly), RHO * math.dist(q1, q2) * 1e-3 / (w * 1e-3 * CU)))
    for k, plist in pads.items():
        for ly, qs in pts.items():
            for q in qs:
                if any(p.IsOnLayer(ly) and p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(q[0]), pcbnew.FromMM(q[1])))
                       for p in plist):
                    edges.append((("pad",) + k, key(q, ly), 1e-6))
    idx = {}
    for u, v, _ in edges:
        for n in (u, v):
            idx.setdefault(n, len(idx))
    s, d = ("pad",) + src, ("pad",) + dst
    if s not in idx or d not in idx:
        return math.inf
    nb = {}
    for u, v, _ in edges:
        nb.setdefault(u, set()).add(v)
        nb.setdefault(v, set()).add(u)
    comp, todo = {d}, [d]                                   # only the part of the network connected to dst
    while todo:
        for v in nb[todo.pop()] - comp:
            comp.add(v)
            todo.append(v)
    if s not in comp:
        return math.inf
    edges = [e for e in edges if e[0] in comp]
    idx = {}
    for u, v, _ in edges:
        for k in (u, v):
            idx.setdefault(k, len(idx))
    n = len(idx)
    g = [dict() for _ in range(n)]
    for u, v, r in edges:
        i, j = idx[u], idx[v]
        if i == j:
            continue
        c = 1.0 / r
        g[i][i] = g[i].get(i, 0) + c
        g[j][j] = g[j].get(j, 0) + c
        g[i][j] = g[i].get(j, 0) - c
        g[j][i] = g[j].get(i, 0) - c
    gi = idx[d]                                             # ground dst: drop its row/column
    keep = [i for i in range(n) if i != gi]
    pos = {i: k for k, i in enumerate(keep)}
    m = len(keep)
    A = [[0.0] * (m + 1) for _ in range(m)]
    for i in keep:
        for j, c in g[i].items():
            if j != gi:
                A[pos[i]][pos[j]] = c
    A[pos[idx[s]]][m] = 1.0
    for col in range(m):                                    # Gauss-Jordan with partial pivoting
        piv = max(range(col, m), key=lambda r: abs(A[r][col]))
        if abs(A[piv][col]) < 1e-12:
            return math.inf                                 # floating part of the net (not connected to dst)
        A[col], A[piv] = A[piv], A[col]
        pv = A[col][col]
        row = A[col]
        nz = [k for k in range(col, m + 1) if row[k] != 0.0]
        for r in range(m):
            if r != col and A[r][col] != 0.0:
                f = A[r][col] / pv
                ar = A[r]
                for k in nz:
                    ar[k] -= f * row[k]
    return A[pos[idx[s]]][m] / A[pos[idx[s]]][pos[idx[s]]]


def main(collect=None, board=None):
    """collect: if a dict is given, nothing is written; it receives {"uuids": track uuids of the widest path, "ok": verdict}
    for every path (for widen_trunk.py), keyed by (net, from, to)."""
    b = board or pcbnew.LoadBoard(os.path.join(HERE, "..", "kicad_c", "grindzero_c.kicad_pcb"))
    rows, bad, notes = [], 0, set()
    for net, (ra, pa), (rb, pb), cur, why, imax, *opt in PATHS:
        wide, dmax = (opt + [WIDE, DROP_MAX])[:2] if len(opt) < 2 else opt
        segs, vias, trk = [], [], []
        for t in b.GetTracks():
            if t.GetNetname().split("/")[-1] != net:
                continue
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition()
                vias.append(((mm(p.x), mm(p.y)), mm(t.GetWidth(pcbnew.F_Cu)) / 2))
            else:
                s, e = t.GetStart(), t.GetEnd()
                segs.append(((mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)), mm(t.GetWidth()), t.GetLayer()))
                trk.append(t.m_Uuid.AsString())
        pads = {}
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname().split("/")[-1] == net:
                    pads.setdefault((fp.GetReference(), p.GetNumber()), []).append(p)
        # nodes: ("s", i) segments, ("v", j) vias, ("p", key) pads
        nodes = [("s", i) for i in range(len(segs))] + [("v", j) for j in range(len(vias))] + [("p", k) for k in pads]
        adj = {n: [] for n in nodes}

        def link(u, v):
            adj[u].append(v)
            adj[v].append(u)

        for i, (a, e, w, ly) in enumerate(segs):
            for j in range(i + 1, len(segs)):
                a2, e2, w2, ly2 = segs[j]
                if ly == ly2 and min(seg_dist(a, a2, e2), seg_dist(e, a2, e2), seg_dist(a2, a, e), seg_dist(e2, a, e)) < 0.01:
                    link(("s", i), ("s", j))
            for j, (c, r) in enumerate(vias):
                if min(math.dist(a, c), math.dist(e, c)) < r:
                    link(("s", i), ("v", j))
            for k, plist in pads.items():
                for p in plist:
                    if p.IsOnLayer(ly) and any(p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(q[0]), pcbnew.FromMM(q[1])))
                                               for q in (a, e)):
                        link(("s", i), ("p", k))
                        break
        width = {n: (segs[n[1]][2] if n[0] == "s" else math.inf) for n in nodes}
        # widest path (maximise the bottleneck), ties broken by shorter narrow length
        src, dst = ("p", (ra, pa)), ("p", (rb, pb))
        best = {src: (math.inf, 0.0)}
        prev = {}
        heap = [(-math.inf, 0.0, src)]
        while heap:
            nb, nl, u = heapq.heappop(heap)
            nb = -nb
            if u == dst:
                break
            if best.get(u, (-1, 0))[0] > nb:
                continue
            for v in adj[u]:
                bw = min(nb, width[v])
                ln = nl
                if v[0] == "s" and width[v] < wide - 1e-6:
                    a, e = segs[v[1]][:2]
                    ln += math.dist(a, e)
                old = best.get(v)
                if old is None or bw > old[0] + 1e-9 or (abs(bw - old[0]) < 1e-9 and ln < old[1] - 1e-9):
                    best[v] = (bw, ln)
                    prev[v] = u
                    heapq.heappush(heap, (-bw, ln, v))
        if dst not in best:
            rows.append(f"| {net} | {ra}.{pa} → {rb}.{pb} | {why} | {cur} | not connected | | | | | **FAIL** |")
            bad += 1
            continue
        bw, ln = best[dst]
        res, u = 0.0, dst
        while u != src:
            if u[0] == "s" and collect is not None:
                collect.setdefault((net, f"{ra}.{pa}", f"{rb}.{pb}"), {"uuids": []})["uuids"].append(trk[u[1]])
            if u[0] == "s":
                a, e, w, _ = segs[u[1]]
                res += RHO * math.dist(a, e) * 1e-3 / (w * 1e-3 * CU)
            u = prev[u]
        area = bw / 0.0254 * CU / 25.4e-6                      # mil^2
        dt = (imax / (0.048 * area ** 0.725)) ** (1 / 0.44)
        rnet = network_res(segs, vias, pads, (ra, pa), (rb, pb))
        drop = rnet * imax
        if ln <= NECK_MAX:
            verdict = "OK"
        elif drop <= dmax and dt <= DT_MAX:
            verdict = "accepted (computed)"
        elif (net, f"{ra}.{pa}", f"{rb}.{pb}") in JUSTIFIED and drop <= JUSTIFIED[(net, f"{ra}.{pa}", f"{rb}.{pb}")][0] \
                and dt <= DT_MAX:
            verdict = "accepted (justified, see notes)"
            notes.add(JUSTIFIED[(net, f"{ra}.{pa}", f"{rb}.{pb}")][1])
        else:
            verdict = "**FAIL**"
            bad += 1
        if collect is not None:
            collect[(net, f"{ra}.{pa}", f"{rb}.{pb}")]["ok"] = verdict in ("OK", "accepted (computed)")
        rows.append(f"| {net} | {ra}.{pa} → {rb}.{pb} | {why} | {cur} | {bw:.2f} mm | {ln:.1f} mm | "
                    f"{res * 1e3:.0f} mΩ | {rnet * 1e3:.0f} mΩ / {drop * 1e3:.0f} mV | {dt:.1f} K | {verdict} |")
    if collect is not None:
        return rows
    out = ["# Stage 3 variant C – current-carrying power paths", "",
           f"Widest path between the pads; class width {WIDE} mm (3.3 V: 0.4 mm), allowed neck-down ≤ {NECK_MAX} mm per path "
           "(SOT-23/SOD-123 pins); otherwise accepted if the drop at the maximum current is ≤ 10 mV and the narrowest segment "
           "warms ≤ 2 K (IPC-2221, 1 oz); 3.3 V paths: drop ≤ 15 / 30 mV. The drop uses the DC resistance of the whole track network "
           "between the two pads (nodal analysis, parallel branches and vias 0.3/25 µm included; pours not counted). "
           "Signal branches (dividers, gates, bypass caps, test pads) are not listed.", "",
           "| Net | Path | Function | Current | Bottleneck | Length < class width | R widest path | R network / drop at I max | ΔT narrowest | Result |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    out += rows
    if notes:
        out += ["", "Notes on the justified paths (need the user's approval):", ""] + [f"- {n}" for n in sorted(notes)]
    fault = (2.1 / (0.048 * (WIDE / 0.0254 * CU / 25.4e-6) ** 0.725)) ** (1 / 0.44)
    out += ["", f"Fault case on the cell nets (XB5353A DS: overcurrent 2.1 / 3 / 3.9 A min/typ/max, trip after 10 ms; "
            f"short 20 A after 75 us): up to 2.1 A can flow without a trip; a {WIDE} mm track then warms ≈ {fault:.0f} K "
            "(IPC-2221) – acceptable for a fault. Higher currents trip within 10 ms.", "",
            "PASS" if not bad else f"{bad} FAIL"]
    open(os.path.join(HERE, "checks", "stage3_power_paths.md"), "w").write("\n".join(out) + "\n")
    print("\n".join(out[6:]))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
