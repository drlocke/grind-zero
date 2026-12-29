#!/usr/bin/env python3
"""Checks port_cover.scad against the exported scale and writes print/: check_port_cover.py <dir with flat/*.stl>"""
import os, subprocess, sys, tempfile
import numpy as np, trimesh, manifold3d as m3
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(sys.argv[1], "flat"); T = tempfile.mkdtemp(); OUT = os.path.join(HERE, "print"); os.makedirs(OUT, exist_ok=True)
ok = True
def say(n, c, v):
    global ok; ok &= bool(c); print(f"{'ok  ' if c else 'FAIL'} {n}: {v}")
def scad(part, *defs):
    f = os.path.join(T, "o.stl"); a = [x for d in defs for x in ("-D", d)]
    subprocess.run(["openscad", "--backend=manifold", "-q", "-D", f'part="{part}"', *a, "-o", f, os.path.join(HERE, "port_cover.scad")], check=True)
    m = trimesh.load(f); m.merge_vertices(digits_vertex=4); return trimesh.util.concatenate([b for b in m.split(only_watertight=False) if b.volume > 0.001])
def man(m): m.merge_vertices(digits_vertex=4); return m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
def load(n):
    o = m3.Manifold()
    for b in trimesh.load(os.path.join(D, n + ".stl")).split(only_watertight=False):
        if b.is_watertight and b.volume > 0.01: o += man(b)
    return o
box = lambda a, b: m3.Manifold.cube(list(np.subtract(b, a))).translate(list(a))
shell = load("shell"); plate = load("plate")
levers = [box((47, y, 5.7), (53.1, y + 2, 7.7)) for y in (11.7, 13.7)]
# socket as in the board model: shell 8.94 x 3.16 outside, 8.34 x 2.56 inside; tongue 6.7 x 0.7 (USB-C standard), 0.35 behind the mouth
cs = lambda w, h: m3.CrossSection.circle(h/2, 48).translate((-(w - h)/2, 0)) + m3.CrossSection.circle(h/2, 48).translate(((w - h)/2, 0)) + m3.CrossSection.square((w - h, h), True)
ex = lambda c, x0, x1: m3.Manifold.extrude(c, x1 - x0).rotate((90, 0, 90)).translate((x0, 3.2, 6.42))
sock = ex(cs(8.94, 3.16) - cs(8.34, 2.56), 43, 49.43) + ex(m3.CrossSection.square((6.7, .7), True), 43, 49.08)
W = shell.translate([-.02, 0, 0]); U = man(scad("usb")); SW = [man(scad("switch", f"lev_y={y}")) for y in (12.7, 14.7)]
def fit(n, a, b, lo, vmax=.1):
    v = (a ^ b).volume(); g = a.min_gap(b, 5); say(n, v < vmax and (g >= lo or lo == 0), f"overlap {v:.3f} mm3, gap {g:.2f} mm")
fit("usb closed, wall", U, W, 0); fit("usb closed, socket and tongue", U, sock, 0); fit("usb closed, weighing plate", U, plate, 1.5)
w = max((U.translate([d, 0, 0]) ^ m).volume() for d in np.arange(0, 4, .2) for m in (W, sock)); say("usb pulled straight off", w < .1, f"overlap {w:.3f} mm3")
c = (box((49.9, -1.6, 4.35), (50, 8.0, 8.31)) - U).volume(); say("usb covers the whole hole", c < .001, f"{c:.3f}")
slot = box((50.6, 11.4, 5.3), (50.7, 16.0, 8.6))
for n, s_, l in zip(("front", "rear"), SW, levers):
    fit(f"switch {n}: wall", s_, W, .05); fit(f"switch {n}: usb stopper", s_, U, .2); fit(f"switch {n}: weighing plate", s_, plate, 1.5)
    v = (s_ ^ l).volume(); say(f"switch {n}: grips the lever (0.05 per side)", .3 < v < 1.5, f"{v:.2f} mm3 squeezed")
    B = s_.bounding_box(); say(f"switch {n}: covers the slot", B[1] <= 11.21 and B[4] >= 16.19 and B[2] < 5 and B[5] > 8.9, f"y {B[1]:.1f}..{B[4]:.1f} over 11.4..16.0, z {B[2]:.1f}..{B[5]:.1f} over 5.3..8.6")
    g = s_.min_gap(box((49.9, -2.8, 3.17), (75, 9.2, 9.67)), 9); say(f"switch {n}: 12 mm wide USB plug", g >= 0 and (s_ ^ box((49.9, -2.8, 3.17), (75, 9.19, 9.67))).volume() < .01, f"gap {g:.2f} mm")
sc = trimesh.Scene()
for row, (part, var, vals) in enumerate((("usb", "plug_h", (2.4, 2.5, 2.6)), ("switch", "lev_w", (1.8, 1.9, 2.0)))):
    for i, h in enumerate(vals):
        m = scad(part + "_print", f"{var}={h}", f"marks={i + 1}"); m.apply_translation([-m.bounds[0][0] + i*14, -m.bounds[0][1] + row*22, -m.bounds[0][2]]); n = f"{part}_{i + 1}_{h}"
        say(f"{n} one watertight body", m.is_watertight and len(m.split()) == 1, f"{np.round(m.extents, 1)} mm, {m.volume/1000*1.21:.2f} g")
        m.export(os.path.join(OUT, n + ".stl")); sc.add_geometry(m, geom_name=n, node_name=n)
        prev = None; ov = []; thin = []
        for z in np.arange(.1, m.bounds[1][2], .2):
            p, _ = m.section([0, 0, 1], [0, 0, z]).to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -z], [0, 0, 0, 1.]])); a = unary_union(p.polygons_full)
            t = a.difference(a.buffer(-.21).buffer(.215, join_style=2)); q = sum(g.area for g in getattr(t, "geoms", [t]) if g.area > .1)
            if q: thin.append((round(float(z), 1), round(q, 2)))
            if prev is not None:
                o = a.difference(prev.buffer(.21)); ov += [(round(float(z), 1), round(g.area, 1), [round(float(c), 1) for c in np.subtract(g.bounds[2:], g.bounds[:2])]) for g in getattr(o, "geoms", [o]) if g.area > .2]
            prev = a
        say(f"   bridges at most 2.1 mm", all(min(o[2]) < 2.1 for o in ov), ov); say("   nothing thinner than 0.42 mm", not thin, thin)
sc.export(os.path.join(OUT, "port_cover_set.3mf")); print("Result", "PASS" if ok else "FAIL")
