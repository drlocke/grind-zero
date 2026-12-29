"""Check the current-carrying paths of the power nets on pcb/kicad_b/grindzero_b.kicad_pcb (run with KiCad's Python).

For every pad pair that carries real current (cell, load, charger), find the path with the widest bottleneck
(max-min track width) and report the bottleneck, the track length narrower than the class width on that path, its
resistance (1 oz = 35 um copper, rho 1.72e-8 Ohm m at 20 C) and the drop at the stated maximum current, and the
temperature rise of the narrowest segment (IPC-2221 external layer: I = 0.048 dT^0.44 A^0.725, A in mil^2).
A path passes if its neck-down is <= NECK_MAX mm, or if the drop is <= DROP_MAX and the rise <= DT_MAX (accepted).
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
PATHS = [   # (net, from (ref, pad), to (ref, pad), current text, why, maximum current in A)
    ("BAT_P", ("J1", "1"), ("Q1", "3"), "≤ 0.5 A (normal)", "cell + to reverse-polarity FET", 0.5),
    ("BAT_N", ("J1", "2"), ("U1", "2"), "≤ 0.5 A (normal)", "cell − to protection FET", 0.5),
    ("BPLUS", ("Q1", "2"), ("Q2", "2"), "≈ 0.1–0.5 A", "battery to load switch", 0.5),
    ("BPLUS", ("Q1", "2"), ("U2", "5"), "≤ 0.38 A", "charger BAT output to the cell", 0.38),
    ("SYS", ("Q2", "3"), ("U3", "BP"), "≈ 0.1–0.5 A", "load switch to SuperMini B+", 0.5),
    ("SYS", ("Q2", "3"), ("D1", "2"), "≈ 0.1–0.5 A", "load switch to D1 (B+ → VBUS)", 0.5),
    ("VBUS", ("U3", "5V"), ("U2", "4"), "≤ 0.4 A", "USB 5 V to charger VCC", 0.4),
    ("VBUS", ("U3", "5V"), ("U2", "8"), "≤ 0.4 A", "USB 5 V to charger CE", 0.4),
    ("VBUS", ("D1", "1"), ("U3", "5V"), "≈ 0.1–0.5 A", "D1 to SuperMini 5 V (LDO input on battery)", 0.5),
]


def mm(v):
    return pcbnew.ToMM(v)


def seg_dist(p, a, b):
    ax, ay, bx, by, px, py = *a, *b, *p
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def main():
    b = pcbnew.LoadBoard(os.path.join(HERE, "..", "kicad_b", "grindzero_b.kicad_pcb"))
    rows, bad = [], 0
    for net, (ra, pa), (rb, pb), cur, why, imax in PATHS:
        segs, vias = [], []
        for t in b.GetTracks():
            if t.GetNetname().split("/")[-1] != net:
                continue
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition()
                vias.append(((mm(p.x), mm(p.y)), mm(t.GetWidth(pcbnew.F_Cu)) / 2))
            else:
                s, e = t.GetStart(), t.GetEnd()
                segs.append(((mm(s.x), mm(s.y)), (mm(e.x), mm(e.y)), mm(t.GetWidth()), t.GetLayer()))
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
                if v[0] == "s" and width[v] < WIDE - 1e-6:
                    a, e = segs[v[1]][:2]
                    ln += math.dist(a, e)
                old = best.get(v)
                if old is None or bw > old[0] + 1e-9 or (abs(bw - old[0]) < 1e-9 and ln < old[1] - 1e-9):
                    best[v] = (bw, ln)
                    prev[v] = u
                    heapq.heappush(heap, (-bw, ln, v))
        if dst not in best:
            rows.append(f"| {net} | {ra}.{pa} → {rb}.{pb} | {why} | {cur} | not connected | | | | **FAIL** |")
            bad += 1
            continue
        bw, ln = best[dst]
        res, u = 0.0, dst
        while u != src:
            if u[0] == "s":
                a, e, w, _ = segs[u[1]]
                res += RHO * math.dist(a, e) * 1e-3 / (w * 1e-3 * CU)
            u = prev[u]
        area = bw / 0.0254 * CU / 25.4e-6                      # mil^2
        dt = (imax / (0.048 * area ** 0.725)) ** (1 / 0.44)
        drop = res * imax
        if ln <= NECK_MAX:
            verdict = "OK"
        elif drop <= DROP_MAX and dt <= DT_MAX:
            verdict = "accepted (computed)"
        else:
            verdict = "**FAIL**"
            bad += 1
        rows.append(f"| {net} | {ra}.{pa} → {rb}.{pb} | {why} | {cur} | {bw:.2f} mm | {ln:.1f} mm | "
                    f"{res * 1e3:.0f} mΩ / {drop * 1e3:.0f} mV | {dt:.1f} K | {verdict} |")
    out = ["# Stage 3 variant B – current-carrying power paths", "",
           f"Widest path between the pads; class width {WIDE} mm, allowed neck-down ≤ {NECK_MAX} mm per path "
           "(SOT-23/SOD-123 pins); otherwise accepted if the drop at the maximum current is ≤ 10 mV and the narrowest segment "
           "warms ≤ 2 K (IPC-2221, 1 oz). Signal branches (dividers, gates, bypass caps, test pads) are not listed.", "",
           "| Net | Path | Function | Current | Bottleneck | Length < 0.5 mm | R / drop at I max | ΔT narrowest | Result |",
           "|---|---|---|---|---|---|---|---|---|"]
    out += rows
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
