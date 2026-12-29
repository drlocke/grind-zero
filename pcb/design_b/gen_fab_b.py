"""Variant B, stage 4: JLCPCB assembly files (BOM + CPL) and the Gerber/drill zip of the single board.

Run with KiCad's Python after finish_stage3.sh and the Gerber/drill export (build_stage4.sh):
  .../python3 gen_fab.py
Writes pcb/fab_b/
  grindzero_b_gerber.zip         Gerber/drill files of pcb/fab_b/gerber/ (flat, as JLCPCB expects; drill maps left out)
  grindzero_b_bom_jlc.csv         Comment, Designator, Footprint, LCSC Part #   (one line per LCSC part)
  grindzero_b_cpl_jlc.csv         Designator, Mid X, Mid Y, Layer, Rotation      (mm, KiCad page coordinates, Y up)
Checks (exit code 1 on any failure):
  - the assembled set on the board equals the bom=True parts of circuit.py (refs, values, LCSC numbers),
  - every assembled part is on the top side and has an LCSC number,
  - the footprint origin is reported against the pad bounding-box centre (JLCPCB places on "Mid X/Y"; parts whose
    origin is not the pad centre are listed so their position can be confirmed in the JLCPCB preview).
CPL coordinates use the same origin as the Gerber export (absolute page coordinates, no aux origin), so JLCPCB's
placement preview lines up with the copper. Rotation: KiCad orientation in degrees, counter-clockwise; whether
JLCPCB's library part has the same zero orientation can only be confirmed in the JLCPCB preview (stage 4 step).
"""
import csv
import os
import sys
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import circuit as C  # noqa: E402

KDIR = os.path.join(HERE, "..", "kicad_b")
FAB = os.path.join(HERE, "..", "fab_b")
PANEL = os.path.join(KDIR, "grindzero_b.kicad_pcb")


def mm(v):
    return pcbnew.ToMM(v)


def main():
    errors = []
    b = pcbnew.LoadBoard(PANEL)
    want = {c["ref"]: c for c in C.COMPONENTS if c["bom"] and c["part"] != "PWR_FLAG"}
    rows = []
    offsets = []
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        attrs = fp.GetAttributes()
        if attrs & (pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY) or fp.IsDNP():
            continue
        if ref not in want:
            errors.append(f"{ref}: assembled on the board but not a bom part in circuit.py")
            continue
        c = want[ref]
        lcsc = fp.GetFieldText("LCSC") if fp.HasField("LCSC") else ""
        if lcsc != c["lcsc"] or not lcsc:
            errors.append(f"{ref}: LCSC '{lcsc}' on the board vs '{c['lcsc']}' in circuit.py")
        if fp.GetValue() != c["value"]:
            errors.append(f"{ref}: value '{fp.GetValue()}' on the board vs '{c['value']}' in circuit.py")
        if fp.IsFlipped():
            errors.append(f"{ref}: on the bottom side (no bottom assembly ordered)")
        x, y = mm(fp.GetPosition().x), -mm(fp.GetPosition().y)
        rot = fp.GetOrientationDegrees() % 360
        ext = []
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            bb = p.GetBoundingBox()
            ext.append((mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())))
        if ext:
            px = (min(e[0] for e in ext) + max(e[2] for e in ext)) / 2
            py = -(min(e[1] for e in ext) + max(e[3] for e in ext)) / 2
            d = ((px - x) ** 2 + (py - y) ** 2) ** 0.5
            if d > 0.05:
                offsets.append((ref, round(px - x, 3), round(py - y, 3)))
        rows.append(dict(ref=ref, value=c["value"], fp=fp.GetFPID().GetLibItemName().wx_str(), lcsc=lcsc,
                         x=x, y=y, rot=rot))
    missing = sorted(set(want) - {r["ref"] for r in rows})
    for ref in missing:
        errors.append(f"{ref}: bom part in circuit.py but not assembled on the board")

    def key(r):
        import re
        m = re.match(r"([A-Z]+)(\d+)", r)
        return (m.group(1), int(m.group(2))) if m else (r, 0)

    os.makedirs(FAB, exist_ok=True)
    groups = {}
    for r in rows:
        groups.setdefault((r["lcsc"], r["fp"]), []).append(r)
    with open(os.path.join(FAB, "grindzero_b_bom_jlc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, fpn), parts in sorted(groups.items(), key=lambda g: min(key(r["ref"]) for r in g[1])):
            parts.sort(key=lambda r: key(r["ref"]))
            vals = list(dict.fromkeys(r["value"] for r in parts))
            w.writerow(["/".join(vals), ",".join(r["ref"] for r in parts), fpn, lcsc])
    with open(os.path.join(FAB, "grindzero_b_cpl_jlc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in sorted(rows, key=lambda r: key(r["ref"])):
            w.writerow([r["ref"], f"{r['x']:.4f}mm", f"{r['y']:.4f}mm", "Top", f"{r['rot']:.1f}"])
    gdir = os.path.join(FAB, "gerber")
    zpath = os.path.join(FAB, "grindzero_b_gerber.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for n in sorted(os.listdir(gdir)):
            if n.startswith(".") or n.endswith("-drl_map.gbr"):
                continue
            z.write(os.path.join(gdir, n), n)
    print(f"assembled parts: {len(rows)} in {len(groups)} BOM lines; zip: {len(zipfile.ZipFile(zpath).namelist())} files")
    print("origin != pad centre (dx, dy mm):", offsets if offsets else "none")
    if errors:
        print("ERRORS:")
        for e in errors:
            print("  " + e)
        sys.exit(1)
    print("BOM/CPL check: PASS")


if __name__ == "__main__":
    main()
