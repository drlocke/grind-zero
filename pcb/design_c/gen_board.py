"""Generate the GRIND ZERO variant C board (stage 3) from circuit.py: outline, holes, footprints, nets, placement.

Run with KiCad's Python (pcbnew):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 gen_board.py

Coordinates: ENCLOSURE frame of cad/pod/grindzero_v23.scad (x along the scale, y from the front to the back, top view);
KiCad X = x, Y = 100 - y. Rotations are KiCad degrees (counter-clockwise seen from the top).
2 layers, 1.0 mm, board underside z 2.7 (top z 3.7) as variant B.
Layout concept (stage 3, docs/VARIANT_C_CONCEPT.md §4):
  - ESP32-C3-WROOM-02 at the front right, antenna towards the right outer wall; the antenna end overhangs the board
    edge (x 89.0 -> 95.0) so there is no copper below it (Espressif's preferred placement); its rear edge stays in
    front of the display clamp screw head (74.3 | 30.2, z >= 6.7).
  - Right edge behind the module: slide switch SW1 (lever through the wall) and USB-C J1.
  - Rear tongue (y 48-56.5, in front of the cell which moves to y 57.7-97.7): JST-PH (entry towards +x), cell pads,
    protection, fuel gauge, NTC next to the cell.
  - HX711 at the rear left next to the load-cell pads (cable channel at y 44, as variants A/B).
Writes pcb/kicad_c/grindzero_c.kicad_pcb and checks/stage3_placement.json.
"""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import circuit as C            # noqa: E402
import gen_schematic as GS     # noqa: E402  (same deterministic UUIDs as the schematic)

KDIR = os.path.join(HERE, "..", "kicad_c")
BOARD_FILE = os.path.join(KDIR, "grindzero_c.kicad_pcb")
LIB = os.path.join(HERE, "..", "lib", "grindzero.pretty")
STD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(100.0 - y))


OUTLINE = [(56.1, 9.0), (95.0, 9.0), (95.0, 51.0), (89.0, 51.0), (89.0, 56.5), (59.5, 56.5), (59.5, 46.5), (56.1, 46.5),
           (56.1, 28.0), (59.25, 28.0), (59.25, 21.0), (56.1, 21.0)]
# notch / rear corner: >= 3.5 mm from the wall posts (55.725 | 24.5) and (55.725 | 50.0): post d 5.6 up to z 4.5 and its
# counterbore collar d 6.4 up to z 2.8 (above the PCB underside z 2.7) + 0.3 mm
HOLES = [("H1", 58.3, 31.0), ("H2", 91.5, 48.5), ("H3", 58.6, 16.0)]   # M2 DIN 912 (posts follow in stage 5)
MODULE = (75.0, 16.0, 180)      # antenna to the front: antenna x 66-84, y 2.9-9.0 beyond the board edge; body y 9.0-22.9

PLACE = {
    "U6": MODULE,
    # ---- right wall: USB-C (mouth x 96.3) and slide switch (lever through the wall) ----
    "J1": (91.355, 19.5, 90),           # wall opening y 13.25-25.75 (stage 5)
    "SW1": (92.8, 30.0, 90),            # body x 90.6-95.0, y 25.65-34.35, lever slot y 27.7-32.3 (stage 5)
    # ---- front right: module supply + EN, touch P pads ----
    "C14": (85.8, 10.9, 90), "C16": (87.05, 10.4, 90), "J7": (91.25, 10.45, 0),    # J7 labels above the pads (y 12.2)
    "R25": (86.8, 13.9, 90), "C17": (87.85, 13.9, 90), "D3": (91.6, 13.65, 0),
    # ---- strip between module and J1: CC resistors (DP/DN/VBUS/CC fan-out) ----
    "R1": (86.0, 16.4, 90), "R2": (86.2, 22.6, 90),
    # ---- front left: 32 kHz crystal, USB series resistors, module-side resistors ----
    "R26": (63.8, 9.95, 180), "R27": (63.8, 11.25, 180), "Y1": (61.2, 11.2, 90), "C18": (59.1, 11.2, 90), "C19": (63.8, 12.6, 0),
    "R24": (63.8, 19.0, 0), "R9": (63.8, 20.5, 0), "R15": (63.8, 22.0, 0),
    "J6": (63.2, 25.0, 0),
    # ---- behind the module: ESD, charge LED (light hole between the touch pockets), charger ----
    "U1": (86.4, 26.2, 90), "C1": (86.75, 28.65, 90),
    "C3": (89.5, 25.5, 90), "R20": (89.5, 28.0, 90),
    "R3": (85.25, 23.77, 270), "R4": (85.25, 28.63, 90),   # 22 R right after the USBLC6 (J1 -> U1 -> R: unique D+/D- path)
    "D1": (74.3, 24.6, 0), "R14": (71.6, 24.6, 0),
    "U2": (80.2, 27.6, 0), "C4": (83.2, 27.0, 90), "R5": (83.2, 29.9, 90), "C6": (85.5, 30.3, 0), "Q1": (88.6, 31.6, 0),
    "R11": (79.0, 24.2, 0), "R10": (81.2, 24.2, 0), "C7": (77.3, 27.6, 90), "C8": (75.8, 27.6, 90),
    "C2": (81.4, 30.6, 0), "R8": (79.3, 30.6, 180), "R6": (77.2, 30.6, 0), "R7": (77.2, 31.8, 0), "JP1": (79.9, 32.4, 0),
    # ---- LDO, switch OR and sense (under the display, SMD only) ----
    "D2": (88.6, 35.0, 0), "R19": (85.5, 34.6, 0), "C13": (85.5, 35.8, 0),
    "U5": (82.4, 35.6, 0), "C11": (79.6, 35.7, 90), "C5": (76.5, 35.7, 90), "C12": (82.4, 38.4, 0), "C15": (82.4, 40.4, 0),
    "JP3": (85.6, 38.4, 0), "R12": (79.0, 39.0, 0), "R13": (79.0, 40.2, 0),
    "Q4": (88.85, 38.4, 0), "R21": (88.8, 40.6, 0), "R22": (88.8, 41.8, 0), "R23": (88.8, 43.0, 0),
    "J5": (92.85, 41.0, 90), "R28": (89.6, 44.6, 90), "R29": (88.5, 44.6, 90),   # J5 labels left of the pads (x 91.1)
    # ---- HX711 (rear left, as variants A/B) ----
    "J8": (57.7, 40.8, 270), "U7": (66.6, 38.4, 270),
    "Q5": (62.15, 44.9, 0), "R30": (60.8, 40.3, 90), "R31": (60.8, 38.0, 90), "C22": (61.9, 36.5, 90),   # J8 labels x 59.53
    "C20": (67.55, 45.3, 0), "C21": (61.9, 40.3, 90), "C23": (65.1, 44.75, 0), "C24": (71.8, 43.0, 90),
    "R32": (71.6, 38.6, 90), "R33": (71.6, 40.8, 90),
    # ---- rear: cell connector (entry +x), cell pads, protection, fuel gauge, NTC next to the cell ----
    "J4": (61.6, 51.8, 90), "J3": (80.3, 54.0, 0),
    "Q3": (73.6, 48.2, 0), "Q2": (77.6, 48.2, 0), "U3": (82.0, 48.2, 0), "U4": (86.6, 48.2, 0),
    "R17": (73.6, 50.4, 0), "R16": (77.6, 50.4, 0), "R18": (81.2, 50.4, 0), "C9": (83.2, 50.4, 0), "C10": (86.6, 50.4, 0),
    "JP2": (73.7, 53.3, 0), "RT1": (74.0, 55.6, 0), "J2": (86.2, 53.8, 90),
    # ---- bottom side: test pads (no assembly) ----
    "TP1": (88.9, 26.6, 0), "TP2": (77.2, 44.4, 0), "TP3": (80.8, 44.4, 0), "TP4": (84.4, 44.4, 0), "TP5": (88.0, 44.4, 0),
    "TP6": (89.6, 12.4, 0), "TP7": (77.2, 40.8, 0),
}
BOTTOM = {"TP1", "TP2", "TP3", "TP4", "TP5", "TP6", "TP7"}

# silkscreen texts (enclosure frame). Every label belongs to the footprint whose pads it names (checked by check_silk.py:
# nearest pad, side, clearances); wire pads are soldered from the top, so their labels are on top (layout review S3-L1).
# (owner ref or "" for board texts, text, x, y, angle, side, character width)
LABELS = [
    ("J8", "E+", 59.53, 44.61, 90, "F", 0.9), ("J8", "E-", 59.53, 42.07, 90, "F", 0.9),     # load cell: red, black
    ("J8", "A-", 59.53, 39.53, 90, "F", 0.9), ("J8", "A+", 59.53, 36.99, 90, "F", 0.9),     # white, blue; 0.9: the
    # gap between the labels (0.9 mm) is twice the "E"-"+" gap inside them (S9)
    # character widths: S8 in check_silk.py wants >= 0.10 mm between neighbouring letters (stage 3 review round 3).
    # "3V3" needs width 1.15 for that ("V3" 0.044 mm at 0.85), so the module supply pads say "VCC" like the OLED and
    # TTP223 modules themselves (0.12 mm at 0.7)
    ("J5", "VCC", 91.165, 37.19, 90, "F", 0.7), ("J5", "G", 91.165, 39.73, 90, "F", 1.0),   # OLED; x: in the
    # 1.5 mm gap between the Q4 pads (SWS_G, GND) and J5, >= 0.15 mm from both and nearer to J5
    ("J5", "SDA", 91.165, 42.27, 90, "F", 0.7), ("J5", "SCL", 91.165, 44.81, 90, "F", 0.7),   # 0.7: a visible gap
    # between neighbouring 3-letter labels at the 2.54 mm pitch (0.85 read as "SDASCL")
    ("J6", "VCC", 60.9, 26.75, 0, "F", 0.85), ("J6", "G", 63.2, 26.75, 0, "F", 1.0),       # touch module "tare"
    ("J6", "TARE", 65.9, 26.75, 0, "F", 0.85),
    ("J7", "VCC", 88.71, 12.15, 0, "F", 0.85), ("J7", "G", 91.25, 12.15, 0, "F", 1.0),     # touch module "on/off"
    ("J7", "PWR", 93.63, 12.2, 0, "F", 0.75),  # TOUCH_PWR (power key; "ON" read like the switch); 0.25 mm from the edge
    ("J3", "+", 78.05, 51.62, 0, "F", 1.0), ("J3", "-", 82.55, 51.62, 0, "F", 1.0),         # cell pads (glyph centres level)
    ("J2", "NTC", 88.03, 53.8, 90, "F", 0.85),                                               # wired cell NTC (non-polar)
    ("J4", "+", 61.6, 48.6, 0, "F", 1.0),                                                    # JST-PH pin 1 = BAT+
    ("", "ONE CELL ONLY", 76.9, 46.0, 0, "F", 0.85),   # concept §1/§9 #8: J3 pads and J4 socket are in parallel;
    ("", "PADS OR PH", 76.9, 44.5, 0, "F", 0.85),      # below the cell row, where a plug in J4 (entry from +x) does not
    # cover it; two lines: "1 CELL" reads like "1S", and one line with both messages does not fit at a width that keeps
    # the letters apart (S8; "ONE CELL:" left 0.047 mm at "L:")
    ("JP1", "800mAh+", 84.15, 32.4, 0, "F", 0.8),             # bridge for cells >= 800 mAh (459 mA charge current)
    ("JP2", "NTC", 69.8, 51.72, 0, "F", 0.85),                # what JP2 selects (the J2 "NTC" pads are 13 mm away)
    ("JP2", "INT", 72.3, 51.72, 0, "F", 0.8), ("JP2", "WIRE", 75.0, 51.72, 0, "F", 0.75),   # NTC on the board
    # (default, copper bridge 1-2) / wired at J2; "EXT" needs width 1.1 ("XT") and then comes 0.14 mm to the J3 pad
    ("JP3", "mA", 85.6, 40.0, 0, "F", 1.0),                   # 3V3 current measurement (bridged by copper; cut to measure);
    # "3V3 mA" does not fit between C15 and R21 at a width that keeps the letters apart; clear of the via (86.76 | 41.47)
    ("TP1", "VBUS", 88.9, 28.2, 0, "B", 0.85), ("TP2", "VSYS", 76.9, 46.0, 0, "B", 0.95),    # "SY" 0.12 mm (S8); 0.8 mm to "BAT+" (S9)
    ("TP3", "BAT+", 80.8, 46.0, 0, "B", 0.8), ("TP4", "3V3", 84.4, 46.0, 0, "B", 1.15),
    ("TP5", "GND", 88.0, 46.0, 0, "B", 0.85), ("TP6", "EN", 87.6, 12.4, 0, "B", 1.0),
    ("TP7", "BOOT", 77.2, 39.2, 0, "B", 0.85),
    ("", "GRIND ZERO PCB C1  DrLocke", 70.1, 21.9, 0, "B", 0.9),   # C1: variant C, first spin; ends left of the vias at x 81.6 / 82.3
    ("", "JLCJLCJLCJLC", 72.0, 20.0, 0, "B", 0.8),           # JLC order number goes here
]
# extra footprint silk lines (owner, points in the enclosure frame): the SW1 body edge on the board side (its library
# outline touches the pads and the board edge, and the lever is off the board). Two pieces: the routed session has vias
# on x 90.6 at y 25.33, 26.59 and 31.61 (a silk line keeps vias out, see route_board.add_silk_keepouts)
SILK_LINES = [("SW1", [(90.6, 27.1), (90.6, 31.1)]), ("SW1", [(90.6, 32.1), (90.6, 34.35)])]
# pin-1 / cathode dots (enclosure frame) where the automatic place (outward from pad 1) hits a neighbour
PIN1_AT = {"U3": (83.3, 46.6), "U1": (88.45, 25.25), "U5": (80.75, 34.05), "U2": (78.35, 28.90), "D1": (73.5, 23.65), "U7": (64.9, 43.6), "D3": (88.95, 13.75)}
PIN1_DOT = ["U2", "U4", "U7", "U1", "U3", "U5", "D1", "D3"]   # D1/D3: pin 1 = cathode; U6 is oriented by its antenna
WIRE_PADS = ("Pads_",)       # library wire-pad footprints: their bottom labels are replaced by LABELS
TEXT_H, TEXT_W = 1.0, 0.16   # JLC silkscreen minimum: 1.0 mm height, 0.153 mm stroke (layout review)


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = LIB if lib == "grindzero" else os.path.join(STD, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def clean_silk(fp):
    """Hide reference designators (assembly view on F.Fab) and move body outlines that touch pads to Dwgs.User."""
    fp.Reference().SetVisible(False)
    pads = []
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        bb.Inflate(pcbnew.FromMM(0.2))
        pads.append(bb)
    for item in list(fp.GraphicalItems()):
        if item.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS) or item.GetClass() in ("PCB_TEXT", "FP_TEXT"):
            continue
        if fp.GetReference().startswith(("R", "C", "Q", "U", "D", "SW")) or any(item.GetBoundingBox().Intersects(p) for p in pads):
            item.SetLayer(pcbnew.Dwgs_User)
    for item in list(fp.GraphicalItems()):
        if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and item.GetClass() not in ("PCB_TEXT", "FP_TEXT") \
                and pcbnew.ToMM(item.GetWidth()) < TEXT_W and not item.IsSolidFill():
            item.SetWidth(pcbnew.FromMM(TEXT_W))                     # JLC minimum line 0.153 mm
        if (str(fp.GetFPID().GetLibItemName()).startswith(WIRE_PADS) and item.GetClass() in ("PCB_TEXT", "FP_TEXT")
                or fp.GetReference() == "JP2") and item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            item.SetLayer(pcbnew.Dwgs_User)                          # replaced by LABELS (JP2: its triangle -> INT/EXT)
    for item in fp.GraphicalItems():   # library labels are 0.8/0.12 (variant A); variant B uses the JLC minimum
        if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and item.GetClass() in ("PCB_TEXT", "FP_TEXT") \
                and (pcbnew.ToMM(item.GetTextHeight()) < TEXT_H or pcbnew.ToMM(item.GetTextThickness()) < TEXT_W):
            item.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(TEXT_H), pcbnew.FromMM(TEXT_H)))
            item.SetTextThickness(pcbnew.FromMM(TEXT_W))


def add_pin1_dots(board):
    import math
    for ref in PIN1_DOT:
        fp = board.FindFootprintByReference(ref)
        if ref in PIN1_AT:
            x, y = PIN1_AT[ref][0], 100 - PIN1_AT[ref][1]
            d = pcbnew.PCB_SHAPE(fp)
            d.SetShape(pcbnew.SHAPE_T_CIRCLE)
            d.SetCenter(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            d.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x + 0.12), pcbnew.FromMM(y)))
            d.SetFilled(True)
            d.SetWidth(pcbnew.FromMM(0.1))
            d.SetLayer(pcbnew.F_SilkS)
            fp.Add(d)
            continue
        pad1 = [p for p in fp.Pads() if p.GetNumber() == "1"][0]
        c, p1 = fp.GetPosition(), pad1.GetPosition()
        dx, dy = pcbnew.ToMM(p1.x - c.x), pcbnew.ToMM(p1.y - c.y)
        n = math.hypot(dx, dy) or 1.0
        bb = pad1.GetBoundingBox()
        reach = max(pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())) / 2 + 0.45
        x, y = pcbnew.ToMM(p1.x) + dx / n * reach, pcbnew.ToMM(p1.y) + dy / n * reach
        d = pcbnew.PCB_SHAPE(fp)
        d.SetShape(pcbnew.SHAPE_T_CIRCLE)
        d.SetCenter(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        d.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x + 0.12), pcbnew.FromMM(y)))
        d.SetFilled(True)
        d.SetWidth(pcbnew.FromMM(0.1))
        d.SetLayer(pcbnew.F_SilkS)
        fp.Add(d)


def silk_off_board(board):
    """Footprint silkscreen that lies outside the outline (e.g. the module's antenna label) goes to Dwgs.User."""
    edge = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(edge, True)
    for fp in board.GetFootprints():
        for item in list(fp.GraphicalItems()) + [fp.Value()]:
            if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                bb = item.GetBoundingBox()
                corners = [pcbnew.VECTOR2I(x, y) for x in (bb.GetLeft(), bb.GetRight()) for y in (bb.GetTop(), bb.GetBottom())]
                if not all(edge.Contains(c) for c in corners):
                    item.SetLayer(pcbnew.Dwgs_User)


def add_silk_lines(board):
    for ref, pts in SILK_LINES:
        fp = board.FindFootprintByReference(ref)
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            ln = pcbnew.PCB_SHAPE(fp)
            ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
            ln.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(xa), pcbnew.FromMM(100 - ya)))
            ln.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(xb), pcbnew.FromMM(100 - yb)))
            ln.SetWidth(pcbnew.FromMM(TEXT_W))
            ln.SetLayer(pcbnew.F_SilkS)
            fp.Add(ln)


def add_texts(board):
    """LABELS: footprint-owned texts (or board texts for owner ""), 1.0 mm high, 0.16 mm stroke, bottom ones mirrored."""
    for owner, txt, x, y, angle, side, cw in LABELS:
        parent = board.FindFootprintByReference(owner) if owner else board
        t = pcbnew.PCB_TEXT(parent)
        t.SetText(txt)
        t.SetLayer(pcbnew.F_SilkS if side == "F" else pcbnew.B_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(TEXT_H * cw), pcbnew.FromMM(TEXT_H)))
        t.SetTextThickness(pcbnew.FromMM(TEXT_W))
        t.SetMirrored(side == "B")
        parent.Add(t)
        t.SetPosition(P(x, y))
        t.SetTextAngleDegrees(angle)
        t.SetKeepUpright(False)


def add_outline(board):
    pts = OUTLINE + [OUTLINE[0]]
    for a, b in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a))
        s.SetEnd(P(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(pcbnew.FromMM(0.05))
        board.Add(s)


def schematic_net_names():
    import xml.etree.ElementTree as ET
    root = ET.parse(os.path.join(KDIR, "grindzero_c.net.xml")).getroot()
    out, nc = {}, {}
    for n in root.find("nets"):
        name = n.get("name")
        if name.startswith("unconnected-"):
            for node in n.findall("node"):
                nc[(node.get("ref"), node.get("pin"))] = name
        else:
            out[name.split("/")[-1]] = name
    return out, nc


def main():
    board = pcbnew.NewBoard(BOARD_FILE)
    netname, ncname = schematic_net_names()
    ds = board.GetDesignSettings()
    board.SetCopperLayerCount(2)
    ds.SetCopperLayerCount(2)
    ds.SetBoardThickness(pcbnew.FromMM(1.0))
    add_outline(board)
    nets = {}

    def net(name, raw=False):
        name = name if raw else netname[name]
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    missing = []
    for c in C.COMPONENTS:
        if C.PARTS[c["part"]].get("flag"):
            continue
        fp = load_fp(c["fp"])
        fp.SetReference(c["ref"])
        fp.SetValue(c["value"])
        fp.SetField("LCSC", c["lcsc"])
        if fp.HasField("LCSC Part"):      # easyeda2kicad field of the library footprint: may name another part
            fp.SetField("LCSC Part", c["lcsc"])
        fp.SetField("Note", c["note"])
        fp.SetField("Description", C.PARTS[c["part"]].get("ds", ""))
        for fname in ("LCSC", "Note", "Description"):
            fp.GetField(fname).SetVisible(False)
        fp.SetPath(pcbnew.KIID_PATH(f"/{GS.uid('sheetsym', c['sheet'])}/{GS.uid('sym', c['ref'])}"))
        if not c["bom"]:
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num == "":
                continue
            n = c["pins"].get(num)
            if n:
                pad.SetNet(net(n))
                if c["ref"].startswith("J") and c["ref"] not in ("J1", "J5", "J7", "J8") and n == "GND":   # SW1, J5, J7, J8 GND: solid (thermals starve between tracks)
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)   # hand-soldered pads: thermal relief
            elif (c["ref"], num) in ncname:
                pad.SetNet(net(ncname[(c["ref"], num)], raw=True))
        clean_silk(fp)
        board.Add(fp)
        if c["ref"] in PLACE:
            x, y, rot = PLACE[c["ref"]]
            fp.SetPosition(P(x, y))
            if c["ref"] in BOTTOM:
                fp.Flip(P(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            fp.SetOrientationDegrees(rot)
        else:
            missing.append(c["ref"])
            fp.SetPosition(P(40, 50 - len(missing) * 3))
    for ref, x, y in HOLES:
        fp = load_fp("MountingHole:MountingHole_2.2mm_M2")
        fp.SetReference(ref)
        fp.Reference().SetVisible(False)
        fp.SetValue("M2")
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(P(x, y))
        board.Add(fp)
    add_pin1_dots(board)
    add_silk_lines(board)
    add_texts(board)
    silk_off_board(board)
    pcbnew.SaveBoard(BOARD_FILE, board)
    dump(board)
    print(f"saved {BOARD_FILE}; unplaced: {missing if missing else 'none'}")


def dump(board):
    out = {"outline": OUTLINE, "holes": HOLES, "fps": []}
    for fp in board.GetFootprints():
        side = "B" if fp.IsFlipped() else "F"
        cy = fp.GetCourtyard(pcbnew.B_CrtYd if side == "B" else pcbnew.F_CrtYd)
        if cy.OutlineCount():
            poly = [(pcbnew.ToMM(p.x), 100 - pcbnew.ToMM(p.y)) for p in cy.Outline(0).CPoints()]
        else:
            bb = fp.GetBoundingBox(False)
            x0, y0, x1, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()))
            poly = [(x0, 100 - y0), (x1, 100 - y0), (x1, 100 - y1), (x0, 100 - y1)]
        pads = []
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            pads.append(dict(num=pad.GetNumber(), net=pad.GetNetname().split("/")[-1],
                             x=pcbnew.ToMM(pad.GetPosition().x), y=100 - pcbnew.ToMM(pad.GetPosition().y),
                             w=pcbnew.ToMM(bb.GetWidth()), h=pcbnew.ToMM(bb.GetHeight()),
                             layer="B" if (pad.IsOnLayer(pcbnew.B_Cu) and not pad.IsOnLayer(pcbnew.F_Cu)) else "F"))
        pos = fp.GetPosition()
        out["fps"].append(dict(ref=fp.GetReference(), x=pcbnew.ToMM(pos.x), y=100 - pcbnew.ToMM(pos.y), side=side,
                               rot=fp.GetOrientationDegrees(), courtyard=poly, pads=pads))
    os.makedirs(os.path.join(HERE, "checks"), exist_ok=True)
    with open(os.path.join(HERE, "checks", "stage3_placement.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
