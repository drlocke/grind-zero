"""Checks sleeve_flat2.scad on the exported scale: tools/check_sleeve_flat2.py <dir from export.sh> [fit|way|print|write]   (run check_tpu.py and make_tpu_flat2.py first)
write: print/flat2_sleeve.3mf and print/flat2_sleeve_fit_test.3mf (closed end down)"""
import os, subprocess, sys, zipfile, numpy as np, trimesh, manifold3d as mf
from concurrent.futures import ThreadPoolExecutor
from shapely.geometry import Polygon
W = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../tools"); import make_3mf as w3; what = sys.argv[2:] or ["fit", "way", "print", "write"]; ok = True
def say(n, c, v=""):
    global ok; ok &= bool(c); print(f"{'ok   ' if c else 'FAIL '} {n}: {v}")
def mesh(f): return trimesh.load(f"{W}/{f}.off", process=False)
def man(m): r = mf.Manifold(mf.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64))); assert r.volume() > 0; return r
def scad(part):
    f = f"sleeve_{part}_{what[0]}"; subprocess.run(["openscad", "--backend=manifold", "-q", "-D", f'part="{part}"', "-o", f"{W}/{f}.off", f"{H}/../sleeve_flat2.scad"], check=True); return mesh(f)
box = lambda a, b: mf.Manifold.cube(list(np.subtract(b, a))).translate(list(a)); y2 = lambda m: m + m.translate([0, 2, 0])          # both switch positions
if "fit" in what or "way" in what:
    sm = scad("sleeve"); S = man(sm)
    base = man(mesh("shell")) + man(mesh("bottom")) + man(mesh("bezel"))
    P = dict(base=base, feet=man(mesh("d_feet")), plate=man(mesh("d_plate")), lever=y2(box((-53.1, 11.7, 4.05), (-50.5, 13.7, 6.05))), usb_stopper=man(mesh("tpu_stopper")), switch_slider=y2(man(mesh("tpu_slider"))))
    say("parts", len(P["feet"].decompose()) == 10, f"{len(P['feet'].decompose())} feet"); feet, plate = P["feet"], P["plate"]
if "fit" in what:
    say("sleeve watertight, one body", sm.is_watertight and len(S.decompose()) == 1, f"{sm.volume/1000:.1f} cm3, {np.round(sm.extents, 1)} mm")
    for n, lo in dict(base=0.0, feet=0.5, plate=0.3, lever=0.4, usb_stopper=0.5, switch_slider=0.5).items():
        d = S.min_gap(P[n], 5); v = (S ^ P[n]).volume(); say(f"seated {n}", v < 0.05 and d >= lo, f"overlap {v:.3f} mm3, gap {d:.2f} mm")
    hit = lambda q: (S ^ base.translate(q)).volume() > 0.5
    up = next(z for z in np.arange(0, 3, .02) if hit([0, 0, z])); say("lift until the roof meets the fins", up < 0.6, f"{up:.2f} mm")
    dn = next(z for z in np.arange(0, 3, .02) if hit([0, 0, -z])); say("rests on the rails, feet still free", dn < .3 and S.min_gap(feet.translate([0, 0, -dn]), 5) > .4, f"{dn:.2f} mm down, feet {S.min_gap(feet.translate([0, 0, -dn]), 5):.2f} mm")
    for dx in (-.38, 0, .38):
        g = S.min_gap(plate.translate([dx, 0, up]), 5); say(f"turned over, x {dx:+.2f}: plate still free", g > 0.15, f"{g:.2f} mm"); say("   base still under the fins", (S ^ base.translate([dx, 0, up + .25])).volume() > 1, "engaged")
    side = [next(x for x in np.arange(0, 3, .02) if hit([s*x, 0, .02])) for s in (-1, 1)]; say("side play left/right", max(side) < .5 and min(side) > .3, np.round(side, 2))
    back = next(y for y in np.arange(0, 3, .02) if hit([0, y, .02])); g = S.min_gap(plate.translate([0, back, 0]), 5); say("pushed to the back: base touches, plate free", back < .2 and g > .4, f"{back:.2f} mm, plate {g:.2f} mm")
    fr = next(y for y in np.arange(0, 6, .02) if hit([0, -y, .02])); say("play to the catch", .2 < fr < 1, f"{fr:.2f} mm")
    say("wrong way round is blocked (front first)", (S ^ base.rotate([0, 0, 180]).translate([0, 80.65 - 40, 0])).volume() > 5, "stops at the fins")
    t, L, h, w, E = 2.4, 38.0, 1.2, 25.0, 1800; print(f"info  catch (beam estimate, not simulated): strain {150*t*h/L**2:.2f} %, force {E*w*t**3*h/(4*L**3):.1f} N at the tip (PETG across the layers, E {E} MPa assumed)")
if "way" in what:
    R = S - box((-12.6, -26, -9), (12.6, -14, 4)); bumps = S ^ box((-12.6, -26, -0.7), (12.6, -14, 4))              # way in: only the catch may touch (it bends)
    def run(n):
        w = (0, 0)
        for y in np.arange(0, 126, 1.0):
            for dx in (-.35, .35):
                v = (R ^ P[n].translate([dx, -y, 0.02])).volume(); w = max(w, (v, y))
        return n, w
    with ThreadPoolExecutor(6) as ex: res = list(ex.map(run, P))
    for n, (v, y) in res: say(f"way in, {n}", v < 0.05, f"overlap {v:.3f} mm3" + (f" at {y:.0f} mm" if v > .001 else ""))
    v = max((bumps ^ feet.translate([dx, -y, 0])).volume() for y in np.arange(0, 126, .5) for dx in (-.4, .4)); say("feet pass between the two catch bumps", v < 1e-3, f"overlap {v:.3f} mm3")
if "print" in what:
    pr = scad("print"); prev = None; ov = []; thin = []
    for z in np.arange(0.1, pr.bounds[1][2], 0.2):
        a = Polygon()
        for d in pr.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete: a = a.symmetric_difference(Polygon(d[:, :2]).buffer(0))
        t = a.difference(a.buffer(-0.42).buffer(0.425, join_style=2)); w = sum(g.area for g in getattr(t, "geoms", [t]) if g.area > .5)
        if w > 1: thin.append((round(float(z), 1), round(w, 1)))
        if prev is not None:
            o = a.difference(prev.buffer(0.21))    # the 0.4 deep engraving on the outer ceiling face has ledges of one line: wanted
            ov += [(round(float(z), 1), round(g.area, 1), [round(float(c), 1) for c in g.bounds]) for g in getattr(o, "geoms", [o]) if g.area > .3 and g.bounds[1] < pr.bounds[1][1] - 0.41]
        prev = a
    say("print: overhang over 45 deg per layer > 0.3 mm2", not ov, ov[:12]); say("print: thinner than 0.84 mm", not thin, thin[:12])
if "write" in what:
    for part, n in (("print", "flat2_sleeve"), ("test_print", "flat2_sleeve_fit_test")):
        q = scad(part); q.apply_translation([-q.bounds[0][0], -q.bounds[0][1], -q.bounds[0][2]]); say(n + " watertight, one body", q.is_watertight and len([b for b in man(q).decompose() if b.volume() > .01]) == 1, f"{np.round(q.extents, 1)} mm, {q.volume/1000*1.27:.0f} g PETG if solid")
        q.export(f"{H}/../print/stl/{n}.stl")
        with zipfile.ZipFile(f"{H}/../print/{n}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", w3.CT); z.writestr("_rels/.rels", w3.RELS)
            z.writestr("3D/3dmodel.model", '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">' + f'<resources>{w3.mesh_xml(1, n + " - PETG", q)}</resources><build><item objectid="1"/></build></model>')
print("Result", "PASS" if ok else "FAIL"); sys.exit(not ok)
