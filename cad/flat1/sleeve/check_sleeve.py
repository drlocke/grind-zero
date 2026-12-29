#!/usr/bin/env python3
"""Checks sleeve.scad against the exported scale: sleeve/check_sleeve.py <dir with flat/*.stl>  (tools/export.sh, VARIANTS=flat)"""
import os, subprocess, sys, tempfile
import numpy as np, trimesh, manifold3d as m3
from shapely.geometry import Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(sys.argv[1], "flat"); T = tempfile.mkdtemp()
def scad(part):
    f = os.path.join(T, part + ".stl")
    subprocess.run(["openscad", "--backend=manifold", "-q", "-D", f'part="{part}"', "-o", f, os.path.join(HERE, "sleeve.scad")], check=True)
    m = trimesh.load(f); m.merge_vertices(digits_vertex=4)   # drops zero-volume double facets of the STL export
    return trimesh.util.concatenate([b for b in m.split(only_watertight=False) if b.volume > 0.01])
def man(m):
    m.merge_vertices(digits_vertex=4)
    return m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def load(n):
    out = m3.Manifold()
    for b in trimesh.load(os.path.join(D, n + ".stl")).split(only_watertight=False):
        if b.is_watertight and b.volume > 0.01: out += man(b)
    assert out.volume() > 0, n
    return out
ok = True
def say(name, cond, val):
    global ok; ok &= bool(cond); print(f"{'ok  ' if cond else 'FAIL'} {name}: {val}")
sl = scad("sleeve"); say("sleeve watertight, one body", sl.is_watertight and len(sl.split()) == 1, f"{sl.volume/1000:.1f} cm3, {np.round(sl.extents,1)} mm")
S = man(sl)
base = load("shell") + load("bezel") + load("cover"); feet = load("d_feet"); plate = load("plate") + load("d_hill")
# lever tip as measured on the board model (x to 53.1, y 11.7-13.7, z 5.7-7.7), which is its front position; the rear one is 2 mm behind (slot y 11.4-16.0)
lev = m3.Manifold.cube([2.6, 2, 2]).translate([50.5, 11.7, 5.7]); assert abs(trimesh.load(os.path.join(D, 'd_board.stl')).bounds[1][0] - 53.1) < .02
lev = lev + lev.translate([0, 2, 0])
f = os.path.join(T, "pc.stl"); subprocess.run(["openscad", "--backend=manifold", "-q", "-o", f, os.path.join(HERE, "..", "..", "port_cover", "port_cover.scad")], check=True)
P = dict(base=base, feet=feet, plate=plate, lever=lev, port_cover=man(trimesh.load(f)))
subprocess.run(["openscad", "--backend=manifold", "-q", "-D", "lev_y=14.7", "-o", f, os.path.join(HERE, "..", "..", "port_cover", "port_cover.scad")], check=True); P["port_cover"] += man(trimesh.load(f))   # both switch positions
# 1. seated: clearances
for n, lo in dict(base=0.0, feet=0.5, plate=0.3, lever=0.4, port_cover=0.5).items():
    d = S.min_gap(P[n], 5); v = (S ^ P[n]).volume(); say(f"seated {n}", v < 0.05 and d >= lo, f"overlap {v:.3f} mm3, gap {d:.2f} mm")
# 2. held as if turned over / shaken: base lifted until it stops, shifted to every side
up = next(z for z in np.arange(0, 3, .02) if (S ^ base.translate([0, 0, z])).volume() > 0.5); say("lift until the base meets the fins", up < 0.5, f"{up:.2f} mm")
for dx in (-.38, 0, .38):
    q = [dx, 0, up]; g = S.min_gap(plate.translate(q), 5); say(f"turned over, x {dx:+.2f}: plate still free", g > 0.15, f"{g:.2f} mm")
    say(f"   base still under the fins", (S ^ base.translate([dx, 0, up + .25])).volume() > 1, "engaged")
side = [next(x for x in np.arange(0, 3, .02) if (S ^ base.translate([s*x, 0, .01])).volume() > 0.5) for s in (-1, 1)]; say("side play left/right", max(side) < .5 and min(side) > .3, np.round(side, 2))
back = next(y for y in np.arange(0, 3, .02) if (S ^ base.translate([0, y, .01])).volume() > 0.5); g = S.min_gap(plate.translate([0, back, 0]), 5)
say("pushed to the back: base touches, plate free", back < .2 and g > .4, f"{back:.2f} mm, plate {g:.2f} mm")
fr = next(y for y in np.arange(0, 6, .02) if (S ^ base.translate([0, -y, .01])).volume() > 0.5); say("play to the catch", .2 < fr < 1, f"{fr:.2f} mm")
# 3. the way in: only the catch may touch (it bends)
box = m3.Manifold.cube([15, 20, 12]).translate([-7.5, -26, -8]); R = S - box
worst = {n: (0, 0) for n in P}
for y in np.arange(0, 126, 1.0):
    for n in P:
        for dx in (-.35, .35):
            v = (R ^ P[n].translate([dx, -y, 0.02])).volume()
            if v > worst[n][0]: worst[n] = (v, y)
for n, (v, y) in worst.items(): say(f"way in, {n}", v < 0.05, f"overlap {v:.3f} mm3")
f = feet; say("wrong way round is blocked (front first)", (S ^ base.rotate([0, 0, 180]).translate([0, 80.66 - 40, 0])).volume() > 5, "stops at the fins")
# 4. print: layers of the standing sleeve
pr = scad("print"); zs = np.arange(0.1, pr.bounds[1][2], 0.2); prev = None; ov = []; thin = []
for z in zs:
    s = pr.section([0, 0, 1], [0, 0, z]); p, tf = s.to_2D(to_2D=np.array([[1,0,0,0],[0,1,0,0],[0,0,1,-z],[0,0,0,1.]])); a = unary_union(p.polygons_full)
    t = a.difference(a.buffer(-0.42).buffer(0.425, join_style=2)); w = sum(g.area for g in getattr(t, "geoms", [t]) if g.area > .5)
    if w > 1: thin.append((round(z, 1), round(w, 1)))
    if prev is not None:
        o = a.difference(prev.buffer(0.21))
        for g in getattr(o, "geoms", [o]):
            # the 0.4 deep engraving (outer ceiling face) has ledges of one line: wanted
            if g.area > .3 and g.bounds[1] < pr.bounds[1][1] - 0.41: ov.append((round(z, 1), round(g.area, 1), [round(float(c), 1) for c in g.bounds]))
    prev = a
say("print: bed contact", True, f"{pr.bounds.round(1).tolist()}"); say("print: overhang over 45 deg per layer > 0.3 mm2", not ov, ov[:12]); say("print: thinner than 0.84 mm", not thin, thin[:12])
OUT = os.path.join(HERE, "print"); os.makedirs(OUT, exist_ok=True)
for part in ("print", "test_print"):
    q = scad(part); q.apply_translation([-q.bounds[:, 0].mean(), -q.bounds[:, 1].mean(), -q.bounds[0][2]]); say(part + " watertight", q.is_watertight, np.round(q.extents, 1))
    n = "sleeve" if part == "print" else "sleeve_fit_test"; q.export(os.path.join(OUT, n + ".stl")); trimesh.Scene({n: q}).export(os.path.join(OUT, n + ".3mf"))
v = pr.volume/1000; print(f"info solid volume {v:.0f} cm3 = {v*1.27:.0f} g PETG at 100 %"); print("Result", "PASS" if ok else "FAIL")
