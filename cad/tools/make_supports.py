"""Designed-in supports for the PoC shell (as v27: the slicer's own supports stay off), built from the exported shell:
  tools/make_supports.py <dir> [variant]     (needs <dir>/<variant>/shell.stl, shell_pla.stl, block.stl from export.sh)
writes <dir>/<variant>/sup_pla.stl/.ply, sup_petg.stl/.ply and prints a short report.

Rules (v27):
  Support_PLA            - bodies from the bed up, 0.3 from the shell (first layer 0.4); under a PETG ceiling (the
                           load-cell head recess in the PETG block) PLA reaches the ceiling itself (PLA on PETG: no bond)
  Support_interface_PETG - the 2 layers (0.4) right under every PLA ceiling (PETG does not bond to PLA)
Where: under every downward face that is not self-supporting (overhang flatter than about 45°, wider than 1.0 mm),
layer by layer (0.2). Every body can be pulled out downwards: its outline at a layer lies inside its outline at every
layer below (columns that would stand on the shell, e.g. in the J1 hole or the tab slots, are dropped: those print as
short bridges)."""
import sys, os, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union

W = sys.argv[1]; V = sys.argv[2] if len(sys.argv) > 2 else "flat"
LH, G, G1, OPEN, MIN_A = 0.2, 0.3, 0.4, 0.5, 1.0

def load(n):
    m = trimesh.load(os.path.join(W, V, n + ".stl")); m.merge_vertices(); return m
def sec(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return Polygon()
    p, _ = s.to_2D(to_2D=np.eye(4))
    g = Polygon()   # even-odd fill of all closed loops (trimesh's polygons_full can mis-nest a ring's hole)
    for d in p.discrete:
        if len(d) >= 4: g = g.symmetric_difference(Polygon(d).buffer(0))
    return g
def clean(g, r=0.0, amin=MIN_A):
    if r: g = g.buffer(-r, join_style=2).buffer(r, join_style=2)
    g = g.buffer(0)
    parts = [q for q in getattr(g, "geoms", [g]) if isinstance(q, Polygon) and q.area >= amin]
    return unary_union(parts) if parts else Polygon()

sh, pla, blk = load("shell"), load("shell_pla"), load("block")
ztop = sh.bounds[1][2]; n = int(np.ceil(ztop / LH)) + 2
zs = [LH * (k + 0.5) for k in range(n)]
# shell in a support layer = its sections near the bottom and the top of the layer (ceilings off the 0.2 grid, e.g. the
# strip ceiling at 11.35, must not be cut into by the support; 0.013 off: no cut through a model vertex plane)
S = [unary_union([sec(sh, LH * k + 0.013), sec(sh, LH * (k + 1) - 0.013)]) for k in range(n)]
SP = [unary_union([sec(pla, LH * k + 0.013), sec(pla, LH * (k + 1) - 0.013)]) for k in range(n)]
BIG = box(-200, -200, 200, 200)

# overhangs: material at layer k with nothing within 0.25 below it (45° at 0.2 layers = 0.2 per layer)
O = [Polygon()] + [clean(S[k].difference(S[k - 1].buffer(0.25)), OPEN) for k in range(1, n)]
# columns top-down, 0.3 from the shell
sup = [Polygon()] * n
for k in range(n - 2, -1, -1):
    sup[k] = clean(unary_union([sup[k + 1], O[k + 1]]).intersection(BIG.difference(S[k].buffer(G))), 0.3)
# pull-out rule: never wider than the layer below
for k in range(1, n):
    sup[k] = clean(sup[k].intersection(sup[k - 1]), 0.3)
sup[0] = clean(sup[0].intersection(BIG.difference(S[0].buffer(G1))), 0.3)   # first layer 0.4 (squish); layer 1 stays 0.3 from layer 0's shell

# second pass, support on the model: what the bed columns leave open (wider than 1.0, pieces >= 20 mm²: over the
# front foot islands and similar) gets columns that stand on the shell, with 2 PETG layers at their foot as well (PETG
# does not bond to the PLA below; they come out sideways). Smaller spots (J1 hole, lever slot, the spots over the ear
# towers in the middle of a supported ceiling) print as short bridges.
lz = [Polygon()] + [clean(O[k].difference(sup[k - 1].buffer(G + 0.05)), OPEN, 20.0) for k in range(1, n)]
s2 = [Polygon()] * n
for k in range(n - 2, -1, -1):
    s2[k] = clean(unary_union([s2[k + 1], lz[k + 1]]).intersection(BIG.difference(S[k].buffer(G))), 0.3)
allsup = [clean(unary_union([sup[k], s2[k]]), 0.0, 0.05) for k in range(n)]
# interface: the two layers under a PLA ceiling, and the two layers over the shell under an on-model column, are PETG
petg, plab = [], []
for k in range(n):
    c = unary_union([SP[j] for j in (k + 1, k + 2) if j < n])
    pe = sup[k].intersection(c.buffer(0.01)) if not sup[k].is_empty else Polygon()
    if not s2[k].is_empty:
        f = unary_union([S[j] for j in (k - 1, k - 2) if j >= 0])
        pe = unary_union([pe, s2[k].intersection(unary_union([c, f]).buffer(0.01))])
    pe = clean(pe, 0.2)
    petg.append(pe); plab.append(clean(allsup[k].difference(pe), 0.0, 0.05))
sup = allsup

def solid(layers):
    parts = []
    for k, g in enumerate(layers):
        g = g.buffer(-0.02, join_style=2).buffer(0.01, join_style=2)   # opens pinch points (they would give edges with 4 faces)
        for q in getattr(g, "geoms", [g]):
            if q.is_empty: continue
            q = q.simplify(0.01)
            rings = [list(q.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in q.interiors]
            rings = [r if Polygon(r).exterior.is_ccw == (i == 0) else r[::-1] for i, r in enumerate(rings)]
            parts.append(mf.Manifold.extrude(mf.CrossSection(rings), LH).translate([0, 0, LH * k]))
    if not parts: return None
    m = mf.Manifold.batch_boolean(parts, mf.OpType.Add).to_mesh()
    return trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts, process=False)   # keep manifold3d's split pinch vertices

out = {}
for name, layers in (("sup_pla", plab), ("sup_petg", petg)):
    t = solid(layers)
    if t is not None:   # .ply keeps float64 (STL's float32 merges the 0.02 overlaps into degenerate faces)
        t.export(os.path.join(W, V, name + ".stl")); t.export(os.path.join(W, V, name + ".ply")); out[name] = t
# report: overhang area covered (the support's top layer right under it) and what is left
cov = left = 0.0; lefts = {}
for k in range(1, n):
    if O[k].is_empty: continue
    under = sup[k - 1].buffer(G + 0.05)
    c = O[k].intersection(under).area; cov += c; l = O[k].area - c; left += l
    if l > 1.0:
        lz = O[k].difference(under); wmax = 0.0   # widest unsupported strip (2 x the largest inscribed radius, 0.1 steps)
        while not lz.buffer(-(wmax / 2 + 0.05)).is_empty and wmax < 20: wmax += 0.1
        zk = round(zs[k] - LH / 2, 1); a0, w0 = lefts.get(zk, (0, 0)); lefts[zk] = (a0 + l, max(w0, wmax))
print(f"{V}: support PLA {out['sup_pla'].volume / 1000:.2f} cm³ (watertight {out['sup_pla'].is_watertight}), "
      f"PETG interface {out['sup_petg'].volume / 1000:.2f} cm³ (watertight {out['sup_petg'].is_watertight})")
print(f"overhang faces supported {cov:.0f} mm², not supported {left:.0f} mm² (z: area)")
for z, (a, w) in sorted(lefts.items()): print(f"  z {z:5.1f}: {a:7.1f} mm², widest strip {w:.1f} mm")
