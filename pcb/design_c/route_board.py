"""Route the GRIND ZERO variant C board (stage 3, 2 layers): net classes, keep-outs, Freerouting, GND pours, stitching.

Run with KiCad's Python after gen_board.py:
  .../Python.framework/Versions/3.9/bin/python3 route_board.py [passes] [--reimport]

Keep-outs (enclosure frame):
  - ESP32-C3-WROOM-02, F.Cu: no tracks under the module body (its underside is solder-masked except the castellations
    and the GND pad); tented vias are allowed so the pins can drop to B.Cu; the F.Cu GND pour stays (Espressif: GND
    plane under the module). The antenna overhangs the board edge (no copper below it).
  - GND is given to Freerouting as a B.Cu plane (it fans GND pads out with vias); the real pours on both layers and the
    stitching vias are added after the import.
  - BQ24073 U2, B.Cu: no tracks under its exposed pad, so the bottom pour under the thermal vias stays whole.
  - USB-C J1: no tracks under the receptacle body; copper keep-out around the two NPTH locating pegs.
  - Screw heads, F.Cu: no tracks/vias within r 2.3 mm of the M2 holes.
--reimport re-applies route_work/board.ses to a regenerated board (placement unchanged).
"""
import math
import os
import subprocess
import sys

import pcbnew

import nudge_vias

KEEP = []
HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad_c")
BOARD_FILE = os.path.join(KDIR, "grindzero_c.kicad_pcb")
WORK = os.path.join(HERE, "route_work")
FREEROUTING = os.path.expanduser("~/.local/opt/freerouting-2.6.0/freerouting-cli")
MM = pcbnew.FromMM

CLASSES = {   # name: (track, clearance, via dia, via drill, net-name patterns; local nets carry a sheet path prefix)
    "Cell": (0.50, 0.3, 0.6, 0.3, ["*BAT_P", "*BAT_N"]),                  # unprotected cell nets: wide, 0.3 mm to everything
    "Power": (0.40, 0.2, 0.6, 0.3, ["*BPLUS", "*VSYS", "*VBUS"]),         # charger currents up to ~0.5 A (USB500); widened to 0.5 later
    "Supply3V3": (0.40, 0.2, 0.6, 0.3, ["3V3", "*V3V3_LDO", "GND"]),      # module TX peaks ~350 mA
    "Analog": (0.30, 0.2, 0.6, 0.3, ["*AVDD"]),
}
DEFAULT = (0.25, 0.2, 0.6, 0.3)
MODULE_BODY = (67.2, 9.0, 82.8, 22.9)          # WROOM-02 body between the castellation pads (x 66-84, y 9.0-22.9)
MODULE_TOP = (68.8, 9.0, 81.2, 22.9)           # F.Cu track keep-out: body minus 1.6 mm stubs from the pads to vias
MODULE_EPAD = (72.35, 14.5, 75.75, 17.9)       # its 3 x 3 GND pad array (centre 74.04 | 16.2) + margin
U2_POUR = (78.9, 26.3, 81.5, 28.9)             # B.Cu under the BQ24073 exposed pad (80.2 | 27.6)
J1_BODY = (90.2, 15.9, 95.0, 23.1)            # no tracks under the USB-C receptacle body (beyond the D- join at the pad tips)
NPTH = [(90.06, 16.61), (90.06, 22.39)]        # J1 locating pegs, d 0.7
HOLES = [(58.3, 31.0), (91.5, 48.5), (58.6, 16.0)]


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
    mx0, my0, mx1, my1 = MODULE_TOP
    ex0, ey0, ex1, ey1 = MODULE_EPAD
    for i, r in enumerate(((mx0, my0, mx1, ey0), (mx0, ey1, mx1, my1), (mx0, ey0, ex0, ey1), (ex1, ey0, mx1, ey1))):
        rule_area(board, rect_poly(*r), [pcbnew.F_Cu], f"module_top_{i}", vias=False, fills=False)   # tented vias allowed
    rule_area(board, rect_poly(*MODULE_EPAD), [pcbnew.F_Cu], "module_epad", vias=False, fills=False)
    rule_area(board, rect_poly(*U2_POUR), [pcbnew.B_Cu], "bq24073_pour", vias=False, fills=False)
    rule_area(board, rect_poly(*XTAL_GUARD), [pcbnew.B_Cu], "xtal_guard", fills=False)
    rule_area(board, rect_poly(*J1_BODY), [pcbnew.F_Cu, pcbnew.B_Cu], "usb_c_body", vias=False, fills=False)
    for i, (x, y) in enumerate(NPTH):                # NPTH = board edge for KiCad: 0.25 mm rule + margin
        rule_area(board, circle_poly(x, y, 0.35 + 0.55), [pcbnew.F_Cu, pcbnew.B_Cu], f"usb_peg_{i}", fills=False)
    for i, (x, y) in enumerate(HOLES):
        rule_area(board, circle_poly(x, y, 2.3), [pcbnew.F_Cu], f"screw_head_{i}", fills=False)
    add_silk_keepouts(board)


SILK_VIA_GAP = 0.05      # a rule area blocks a via whose copper (r 0.3) touches it: drill edge >= 0.15 + 0.05 from silk (JLC: 0.15)


def add_silk_keepouts(board):
    """No vias under the footprint labels and pin-1 dots (JLC clips silk over drill holes): one via-only rule area per
    silk item (bounding box + SILK_VIA_GAP, both layers; tracks and pours stay allowed). The long board texts
    (identity, JLC number, "1 CELL ONLY") get none - as keep-outs they cut the routing; nudge_vias.py moves the few
    vias that end up under them."""
    n = 0
    items = [i for fp in board.GetFootprints() for i in fp.GraphicalItems()]
    for it in items:
        if it.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            continue
        if it.GetClass() in ("PCB_TEXT", "PCB_FIELD") and not it.IsVisible():
            continue
        bb = it.GetBoundingBox()
        x0, x1 = pcbnew.ToMM(bb.GetLeft()) - SILK_VIA_GAP, pcbnew.ToMM(bb.GetRight()) + SILK_VIA_GAP
        y0, y1 = 100 - pcbnew.ToMM(bb.GetBottom()) - SILK_VIA_GAP, 100 - pcbnew.ToMM(bb.GetTop()) + SILK_VIA_GAP
        rule_area(board, rect_poly(x0, y0, x1, y1), [pcbnew.F_Cu, pcbnew.B_Cu], f"silk_{n}", tracks=False, fills=False)
        n += 1
    return n


def via_forbidden(board, pt, r=0.3):
    """True if a via of radius r at pt would touch a rule area that forbids vias, or its 0.3 mm hole would come closer
    than 0.15 mm to the silkscreen (board texts have no keep-out, see add_silk_keepouts)."""
    for z in board.Zones():
        if z.GetIsRuleArea() and z.GetDoNotAllowVias() and z.Outline().Collide(pt, MM(r)):
            return True
    if not hasattr(board, "_silk_cache"):
        board._silk_cache = nudge_vias.silk_polys(board)
    return any(sp.Collide(pt, MM(0.15 + nudge_vias.SILK_GAP)) for sp in board._silk_cache)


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


def gnd_plane_b(board):
    """Temporary B.Cu GND zone, exported to the DSN as a plane (removed again before the session import)."""
    ep = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(ep, True)
    z = pcbnew.ZONE(board)
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(board.FindNet("GND"))
    KEEP.append(pcbnew.SHAPE_POLY_SET(ep))
    z.SetOutline(KEEP[-1])
    board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill([z])
    return z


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
            cell = t.GetNetname().split("/")[-1] in ("BAT_P", "BAT_N")          # Cell class: 0.3 mm to everything
            segs.append((pcbnew.ToMM(s.x), 100 - pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), 100 - pcbnew.ToMM(e.y),
                         pcbnew.ToMM(t.GetWidth()) / 2 + (0.1 if cell else 0.0)))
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
        for j in range(int((56.5 - 9.0) / pitch) + 1):
            x, y = 56.6 + i * pitch, 9.6 + j * pitch
            ok = all(ep.Contains(pcbnew.VECTOR2I(MM(x + dx), MM(100 - (y + dy)))) for dx, dy in
                     ((0.65, 0), (-0.65, 0), (0, 0.65), (0, -0.65)))
            ok = ok and all(math.hypot(x - hx, y - hy) > 2.6 for hx, hy in HOLES)
            ok = ok and not in_rect(x, y, MODULE_BODY, 0.4) and not in_rect(x, y, U2_POUR, 0.2)
            ok = ok and not via_forbidden(board, pcbnew.VECTOR2I(MM(x), MM(100 - y)))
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


def bridge_gnd_islands(board, ref="U6", pad="19"):
    """Pour fragments whose GND items are not connected to the main GND (the module's ground pad) get a 0.6/0.3 via
    where the fragment overlaps a main-GND fragment of the other layer (both fills shrunk by the via radius, 0.55 mm
    hole-to-hole, via copper >= 0.2 mm from GND SMD pads); repeats until all GND items are connected. Returns the via
    positions."""
    added = []
    gnd = board.FindNet("GND")
    for _ in range(10):
        board.BuildConnectivity()
        start = [p for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber() == pad][0]
        main = {i.m_Uuid.AsString() for i in board.GetConnectivity().GetConnectedItems(start)}
        items = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
        items += [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() == "GND"]
        lost = [i for i in items if i.m_Uuid.AsString() not in main]
        if not lost:
            return added
        frags = {}
        for z in board.Zones():
            if z.GetIsRuleArea() or z.GetNetname() != "GND":
                continue
            L = z.GetLayer()
            fp = z.GetFilledPolysList(L)
            for i in range(fp.OutlineCount()):
                sp = pcbnew.SHAPE_POLY_SET()
                sp.AddOutline(fp.Outline(i))
                is_main = any(sp.Contains(it.GetPosition()) and it.IsOnLayer(L) for it in items if it.m_Uuid.AsString() in main)
                is_lost = any(sp.Contains(it.GetPosition()) and it.IsOnLayer(L) for it in lost)
                inner = pcbnew.SHAPE_POLY_SET(sp)
                inner.Inflate(MM(-0.3), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, MM(0.01))
                frags.setdefault(L, []).append((sp, inner, is_main, is_lost))
        holes = [t.GetPosition() for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
        holes += [p.GetPosition() for fp in board.GetFootprints() for p in fp.Pads() if p.HasHole()]
        # the pour reaches GND SMD pads directly: keep the via copper >= 0.2 mm from them (no via in or at a pad)
        smd = [(p, p.GetEffectivePolygon(pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu))
               for fp in board.GetFootprints() for p in fp.Pads()
               if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNetname() == "GND"]

        def near_pad(pt):
            return any(poly.Contains(pt) or poly.SquaredDistance(pt) < MM(0.5) ** 2 for _, poly in smd)
        done = False
        for La, Lb in ((pcbnew.F_Cu, pcbnew.B_Cu), (pcbnew.B_Cu, pcbnew.F_Cu)):
            for sa, inner_a, _, lost_a in frags.get(La, []):
                if not lost_a or done:
                    continue
                bb = sa.BBox()
                for x in range(bb.GetLeft(), bb.GetRight(), MM(0.1)):
                    for y in range(bb.GetTop(), bb.GetBottom(), MM(0.1)):
                        pt = pcbnew.VECTOR2I(x, y)
                        if not inner_a.Contains(pt) or any(math.hypot(pcbnew.ToMM(pt.x - h.x), pcbnew.ToMM(pt.y - h.y)) < 0.85
                                                           for h in holes) or near_pad(pt) or via_forbidden(board, pt):
                            continue
                        for _, inner_b, main_b, _ in frags.get(Lb, []):
                            if main_b and inner_b.Contains(pt):
                                v = pcbnew.PCB_VIA(board)
                                v.SetPosition(pt)
                                v.SetWidth(MM(0.6))
                                v.SetDrill(MM(0.3))
                                v.SetNet(gnd)
                                board.Add(v)
                                added.append((round(pcbnew.ToMM(x), 2), round(100 - pcbnew.ToMM(y), 2)))
                                done = True
                                break
                        if done:
                            break
                    if done:
                        break
        if not done:
            print("GND islands left without a bridge:", len(lost))
            return added
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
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
    # USB-C GND pads to the adjacent shell legs (the NPTH peg keep-outs starve their pour connection)
    ("GND", pcbnew.F_Cu, 0.3, [(88.97, 16.3), (89.53, 15.18)]),
    ("GND", pcbnew.F_Cu, 0.3, [(88.97, 22.7), (89.53, 23.82)]),
    # VBUS: both USB-C VBUS pads -> vias just left of the pad row -> B.Cu spine at x 87.9 towards C3 / the charger
    ("VBUS", pcbnew.F_Cu, 0.4, [(88.97, 17.1), (87.9, 17.1)]),
    ("VBUS", pcbnew.F_Cu, 0.4, [(88.97, 21.9), (87.9, 21.9)]),
    ("VBUS", pcbnew.B_Cu, 0.5, [(87.9, 17.1), (87.9, 21.9), (87.9, 24.0)]),
    # VBUS trunk to the charger: B.Cu spine on past TP1 and the locked USBC_DN via (86.4 | 27.09), diagonal to a via
    # beside U2.13 (the short F.Cu stubs to U2.13 and C2.1 are left to Freerouting: fixed, they block TMR U2.14 -> R8)
    # (left to Freerouting, the trunk looped 35 mm around the top of the board: 30 mV drop at 0.5 A)
    ("VBUS", pcbnew.B_Cu, 0.6, [(87.9, 24.0), (87.9, 27.4), (85.32, 29.98), (81.13, 29.98)]),
    # GND of the charger: B.Cu from the solid pour under U2 (track-free keep-out bq24073_pour, top edge 28.9) past the
    # VBUS via, between JP1 and C11, to a GND via (the VBUS trunk and the routed signals around U2 otherwise enclose
    # its bottom pour: U2 without GND)
    ("GND", pcbnew.B_Cu, 0.4, [(79.75, 29.15), (79.75, 33.8)]),
]
PREVIAS = [("VBUS", 87.9, 17.1), ("VBUS", 87.9, 21.9), ("VBUS", 87.9, 24.0), ("VBUS", 81.13, 29.98),
           ("GND", 79.75, 33.8)]
NO_TRIM = {("GND", (79.75, 29.15))}   # links, not stubs: a junction on them must not shorten them

# USB data lines, fixed (locked) before Freerouting so both pass through the USBLC6 (review C3-R6):
#   J1 -> U1 right pin (1 = D+ / 3 = D-) -> under U1 to the left pin (6 / 4) -> 22 R series resistor R3 / R4 next to it.
# The long runs R3/R4 -> module pins 14/13 are separate two-pad nets (USB_DP/USB_DN) left to Freerouting.
# D- rows B7/A7 are joined at the pad tips (x 89.85, 0.2 mm to the A6 tip), D+ rows A6/B6 on the left of the pad row.
USB_ROUTES = [
    ("USBC_DP", pcbnew.F_Cu, 0.25, [(88.97, 19.25), (88.10, 19.25), (88.10, 20.25), (88.97, 20.25)]),
    ("USBC_DP", pcbnew.F_Cu, 0.25, [(88.10, 20.25), (87.14, 20.25)]),
    ("USBC_DP", pcbnew.B_Cu, 0.25, [(87.14, 20.25), (87.0, 20.39), (87.0, 22.0)]),        # under the CC2 track
    ("USBC_DP", pcbnew.F_Cu, 0.25, [(87.0, 22.0), (87.0, 25.25), (87.55, 25.25)]),
    ("USBC_DP", pcbnew.F_Cu, 0.25, [(87.0, 25.25), (85.25, 25.25), (85.25, 24.28)]),     # under U1 to pin 6 -> R3.1
    ("USBC_DN", pcbnew.F_Cu, 0.2, [(88.97, 18.75), (89.85, 18.75), (89.85, 19.75), (88.97, 19.75)]),
    ("USBC_DN", pcbnew.F_Cu, 0.25, [(88.97, 18.75), (87.72, 18.75), (87.21, 19.27), (85.95, 20.53), (85.95, 21.24)]),
    ("USBC_DN", pcbnew.B_Cu, 0.25, [(85.95, 21.24), (85.95, 26.64), (86.4, 27.09)]),
    ("USBC_DN", pcbnew.F_Cu, 0.25, [(86.4, 27.09), (86.4, 27.15)]),                         # via under U1, mid-way
    ("USBC_DN", pcbnew.F_Cu, 0.25, [(87.55, 27.15), (85.25, 27.15), (85.25, 28.12)]),     # pin 3 -> under U1 -> pin 4 -> R4.1
]
USB_VIAS = [("USBC_DP", 87.14, 20.25), ("USBC_DP", 87.0, 22.0), ("USBC_DN", 85.95, 21.24), ("USBC_DN", 86.4, 27.09)]
XTAL_GUARD = (58.4, 9.4, 63.0, 13.3)          # B.Cu: no tracks/vias under the 32 kHz crystal and its load caps (C3-R17)
RT1_GAP = (72.6, 54.4, 75.4, 56.5)             # no top pour around the on-board NTC (thermal gap, concept §4 / C3-R3);
                                               # its GND pad reaches the bottom pour through one thin track and via


def add_usb_routes(board):
    """Locked USB tracks/vias (Freerouting treats them as fixed; the session import drops them, so they are re-added)."""
    have = {(round(pcbnew.ToMM(t.GetStart().x), 2), round(pcbnew.ToMM(t.GetStart().y), 2),
             round(pcbnew.ToMM(t.GetEnd().x), 2), round(pcbnew.ToMM(t.GetEnd().y), 2), t.GetLayer())
            for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"}
    vias = {(round(pcbnew.ToMM(v.GetPosition().x), 2), round(pcbnew.ToMM(v.GetPosition().y), 2))
            for v in board.GetTracks() if v.GetClass() == "PCB_VIA"}
    for net, x, y in USB_VIAS:
        if (round(x, 2), round(100 - y, 2)) in vias:
            continue
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
        v.SetWidth(MM(0.6))
        v.SetDrill(MM(0.3))
        v.SetNet(find_net(board, net))
        v.SetLocked(True)
        board.Add(v)
    for net, layer, w, pts in USB_ROUTES:
        n = find_net(board, net)
        for a, c in zip(pts, pts[1:]):
            if (round(a[0], 2), round(100 - a[1], 2), round(c[0], 2), round(100 - c[1], 2), layer) in have:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(100 - a[1])))
            t.SetEnd(pcbnew.VECTOR2I(MM(c[0]), MM(100 - c[1])))
            t.SetWidth(MM(w))
            t.SetLayer(layer)
            t.SetNet(n)
            t.SetLocked(True)
            board.Add(t)


THERMAL_VIAS = [(79.6, 27.6), (80.8, 27.6), (80.2, 27.0), (80.2, 28.2),             # BQ24073 EP (80.2 | 27.6) -> bottom pour,
                                                                                    # on the axes between the 4 paste windows (hole 0.15 mm
                                                                                    # from the paste, 0.55 mm hole to hole)
                (73.49, 15.65), (74.59, 15.65), (73.49, 16.75), (74.59, 16.75),    # WROOM-02 GND pad array, between the pads
                (90.8, 19.5)]                                                       # B.Cu pour under the USB-C body (else an island)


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


def find_net(board, net):
    """Net by full or short name (local nets carry the sheet path)."""
    return board.FindNet(net) or board.FindNet(str([k for k in board.GetNetsByName().keys() if str(k).split("/")[-1] == net][0]))


def add_preroutes(board):
    for net, x, y in PREVIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(100 - y)))
        v.SetWidth(MM(0.6))
        v.SetDrill(MM(0.3))
        v.SetNet(find_net(board, net))
        board.Add(v)
    for net, layer, w, pts in PREROUTES:
        n = find_net(board, net)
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
        if (net, pts[0]) in NO_TRIM:
            continue
        (sx, sy), (ex, ey) = pts[0], pts[-1]
        stub = None
        joins = []
        for t in board.GetTracks():
            if t.GetClass() == "PCB_VIA" or t.GetNetname().split("/")[-1] != net or t.GetLayer() != layer:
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
    add_usb_routes(board)          # locked: not in the session, re-added after the import below
    dsn, ses = os.path.join(WORK, "board.dsn"), os.path.join(WORK, "board.ses")
    if not reimport:
        plane = gnd_plane_b(board)
        if not pcbnew.ExportSpecctraDSN(board, dsn):
            raise SystemExit("DSN export failed")
        board.Remove(plane)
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
    add_usb_routes(board)
    zero = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetStart() == t.GetEnd()]
    for t in zero:                     # Freerouting occasionally returns zero-length segments (DRC: dangling track)
        board.Remove(t)
    if zero:
        print("zero-length tracks removed:", len(zero))
    have = {(round(pcbnew.ToMM(v.GetPosition().x), 2), round(100 - pcbnew.ToMM(v.GetPosition().y), 2))
            for v in board.GetTracks() if v.GetClass() == "PCB_VIA"}
    if not all(p in have for p in THERMAL_VIAS):
        add_thermal_vias(board)        # fixed vias are not returned in the session file
    rule_area(board, rect_poly(*RT1_GAP), [pcbnew.F_Cu], "ntc_thermal_gap", tracks=False, vias=False)
    print("GND stitching vias:", stitch_gnd(board))
    add_gnd_zones(board)
    print("dangling GND vias removed:", prune_dangling_vias(board))
    print("GND island bridges:", bridge_gnd_islands(board))
    pcbnew.SaveBoard(BOARD_FILE, board)
    print("saved", BOARD_FILE)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(int(args[0]) if args else 30, reimport="--reimport" in sys.argv)
