"""Cell variants of cad/pod/grindzero_v24.scad (and v25 option A, TITLE=v25): vape pouch on the pouch_tray and a 903040 on the floor.

Usage (project venv): .venv/bin/python cad/pod/tools/check_cells.py <dir v24> <dir pouch> <dir 903040>
  <dir v24>    default export (export_parts.sh, cell_type 803040)
  <dir pouch>  DEFS='-D cell_type="pouch"' export of d_batt pouch_tray_inplace pouch_tray
  <dir 903040> DEFS='-D cell_type="903040" -D batt_h=9' export of d_batt lid_inplace base
Overlap volumes (manifold) and smallest gaps between the cell / tray and everything around them.
The mated JST-PH plug is modelled as a box from the header back (x 60.25) to the plug rear (x 69.85, JST PH
catalogue: side entry, 7.6 header + plug = 9.6 mm), y 49.85-55.75, z 3.7-8.5 (header height 4.8 above the board).
Writes cad/pod/tools/check_cells.md (or $REPORT, e.g. REPORT=check_cells_v25.md for the v25 option A exports).
"""
import os as _os
TITLE = _os.environ.get("TITLE", "v24")
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
D, DP, DN = sys.argv[1:4]
out = []


def say(s=""):
    print(s)
    out.append(s)


def load(d, n):
    return trimesh.load(os.path.join(d, n + ".3mf"), force="mesh", process=False)


def overlap(a, b):
    i = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if i.is_empty else i.volume


def gap(a, b, n=40000):
    """smallest distance from surface samples of a to the surface of b (0 if they overlap)"""
    p, _ = trimesh.sample.sample_surface_even(a, n, seed=3)
    p = np.vstack([p, a.vertices])
    lo, hi = b.bounds
    sel = np.all((p >= lo - 3) & (p <= hi + 3), axis=1)
    if not sel.any():
        return float("inf"), None
    d = trimesh.proximity.closest_point(b, p[sel])[1]      # unsigned (signed_distance returned 0 for some points)
    k = int(np.argmin(d))
    return float(d[k]), np.round(p[sel][k], 2).tolist()


plug = trimesh.creation.box(bounds=[[60.25, 49.85, 3.8], [69.85, 55.75, 8.6]])   # v26: board 0.1 higher
parts = trimesh.load(os.path.join(HERE, "..", "..", "tools", "board_c_parts.stl"), force="mesh")
parts.apply_translation([0, 0, float(os.environ.get("PCB_DZ", "0.1"))])   # v26: board 0.1 above the KiCad export
fails = 0

for title, dcell, cell_name, extra, dlid, dbase in [
        ("Vape pouch 17 x 45 x 7 on the pouch_tray", DP, "d_batt", ["pouch_tray_inplace"], D, D),
        ("903040 (9 mm) on the floor, lid with batt_h = 9", DN, "d_batt", [], DN, DN),
        ("803040 (8 mm) on the floor, default lid", D, "d_batt", [], D, D)]:
    say(f"## {title}\n")
    cell = load(dcell, cell_name)
    say(f"- cell bounds x {cell.bounds[0][0]:.2f}-{cell.bounds[1][0]:.2f}, y {cell.bounds[0][1]:.2f}-{cell.bounds[1][1]:.2f}, "
        f"z {cell.bounds[0][2]:.2f}-{cell.bounds[1][2]:.2f}")
    others = {"base": load(dbase, "base"), "lid": load(dlid, "lid_inplace"), "PCB": load(D, "d_pcb"),
              "display + clamp": trimesh.util.concatenate([load(D, "d_oled"), load(D, "clamp_inplace")]),
              "J4 + mated plug (box)": plug}
    for e in extra:
        others[e] = load(dcell, e)
    say("| Cell against | overlap mm³ | smallest gap mm | at | OK |\n|---|---|---|---|---|")
    for n, m in others.items():
        v = overlap(cell, m) if m.is_watertight else float("nan")
        g, at = gap(cell, m)
        touching_ok = n.startswith("pouch_tray") or n == "base"          # the cell rests on the tray / floor
        ok = (v < 0.01) and (g >= 0.2 or touching_ok)
        fails += not ok
        say(f"| {n} | {v:.3f} | {g:.2f} | {at} | {'OK' if ok else '**CHECK**'} |")
    # board parts: samples inside the cell box, smallest gap
    p, _ = trimesh.sample.sample_surface_even(parts, 150000, seed=4)
    p = np.vstack([p, parts.vertices])
    inside = cell.contains(p[np.all((p >= cell.bounds[0] - 2) & (p <= cell.bounds[1] + 2), axis=1)])
    g, at = gap(parts, cell, 150000)
    say(f"| board C parts (KiCad 3D) | {int(inside.sum())} samples inside | {g:.2f} | {at} | "
        f"{'OK' if not inside.any() and g >= 0.2 else '**CHECK**'} |")
    fails += int(inside.any() or g < 0.2)
    if extra:
        tray = load(dcell, "pouch_tray_inplace")
        say(f"\n- pouch_tray watertight {tray.is_watertight}, volume {tray.volume:.0f} mm³ (≈ {tray.volume * float(os.environ.get("DENSITY", "1.27")) * 1e-3:.1f} g {os.environ.get("MAT", "PETG")})")
        for n in ["base", "lid"]:
            v = overlap(tray, others[n])
            g, at = gap(tray, others[n])
            say(f"- pouch_tray against {n}: overlap {v:.3f} mm³, smallest gap {g:.2f} mm at {at}")
            fails += v >= 0.01
    lid = others["lid"]
    ceil = min((z for z in [lid.ray.intersects_location([[x, y, cell.bounds[1][2] + 0.01]], [[0, 0, 1.0]])[0][:, 2].min(initial=99)
                for x in np.linspace(cell.bounds[0][0] + 1, cell.bounds[1][0] - 1, 9) for y in np.linspace(cell.bounds[0][1] + 1, cell.bounds[1][1] - 1, 9)]), default=99)
    say(f"- free space above the cell to the lid (ribs or ceiling, smallest over a 9 x 9 grid): {ceil - cell.bounds[1][2]:.2f} mm\n")

say(f"Result: {'PASS' if fails == 0 else str(fails) + ' items to check'}")
with open(os.path.join(HERE, os.environ.get("REPORT", "check_cells.md")), "w") as f:
    f.write(f"# Cell variants check ({TITLE})\n\nGenerated by `cad/pod/tools/check_cells.py`.\n\n" + "\n".join(out) + "\n")
