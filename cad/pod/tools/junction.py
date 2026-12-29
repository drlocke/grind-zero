#!/usr/bin/env python3
"""Bending stiffness of the base across the junction plate area -> pod (sections normal to x).

Usage: junction.py <out.md> <label>=<base.3mf>[+<lid.3mf>][@x0:x1] ...   (default range x 44 ... 95.3, step 0.1)

For every x in the range the section of the base (and, if given, base + lid as one body: upper bound,
the lid is screwed to the base only at the bosses) is taken and its second moment of area about the horizontal
centroid axis (bending in the x-z plane: one end lifted, the other pressed) is computed. Reported: the section with
the smallest I and the section with the smallest moment to yield the outer fibre (they can differ).
"""
import sys

import numpy as np
import trimesh
from shapely.ops import unary_union


def sec(ms, x):
    out = []
    for m in ms:
        s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        if s is None:
            continue
        T = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -x], [0, 0, 0, 1.0]])   # (y, z)
        p2, _ = s.to_2D(to_2D=T)
        out += list(p2.polygons_full)
    return unary_union(out)


def inertia(poly, res=0.02):
    # raster: y along the section, z up
    if poly.is_empty:
        return 0, 0, 0
    import shapely
    y0, z0, y1, z1 = poly.bounds
    ys = np.arange(y0, y1, res) + res / 2; zs = np.arange(z0, z1, res) + res / 2
    Y, Z = np.meshgrid(ys, zs)
    m = shapely.contains_xy(poly, Y, Z)
    A = m.sum() * res * res
    zc = (Z[m]).mean()
    I = ((Z[m] - zc) ** 2).sum() * res * res
    return A, zc, I


def main():
    out = sys.argv[1]
    lines = ["# Junction stiffness (plate area -> pod)\n",
             "Sections normal to x every 0.1 mm over the range given per model; I = second moment of area about the horizontal centroid axis "
             "(bending in the x-z plane). PETG E = 2000 MPa, yield about 45 MPa (assumed).\n",
             "| model | x range | min I [mm^4] | at x | height there | lowest moment to yield the outer fibre [N m] | at x |",
             "|---|---|---|---|---|---|---|"]
    for arg in sys.argv[2:]:
        label, paths = arg.split("=", 1)
        x0, x1 = 44.0, 95.3
        if "@" in paths:
            paths, rng = paths.split("@"); x0, x1 = map(float, rng.split(":"))
        ms = [trimesh.load(p, force="mesh", process=False) for p in paths.split("+")]
        rows = []
        for x in np.arange(x0, x1, 0.1):
            p = sec(ms, x)
            if p.is_empty:
                continue
            A, zc, I = inertia(p, 0.05)
            c = max(p.bounds[3] - zc, zc - p.bounds[1])
            rows.append((x, I, 45.0 * I / c / 1000, p))
        xi, I, _, p = min(rows, key=lambda r: r[1])
        _, _, I = inertia(p, 0.02)
        xm, _, _, pm = min(rows, key=lambda r: r[2])
        _, zcm, Im = inertia(pm, 0.02)
        My = 45.0 * Im / max(pm.bounds[3] - zcm, zcm - pm.bounds[1]) / 1000
        lines.append(f"| {label} | {x0:g} … {x1:g} | {I:.0f} | {xi:.1f} | {p.bounds[1]:.2f} … {p.bounds[3]:.2f} | {My:.1f} | {xm:.1f} |")
        print(lines[-1], flush=True)
    open(out, "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
