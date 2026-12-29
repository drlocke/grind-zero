#!/usr/bin/env python3
"""Find walls thinner than a limit (default 1.4 mm) in printed parts.

Usage: check_walls.py <out.md> <part.3mf|stl> [more parts ...]   (env LIMIT=1.4, STEP_Z=0.2, STEP_XY=0.5)

Every part is cut by planes normal to z (print layers, walls), x and y (floors, ceilings, ribs seen edge-on).
In each section the material that a morphological opening with a disk of the limit diameter removes is
thinner than the limit there. Corner slivers of an opening are thin by nature, so only flagged pieces at
least 0.3 mm thick are kept (walls 0.3 .. limit). Flagged pieces are grouped into clusters in 3D and
reported with their bounding box and the thinnest wall measured in them.

The thickness of a flagged piece is its local thickness in the whole section (the largest disk inside the
section that covers the point, raster 0.04 mm; median over the piece, because convex corners read ~0), so a 1.25 mm step on a thick floor reads 1.25, not the
height of the step. Pieces whose local thickness reaches the limit are opening artefacts and are dropped.

An allow file (env ALLOW=allow.json) classifies known pieces: a list of {"part": substring of the part
argument, "box": [x0, y0, z0, x1, y1, z1], "min": lowest accepted thickness, "why": reason}. Clusters whose
flagged pieces all fall in allowed boxes (and are at least "min" thick) are listed as classified, all others
as open findings.
"""
import os
import json
import sys

import numpy as np
import shapely
import trimesh
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

LIMIT = float(os.environ.get("LIMIT", 1.4))
SZ = float(os.environ.get("STEP_Z", 0.2))
SXY = float(os.environ.get("STEP_XY", 0.5))


def load(p):
    """'a.3mf+b.3mf' loads several files as one part (bodies printed together, e.g. base + signature)."""
    ms = [trimesh.load(q, force="mesh", process=False) if q.endswith(".3mf") else trimesh.load(q, force="mesh")
          for q in p.split("+")]
    return ms


def polys(path2d):
    try:
        full = path2d.polygons_full
    except ValueError:
        full = [p.buffer(0) for p in path2d.polygons_closed if p is not None]   # fallback: even-odd by xor below
        acc = Polygon()
        for p in full:
            acc = acc.symmetric_difference(p)
        return acc
    out = [p if p.is_valid else p.buffer(0) for p in full if p is not None and p.area > 1e-4]
    return unary_union(out) if out else Polygon()


RES = 0.04


def width(piece, sec):
    """Smallest local thickness of the section over the piece (largest covering inscribed disk, raster)."""
    x0, y0, x1, y1 = piece.bounds
    m = LIMIT
    xs = np.arange(x0 - m, x1 + m, RES); ys = np.arange(y0 - m, y1 + m, RES)
    X, Y = np.meshgrid(xs, ys)
    inside = shapely.contains_xy(sec, X, Y)
    D = distance_transform_edt(inside) * RES - RES / 2
    P = shapely.contains_xy(piece, X, Y) & inside
    if not P.any():
        return LIMIT
    qi = np.where(D > RES)
    qx, qy, qd = X[qi], Y[qi], D[qi]
    t = []
    for px, py in zip(X[P], Y[P]):
        ok = (qx - px) ** 2 + (qy - py) ** 2 <= (qd + RES) ** 2
        t.append(2 * qd[ok].max() if ok.any() else 0.0)
    # median: convex corners of any body read ~0 in a local-thickness map, the bulk of the piece gives its wall
    return float(np.median(t))


def flagged(poly):
    r = LIMIT / 2 - 0.01   # a wall of exactly LIMIT passes
    op = poly.buffer(-r, join_style=1).buffer(r, join_style=1)
    d = poly.difference(op.buffer(0.01))
    parts = list(d.geoms) if isinstance(d, MultiPolygon) else ([d] if not d.is_empty else [])
    res = []
    for g in parts:
        if g.area < 0.05 or g.buffer(-0.15).is_empty:
            continue
        w = width(g, poly)
        if w < LIMIT - 0.02:
            res.append((g, w))
    return res


def scan(ms):
    hits = []   # (axis, x, y, z, width, area)
    lo = np.min([m.bounds[0] for m in ms], axis=0); hi = np.max([m.bounds[1] for m in ms], axis=0)
    for ax in (2, 0, 1):
        step = SZ if ax == 2 else SXY
        n = np.zeros(3); n[ax] = 1
        for c in np.arange(lo[ax] + step / 2, hi[ax], step):
            o = np.zeros(3); o[ax] = c
            # one common 2D frame for all bodies of the part: project the 3D section onto the plane axes
            ia = [a for a in range(3) if a != ax]
            sec = Polygon()
            for m in ms:
                s = m.section(plane_origin=o, plane_normal=n)
                if s is None:
                    continue
                T = np.eye(4); T[:3, :3] = np.eye(3)[ia + [ax]]; T[:3, 3] = -T[:3, :3] @ o
                p2, _ = s.to_2D(to_2D=T)
                sec = sec.union(polys(p2))
            Ti = np.linalg.inv(T)
            for g, w in flagged(sec):
                q = g.representative_point()
                P = trimesh.transform_points([[q.x, q.y, 0]], Ti)[0]
                hits.append((ax, *P, w, g.area))
    return hits


def allowed(p, h):
    for a in ALLOW:
        if a["part"] in p and all(a["box"][k] <= h[1 + k] <= a["box"][3 + k] for k in range(3)) and h[4] >= a.get("min", 0):
            return a["why"]
    return None


ALLOW = json.load(open(os.environ["ALLOW"])) if os.environ.get("ALLOW") else []


def cluster(hits, eps=1.5):
    if not hits:
        return []
    pts = np.array([h[1:4] for h in hits])
    lab = -np.ones(len(pts), int); k = 0
    for i in range(len(pts)):
        if lab[i] >= 0:
            continue
        stack = [i]; lab[i] = k
        while stack:
            j = stack.pop()
            nb = np.where((lab < 0) & (np.linalg.norm(pts - pts[j], axis=1) < eps))[0]
            lab[nb] = k; stack.extend(nb.tolist())
        k += 1
    out = []
    for c in range(k):
        idx = np.where(lab == c)[0]
        P = pts[idx]; W = np.array([hits[i][4] for i in idx]); A = sum(hits[i][5] for i in idx)
        axes = sorted({"zxy"[[2, 0, 1].index(hits[i][0])] for i in idx})
        why = sorted({hits[i][6] or "" for i in idx})
        out.append(dict(lo=P.min(0), hi=P.max(0), wmin=W.min(), at=P[W.argmin()], n=len(idx), area=A, axes="".join(axes),
                        why="" if "" in why else "; ".join(why)))
    return sorted(out, key=lambda d: d["wmin"])


def main():
    out = sys.argv[1]
    lines = [f"# Wall check (< {LIMIT} mm)\n",
             f"Sections every {SZ} mm in z and {SXY} mm in x and y; flagged = removed by an opening with a {LIMIT} mm disk, "
             "pieces >= 0.3 mm thick. Axes: z = seen in a print layer (side wall), x/y = seen in a vertical section "
             "(floor, ceiling, rib). Every cluster must be fixed or classified as non-structural.\n"]
    total = 0
    dump = {}
    for p in sys.argv[2:]:
        hits = [h + (allowed(p, h),) for h in scan(load(p))]
        # open findings and classified pieces are clustered apart
        cl = cluster([h for h in hits if not h[6]]) + cluster([h for h in hits if h[6]])
        op = [c for c in cl if not c["why"]]; ok = [c for c in cl if c["why"]]
        total += len(op)
        dump[p] = [dict(lo=c['lo'].tolist(), hi=c['hi'].tolist(), wmin=c['wmin'], at=c['at'].tolist(), axes=c['axes'], n=c['n'],
                        why=c['why']) for c in cl]
        name = " + ".join(os.path.basename(q) for q in p.split("+"))
        lines.append(f"\n## {name}: {len(op)} open, {len(ok)} classified\n")
        for title, lst in (("Open", op), ("Classified", ok)):
            if not lst:
                continue
            lines.append(f"{title}:\n")
            lines.append("| # | min wall | thinnest at (x, y, z) | x | y | z | seen in | slices | class |")
            lines.append("|---|---|---|---|---|---|---|---|---|")
            for i, c in enumerate(lst):
                f = lambda a: f"{c['lo'][a]:.1f}…{c['hi'][a]:.1f}"
                at = ", ".join(f"{v:.1f}" for v in c['at'])
                lines.append(f"| {i} | {c['wmin']:.2f} | {at} | {f(0)} | {f(1)} | {f(2)} | {c['axes']} | {c['n']} | {c['why']} |")
            lines.append("")
        print(os.path.basename(p), len(op), "open", len(ok), "classified", flush=True)
    lines.append(f"\nOpen findings: {total}\n")
    open(out, "w").write("\n".join(lines) + "\n")
    json.dump(dump, open(os.path.splitext(out)[0] + ".json", "w"), indent=1)


if __name__ == "__main__":
    main()
