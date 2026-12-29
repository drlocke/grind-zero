"""Variant B copy of pcb/design/check_heights.py.
Stage 3: 3D clearance check of the assembled board against the enclosure keep-outs of pcb/concept_a/REPORT.md.
Variant B: PCB underside z 2.7 (0.5 mm lower than variant A, enclosure posts follow in stage 5); the hand-soldered
SuperMini has no 3D model and is added as boxes from docs/PARTS.md (PCB 1.2 mm, parts 1.1 mm, buttons 1.6 mm in the band
7-12 mm from the USB end (product photo), USB-C 3.3 mm tall,
overhang 1.7 mm user / 2.2 mm drawing -> both checked).

Exports the board with all 3D models as GLB (kicad-cli), transforms it into the enclosure frame
(x, y as in cad/pod/grindzero_v23.scad, z from the table: PCB underside at z 3.2, top at z 4.2) and tests every
triangle vertex against the keep-out volumes above and around the board. Also reports the highest part and the
USB-C receptacle position. Run with the project venv. Writes checks/stage3_heights.md.
"""
import os
import subprocess

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, "..", "kicad_b")
KC = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
GLB = os.path.join(HERE, "route_work", "board_parts.glb")
PCB_BOTTOM = 2.7
PCB_T = 1.0

# keep-outs (enclosure frame): name, kind, params, z_min, margin
KEEPOUTS = [
    ("clamp screw head (74.325|30.2), d 3.8, z >= 6.7", "cyl", (74.325, 30.2, 1.9), 6.7, 0.3),
    ("clamp screw head (74.325|49.8), d 3.8, z >= 6.7", "cyl", (74.325, 49.8, 1.9), 6.7, 0.3),
    ("display clamp frame x 60.3-92.7, y 31.8-48.2, z >= 8.7", "box", (60.3, 31.8, 92.7, 48.2), 8.7, 0.3),
    ("touch pocket T (63.325|17), 15.5 x 19.5, z >= 9.1", "box", (63.325 - 7.75, 17 - 9.75, 63.325 + 7.75, 17 + 9.75), 9.1, 0.3),
    ("touch pocket P (85.325|17), 15.5 x 19.5, z >= 9.1", "box", (85.325 - 7.75, 17 - 9.75, 85.325 + 7.75, 17 + 9.75), 9.1, 0.3),
    ("lid inner surface, z >= 12.1", "box", (40, -5, 110, 110), 12.1, 0.3),
    ("PCB screw heads M2 DIN 912 d 3.8 (parts must stay outside, z 4.2-6.2)", "cyls",
     [(58.3, 31.0, 1.9), (90.2, 44.3, 1.9), (71.6, 11.2, 1.9)], PCB_BOTTOM + PCB_T, 0.0),
]


def export():
    os.makedirs(os.path.dirname(GLB), exist_ok=True)
    subprocess.run([KC, "pcb", "export", "glb", "-f", "--subst-models", "--no-board-body", "-o", GLB,
                    os.path.join(KDIR, "grindzero_b.kicad_pcb")], capture_output=True, check=True)


def main():
    export()
    scene = trimesh.load(GLB)
    v = scene.to_geometry().vertices * 1000.0          # glTF metres -> mm; axes: x, height, KiCad Y
    # board-only export gives the PCB surfaces: top at height = thickness, bottom at 0 (checked once, see report)
    x, h, ky = v[:, 0], v[:, 1], v[:, 2]
    y = 100.0 - ky
    z = PCB_BOTTOM + h                                   # height 0 = PCB underside
    # SuperMini boxes (enclosure frame): sample their corners + a grid of points
    top = PCB_BOTTOM + PCB_T + 0.05                     # solder joint under the castellations
    boxes = [(70.9, 17.0, 94.4, 35.0, top, top + 1.2),                       # SuperMini PCB
             (70.9, 17.0, 94.4, 35.0, top + 1.2, top + 1.2 + 1.1),           # parts on it: QFN 0.9, SOT-23-5 LDO 1.1 [ASSUMED]
             (94.4 - 12.5, 17.0, 94.4 - 6.5, 35.0, top + 1.2, top + 1.2 + 1.6),  # BOOT/RESET buttons 7-12 mm from the USB end, 1.6 mm [ASSUMED]
             (94.4 - 7.35 + 1.7, 26.0 - 4.47, 94.4 + 2.2, 26.0 + 4.47, top + 1.2, top + 1.2 + 3.3)]   # USB-C, 1.7..2.2 overhang
    pts = []
    for x0, y0, x1, y1, z0, z1 in boxes:
        for xi in np.linspace(x0, x1, 25):
            for yi in np.linspace(y0, y1, 19):
                pts += [(xi, yi, z0), (xi, yi, z1)]
    pts = np.array(pts)
    usb_box = boxes[3]
    x, y, z = np.concatenate([x, pts[:, 0]]), np.concatenate([y, pts[:, 1]]), np.concatenate([z, pts[:, 2]])
    lines, fails = [], 0
    lines.append(f"- Highest part point: z {z.max():.2f} mm (PCB top z {PCB_BOTTOM + PCB_T:.1f}) at "
                 f"x {x[z.argmax()]:.1f}, y {y[z.argmax()]:.1f}")
    lines.append(f"- Lowest point (legs through the board): z {z.min():.2f} mm (must be >= {PCB_BOTTOM - 0.05:.2f}, "
                 "no part below the PCB)")
    if z.min() < PCB_BOTTOM - 0.05:
        fails += 1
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
        if kind == "box" or kind == "cyl":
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
    lines.append(f"- SuperMini USB-C (box model): front x {usb_box[2] - 0.5:.2f}-{usb_box[2]:.2f} (overhang 1.7 / 2.2 mm), "
                 f"y {usb_box[1]:.2f}-{usb_box[3]:.2f}, top z {usb_box[5]:.2f}, opening centre z {(usb_box[4] + usb_box[5]) / 2:.2f} "
                 "-> enclosure USB opening to be moved in stage 5")
    with open(os.path.join(HERE, "checks", "stage3_heights.md"), "w") as f:
        f.write("# Stage 3 height / enclosure clearance check (variant B)\n\nGenerated by `pcb/design_b/check_heights.py` from the "
                "KiCad 3D export (all component models) plus box models of the SuperMini; PCB underside z 2.7.\n\n")
        f.write("| Keep-out | Result | Margin | OK |\n|---|---|---|---|\n")
        f.write("\n".join(l for l in lines if l.startswith("|")) + "\n\n")
        f.write("\n".join(l for l in lines if not l.startswith("|")) + "\n")
    print("\n".join(lines))
    print("FAIL" if fails else "PASS")


if __name__ == "__main__":
    main()
