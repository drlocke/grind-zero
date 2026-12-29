"""Generate the GRIND ZERO board (stage 3) from circuit.py: outline, holes, footprints, nets, placement.

Run with KiCad's Python (pcbnew):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 gen_board.py

Coordinates: placement is written in the ENCLOSURE frame of cad/pod/grindzero_v23.scad (x along the scale, y from the
front (0) to the back, top view). KiCad's frame is X = x, Y = 100 - y, so the KiCad screen shows the same top view.
Rotations are KiCad degrees (counter-clockwise as seen from the top).

Routing is not done here: route_board.py exports Specctra DSN, runs Freerouting and imports the session.
Writes pcb/kicad/grindzero.kicad_pcb and checks/stage3_placement.json (geometry for plot_board.py).
"""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import circuit as C            # noqa: E402
import gen_schematic as GS     # noqa: E402  (same deterministic UUIDs as the schematic)

KDIR = os.path.join(HERE, "..", "kicad")
BOARD_FILE = os.path.join(KDIR, "grindzero.kicad_pcb")
LIB = os.path.join(HERE, "..", "lib", "grindzero.pretty")
STD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"


def P(x, y):
    """enclosure (x, y) -> KiCad VECTOR2I"""
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(100.0 - y))


# --------------------------------------------------------------------------------------
# Board outline (pcb/concept_a/REPORT.md section 5, sketch.py PCB polygon)
# --------------------------------------------------------------------------------------
OUTLINE = [(56.1, 8.85), (92.5, 8.85), (92.5, 20.5), (95.0, 20.5), (95.0, 36.0), (92.5, 36.0),
           (92.5, 46.5), (56.1, 46.5), (56.1, 27.7), (58.9, 27.7), (58.9, 21.3), (56.1, 21.3)]
HOLES = [("H1", 58.3, 31.0), ("H2", 90.2, 44.3), ("H3", 90.2, 17.5)]   # M2 x 3 DIN 912, head d 3.8

# --------------------------------------------------------------------------------------
# Placement: ref -> (x, y, rotation)   [enclosure frame]
# --------------------------------------------------------------------------------------
PLACE = {
    # ---- fixed by the enclosure ----
    "U6": (74.3, 16.58, 180),          # module: antenna end at y 3.8 (overhangs the front edge y 8.85)
    "J1": (91.355, 26.0, 90),          # USB-C: mouth at x 96.325, centre y 26
    "D2": (94.15, 33.9, 270),          # side-view charge LED, lens towards +x (light hole y 33.9)
    "J5": (90.75, 36.9, 90),           # OLED pads x 89.75-91.75, y 32.3-41.5
    "J3": (83.6, 44.0, 0),             # BAT+ / BAT- pads x 79.85-87.35
    "J4": (76.0, 45.0, 0),             # switch pads ON / COM / OFF
    "J2": (69.75, 45.0, 0),             # NTC pads
    "J10": (57.9, 40.8, 270),          # load cell E+ E- A- A+ (E+ at the rear)
    # ---- front left strip ----
    "J6": (60.5, 10.15, 0), "C16": (65.6, 10.2, 90), "R37": (65.60, 12.10, 90),
    "SW1": (59.4, 15.3, 90), "J8": (64.4, 15.7, 90), "J9": (61.2, 20.0, 0),
    # ---- front right strip ----
    "J7": (87.6, 10.4, 0),
    "C15": (83.0, 12.9, 90), "C13": (84.6, 13.5, 90), "C14": (86.4, 13.5, 90),
    "R38": (83.6, 16.2, 0), "R39": (83.6, 17.4, 0), "R40": (83.6, 18.6, 0),
    "U4": (86.2, 16.6, 180), "C8": (86.2, 19.0, 0),
    # ---- BOOT + LDO (left middle) ----
    "SW2": (62.7, 24.2, 0),
    "U5": (64.0, 31.2, 0), "C10": (61.75, 31.20, 90), "C11": (66.25, 31.25, 90),
    "D3": (67.75, 27.95, 270), "R32": (68.2, 31.2, 90), "C12": (69.4, 31.2, 90),
    # ---- HX711 (x 59-73, y 33.5-46) ----
    "U7": (66.6, 38.4, 270),
    "Q9": (61.2, 44.7, 0), "R41": (60.1, 40.3, 90), "R42": (60.1, 38.0, 90), "C19": (61.6, 36.5, 90),
    "C17": (65.90, 45.15, 0), "C18": (61.6, 40.3, 90), "C20": (63.7, 44.35, 90), "C21": (72.00, 42.75, 90),
    "R43": (71.6, 37.1, 90), "R44": (71.6, 39.6, 90),
    # ---- behind the module (x 67-80, y 24.4-29.6): VBAT divider, SW_SENSE ----
    "Q7": (70.95, 26.1, 180), "R28": (70.40, 28.10, 0), "R31": (64.0, 27.5, 0), "Q6": (75.85, 26.1, 180), "R27": (73.55, 26.1, 90),
    "R29": (70.40, 29.10, 0), "R30": (72.30, 28.10, 0), "C9": (74.25, 28.60, 0),
    "Q8": (79.3, 26.0, 0), "R36": (77.40, 28.60, 90), "R34": (76.20, 28.55, 90), "R35": (78.40, 28.60, 90),
    # ---- auto-on, USB_PRESENT, switch resistor (x 67-80, y 29.6-34) ----
    "Q2": (79.6, 31.8, 0), "R13": (76.15, 31.00, 90), "R14": (75.15, 31.00, 90), "R15": (81.85, 32.45, 270),
    "R16": (73.10, 31.00, 90), "R17": (72.10, 31.00, 90), "R18": (71.10, 31.00, 90), "R33": (74.20, 32.50, 0),
    # ---- USB input (x 82.5-88.6, y 21-30) ----
    "D1": (85.9, 21.9, 180), "R1": (86.9, 24.1, 180), "U1": (84.2, 26.0, 90), "C23": (81.9, 26.0, 90),
    "R2": (86.9, 27.9, 180), "C1": (87.3, 29.4, 0), "C22": (87.3, 30.45, 0),
    # ---- charger (x 79-89, y 27.5-36.5) ----
    "U2": (84.3, 31.6, 270),
    "C2": (83.3, 28.7, 180), "C3": (80.9, 28.85, 90), "C4": (79.4, 28.85, 90), "R3": (85.4, 28.45, 270),
    "R4": (87.3, 32.55, 0), "R5": (87.3, 33.6, 0), "Q1": (87.4, 35.6, 0), "R6": (87.4, 37.7, 0),
    "R7": (87.3, 31.5, 0),
    "R11": (80.6, 35.2, 0), "R12": (81.2, 34.0, 180),
    "C5": (82.9, 35.2, 90), "C6": (84.55, 35.2, 90),
    "R19": (92.0, 31.6, 0), "R20": (80.6, 36.4, 0),
    # ---- protection (x 72-88, y 36.5-43.6) ----
    "Q3": (81.35, 40.1, 270), "R21": (83.65, 40.5, 90), "R22": (78.3, 41.2, 90), "R23": (77.2, 41.2, 90),
    "Q4": (74.0, 41.0, 270), "R24": (76.1, 41.2, 90),
    "R25": (76.0, 34.4, 0), "C7": (74.0, 37.6, 90), "C24": (75.6, 37.6, 90), "D4": (73.00, 34.55, 0),
    "U3": (78.0, 37.5, 0), "R26": (78.6, 34.75, 0), "Q5": (86.15, 40.2, 180),
    # ---- bottom side (no assembly), under the module: solder jumpers and test pads ----
    "JP1": (70.4, 19.6, 0), "JP2": (81.3, 37.0, 0), "JP3": (78.4, 15.4, 0), "JP4": (64.2, 28.4, 0), "JP5": (74.2, 15.4, 0),
    "TP1": (68.0, 11.6, 0), "TP2": (71.0, 11.6, 0), "TP3": (74.0, 11.6, 0), "TP4": (77.0, 11.6, 0), "TP5": (80.0, 11.6, 0),
}
BOTTOM = {"JP1", "JP2", "JP3", "JP4", "JP5", "TP1", "TP2", "TP3", "TP4", "TP5"}


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = LIB if lib == "grindzero" else os.path.join(STD, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit(f"footprint not found: {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


KEEP_REF = set()     # pads carry functional labels instead (gen_footprints.py); references stay on F.Fab


def clean_silk(fp):
    """Silkscreen cleanup for a dense board: hide reference designators (they stay on F.Fab / in the assembly
    drawing) except for connectors/buttons; move all body outlines of R/C/Q/U/D parts (except the LED's arrow) and
    any footprint silk graphic that touches a pad to Dwgs.User. Pin-1/polarity is checked on F.Fab and in the JLC
    placement preview (stage 4), not on the silkscreen (JLCPCB would clip
    them anyway; removing them keeps the DRC report meaningful)."""
    ref = fp.Reference()
    if fp.GetReference() not in KEEP_REF:
        ref.SetVisible(False)
    pads = []
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        bb.Inflate(pcbnew.FromMM(0.2))
        pads.append(bb)
    for item in list(fp.GraphicalItems()):
        if item.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            continue
        if item.GetClass() in ("PCB_TEXT", "FP_TEXT"):
            continue
        bb = item.GetBoundingBox()
        if fp.GetReference() != "D2" or any(bb.Intersects(p) for p in pads):
            # move to the user drawing layer instead of deleting (Remove() on footprint children corrupts SWIG state)
            item.SetLayer(pcbnew.Dwgs_User)


# Bottom silkscreen texts (enclosure frame, mirrored for reading from below): test pads, jumpers, identity, rule
BOTTOM_TEXT = [
    ("BUS", 68.0, 10.1), ("SYS", 71.0, 10.1), ("BAT", 74.0, 10.1), ("3V3", 77.0, 10.1), ("GND", 80.0, 10.1),
    ("3V3", 70.0, 16.9), ("AUTO", 74.2, 16.9), ("VBAT", 78.4, 16.9), ("1000mAh", 70.4, 21.1),
    ("TS 10k|NTC", 81.3, 39.0),
    ("GRIND ZERO S3-2  DrLocke", 68.5, 34.6),
    ("JLCJLCJLCJLC", 68.5, 31.6),
    ("CELL: SWITCH OFF + USB OUT", 68.5, 33.1),
]


TOP_TEXT = [("+", 80.15, 41.5), ("-", 86.15, 41.5)]     # cell polarity next to the BAT pads (checked free of pads)


PIN1_DOT = ["U2", "U3", "U4", "U5", "Q5"]   # D4: dot would land on R33; U6: hidden under the module   # U1/U7/D1/D3: no free spot outside pad 1 (U7 body has a pin-1 dimple)


def add_pin1_dots(board):
    """Silkscreen dot 0.45 mm outside pad 1 (direction away from the part centre) for inspection and rework."""
    import math
    for ref in PIN1_DOT:
        fp = board.FindFootprintByReference(ref)
        pad1 = [p for p in fp.Pads() if p.GetNumber() == "1"][0]
        c, p1 = fp.GetPosition(), pad1.GetPosition()
        dx, dy = pcbnew.ToMM(p1.x - c.x), pcbnew.ToMM(p1.y - c.y)
        n = math.hypot(dx, dy) or 1.0
        bb = pad1.GetBoundingBox()
        reach = max(pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())) / 2 + 0.45
        x, y = pcbnew.ToMM(p1.x) + dx / n * reach, pcbnew.ToMM(p1.y) + dy / n * reach
        d = pcbnew.PCB_SHAPE(board)
        d.SetShape(pcbnew.SHAPE_T_CIRCLE)
        d.SetCenter(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        d.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x + 0.12), pcbnew.FromMM(y)))
        d.SetFilled(True)
        d.SetWidth(pcbnew.FromMM(0.1))
        d.SetLayer(pcbnew.F_SilkS)
        board.Add(d)


def add_bottom_texts(board):
    for txt, x, y in TOP_TEXT:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetPosition(P(x, y))
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        t.SetTextThickness(pcbnew.FromMM(0.2))
        board.Add(t)
    for txt, x, y in BOTTOM_TEXT:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetPosition(P(x, y))
        t.SetLayer(pcbnew.B_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        t.SetTextThickness(pcbnew.FromMM(0.15))
        t.SetMirrored(True)
        board.Add(t)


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
    """plain net name -> exact name in the KiCad netlist (local nets carry their sheet path, e.g.
    '/USB input and charger/VBUS'), so the board passes KiCad's schematic-parity check."""
    import xml.etree.ElementTree as ET
    root = ET.parse(os.path.join(KDIR, "grindzero.net.xml")).getroot()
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
    board.SetCopperLayerCount(4)          # user decision 2026-12-03: 4 layers (In1 = solid GND, In2 = signals/power)
    ds.SetCopperLayerCount(4)
    ds.SetBoardThickness(pcbnew.FromMM(1.0))
    add_outline(board)
    add_bottom_texts(board)

    nets = {}

    def net(name, raw=False):
        name = name if raw else netname[name]
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    root = GS.uid("root")
    missing = []
    for c in C.COMPONENTS:
        if C.PARTS[c["part"]].get("flag"):
            continue
        fp = load_fp(c["fp"])
        fp.SetReference(c["ref"])
        fp.SetValue(c["value"])
        fp.SetField("LCSC", c["lcsc"])
        fp.SetField("Note", c["note"])
        fp.SetField("Description", C.PARTS[c["part"]].get("ds", ""))
        for fname in ("LCSC", "Note", "Description"):
            fp.GetField(fname).SetVisible(False)
        sheet_sym = GS.uid("sheetsym", c["sheet"])
        fp.SetPath(pcbnew.KIID_PATH(f"/{sheet_sym}/{GS.uid('sym', c['ref'])}"))
        if not c["bom"]:
            # wire pads, jumpers, test pads: neither in the BOM nor in the JLC placement (CPL) file
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num == "":
                continue          # mechanical holes
            n = c["pins"].get(num)
            if n:
                pad.SetNet(net(n))
                if c["ref"].startswith("J") and c["ref"] != "J1" and n == "GND":
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)   # hand-soldered wire pads: thermal relief
            elif (c["ref"], num) in ncname:
                pad.SetNet(net(ncname[(c["ref"], num)], raw=True))   # KiCad's "unconnected-(...)" single-pad net
        clean_silk(fp)
        board.Add(fp)                 # add first: Flip() needs the board's layer set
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
    pcbnew.SaveBoard(BOARD_FILE, board)
    dump(board)
    print(f"saved {BOARD_FILE}; unplaced: {missing if missing else 'none'}")


def dump(board):
    """Geometry for plot_board.py (courtyards, pads with nets)."""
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
            pads.append(dict(num=pad.GetNumber(), net=pad.GetNetname(),
                             x=pcbnew.ToMM(pad.GetPosition().x), y=100 - pcbnew.ToMM(pad.GetPosition().y),
                             w=pcbnew.ToMM(bb.GetWidth()), h=pcbnew.ToMM(bb.GetHeight())))
        pos = fp.GetPosition()
        out["fps"].append(dict(ref=fp.GetReference(), x=pcbnew.ToMM(pos.x), y=100 - pcbnew.ToMM(pos.y), side=side,
                               rot=fp.GetOrientationDegrees(), courtyard=poly, pads=pads))
    os.makedirs(os.path.join(HERE, "checks"), exist_ok=True)
    with open(os.path.join(HERE, "checks", "stage3_placement.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
