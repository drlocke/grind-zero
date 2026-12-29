"""Hand edits after the Freerouting import (stage 3 variant C; run with KiCad's Python after route_board.py --reimport and
the fixes in fixes.txt, before widen_power.py). Coordinates in the enclosure frame (x | 100 - KiCad y), mm.

E1  BAT_N J4.2 -> trunk: Freerouting leads it on B.Cu around the J4.1 pad (BAT_P) at 0.25 mm, 0.3 mm from that pad (the
    Cell clearance), so it cannot be widened. J4 is through-hole: the edit takes BAT_N from J4.2 on F.Cu past J4.1 to a
    via on the B.Cu trunk (y 49.15) and removes the three B.Cu segments.
E2  BAT_N U3.2 -> C9.2: Freerouting squeezes it at 0.25 mm between U3 pad 3 (XB_VDD) and the BPLUS via at
    (84.888 | 48.012), 1.8 mm long - too long for a pin neck-down (2.8 K at 0.5 A). The edit moves that via to
    (84.5 | 47.3), clear of the SCL track on B.Cu (its F.Cu and B.Cu stubs follow), and leads BAT_N at 0.5 mm on x 84.45
    between pad 3 and the vias.

Each edit checks that the board still has the expected geometry and stops otherwise (a new Freerouting session needs
a new look at the edits). Usage: post_edits.py [board.kicad_pcb]
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "kicad_c", "grindzero_c.kicad_pcb")
MM = pcbnew.FromMM


def pt(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(100 - y))


def near(p, x, y):
    return abs(pcbnew.ToMM(p.x) - x) < 0.02 and abs(100 - pcbnew.ToMM(p.y) - y) < 0.02


def seg(b, net, layer, a, c):
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK" and t.GetNetname().split("/")[-1] == net and t.GetLayer() == layer and \
                ((near(t.GetStart(), *a) and near(t.GetEnd(), *c)) or (near(t.GetStart(), *c) and near(t.GetEnd(), *a))):
            return t
    sys.exit(f"post_edits: {net} segment {a} -> {c} not found (new routing session? check the edits)")


def track(b, net, layer, w, pts):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pt(*a))
        t.SetEnd(pt(*c))
        t.SetWidth(MM(w))
        t.SetLayer(layer)
        t.SetNet(net)
        b.Add(t)


def via(b, net, x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pt(x, y))
    v.SetWidth(MM(0.6))
    v.SetDrill(MM(0.3))
    v.SetNet(net)
    b.Add(v)


def main():
    b = pcbnew.LoadBoard(PCB)
    # E1
    old = [seg(b, "BAT_N", pcbnew.B_Cu, (61.6, 53.8), (60.26, 52.46)),
           seg(b, "BAT_N", pcbnew.B_Cu, (60.26, 52.46), (60.26, 51.2)),
           seg(b, "BAT_N", pcbnew.B_Cu, (60.26, 51.2), (62.31, 49.15))]
    trunk = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname().split("/")[-1] == "BAT_N"
             and t.GetLayer() == pcbnew.B_Cu and t not in old and (near(t.GetStart(), 62.31, 49.15) or
                                                                  near(t.GetEnd(), 62.31, 49.15))]
    if len(trunk) != 1:
        sys.exit("post_edits: BAT_N trunk at (62.31, 49.15) not found (new routing session? check the edits)")
    trunk = trunk[0]
    net = trunk.GetNet()
    for t in old:
        b.Remove(t)
    if near(trunk.GetStart(), 62.31, 49.15):
        trunk.SetStart(pt(63.2, 49.15))
    else:
        trunk.SetEnd(pt(63.2, 49.15))
    track(b, net, pcbnew.F_Cu, 0.5, [(61.6, 53.8), (62.4, 53.8), (63.2, 53.0), (63.2, 49.15)])
    via(b, net, 63.2, 49.15)
    print("post_edits: E1 BAT_N J4.2 on F.Cu to a via on the trunk")
    # E2
    v = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname().split("/")[-1] == "BPLUS"
         and near(t.GetPosition(), 84.888, 48.012)]
    if len(v) != 1:
        sys.exit("post_edits: BPLUS via at (84.888, 48.012) not found (new routing session? check the edits)")
    v[0].SetPosition(pt(84.5, 47.3))
    f = seg(b, "BPLUS", pcbnew.F_Cu, (84.888, 47.252), (84.888, 48.012))
    k = seg(b, "BPLUS", pcbnew.B_Cu, (84.643, 48.012), (84.888, 48.012))
    for t in (f, k):
        if near(t.GetStart(), 84.888, 48.012):
            t.SetStart(pt(84.5, 47.3))
        else:
            t.SetEnd(pt(84.5, 47.3))
    for a, c in (((83.816, 48.2), (84.323, 48.706)), ((84.323, 48.706), (84.323, 49.758)),
                 ((84.323, 49.758), (83.68, 50.4))):
        b.Remove(seg(b, "BAT_N", pcbnew.F_Cu, a, c))
    track(b, net, pcbnew.F_Cu, 0.5, [(83.816, 48.2), (84.25, 48.2), (84.45, 48.4), (84.45, 49.9), (83.95, 50.4),
                                     (83.68, 50.4)])
    print("post_edits: E2 BAT_N U3.2 -> C9.2 at 0.5 mm past the moved BPLUS via")
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(PCB, b)


if __name__ == "__main__":
    main()
