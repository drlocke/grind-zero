#!/usr/bin/env python3
"""Option B battery cover: how far the foam gasket bends the screwed cover (T_COV, default 1.4 mm) between the screws.

Usage: cover_plate.py <bp_cover.3mf> <bp_gasket.3mf> <screws "x,y;x,y;..."> <out.md> <out.png>

Kirchhoff plate on a 0.25 mm grid (finite-difference curvatures, energy form, free edges), thickness from the cover
mesh (T_COV plate, full mesh height where the rib runs). The gasket band (EPDM sponge, 1.0 mm pressed to GAP, default
0.6 mm, when the cover is flush) pushes the cover away from the base with the pressure p0 and the foundation stiffness
k = p0 / C, C = 1.0 - GAP (secant). The screw heads (d 3.5) hold the cover flush (w = 0). Output: deflection w (away
from the base) and the compression that stays, C - w, along the band.
"""
import os
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import shapely
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

E, NU = 2000.0, 0.38          # PETG, printed solid (assumed)
H = 0.25
T_COV = float(os.environ.get("T_COV", "1.4"))
GAP = float(os.environ.get("GAP", "0.6"))
C = 1.0 - GAP
T_RIB = None   # set from the cover mesh


def section(path, z):
    m = trimesh.load(path, force="mesh", process=False)
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    p2, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -z], [0, 0, 0, 1.0]]))
    return unary_union([p for p in p2.polygons_full])


def solve(cover, rib, band, screws, p0):
    k = p0 / C
    x0, y0, x1, y1 = cover.bounds
    xs = np.arange(x0, x1 + H, H); ys = np.arange(y0, y1 + H, H)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    inside = shapely.contains_xy(cover, X, Y)
    t = np.where(shapely.contains_xy(rib, X, Y), T_RIB, T_COV)
    onband = shapely.contains_xy(band, X, Y) & inside
    idx = -np.ones(X.shape, int); idx[inside] = np.arange(inside.sum()); n = inside.sum()
    rows = {"xx": [], "yy": [], "xy": []}; Dw = []
    nx, ny = X.shape
    r = 0
    for i in range(1, nx - 1):
        for j in range(1, ny - 1):
            blk = inside[i - 1:i + 2, j - 1:j + 2]
            if not blk.all():
                continue
            D = E * t[i, j] ** 3 / (12 * (1 - NU ** 2))
            Dw.append(D)
            rows["xx"].append([(idx[i + 1, j], 1), (idx[i, j], -2), (idx[i - 1, j], 1)])
            rows["yy"].append([(idx[i, j + 1], 1), (idx[i, j], -2), (idx[i, j - 1], 1)])
            rows["xy"].append([(idx[i + 1, j + 1], .25), (idx[i - 1, j - 1], .25), (idx[i + 1, j - 1], -.25), (idx[i - 1, j + 1], -.25)])
            r += 1

    def mat(lst):
        I, J, V = [], [], []
        for q, row in enumerate(lst):
            for c, v in row:
                I.append(q); J.append(c); V.append(v / H ** 2)
        return sp.csr_matrix((V, (I, J)), shape=(len(lst), n))
    Cxx, Cyy, Cxy = mat(rows["xx"]), mat(rows["yy"]), mat(rows["xy"])
    # nodes outside every full 3 x 3 block in x and y (the outermost row of rounded tips) carry no bending
    # stiffness in this scheme: left out (their foam load is lost, < 0.3 % of the band)
    used = np.zeros(n, bool)
    for lst in (rows["xx"], rows["yy"]):
        for row in lst:
            for c, _ in row:
                used[c] = True
    Dg = sp.diags(np.array(Dw) * H ** 2)
    K = Cxx.T @ Dg @ Cxx + Cyy.T @ Dg @ Cyy + NU * (Cxx.T @ Dg @ Cyy + Cyy.T @ Dg @ Cxx) + 2 * (1 - NU) * Cxy.T @ Dg @ Cxy
    band_i = idx[onband]; band_i = band_i[used[band_i]]
    K = K + sp.csr_matrix((np.full(len(band_i), k * H ** 2), (band_i, band_i)), shape=(n, n))
    f = np.zeros(n); f[band_i] = p0 * H ** 2
    fixed = np.zeros(n, bool)
    for sx, sy in screws:
        fixed[idx[inside & ((X - sx) ** 2 + (Y - sy) ** 2 <= 1.75 ** 2)]] = True
    free = ~fixed & used
    w = np.full(n, np.nan); w[fixed] = 0.0
    w[free] = spl.spsolve(K[free][:, free].tocsc(), f[free])
    W = np.full(X.shape, np.nan); W[inside] = w
    onband = onband & ~np.isnan(W)
    return X, Y, W, onband


def main():
    cov, gas, scr, out_md, out_png = sys.argv[1:6]
    screws = [tuple(map(float, s.split(","))) for s in scr.split(";")]
    global T_RIB
    cm = trimesh.load(cov, force="mesh", process=False)
    T_RIB = float(cm.bounds[1][2] - cm.bounds[0][2])
    cover = section(cov, T_COV / 2)
    rib = section(cov, T_COV + 0.3)
    band = section(gas, 0.25)
    lines = ["# Option B battery cover: foam pressure vs. cover deflection\n",
             "Kirchhoff plate, finite differences (0.25 mm grid), free edges, screw heads d 3.5 held flush. PETG E = 2000 MPa "
             f"(assumed for a solid print), cover {T_COV} mm, rib {T_RIB:.1f} mm. EPDM sponge 1.0 mm pressed to {GAP} mm ({C * 100:.0f} %): "
             f"the pressure depends on the sponge (soft 0.03, medium 0.06, firm 0.12 MPa assumed; the values were taken for 50 % "
             f"and are kept for {C * 100:.0f} %, which overstates the pressure), foundation k = p0 / {C}.\n",
             "| sponge pressure p0 | max deflection on the band | foam still compressed (min) | where |",
             "|---|---|---|---|"]
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(24, 7))
    for ax, p0 in zip(axs, (0.03, 0.06, 0.12)):
        X, Y, W, onb = solve(cover, rib, band, screws, p0)
        wb = np.where(onb, W, np.nan)
        i = np.nanargmax(wb)
        lines.append(f"| {p0:.2f} MPa | {np.nanmax(wb):.3f} mm | {C - np.nanmax(wb):.2f} mm | x {X.flat[i]:.1f}, y {Y.flat[i]:.1f} |")
        c = ax.pcolormesh(X, Y, W, shading="auto", cmap="viridis"); fig.colorbar(c, ax=ax, label="w [mm]")
        bx, by = band.exterior.xy if band.geom_type == "Polygon" else (None, None)
        for g in getattr(band, "geoms", [band]):
            ax.plot(*g.exterior.xy, "w-", lw=0.8)
            for h in g.interiors: ax.plot(*h.xy, "w-", lw=0.8)
        for sx, sy in screws: ax.plot(sx, sy, "r+", ms=10)
        ax.set_aspect("equal"); ax.set_title(f"p0 = {p0} MPa: max w on the band {np.nanmax(wb):.3f} mm")
    lines.append("\nSeal criterion used: the sponge stays compressed by at least 0.2 mm (20 %) everywhere on the band.\n")
    fig.tight_layout(); fig.savefig(out_png, dpi=60)
    open(out_md, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
