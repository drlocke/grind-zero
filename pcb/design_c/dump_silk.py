"""Dump the silkscreen of pcb/kicad_c/grindzero_c.kicad_pcb as polygons for check_silk.py (run with KiCad's Python).

Writes route_work/silk.json: every visible item on F.SilkS / B.SilkS (owner footprint, kind, text, stroke width, text
height, polygons; texts also per-character prefixes for the letter gaps), the solder-mask openings of all pads per side (with ref, pad number and net), all drill holes, the
footprint courtyards per side and the board outline. Coordinates in KiCad mm (y down).
"""
import json
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "kicad_c", "grindzero_c.kicad_pcb")
ERR = pcbnew.FromMM(0.005)


def mm(v):
    return round(pcbnew.ToMM(v), 4)


def polys(sp):
    out = []
    for i in range(sp.OutlineCount()):
        o = sp.Outline(i)
        out.append([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
    return out


def shape_of(item, layer):
    sp = pcbnew.SHAPE_POLY_SET()
    if item.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
        item.TransformTextToPolySet(sp, 0, ERR, pcbnew.ERROR_INSIDE)
    else:
        item.TransformShapeToPolygon(sp, layer, 0, ERR, pcbnew.ERROR_INSIDE)
    sp.Simplify()
    return polys(sp)


def prefixes(item):
    """Polygons of the text's first 0..n characters, left-aligned, unrotated and unmirrored, same size and stroke: the
    difference of two neighbours is one character, so check_silk.py can measure the gap between letters (S8)."""
    scratch = pcbnew.BOARD()
    out = []
    for i in range(len(item.GetShownText(True)) + 1):
        t = pcbnew.PCB_TEXT(scratch)
        t.SetText(item.GetShownText(True)[:i])
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(item.GetTextSize())
        t.SetTextThickness(item.GetTextThickness())
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        sp = pcbnew.SHAPE_POLY_SET()
        if i:
            t.TransformTextToPolySet(sp, 0, ERR, pcbnew.ERROR_INSIDE)
        out.append(polys(sp))
    return out


def main():
    b = pcbnew.LoadBoard(PCB)
    side = {pcbnew.F_SilkS: "F", pcbnew.B_SilkS: "B"}
    silk = []

    def add(item, owner):
        ly = item.GetLayer()
        if ly not in side:
            return
        if item.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
            if not item.IsVisible() or not item.GetText().strip():
                return
            silk.append({"owner": owner, "kind": "text", "text": item.GetShownText(True), "side": side[ly],
                         "w": mm(item.GetTextThickness()), "h": mm(item.GetTextHeight()),
                         "mirrored": bool(item.IsMirrored()), "angle": item.GetTextAngleDegrees(),
                         "pos": (mm(item.GetPosition().x), mm(item.GetPosition().y)), "polys": shape_of(item, ly),
                         "prefixes": prefixes(item)})
        else:
            silk.append({"owner": owner, "kind": "shape", "text": "", "side": side[ly], "w": mm(item.GetWidth()),
                         "filled": bool(item.IsSolidFill()) if hasattr(item, "IsSolidFill") else False, "h": None,
                         "pos": (mm(item.GetCenter().x), mm(item.GetCenter().y)), "polys": shape_of(item, ly)})

    for fp in b.GetFootprints():
        ref = fp.GetReference()
        for item in [fp.Reference(), fp.Value()] + list(fp.GraphicalItems()):
            add(item, ref)
    for item in b.GetDrawings():
        add(item, "")
    masks, holes, court = [], [], []
    for fp in b.GetFootprints():
        for s, cy in (("F", pcbnew.F_CrtYd), ("B", pcbnew.B_CrtYd)):
            sp = fp.GetCourtyard(cy)
            if sp.OutlineCount():
                court.append({"ref": fp.GetReference(), "side": s, "polys": polys(sp)})
        for p in fp.Pads():
            for s, ml in (("F", pcbnew.F_Mask), ("B", pcbnew.B_Mask)):
                if p.IsOnLayer(ml):
                    sp = pcbnew.SHAPE_POLY_SET()
                    p.TransformShapeToPolygon(sp, ml, p.GetSolderMaskExpansion(ml), ERR, pcbnew.ERROR_OUTSIDE)
                    masks.append({"ref": fp.GetReference(), "pad": p.GetNumber(), "net": p.GetNetname().split("/")[-1],
                                  "side": s, "polys": polys(sp)})
            if p.HasHole():
                holes.append({"what": f"{fp.GetReference()}.{p.GetNumber()}", "x": mm(p.GetPosition().x),
                              "y": mm(p.GetPosition().y), "r": mm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2})
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            holes.append({"what": "via " + t.GetNetname().split("/")[-1], "x": mm(t.GetPosition().x),
                          "y": mm(t.GetPosition().y), "r": mm(t.GetDrillValue()) / 2})
    edge = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(edge, True)
    json.dump({"silk": silk, "masks": masks, "holes": holes, "courtyards": court, "edge": polys(edge)},
              open(os.path.join(HERE, "route_work", "silk.json"), "w"))
    print(f"dump_silk: {len(silk)} silk items, {len(masks)} mask openings, {len(holes)} holes")


if __name__ == "__main__":
    main()
