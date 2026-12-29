"""Dump board C (pcb/kicad_c) into the enclosure frame for cad/pod/grindzero_v24.scad.

Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 cad/tools/dump_board_c.py
Writes cad/tools/board_c.json: outline polygon(s), mounting holes, footprint positions (enclosure frame:
x = KiCad x, y = 100 - KiCad y).
"""
import json
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "..", "pcb", "kicad_c", "grindzero_c.kicad_pcb")


def mm(v):
    return pcbnew.ToMM(v)


def main():
    b = pcbnew.LoadBoard(PCB)
    ol = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ol, False)
    polys = []
    for i in range(ol.OutlineCount()):
        o = ol.Outline(i)
        polys.append([[round(mm(o.CPoint(k).x), 4), round(100.0 - mm(o.CPoint(k).y), 4)] for k in range(o.PointCount())])
    holes, parts = [], []
    for fp in b.GetFootprints():
        p = fp.GetPosition()
        ref = fp.GetReference()
        parts.append({"ref": ref, "x": round(mm(p.x), 3), "y": round(100.0 - mm(p.y), 3), "rot": fp.GetOrientationDegrees(),
                      "side": "B" if fp.IsFlipped() else "F", "value": fp.GetValue()})
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or (ref.startswith("H") and pad.GetDrillSize().x > 0):
                q = pad.GetPosition()
                holes.append({"ref": ref, "x": round(mm(q.x), 3), "y": round(100.0 - mm(q.y), 3), "d": round(mm(pad.GetDrillSize().x), 3)})
            elif pad.GetDrillSize().x > 0:
                q = pad.GetPosition()
                parts[-1].setdefault("tht", []).append([round(mm(q.x), 3), round(100.0 - mm(q.y), 3),
                                                        round(mm(pad.GetDrillSize().x), 3), round(mm(pad.GetDrillSize().y), 3)])
    with open(os.path.join(HERE, "board_c.json"), "w") as f:
        json.dump({"outline": polys, "holes": holes, "parts": parts}, f, indent=1)
    print(len(polys), "outline(s),", len(polys[0]), "points;", holes)
    for p in parts:
        if "tht" in p:
            print(p["ref"], p["tht"])


main()
