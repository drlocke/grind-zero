"""Route the GRIND ZERO variant B board (stage 3, 2 layers): net classes, keep-outs, Freerouting, GND pours, stitching.

Run with KiCad's Python after gen_board.py:
  .../Python.framework/Versions/3.9/bin/python3 route_board.py [passes] [--reimport]

Keep-outs (enclosure frame):
  - SuperMini interior, F.Cu: no tracks, vias or pour under the hand-soldered module (its underside carries bare pads
    and vias); only its castellation pads and the B+/B- holes are there.
  - Ceramic antenna of the SuperMini (rear corner of its far end): no copper on either layer.
  - Screw heads, F.Cu: no tracks/vias within r 2.3 mm of the M2 holes.
--reimport re-applies route_work/board.ses to a regenerated board (placement unchanged).
"""
import math
import os
import subprocess
import sys

import pcbnew

KEEP = []
HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad_b")
BOARD_FILE = os.path.join(KDIR, "grindzero_b.kicad_pcb")
WORK = os.path.join(HERE, "route_work")
FREEROUTING = os.path.expanduser("~/.local/opt/freerouting-2.6.0/freerouting-cli")
MM = pcbnew.FromMM

CLASSES = {   # name: (track, clearance, via dia, via drill, net-name patterns; local nets carry a sheet path prefix)
    "Cell": (0.50, 0.3, 0.6, 0.3, ["*BAT_P", "*BAT_N"]),          # unprotected cell nets: wide, 0.3 mm to everything (review B3-R1)
    "Power": (0.50, 0.2, 0.6, 0.3, ["*BPLUS", "*SYS", "*VBUS"]),  # review B3-R2: 0.5 mm, neck-down only at pins
    "Supply3V3": (0.30, 0.2, 0.6, 0.3, ["3V3", "*AVDD", "GND"]),
}
DEFAULT = (0.25, 0.2, 0.6, 0.3)
SUPERMINI_INNER = (72.7, 18.8, 95.0, 33.2)     # SuperMini outline 70.9-94.4 / 17.0-35.0, inset 1.8 mm (pads reach 1.6 mm in); to the board edge at the USB end (review B3-R6)
SUPERMINI_VIAS = (70.6, 16.7, 95.0, 35.3)      # no vias under / at the edge of the module (its underside has bare pads, review B3-R7)
U2_POUR = (77.6, 9.4, 82.4, 15.2)              # B.Cu under the TP4056: no tracks, so the bottom pour under the thermal vias stays whole (B3-R5)
ANTENNA = (68.0, 22.5, 76.5, 33.2)
HOLES = [(58.3, 31.0), (90.2, 44.3), (71.6, 11.2)]
LEG_HOLES = [(93.3, 21.7), (93.3, 30.3), (89.2, 21.7), (89.2, 30.3)]   # SuperMini USB-C shell legs (footprint)


def set_netclasses(board):
    ns = board.GetDesignSettings().m_NetSettings
    d = ns.GetDefaultNetclass()
    d.SetTrackWidth(MM(DEFAULT[0]))
    d.SetClearance(MM(DEFAULT[1]))
    d.SetViaDiameter(MM(DEFAULT[2]))
    d.SetViaDrill(MM(DEFAULT[3]))
    ns.ClearNetclassPatternAssignments()
    for name, (tw, cl, vd, vdr, nets) in CLASSES.items():
        nc = pcbnew.NETCLASS(name)
        nc.SetTrackWidth(MM(tw))
        nc.SetClearance(MM(cl))
        nc.SetViaDiameter(MM(vd))
        nc.SetViaDrill(MM(vdr))
        ns.SetNetclass(name, nc)
        for n in nets:
            ns.SetNetclassPatternAssignment(n, name)
    ns.RecomputeEffectiveNetclasses()
    board.SynchronizeNetsAndNetClasses(True)


def rect_poly(x0, y0, x1, y1):
    p = pcbnew.SHAPE_POLY_SET()
    p.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        p.Append(MM(x), MM(100 - y))
    KEEP.append(p)
    return p


def circle_poly(cx, cy, r, n=32):
    p = pcbnew.SHAPE_POLY_SET()
    p.NewOutline()
    for k in range(n):
        a = 2 * math.pi * k / n
        p.Append(MM(cx + r * math.cos(a)), MM(100 - (cy + r * math.sin(a))))
    KEEP.append(p)
    return p


def rule_area(board, poly, layers, name, tracks=True, vias=True, fills=True):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    for L in layers:
        ls.AddLayer(L)
    z.SetLayerSet(ls)
    z.SetOutline(poly)
    z.SetDoNotAllowTracks(tracks)
    z.SetDoNotAllowVias(vias)
    z.SetDoNotAllowZoneFills(fills)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(name)
    board.Add(z)


def add_keepouts(board):
    rule_area(board, rect_poly(*SUPERMINI_INNER), [pcbnew.F_Cu], "supermini_top")
    rule_area(board, rect_poly(*SUPERMINI_VIAS), [pcbnew.F_Cu, pcbnew.B_Cu], "supermini_vias", tracks=False, fills=False)
    rule_area(board, rect_poly(*U2_POUR), [pcbnew.B_Cu], "tp4056_pour", vias=False, fills=False)
    rule_area(board, rect_poly(*ANTENNA), [pcbnew.F_Cu, pcbnew.B_Cu], "antenna")
    for i, (x, y) in enumerate(LEG_HOLES):          # NPTH = board edge for KiCad: 0.25 mm rule + margin (Freerouting keeps rule areas only roughly)
        rule_area(board, rect_poly(x - 0.8 - 0.6, y - 1.2 - 0.6, x + 0.8 + 0.6, y + 1.2 + 0.6), [pcbnew.F_Cu, pcbnew.B_Cu],
                  f"usb_leg_{i}", fills=False)
    for i, (x, y) in enumerate(HOLES):
        rule_area(board, circle_poly(x, y, 2.3), [pcbnew.F_Cu], f"screw_head_{i}", fills=False)


def add_gnd_zones(board):
    gnd = board.FindNet("GND")
    edge_poly = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge_poly, True)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(gnd)
        KEEP.append(pcbnew.SHAPE_POLY_SET(edge_poly))
        z.SetOutline(KEEP[-1])
        z.SetLocalClearance(MM(0.25))
        z.SetMinThickness(MM(0.25))
        z.SetThermalReliefGap(MM(0.3))
        z.SetThermalReliefSpokeWidth(MM(0.35))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


def in_rect(x, y, r, m=0.0):
    x0, y0, x1, y1 = r
    return x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m


def stitch_gnd(board, pitch=2.0):
    """GND vias on a grid where a 0.6/0.3 via fits (0.25 mm to other copper, 0.65 mm to the edge, outside keep-outs,
    0.8 mm from signal pads); ties the top and bottom pours together."""
    gnd = board.FindNet("GND")
    ep = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ep, True)
    R, CL = 0.3, 0.25
    segs, discs, rects = [], [], []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            discs.append((pcbnew.ToMM(p.x), 100 - pcbnew.ToMM(p.y), pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2))
        else:
            s, e = t.GetStart(), t.GetEnd()
            segs.append((pcbnew.ToMM(s.x), 100 - pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), 100 - pcbnew.ToMM(e.y), pcbnew.ToMM(t.GetWidth()) / 2))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            rects.append((pcbnew.ToMM(bb.GetLeft()), 100 - pcbnew.ToMM(bb.GetBottom()), pcbnew.ToMM(bb.GetRight()),
                          100 - pcbnew.ToMM(bb.GetTop()), pad.GetNetname()))

    def seg_dist(px, py, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        u = 0 if L2 == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L2))
        return math.hypot(px - (x0 + u * dx), py - (y0 + u * dy))

    added = 0
    for i in range(int((95 - 56) / pitch) + 1):
        for j in range(int((47 - 8.8) / pitch) + 1):
            x, y = 56.6 + i * pitch, 9.4 + j * pitch
            ok = all(ep.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(100 - (y + dy)))) for dx, dy in
                     ((0.65, 0), (-0.65, 0), (0, 0.65), (0, -0.65)))
            ok = ok and all(math.hypot(x - hx, y - hy) > 2.6 for hx, hy in HOLES)
            ok = ok and not in_rect(x, y, SUPERMINI_INNER, 0.4) and not in_rect(x, y, ANTENNA, 0.4)
            if ok:
                for x0, y0, x1, y1, net in rects:
                    need = R + (0.8 if net != "GND" else CL)
                    if math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) < need:
                        ok = False
                        break
            if ok:
                ok = all(seg_dist(x, y, *s[:4]) >= R + CL + s[4] for s in segs)
            if ok:
                ok = all(math.hypot(x - vx, y - vy) >= R + vr + 0.55 for vx, vy, vr in discs)
            if ok:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
                v.SetWidth(MM(0.6))
                v.SetDrill(MM(0.3))
                v.SetNet(gnd)
                board.Add(v)
                discs.append((x, y, R))
                added += 1
    return added


def prune_dangling_vias(board):
    """GND vias whose position is not inside the filled GND pour on BOTH layers (and that no track touches) are removed;
    returns their positions. Zones are refilled afterwards."""
    fills = {}
    for z in board.Zones():
        if not z.GetIsRuleArea() and z.GetNetname() == "GND":
            fills[z.GetLayer()] = z.GetFilledPolysList(z.GetLayer())
    ends = set()
    for t in board.GetTracks():
        if t.GetClass() != "PCB_VIA":
            ends.add((t.GetStart().x, t.GetStart().y))
            ends.add((t.GetEnd().x, t.GetEnd().y))
    drop = []
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]:
        p = v.GetPosition()
        if (p.x, p.y) in ends:
            continue
        if not all(L in fills and fills[L].Contains(p) for L in (pcbnew.F_Cu, pcbnew.B_Cu)):
            drop.append(v)
    out = [(round(pcbnew.ToMM(v.GetPosition().x), 2), round(100 - pcbnew.ToMM(v.GetPosition().y), 2)) for v in drop]
    for v in drop:
        board.Remove(v)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    return out


PREROUTES = [   # (net, layer, width, points)
    # SYS (review B3-R2): Q2 drain -> via outside the module/antenna keep-outs -> B.Cu under the SuperMini at y 19.6 ->
    # up at x 91.25 between the USB-leg holes -> B+ hole; 0.5 mm, ~ 29 mm (~ 30 mOhm)
    ("SYS", pcbnew.F_Cu, 0.5, [(70.45, 20.0), (70.25, 21.55)]),
    ("SYS", pcbnew.B_Cu, 0.5, [(70.25, 21.55), (72.2, 19.6), (91.25, 19.6), (91.25, 24.0), (92.56, 24.0)]),
]
PREVIAS = [("SYS", 70.25, 21.55)]


THERMAL_VIAS = [(79.4, 11.2), (80.6, 11.2), (79.4, 12.3), (80.6, 12.3), (79.4, 13.4), (80.6, 13.4)]   # TP4056 EP (U2 at 80.0|12.3) -> bottom GND pour


def add_thermal_vias(board):
    gnd = board.FindNet("GND")
    for x, y in THERMAL_VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
        v.SetWidth(MM(0.6))
        v.SetDrill(MM(0.3))
        v.SetNet(gnd)
        v.SetLocked(True)
        board.Add(v)


def add_preroutes(board):
    for net, x, y in PREVIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
        v.SetWidth(MM(0.6))
        v.SetDrill(MM(0.3))
        v.SetNet(board.FindNet(net))
        board.Add(v)
    for net, layer, w, pts in PREROUTES:
        n = board.FindNet(net)
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(100 - a[1])))
            t.SetEnd(pcbnew.VECTOR2I(MM(c[0]), MM(100 - c[1])))
            t.SetWidth(MM(w))
            t.SetLayer(layer)
            t.SetNet(n)
            board.Add(t)


def trim_preroutes(board):
    """Freerouting may join a pre-routed stub in its middle: shorten the stub to the junction farthest from its start."""
    for net, layer, w, pts in PREROUTES:
        (sx, sy), (ex, ey) = pts[0], pts[-1]
        stub = None
        joins = []
        for t in board.GetTracks():
            if t.GetClass() == "PCB_VIA" or t.GetNetname() != net or t.GetLayer() != layer:
                continue
            a = (round(pcbnew.ToMM(t.GetStart().x), 3), round(100 - pcbnew.ToMM(t.GetStart().y), 3))
            c = (round(pcbnew.ToMM(t.GetEnd().x), 3), round(100 - pcbnew.ToMM(t.GetEnd().y), 3))
            if {a, c} == {(sx, sy), (ex, ey)}:
                stub = t
                continue
            for p in (a, c):
                # point on the stub line (horizontal or vertical stubs only)
                if (sy == ey and abs(p[1] - sy) < 0.01 and min(sx, ex) - 0.01 <= p[0] <= max(sx, ex) + 0.01) or \
                   (sx == ex and abs(p[0] - sx) < 0.01 and min(sy, ey) - 0.01 <= p[1] <= max(sy, ey) + 0.01):
                    joins.append(p)
        if stub is None or not joins:
            continue
        far = max(joins, key=lambda p: math.hypot(p[0] - sx, p[1] - sy))
        if math.hypot(far[0] - ex, far[1] - ey) > 0.01:
            stub.SetStart(pcbnew.VECTOR2I(MM(sx), MM(100 - sy)))
            stub.SetEnd(pcbnew.VECTOR2I(MM(far[0]), MM(100 - far[1])))
            print(f"preroute {net} trimmed to {far}")


def main(passes, reimport=False):
    os.makedirs(WORK, exist_ok=True)
    board = pcbnew.LoadBoard(BOARD_FILE)
    set_netclasses(board)
    add_keepouts(board)
    if not reimport:
        add_preroutes(board)       # the stored session already contains them
        add_thermal_vias(board)
    dsn, ses = os.path.join(WORK, "board.dsn"), os.path.join(WORK, "board.ses")
    if not reimport:
        if not pcbnew.ExportSpecctraDSN(board, dsn):
            raise SystemExit("DSN export failed")
        r = subprocess.run([FREEROUTING, "-de", dsn, "-do", ses, f"--router.autorouter.max_passes={passes}",
                            "--router.max_threads=8", "--router.neck_width_um=250", "--router.hole_to_hole_um=550",
                            "--router.hole_clearance_um=260", "--router.copper_to_edge_clearance_um=350",
                            "--router.autorouter.via_touching_pad=false", "--router.autorouter.via_in_pad=false"],
                           capture_output=True, text=True, timeout=3000)
        log = r.stdout + r.stderr
        open(os.path.join(WORK, "freerouting.log"), "w").write(log)
        for line in log.splitlines():
            if any(k in line.lower() for k in ("unrouted", "completed", "incomplete", "error")):
                print("  fr:", line[-160:])
    snap = {fp.GetReference(): (fp.GetPosition(), fp.GetOrientationDegrees()) for fp in board.GetFootprints()}
    if not pcbnew.ImportSpecctraSES(board, ses):
        raise SystemExit("SES import failed")
    for fp in board.GetFootprints():
        pos, rot = snap[fp.GetReference()]
        if fp.GetPosition() != pos or fp.GetOrientationDegrees() != rot:
            fp.SetPosition(pos)
            fp.SetOrientationDegrees(rot)
    trim_preroutes(board)
    have = {(round(pcbnew.ToMM(v.GetPosition().x), 2), round(100 - pcbnew.ToMM(v.GetPosition().y), 2))
            for v in board.GetTracks() if v.GetClass() == "PCB_VIA"}
    if not all(p in have for p in THERMAL_VIAS):
        add_thermal_vias(board)        # fixed vias are not returned in the session file
    print("GND stitching vias:", stitch_gnd(board))
    add_gnd_zones(board)
    print("dangling GND vias removed:", prune_dangling_vias(board))
    pcbnew.SaveBoard(BOARD_FILE, board)
    print("saved", BOARD_FILE)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(int(args[0]) if args else 30, reimport="--reimport" in sys.argv)
