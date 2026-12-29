"""Route the GRIND ZERO board (stage 3): net classes, GND fan-out vias, Freerouting, GND pours.

Run with KiCad's Python after gen_board.py:
  .../Python.framework/Versions/3.9/bin/python3 route_board.py [passes]

Steps
1. Net classes (track width, clearance, vias) matching pcb/kicad/grindzero.kicad_dru.
2. In1.Cu GND zone (exported as a Specctra plane, so Freerouting fans GND out to it) and edge keep-outs.
3. Export Specctra DSN, run Freerouting CLI, import the session.
4. GND zones on all four layers (In1.Cu = solid plane without tracks), filled.
"""
import math
import os
import re
import subprocess
import sys

import faulthandler

import pcbnew

faulthandler.enable()
KEEP = []      # SHAPE_POLY_SET objects handed to ZONE.SetOutline must outlive the zone (no ownership transfer in SWIG)

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad")
BOARD_FILE = os.path.join(KDIR, "grindzero.kicad_pcb")
WORK = os.path.join(HERE, "route_work")
FREEROUTING = os.path.expanduser("~/.local/opt/freerouting-2.6.0/freerouting-cli")
MM = pcbnew.FromMM

CLASSES = {   # name: (track, clearance, via dia, via drill, net-name patterns; local nets carry a sheet path prefix)
    "Power": (0.30, 0.16, 0.6, 0.3, ["*VBUS", "VSYS", "BPLUS", "*BAT_P", "*BAT_N", "*FS_D"]),
    "Supply3V3": (0.30, 0.16, 0.6, 0.3, ["3V3", "*V3V3_LDO", "*AVDD"]),
    "USB": (0.25, 0.16, 0.6, 0.3, ["USB_DP", "USB_DN"]),
}
DEFAULT = (0.20, 0.16, 0.6, 0.3)     # 0.16: Freerouting rounds clearances; KiCad DRC checks 0.15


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


def copper_obstacles(board):
    """(x, y, half_w, half_h, net) for every pad, in mm, KiCad frame."""
    obs = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            obs.append((pcbnew.ToMM(bb.GetCenter().x), pcbnew.ToMM(bb.GetCenter().y),
                        pcbnew.ToMM(bb.GetWidth()) / 2, pcbnew.ToMM(bb.GetHeight()) / 2,
                        pad.GetNetname(), pad.IsOnLayer(pcbnew.F_Cu), pad.IsOnLayer(pcbnew.B_Cu)))
    return obs


def gnd_fanout(board):
    gnd = board.FindNet("GND")
    obs = copper_obstacles(board)
    outline = board.GetBoardEdgesBoundingBox()
    edge_poly = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge_poly, True)
    vias = []
    VIA_R, CL = 0.3, 0.2

    def free(x, y):
        if not edge_poly.Contains(pcbnew.VECTOR2I(MM(x), MM(y))):
            return False
        # distance to the board edge (copper to edge >= 0.3 mm)
        for dx, dy in ((0.65, 0), (-0.65, 0), (0, 0.65), (0, -0.65)):
            if not edge_poly.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(y + dy))):
                return False
        for ox, oy, hw, hh, net, f, b in obs:
            dx, dy = max(abs(x - ox) - hw, 0), max(abs(y - oy) - hh, 0)
            if math.hypot(dx, dy) < VIA_R + CL + (0 if net == "GND" else 0.05):
                if net != "GND" or (abs(x - ox) < hw and abs(y - oy) < hh):
                    return False
        for vx, vy in vias:
            if math.hypot(x - vx, y - vy) < 2 * VIA_R + 0.25:
                return False
        return True

    count, failed = 0, []
    for fp in board.GetFootprints():
        if fp.IsFlipped():
            continue
        for pad in fp.Pads():
            if pad.GetNetname() != "GND" or pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                continue
            if fp.GetReference() == "U6" and pad.GetNumber() != "GND":
                pass
            bb = pad.GetBoundingBox()
            cx, cy = pcbnew.ToMM(bb.GetCenter().x), pcbnew.ToMM(bb.GetCenter().y)
            hw, hh = pcbnew.ToMM(bb.GetWidth()) / 2, pcbnew.ToMM(bb.GetHeight()) / 2
            if fp.GetReference() == "U6" and pad.GetNumber() == "GND" and hw > 0.5:
                # module centre pads: via in the pad (Espressif land pattern shows thermal vias)
                cand = [(cx, cy)]
            else:
                cand = []
                for dist in (0.55, 0.75, 1.0, 1.3):
                    for ang in range(0, 360, 30):
                        a = math.radians(ang)
                        cand.append((cx + math.cos(a) * (hw + dist), cy + math.sin(a) * (hh + dist)))
                cand.sort(key=lambda p: math.hypot(p[0] - cx, p[1] - cy))
            done = False
            for x, y in cand:
                if (x, y) == (cx, cy) or free(x, y):
                    v = pcbnew.PCB_VIA(board)
                    v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
                    v.SetWidth(MM(0.6))
                    v.SetDrill(MM(0.3))
                    v.SetNet(gnd)
                    board.Add(v)
                    if (x, y) != (cx, cy):
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(pcbnew.VECTOR2I(MM(cx), MM(cy)))
                        t.SetEnd(pcbnew.VECTOR2I(MM(x), MM(y)))
                        t.SetWidth(MM(0.3))
                        t.SetLayer(pcbnew.F_Cu)
                        t.SetNet(gnd)
                        board.Add(t)
                    vias.append((x, y))
                    count += 1
                    done = True
                    break
            if not done:
                failed.append(f"{fp.GetReference()}.{pad.GetNumber()}")
    return count, failed


def add_plane_and_keepouts(board):
    """In1.Cu: GND zone, exported to Freerouting as a plane (it then fans GND out to the plane by itself).
    Edge keep-out: thin rule areas along every outline segment (no tracks/vias within 0.35 mm of the edge)."""
    gnd = board.FindNet("GND")
    ep = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ep, True)
    z = pcbnew.ZONE(board)
    z.SetLayer(pcbnew.In1_Cu)
    z.SetNet(gnd)
    KEEP.append(pcbnew.SHAPE_POLY_SET(ep))
    z.SetOutline(KEEP[-1])
    z.SetLocalClearance(MM(0.2))
    z.SetMinThickness(MM(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    board.Add(z)
    outl = ep.Outline(0)
    pts = [(pcbnew.ToMM(outl.CPoint(i).x), pcbnew.ToMM(outl.CPoint(i).y)) for i in range(outl.PointCount())]
    w = 0.35
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        nx, ny = -(y1 - y0) / L * w, (x1 - x0) / L * w
        ux, uy = (x1 - x0) / L * w, (y1 - y0) / L * w
        poly = pcbnew.SHAPE_POLY_SET()
        poly.NewOutline()
        for px, py in ((x0 - ux + nx, y0 - uy + ny), (x1 + ux + nx, y1 + uy + ny),
                       (x1 + ux - nx, y1 + uy - ny), (x0 - ux - nx, y0 - uy - ny)):
            poly.Append(MM(px), MM(py))
        ra = pcbnew.ZONE(board)
        ra.SetIsRuleArea(True)
        ra.SetLayerSet(pcbnew.LSET.AllCuMask())
        KEEP.append(poly)
        ra.SetOutline(poly)
        ra.SetDoNotAllowTracks(True)
        ra.SetDoNotAllowVias(True)
        ra.SetDoNotAllowZoneFills(False)
        ra.SetDoNotAllowPads(False)
        ra.SetDoNotAllowFootprints(False)
        ra.SetZoneName("edge_keepout")
        board.Add(ra)


MODULE_INNER = (69.0, 11.6, 79.6, 22.0)        # enclosure frame: module centre area (F.Cu: no tracks); a 1.2 mm ring next to the pads stays free for fan-out vias


def add_module_keepout(board):
    x0, y0, x1, y1 = MODULE_INNER
    poly = pcbnew.SHAPE_POLY_SET()
    poly.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        poly.Append(MM(x), MM(100 - y))
    KEEP.append(poly)
    ra = pcbnew.ZONE(board)
    ra.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ra.SetLayerSet(ls)
    ra.SetOutline(poly)
    ra.SetDoNotAllowTracks(True)
    ra.SetDoNotAllowVias(False)
    ra.SetDoNotAllowZoneFills(False)
    ra.SetDoNotAllowPads(False)
    ra.SetDoNotAllowFootprints(False)
    ra.SetZoneName("module_top_keepout")
    board.Add(ra)


# Hand pre-routes (enclosure frame) where the autorouter could not escape a fine-pitch pin: (net, layer, width, points)
PREROUTES = [
    ("VSYS", pcbnew.F_Cu, 0.3, [(84.55, 29.75), (84.05, 29.75), (84.075, 28.7)]),   # BQ24073 OUT pins 10/11 -> C2
    # BQ24073 CHG (pin 9) escapes between the two pads of C2 to a via (0.15 mm to both pads)
    ("CHG_N", pcbnew.F_Cu, 0.2, [(83.55, 30.1), (83.55, 29.6), (83.3, 29.35), (83.3, 27.8)]),
    # BQ24073 ILIM (pin 12) -> R3 pin 1 (R3 rotated so its GND pad points away)
    ("/USB input and charger/ILIM", pcbnew.F_Cu, 0.2, [(85.05, 30.1), (85.05, 29.5), (85.4, 29.15), (85.4, 28.96)]),
    # VBAT divider: R27 sits between Q6 source (BPLUS) and gate (VBD_G); Q7 drain -> R27 pin 2
    ("BPLUS", pcbnew.F_Cu, 0.25, [(73.55, 25.59), (74.7, 25.15)]),
    ("/Battery, protection and fuel gauge/VBD_G", pcbnew.F_Cu, 0.2, [(73.55, 26.61), (74.7, 27.05)]),
    ("/Battery, protection and fuel gauge/VBD_G", pcbnew.F_Cu, 0.2, [(71.95, 26.1), (72.45, 26.61), (73.55, 26.61)]),
    # BQ24073 CE (pin 4) -> R12 pin 1 (R12 turned so its CE pad faces the charger)
    ("CE", pcbnew.F_Cu, 0.2, [(83.55, 33.1), (83.55, 33.6), (81.71, 33.6), (81.71, 34.0)]),
    # BQ24073 EN1 (pin 6) -> R15 pin 2 placed right next to it
    ("/USB input and charger/EN1", pcbnew.F_Cu, 0.2, [(82.8, 31.85), (81.85, 31.85), (81.85, 31.95)]),
]
PREVIAS = [   # (net, x, y[, diameter])
    ("CHG_N", 83.3, 27.8),
    ("GND", 72.3, 19.6),          # bottom pour island at JP1 pad 2 (under the module) -> In1 plane
]
# BQ24073 exposed pad: 4 thermal vias 0.3/0.45 mm on the cross between the 4 paste windows (U2 at 84.3|31.6).
# Added AFTER routing (otherwise Freerouting adopts the small via size everywhere); during routing In2/B.Cu under the
# pad are kept free of tracks.
THERMAL_VIAS = [(84.3, 32.15), (84.3, 31.05), (83.75, 31.6), (84.85, 31.6)]
U2_PAD_AREA = (83.35, 30.65, 85.25, 32.55)
KEEPOUT_F = [   # F.Cu: no tracks, no vias (enclosure frame) - copper under the grounded USB shell / under screw heads
    ("rect", (89.75, 21.6, 95.0, 30.4)),
    ("circ", (58.3, 31.0, 2.3)), ("circ", (90.2, 44.3, 2.3)), ("circ", (90.2, 17.5, 2.3)),
]


def add_thermal_vias(board):
    gnd = board.FindNet("GND")
    for x, y in THERMAL_VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
        v.SetWidth(MM(0.45))
        v.SetDrill(MM(0.3))
        v.SetNet(gnd)
        v.SetLocked(True)
        board.Add(v)


def in_keepout(x, y, margin=0.35):
    """enclosure-frame point inside one of the F.Cu mechanical keep-outs (+ margin)?"""
    for kind, par in KEEPOUT_F:
        if kind == "rect":
            x0, y0, x1, y1 = par
            if x0 - margin <= x <= x1 + margin and y0 - margin <= y <= y1 + margin:
                return True
        else:
            cx, cy, r = par
            if math.hypot(x - cx, y - cy) <= r + margin:
                return True
    x0, y0, x1, y1 = U2_PAD_AREA
    return x0 - 0.4 <= x <= x1 + 0.4 and y0 - 0.4 <= y <= y1 + 0.4


def add_mech_keepouts(board):
    # tracks only, on In2/B.Cu under the BQ24073 exposed pad (thermal vias go there after routing)
    x0, y0, x1, y1 = U2_PAD_AREA
    poly = pcbnew.SHAPE_POLY_SET()
    poly.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        poly.Append(MM(x), MM(100 - y))
    KEEP.append(poly)
    ra = pcbnew.ZONE(board)
    ra.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.In2_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    ra.SetLayerSet(ls)
    ra.SetOutline(poly)
    ra.SetDoNotAllowTracks(True)
    ra.SetDoNotAllowVias(False)
    ra.SetDoNotAllowZoneFills(False)
    ra.SetDoNotAllowPads(False)
    ra.SetDoNotAllowFootprints(False)
    ra.SetZoneName("u2_pad_keepout")
    board.Add(ra)
    for kind, par in KEEPOUT_F:
        poly = pcbnew.SHAPE_POLY_SET()
        poly.NewOutline()
        if kind == "rect":
            x0, y0, x1, y1 = par
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        else:
            cx, cy, r = par
            pts = [(cx + r * math.cos(a * math.pi / 12), cy + r * math.sin(a * math.pi / 12)) for a in range(24)]
        for x, y in pts:
            poly.Append(MM(x), MM(100 - y))
        KEEP.append(poly)
        ra = pcbnew.ZONE(board)
        ra.SetIsRuleArea(True)
        ls = pcbnew.LSET()
        ls.AddLayer(pcbnew.F_Cu)
        ra.SetLayerSet(ls)
        ra.SetOutline(poly)
        ra.SetDoNotAllowTracks(True)
        ra.SetDoNotAllowVias(True)
        ra.SetDoNotAllowZoneFills(False)
        ra.SetDoNotAllowPads(False)
        ra.SetDoNotAllowFootprints(False)
        ra.SetZoneName("mech_keepout")
        board.Add(ra)


def add_preroutes(board):
    for netname, layer, w, pts in PREROUTES:
        net = board.FindNet(netname)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(MM(x0), MM(100 - y0)))
            t.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(100 - y1)))
            t.SetWidth(MM(w))
            t.SetLayer(layer)
            t.SetNet(net)
            t.SetLocked(True)
            board.Add(t)
    for pv in PREVIAS:
        netname, x, y = pv[:3]
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
        v.SetWidth(MM(pv[3] if len(pv) > 3 else 0.6))
        v.SetDrill(MM(0.3))
        v.SetNet(board.FindNet(netname))
        v.SetLocked(True)
        board.Add(v)
    jp1 = board.FindFootprintByReference("JP1")          # short bottom stub JP1 pad 2 (GND) -> via
    for pad in jp1.Pads():
        if pad.GetNetname() == "GND":
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pad.GetPosition())
            t.SetEnd(pcbnew.VECTOR2I(MM(72.3), MM(100 - 19.6)))
            t.SetWidth(MM(0.3))
            t.SetLayer(pcbnew.B_Cu)
            t.SetNet(board.FindNet("GND"))
            t.SetLocked(True)
            board.Add(t)


def plane_layer(dsn_in, dsn_out):
    s = open(dsn_in).read()
    s = re.sub(r'\(layer In1\.Cu\s*\(type signal\)', '(layer In1.Cu (type power)', s)
    open(dsn_out, "w").write(s)


def strip_gnd(dsn_in, dsn_out):
    s = open(dsn_in).read()
    # In1.Cu is the solid GND plane: declare it a plane ("power") layer so Freerouting does not route on it
    s = re.sub(r'\(layer In1\.Cu\s*\(type signal\)', '(layer In1.Cu (type power)', s)
    # remove the GND net from the network section so Freerouting does not route it
    s2, n = re.subn(r'\(net GND\s*\(pins[^)]*\)\s*\)', "", s)
    s2 = re.sub(r'(\(class [^\n]*?)\bGND\b', r"\1", s2)
    open(dsn_out, "w").write(s2)
    return n


def add_gnd_zones(board):
    gnd = board.FindNet("GND")
    edge_poly = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge_poly, True)
    for layer in (pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(gnd)
        KEEP.append(pcbnew.SHAPE_POLY_SET(edge_poly))
        z.SetOutline(KEEP[-1])
        z.SetLocalClearance(MM(0.2))
        z.SetMinThickness(MM(0.2))
        z.SetThermalReliefGap(MM(0.25))
        z.SetThermalReliefSpokeWidth(MM(0.3))
        # SMD GND pads connect solidly (reflow assembly; avoids starved thermals on 0402 pads)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(0)
        board.Add(z)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def stitch_gnd(board, pitch=1.2):
    """GND stitching vias on a grid wherever a 0.6/0.3 via fits on every copper layer (0.2 mm to any other copper,
    0.65 mm to the board edge, 2.5 mm from screw holes, not under the module's top-side keep-out centre is fine).
    Connects every GND pour fragment to the In1 plane."""
    gnd = board.FindNet("GND")
    ep = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ep, True)
    R, CL = 0.3, 0.2
    segs, discs = [], []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            discs.append((pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2, t.GetNetname()))
        else:
            s, e = t.GetStart(), t.GetEnd()
            segs.append((pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y), pcbnew.ToMM(t.GetWidth()) / 2, t.GetNetname()))
    rects = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            rects.append((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom()), pad.GetNetname()))
    holes = [(58.3, 100 - 31.0), (90.2, 100 - 44.3), (90.2, 100 - 17.5)]

    def seg_dist(px, py, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        u = 0 if L2 == 0 else max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / L2))
        return math.hypot(px - (x0 + u * dx), py - (y0 + u * dy))

    added = 0
    bb = ep.BBox()
    x = pcbnew.ToMM(bb.GetLeft()) + 0.8
    while x < pcbnew.ToMM(bb.GetRight()):
        y = pcbnew.ToMM(bb.GetTop()) + 0.8
        while y < pcbnew.ToMM(bb.GetBottom()):
            ok = all(ep.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(y + dy))) for dx, dy in
                     ((0.65, 0), (-0.65, 0), (0, 0.65), (0, -0.65), (0.46, 0.46), (-0.46, 0.46), (0.46, -0.46), (-0.46, -0.46)))
            ok = ok and all(math.hypot(x - hx, y - hy) > 2.6 for hx, hy in holes)
            ok = ok and not in_keepout(x, 100 - y)
            if ok:
                for x0, y0, x1, y1, net in rects:
                    # keep 0.8 mm from signal pads (their escape room), 0.2 mm (+ring gap 0.12) from GND pads
                    need = R + (0.8 if net != "GND" else max(CL, 0.12))
                    if math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) < need:
                        ok = False
                        break
            if ok:
                for x0, y0, x1, y1, hw, net in segs:
                    if seg_dist(x, y, x0, y0, x1, y1) < R + CL + hw:
                        ok = False
                        break
            if ok:
                for vx, vy, vr, net in discs:
                    if math.hypot(x - vx, y - vy) < R + vr + max(CL, 0.55):    # hole-to-hole >= 0.55 mm edge to edge
                        ok = False
                        break
            if ok:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
                v.SetWidth(MM(0.6))
                v.SetDrill(MM(0.3))
                v.SetNet(gnd)
                board.Add(v)
                discs.append((x, y, R, "GND"))
                added += 1
            y += pitch
        x += pitch
    return added


def main(passes, cont=False, reimport=False):
    os.makedirs(WORK, exist_ok=True)
    board = pcbnew.LoadBoard(BOARD_FILE)
    if reimport:
        # board regenerated with unchanged pads (e.g. silkscreen edits): re-apply the last Freerouting session
        set_netclasses(board)
        add_plane_and_keepouts(board)
        add_module_keepout(board)
        add_mech_keepouts(board)
        add_preroutes(board)
        ses = os.path.join(WORK, "board.ses")
        # the session also carries component placement: keep the placement of the regenerated board
        snap = {fp.GetReference(): (fp.GetPosition(), fp.GetOrientationDegrees()) for fp in board.GetFootprints()}
        if not pcbnew.ImportSpecctraSES(board, ses):
            raise SystemExit("SES import failed")
        for fp in board.GetFootprints():
            pos, rot = snap[fp.GetReference()]
            if fp.GetPosition() != pos or fp.GetOrientationDegrees() != rot:
                print("placement restored after SES import:", fp.GetReference())
                fp.SetPosition(pos)
                fp.SetOrientationDegrees(rot)
        add_thermal_vias(board)
        print("GND stitching vias:", stitch_gnd(board))
        add_gnd_zones(board)
        pcbnew.SaveBoard(BOARD_FILE, board)
        print("saved (reimported)", BOARD_FILE)
        return
    if cont:
        # continue from the current routing: keep tracks/vias and the In1 plane, drop the other pours
        set_netclasses(board)        # before any Remove(): SWIG wrappers go stale afterwards
        drop = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetLayer() != pcbnew.In1_Cu]
        for z in drop:
            board.Remove(z)
    else:
        for t in list(board.GetTracks()):
            board.Remove(t)
        for z in list(board.Zones()):
            board.Remove(z)
        set_netclasses(board)
        add_plane_and_keepouts(board)
        add_module_keepout(board)
        add_mech_keepouts(board)
        add_preroutes(board)
    dsn, dsn2, ses = (os.path.join(WORK, f) for f in ("board.dsn", "board_plane.dsn", "board.ses"))
    if not pcbnew.ExportSpecctraDSN(board, dsn):
        raise SystemExit("DSN export failed")
    plane_layer(dsn, dsn2)
    # neck_width 0.25 mm: power/3V3 tracks may only narrow to 0.25 mm at fine-pitch pins (default fallback was 0.15 mm
    # for whole nets); hole_to_hole 0.55 / hole_clearance 0.26 / copper_to_edge 0.35 mm keep margin to the JLC rules.
    r = subprocess.run([FREEROUTING, "-de", dsn2, "-do", ses, f"--router.autorouter.max_passes={passes}",
                        "--router.max_threads=8", "--router.neck_width_um=250", "--router.hole_to_hole_um=550",
                        "--router.hole_clearance_um=260", "--router.copper_to_edge_clearance_um=350",
                        # no vias touching or inside SMD pads (solder wicking, mask slivers < 0.1 mm)
                        "--router.autorouter.via_touching_pad=false", "--router.autorouter.via_in_pad=false"],
                       capture_output=True, text=True, timeout=3000)
    log = r.stdout + r.stderr
    open(os.path.join(WORK, "freerouting.log"), "w").write(log)
    for line in log.splitlines():
        if any(k in line.lower() for k in ("unrouted", "completed", "incomplete", "error", "pass #")):
            print("  fr:", line[-160:])
    if not os.path.exists(ses):
        raise SystemExit("no session file")
    if not pcbnew.ImportSpecctraSES(board, ses):
        raise SystemExit("SES import failed")
    add_thermal_vias(board)
    print("GND stitching vias:", stitch_gnd(board))
    add_gnd_zones(board)
    pcbnew.SaveBoard(BOARD_FILE, board)
    print("saved", BOARD_FILE)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(int(args[0]) if args else 25, cont="--continue" in sys.argv, reimport="--reimport" in sys.argv)
