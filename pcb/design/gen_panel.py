"""Stage 4: JLCPCB production panel (70 x 70 mm frame, break-off tabs with mouse bites, 3 fiducials).

Run with KiCad's Python after finish_stage3.sh:
  .../python3 gen_panel.py
Reads pcb/kicad/grindzero.kicad_pcb (the routed single board, unchanged) and writes
pcb/kicad/grindzero_panel.kicad_pcb (+ .kicad_pro / .kicad_dru copies) with
  - a 70 x 70 mm frame; the milled slot around the board is >= 2 mm (JLC), >= 5.5 mm in front of the module
    antenna overhang and >= 1.0 mm in front of the USB-C shell overhang (pcb/concept_a/REPORT.md section 5),
  - 5 tabs of 5 mm (JLC minimum for mouse-bite tabs) at board-edge spans that are free of pads, tracks and vias
    on all layers within 1.0 mm of the edge, each with 5 NPTH of 0.6 mm at 1.0 mm pitch on the board edge line,
  - copper keep-out along every tab: no pour within 1.0 mm of the edge over the tab span extended by 1.0 mm past both
    tab ends (review L2-M1, stage 4 review F2), no tracks/vias over the tab span itself; GND stitching vias without
    tracks that fall into these areas are dropped (they would be left without pour; 4 vias, see STAGE4_REPORT.md),
  - 3 fiducials 1 mm / 2 mm mask on the rails, centre 5.0 mm from both frame edges (asymmetric). JLC help "How to Add
    Edge Rails and Fiducials" (updated 2026-09-09): >= 3.35 mm from the board edge including the keep-out (mask
    opening r 1.0) -> centre >= 4.35 mm; stage 4 review: the first version had 4.0 mm (keep-out edge at 3.0 mm),
  - 4 tooling holes NPTH 2.0 mm, centre 2.5 mm from both frame edges (JLC "Specifications for Adding Process Edges
    and Positioning Holes": 5 mm edge, 2 mm tooling holes centred on it). Rails are 12.25-13.3 mm wide, so JLC's
    "Edge Rails/Fiducials: Added by Customer" applies for Standard PCBA.
Coordinates: enclosure frame (KiCad Y = 100 - y).
"""
import os
import shutil

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad")
SRC = os.path.join(KDIR, "grindzero.kicad_pcb")
DST = os.path.join(KDIR, "grindzero_panel.kicad_pcb")
LIB = os.path.join(HERE, "..", "lib", "grindzero.pretty")
STD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
MM = pcbnew.FromMM

INNER = (54.1, 3.0, 97.5, 48.5)          # milled window around the board (x0, y0, x1, y1)
FRAME = 70.0
TABS = [   # name, orientation of the edge, board-edge coordinate, span (from, to), outward direction
    # spans checked free of pads/tracks/vias on all layers within 1.0 mm of the edge (stage 4 analysis)
    ("TAB_L1", "v", 56.1, (28.0, 33.0), -1),     # left edge, y 28-33
    ("TAB_L2", "v", 56.1, (9.0, 14.0), -1),      # left edge, y 9-14
    ("TAB_R1", "v", 92.5, (10.0, 15.0), +1),     # right edge, y 10-15 (stage 4 review F1: at y 15.2-20.2 the slot
                                                 # to the USB/LED overhang at y 20.5 was only 0.3 mm wide)
    ("TAB_B1", "h", 46.5, (56.5, 61.5), +1),     # rear edge, x 56.5-61.5
    ("TAB_B2", "h", 46.5, (87.5, 92.5), +1),     # rear edge, x 87.5-92.5
]
KEEP = []


def P(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(100 - y))


def rect_poly(x0, y0, x1, y1):
    p = pcbnew.SHAPE_POLY_SET()
    p.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        p.Append(MM(x), MM(100 - y))
    KEEP.append(p)
    return p


def edge_poly(board, poly):
    for i in range(poly.OutlineCount()):
        for chain in [poly.Outline(i)] + [poly.Hole(i, h) for h in range(poly.HoleCount(i))]:
            n = chain.PointCount()
            for k in range(n):
                a, c = chain.CPoint(k), chain.CPoint((k + 1) % n)
                s = pcbnew.PCB_SHAPE(board)
                s.SetShape(pcbnew.SHAPE_T_SEGMENT)
                s.SetStart(a)
                s.SetEnd(c)
                s.SetLayer(pcbnew.Edge_Cuts)
                s.SetWidth(MM(0.05))
                board.Add(s)


def load_fp(lib, name):
    path = LIB if lib == "grindzero" else os.path.join(STD, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def tab_boxes(ori, pos, a, c):
    """(pour keep-out, track/via keep-out) rectangles of one tab in the enclosure frame"""
    if ori == "v":
        return (pos - 1.0, a - 1.0, pos + 1.0, c + 1.0), (pos - 1.0, a, pos + 1.0, c)
    return (a - 1.0, pos - 1.0, c + 1.0, pos + 1.0), (a, pos - 1.0, c, pos + 1.0)


def drop_stitching_vias():
    """Remove GND vias without attached tracks inside the pour keep-outs and save the result to DST.
    Runs in its own process (gen_panel.py --drop-vias): after BOARD.Remove() the SWIG wrappers of the process are
    unreliable, even for a freshly loaded board."""
    b = pcbnew.LoadBoard(SRC)
    tracks = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    ends = {(t.GetStart().x, t.GetStart().y) for t in tracks} | {(t.GetEnd().x, t.GetEnd().y) for t in tracks}
    drop = []
    for v in [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]:
        if v.GetNetname() != "GND" or (v.GetPosition().x, v.GetPosition().y) in ends:
            continue
        x, y = pcbnew.ToMM(v.GetPosition().x), 100 - pcbnew.ToMM(v.GetPosition().y)
        r = pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)) / 2
        for name, ori, pos, (a, c), out in TABS:
            x0, y0, x1, y1 = tab_boxes(ori, pos, a, c)[0]
            if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                drop.append((v, name, round(x, 2), round(y, 2)))
                break
    for v, *_ in drop:
        b.Remove(v)
    print("stitching vias dropped:", [d[1:] for d in drop])
    pcbnew.SaveBoard(DST, b)


def main():
    import subprocess
    import sys
    subprocess.run([sys.executable, os.path.abspath(__file__), "--drop-vias"], check=True)
    b = pcbnew.LoadBoard(DST)
    board_outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(board_outline, True)
    KEEP.append(board_outline)
    # the single-board outline becomes part of the panel slots: move it to a drawing layer for reference
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            d.SetLayer(pcbnew.Dwgs_User)
    # milled slots = window - board - tabs
    slot = rect_poly(*INNER)
    slot.BooleanSubtract(board_outline)
    for name, ori, pos, (a, c), out in TABS:
        if ori == "v":
            x0, x1 = (INNER[0], pos + 0.01) if out < 0 else (pos - 0.01, INNER[2])
            slot.BooleanSubtract(rect_poly(x0, a, x1, c))
        else:
            y0, y1 = (pos - 0.01, INNER[3]) if out > 0 else (INNER[1], pos + 0.01)
            slot.BooleanSubtract(rect_poly(a, y0, c, y1))
    edge_poly(b, slot)
    cx, cy = (INNER[0] + INNER[2]) / 2, (INNER[1] + INNER[3]) / 2
    fx0, fy0, fx1, fy1 = cx - FRAME / 2, cy - FRAME / 2, cx + FRAME / 2, cy + FRAME / 2
    edge_poly(b, rect_poly(fx0, fy0, fx1, fy1))
    # mouse bites (hole centres 0.1 mm outside the board edge -> 0.2 mm into the board) and copper keep-outs
    for name, ori, pos, (a, c), out in TABS:
        fp = load_fp("grindzero", "MouseBite_5x0.6_P1.0")
        fp.SetReference(name)
        fp.Reference().SetVisible(False)
        b.Add(fp)
        mid = (a + c) / 2
        if ori == "v":
            fp.SetPosition(P(pos + out * 0.1, mid))
            fp.SetOrientationDegrees(90)
        else:
            fp.SetPosition(P(mid, pos + out * 0.1))
        for box, fills, tracks, suffix in zip(tab_boxes(ori, pos, a, c), (True, False), (False, True), ("pour", "track")):
            ra = pcbnew.ZONE(b)
            ra.SetIsRuleArea(True)
            ra.SetLayerSet(pcbnew.LSET.AllCuMask())
            ra.SetOutline(rect_poly(*box))
            ra.SetDoNotAllowZoneFills(fills)
            ra.SetDoNotAllowTracks(tracks)
            ra.SetDoNotAllowVias(tracks)
            ra.SetDoNotAllowPads(False)
            ra.SetDoNotAllowFootprints(False)
            ra.SetZoneName(f"tab_{suffix}_keepout_" + name)
            b.Add(ra)
    # fiducials on the rails (asymmetric), 4 mm from the frame edges
    for i, (x, y) in enumerate(((fx0 + 2.5, fy0 + 2.5), (fx1 - 2.5, fy0 + 2.5), (fx0 + 2.5, fy1 - 2.5), (fx1 - 2.5, fy1 - 2.5))):
        fp = load_fp("MountingHole", "MountingHole_2mm")
        fp.SetReference(f"TH{i + 1}")
        fp.Reference().SetVisible(False)
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        b.Add(fp)
        fp.SetPosition(P(x, y))
    for i, (x, y) in enumerate(((fx0 + 5, fy0 + 5), (fx1 - 5, fy0 + 5), (fx0 + 5, fy1 - 5))):
        fp = load_fp("Fiducial", "Fiducial_1mm_Mask2mm")
        fp.SetReference(f"FID{i + 1}")
        fp.Reference().SetVisible(False)
        fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM)
        b.Add(fp)
        fp.SetPosition(P(x, y))
    t = pcbnew.PCB_TEXT(b)
    t.SetText("GRIND ZERO S3-2 panel - break tabs, sand flush")
    t.SetPosition(P(cx, fy1 - 4))
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(1.2), MM(1.2)))
    t.SetTextThickness(MM(0.18))
    b.Add(t)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(DST, b)
    import json
    pro = json.load(open(os.path.join(KDIR, "grindzero.kicad_pro")))
    # mouse-bite NPTHs of TAB_L1/TAB_B2 lie inside the screw-head courtyard circles of H1/H2 (d 4.9); the holes sit on
    # the board edge, 0.9-1.0 mm of material remain to the M2 holes and the head (r 1.9) does not reach the edge
    # (depanel these two tabs with side cutters, not by bending - stage 4 review F3)
    pro["board"]["design_settings"]["rule_severities"]["npth_inside_courtyard"] = "ignore"
    json.dump(pro, open(os.path.join(KDIR, "grindzero_panel.kicad_pro"), "w"), indent=2)
    dru = open(os.path.join(KDIR, "grindzero.kicad_dru")).read()
    dru += """
# Panel only: mouse-bite holes 0.6 mm at 1.0 mm pitch (JLC mouse-bite guide: 0.35-0.4 mm web between holes)
(rule "mouse bites"
  (condition "A.memberOfFootprint('TAB_*') && B.memberOfFootprint('TAB_*')")
  (constraint hole_to_hole (min 0.35mm)))
"""
    open(os.path.join(KDIR, "grindzero_panel.kicad_dru"), "w").write(dru)
    print(f"panel {FRAME} x {FRAME} mm, frame x {fx0:.2f}-{fx1:.2f}, y {fy0:.2f}-{fy1:.2f} (enclosure frame) -> {DST}")


if __name__ == "__main__":
    import sys
    drop_stitching_vias() if "--drop-vias" in sys.argv else main()
