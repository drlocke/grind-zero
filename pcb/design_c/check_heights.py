"""Variant C copy of pcb/design_b/check_heights.py.
Stage 3: 3D clearance check of the assembled board against the enclosure keep-outs (cad/pod/grindzero_v23.scad).
Variant C: PCB underside z 2.7, 1.0 mm (enclosure posts follow in stage 5). All parts have KiCad 3D models
(module, switch and JST-PH from EasyEDA/KiCad libraries).

Exports the board with all 3D models as GLB (kicad-cli), transforms it into the enclosure frame and tests every
triangle vertex against the keep-out volumes above and around the board. USB-C J1 and slide switch SW1 are meant to
reach into the right wall: their wall penetration is reported against the planned openings (stage 5).
Also reports the lowest point (THT leads under the board -> base pockets). Run with the project venv.
Writes checks/stage3_heights.md.
"""
import os
import subprocess

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad_c")
KC = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
GLB = os.path.join(HERE, "route_work", "board_parts.glb")
PCB_BOTTOM = 2.7
PCB_T = 1.0

# keep-outs (enclosure frame): name, kind, params, z_min, margin
KEEPOUTS = [
    ("clamp screw head (74.325|30.2), d 3.8, z >= 6.7", "cyl", (74.325, 30.2, 1.9), 6.7, 0.3),
    ("clamp screw head (74.325|49.8), d 3.8, z >= 6.7", "cyl", (74.325, 49.8, 1.9), 6.7, 0.3),
    ("display clamp frame x 60.3-92.7, y 31.8-48.2, z >= 8.7", "box", (60.3, 31.8, 92.7, 48.2), 8.7, 0.2),
    ("OLED pin-end solder joints x 93.0-95.4, y 35-45, z >= 8.3", "box", (93.0, 35.0, 95.4, 45.0), 8.3, 0.2),
    ("touch pocket T (63.325|17), 15.5 x 19.5, z >= 9.1", "box", (63.325 - 7.75, 17 - 9.75, 63.325 + 7.75, 17 + 9.75), 9.1, 0.3),
    ("touch pocket P (85.325|17), 15.5 x 19.5, z >= 9.1", "box", (85.325 - 7.75, 17 - 9.75, 85.325 + 7.75, 17 + 9.75), 9.1, 0.3),
    ("lid inner surface, z >= 12.1", "box", (40, -5, 110, 110), 12.1, 0.3),
    ("lid screw dome (93.025|3.6) d 5.2, z >= 4.8", "cyl", (93.025, 3.6, 2.6), 4.8, 0.3),
    ("front wall inner y <= 1.3", "box", (40, -5, 110, 1.3), 0.0, 0.3),
    ("cell 803040 moved back: x 56.8-86.8, y >= 57.7", "box", (56.825, 57.7, 86.825, 97.7), 0.0, 0.3),
    ("PCB screw heads M2 DIN 912 d 3.8 (parts must stay outside, z 3.7-5.7)", "cyls",
     [(58.3, 31.0, 1.9), (91.5, 48.5, 1.9), (58.6, 16.0, 1.9)], PCB_BOTTOM + PCB_T, 0.0),
]
WALL_X = 95.325                                       # right wall inner face (outer 97.325)
OPENINGS = {"USB-C opening y 13.25-25.75": (13.25, 25.75), "switch lever slot y 27.7-32.3": (27.7, 32.3)}


def export():
    os.makedirs(os.path.dirname(GLB), exist_ok=True)
    subprocess.run([KC, "pcb", "export", "glb", "-f", "--subst-models", "--no-board-body", "-o", GLB,
                    os.path.join(KDIR, "grindzero_c.kicad_pcb")], capture_output=True, check=True)


def main():
    export()
    scene = trimesh.load(GLB)
    v = scene.to_geometry().vertices * 1000.0          # glTF metres -> mm; axes: x, height, KiCad Y
    # board-only export gives the PCB surfaces: top at height = thickness, bottom at 0 (checked once, see report)
    x, h, ky = v[:, 0], v[:, 1], v[:, 2]
    y = 100.0 - ky
    z = PCB_BOTTOM + h                                   # height 0 = PCB underside
    # SW1 SK12D07VG5 per the HX drawing (the EasyEDA model is only 4.0 mm tall with the lever 2.0 mm above the board):
    # body 8.7 x 4.4 x 4.7 mm on the board, lever 2 x 2 mm, centre 2.7 mm above the board, 5 mm long, both positions
    top = PCB_BOTTOM + PCB_T
    boxes = [(90.6, 25.65, 95.0, 34.35, top, top + 4.7), (95.0, 28.0, 100.0, 32.0, top + 1.7, top + 3.7)]
    pts = []
    for x0, y0, x1, y1, z0, z1 in boxes:
        for xi in np.linspace(x0, x1, 23):
            for yi in np.linspace(y0, y1, 23):
                pts += [(xi, yi, z0), (xi, yi, z1)]
    pts = np.array(pts)
    x, y, z = np.concatenate([x, pts[:, 0]]), np.concatenate([y, pts[:, 1]]), np.concatenate([z, pts[:, 2]])
    lines, fails = [], 0
    lines.append(f"- Highest part point: z {z.max():.2f} mm (PCB top z {PCB_BOTTOM + PCB_T:.1f}) at "
                 f"x {x[z.argmax()]:.1f}, y {y[z.argmax()]:.1f}")
    lines.append(f"- Lowest point: z {z.min():.2f} mm (PCB underside z {PCB_BOTTOM:.1f}; THT leads are trimmed to <= 0.6 mm and "
                 "get base pockets in stage 5)")
    for name, kind, par, zmin, margin in KEEPOUTS:
        if kind == "cyl":
            cx, cy, r = par
            inside = (np.hypot(x - cx, y - cy) <= r + margin) & (z >= zmin - margin)
        elif kind == "cyls":
            inside = np.zeros_like(x, dtype=bool)
            for cx, cy, r in par:
                inside |= (np.hypot(x - cx, y - cy) <= r) & (z >= zmin + 0.05)
        else:
            x0, y0, x1, y1 = par
            inside = (x >= x0 - margin) & (x <= x1 + margin) & (y >= y0 - margin) & (y <= y1 + margin) & (z >= zmin - margin)
        n = int(inside.sum())
        if (kind == "box" or kind == "cyl") and zmin > PCB_BOTTOM:      # volumes from the floor up: vertex count only
            # how close does the hardware come from below inside the footprint of the keep-out?
            if kind == "cyl":
                foot = np.hypot(x - cx, y - cy) <= r + margin
            else:
                foot = (x >= x0 - margin) & (x <= x1 + margin) & (y >= y0 - margin) & (y <= y1 + margin)
            top = z[foot].max() if foot.any() else PCB_BOTTOM + PCB_T
            lines.append(f"| {name} | max part z below it {top:.2f} | gap {zmin - top:.2f} mm | {'OK' if n == 0 else '**FAIL**'} |")
        else:
            lines.append(f"| {name} | vertices inside {n} | | {'OK' if n == 0 else '**FAIL**'} |")
        fails += n > 0
    wall = x > WALL_X + 0.05
    for name, (o0, o1) in OPENINGS.items():
        m = wall & (y >= o0 - 3) & (y <= o1 + 3)
        if m.any():
            lines.append(f"- In the right wall near the {name}: x up to {x[m].max():.2f}, y {y[m].min():.2f}-{y[m].max():.2f}, "
                         f"z {z[m].min():.2f}-{z[m].max():.2f}")
    other = wall & ~np.any([(y >= o0 - 3) & (y <= o1 + 3) for o0, o1 in OPENINGS.values()], axis=0)
    lines.append(f"| right wall x >= {WALL_X} outside the openings | vertices inside {int(other.sum())} | | "
                 f"{'OK' if not other.any() else '**FAIL**'} |")
    fails += int(other.any())
    lead = z < PCB_BOTTOM - 0.05
    if lead.any():
        lines.append(f"- Parts below the PCB (THT leads, base pockets in stage 5): z min {z.min():.2f}, "
                     f"x {x[lead].min():.1f}-{x[lead].max():.1f}, y {y[lead].min():.1f}-{y[lead].max():.1f}")
    with open(os.path.join(HERE, "checks", "stage3_heights.md"), "w") as f:
        f.write("# Stage 3 height / enclosure clearance check (variant C)\n\nGenerated by `pcb/design_c/check_heights.py` from the "
                "KiCad 3D export (all component models) plus box models of SW1 from its drawing; PCB underside z 2.7.\n\n")
        f.write("| Keep-out | Result | Margin | OK |\n|---|---|---|---|\n")
        f.write("\n".join(l for l in lines if l.startswith("|")) + "\n\n")
        f.write("\n".join(l for l in lines if not l.startswith("|")) + "\n")
    print("\n".join(lines))
    print("FAIL" if fails else "PASS")


if __name__ == "__main__":
    main()
