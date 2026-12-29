"""Generate the GRIND ZERO variant B board (stage 3) from circuit.py: outline, holes, footprints, nets, placement.

Run with KiCad's Python (pcbnew):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 gen_board.py

Coordinates: ENCLOSURE frame of cad/pod/grindzero_v23.scad (x along the scale, y from the front to the back, top view);
KiCad X = x, Y = 100 - y. Rotations are KiCad degrees (counter-clockwise seen from the top).
2 layers, 1.0 mm. The board sits 0.5 mm lower than variant A (underside z 2.7 instead of 3.2) so that the SuperMini's
USB-C (top ~z 8.25) clears the touch pocket (z >= 9.1) - the enclosure posts follow in stage 5.
Writes pcb/kicad_b/grindzero_b.kicad_pcb and checks/stage3_placement.json.
"""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import circuit as C            # noqa: E402
import gen_schematic as GS     # noqa: E402  (same deterministic UUIDs as the schematic)

KDIR = os.path.join(HERE, "..", "kicad_b")
BOARD_FILE = os.path.join(KDIR, "grindzero_b.kicad_pcb")
LIB = os.path.join(HERE, "..", "lib", "grindzero.pretty")
STD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(100.0 - y))


# Outline: variant A outline (concept REPORT section 5), right edge at x 95.0 for y 8.85-37.5 (SuperMini + USB end;
# 0.325 mm to the pod wall as the approved variant A tab), left notch kept (base strut).
OUTLINE = [(56.1, 8.85), (95.0, 8.85), (95.0, 37.5), (92.5, 37.5), (92.5, 46.5), (56.1, 46.5), (56.1, 27.7),
           (58.9, 27.7), (58.9, 21.3), (56.1, 21.3)]
HOLES = [("H1", 58.3, 31.0), ("H2", 90.2, 44.3), ("H3", 71.6, 11.2)]   # M2 DIN 912; H3 moved from (90.2, 17.5)
SUPERMINI = (94.4 - 11.75, 26.0, 270)   # outline x 70.9-94.4, y 17.0-35.0   # USB end edge at x 94.4 (USB front x 96.1-96.6), USB -> +x, 5V row at the front

PLACE = {
    "U3": SUPERMINI,
    # ---- wire pads ----
    "J7": (57.7, 40.8, 270),            # load cell (as variant A)
    "J4": (60.6, 10.4, 0),              # touch T pads
    "J5": (89.2, 10.35, 0),             # touch P pads
    "J6": (89.3, 39.6, 0),              # UART: TX, RX, GND (rear right)
    "J3": (81.0, 39.6, 0),              # OLED: 3V3, GND, SDA, SCL
    "J1": (60.9, 17.0, 270),             # BAT+ / BAT- next to the protection (review B3-R1: no cell copper across the board)
    "J2": (76.0, 44.9, 0),              # switch ON / COM / OFF
    # ---- charger + diode, front strip (VBUS parts >= 1.5 mm from the SuperMini pad tips at y 16.0, review B3-R4) ----
    "U2": (80.0, 12.3, 90), "C2": (84.35, 12.6, 90), "C3": (75.2, 13.4, 90),
    "R3": (85.55, 12.6, 90), "R4": (86.55, 12.6, 90), "JP1": (88.35, 13.55, 90),
    "D1": (93.75, 12.3, 90), "C6": (91.2, 13.8, 0),
    # ---- battery block (left): reverse polarity, protection, load switch, soft start, dividers, pull-ups ----
    "U1": (64.9, 14.4, 0), "R2": (67.45, 14.2, 90), "C1": (68.45, 14.2, 90),
    "Q1": (64.9, 17.9, 0), "Q4": (64.9, 21.3, 0), "R20": (67.05, 21.8, 90), "R1": (67.2, 17.0, 90),
    "Q2": (69.3, 20.0, 180),
    "R5": (61.9, 24.6, 90), "R6": (62.9, 24.6, 90), "C12": (63.9, 24.6, 90),
    "R8": (61.9, 27.6, 90), "R9": (62.9, 27.6, 90), "C4": (63.9, 27.6, 90),
    "R12": (65.9, 27.4, 90), "R13": (66.9, 27.4, 90),
    # ---- rear row under the OLED pads (>= 1.5 mm from the rear pad tips at y 36.0) ----
    "R10": (82.4, 37.8, 0), "R11": (84.4, 37.8, 0), "C5": (86.4, 37.8, 0),
    "R14": (77.2, 37.8, 0), "R15": (79.2, 37.8, 0), "R7": (75.0, 37.8, 0),
    # ---- HX711 (rear left, as variant A) ----
    "U4": (66.6, 38.4, 270),
    "Q3": (61.05, 44.75, 0), "R16": (60.1, 40.3, 90), "R17": (60.1, 38.0, 90), "C9": (61.6, 36.5, 90),
    "C7": (65.9, 45.3, 0), "C8": (61.6, 40.3, 90), "C10": (63.7, 44.35, 90), "C11": (71.8, 43.0, 90),
    "R18": (71.6, 38.6, 90), "R19": (71.6, 40.8, 90),
    # ---- test pads, bottom side under the SuperMini ----
    "TP1": (78.6, 22.0, 0), "TP2": (82.1, 22.0, 0), "TP3": (85.6, 22.0, 0), "TP4": (82.1, 29.0, 0), "TP5": (85.6, 29.0, 0),
}
BOTTOM = {"TP1", "TP2", "TP3", "TP4", "TP5"}

BOTTOM_TEXT = [("BAT", 78.6, 20.2), ("SYS", 82.1, 20.2), ("5V", 85.6, 20.2), ("3V3", 82.1, 27.2), ("GND", 85.6, 27.2),
               ("GRIND ZERO B1  DrLocke", 79.4, 25.1), ("SWITCH OFF BEFORE USB", 81.0, 32.4),
               ("JP1: >=800mAh", 88.0, 13.55)]
TOP_TEXT = [("+", 57.5, 19.25), ("-", 57.5, 14.75),   # cell polarity next to J1 (review B3-R8)
            ("800", 86.3, 14.9)]                     # JP1 = charge current for cells >= 800 mAh
PIN1_DOT = ["U1", "U2", "U4"]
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
        if fp.GetReference().startswith(("R", "C", "Q", "U", "D")) or any(item.GetBoundingBox().Intersects(p) for p in pads):
            item.SetLayer(pcbnew.Dwgs_User)
    for item in fp.GraphicalItems():   # library labels are 0.8/0.12 (variant A); variant B uses the JLC minimum
        if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and item.GetClass() in ("PCB_TEXT", "FP_TEXT") \
                and pcbnew.ToMM(item.GetTextHeight()) < TEXT_H:
            item.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(TEXT_H), pcbnew.FromMM(TEXT_H)))
            item.SetTextThickness(pcbnew.FromMM(TEXT_W))


def add_pin1_dots(board):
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


def add_texts(board):
    for layer, items, mirror, size in ((pcbnew.F_SilkS, TOP_TEXT, False, 1.0), (pcbnew.B_SilkS, BOTTOM_TEXT, True, 1.0)):
        for txt, x, y in items:
            t = pcbnew.PCB_TEXT(board)
            t.SetText(txt)
            t.SetPosition(P(x, y))
            t.SetLayer(layer)
            t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
            t.SetTextThickness(pcbnew.FromMM(TEXT_W))
            t.SetMirrored(mirror)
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
    import xml.etree.ElementTree as ET
    root = ET.parse(os.path.join(KDIR, "grindzero_b.net.xml")).getroot()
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
    add_texts(board)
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
                if c["ref"].startswith(("J", "U3")) and n == "GND":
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
