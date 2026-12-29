"""TPU set of flat2: tools/make_tpu_flat2.py <dir from export.sh>   Checks the flat switch slider on the scale and writes print/flat2_tpu_set.3mf
(three USB-C stoppers of ../port_cover and three flat switch sliders, without marks; the sizes are in the object names). The stopper itself is checked by check_tpu.py, which has to run first."""
import sys, os, subprocess, zipfile, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon
from concurrent.futures import ThreadPoolExecutor
W = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../tools"); import make_3mf as w3; bad = 0
def ok(n, c, t=""):
    global bad; bad += not c; print(("ok    " if c else "FAIL  ") + n + (f"  [{t}]" if t else ""))
def man(m): r = mf.Manifold(mf.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64))); assert r.volume() > 0; return r
load = lambda n: man(trimesh.load(f"{W}/{n}.off", process=False)); tri = lambda m: (lambda q: trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False))(m.to_mesh64())
box = lambda a, b: mf.Manifold.cube(list(np.subtract(b, a))).translate(list(a))
def thin_at(t, z):                                                    # as ../port_cover/check_port_cover.py
    g = Polygon()
    for d in t.section(plane_origin=[0, 0, z + t.bounds[0][2]], plane_normal=[0, 0, 1]).discrete: g = g.symmetric_difference(Polygon(d[:, :2]).buffer(0))
    r = g.difference(g.buffer(-.21).buffer(.215, join_style=2)); return any(q.area > .1 for q in getattr(r, "geoms", [r]))
def scad(j):
    f, src, d = j; a = [x for q in d for x in ("-D", q)]; subprocess.run(["openscad", "--backend", "manifold", "-q", *a, "-o", f"{W}/{f}.off", src], check=True); return load(f)
wd = (1.7, 1.8, 1.9); hs = (2.4, 2.5, 2.6)
jobs = [(f"sl{i}", f"{H}/../switch_slider.scad", [f"lev_w={w}"]) for i, w in enumerate(wd, 1)] + [(f"st{i}", f"{H}/../../port_cover/port_cover.scad", ['part="usb_print"', f"plug_h={h}", "marks=0"]) for i, h in enumerate(hs, 1)]
with ThreadPoolExecutor(6) as ex: R = dict(zip([j[0] for j in jobs], ex.map(scad, jobs)))
S, PL, SHUT, U = load("shell"), load("d_plate"), load("shutter"), load("tpu_stopper"); XW, LZ, GAP = -50.425, 5.05, 0.1   # wall face, lever height, gap to the wall
slot = box((-50.7, 11.5, 3.75), (-50.6, 15.9, 6.35)); icon = box((-50.6, 18.3, 2.5), (-50.4, 22.7, 8))
for i, w in enumerate(wd, 1):
    for y, n in ((12.7, "front"), (14.7, "rear")):
        c = R[f"sl{i}"].rotate([90, 0, -90]).translate([XW - GAP, y, LZ]); lv = box((-53.1, y - 1, LZ - 1), (-47, y + 1, LZ + 1)); q = c.bounding_box(); v = (c ^ lv).volume()
        open_ = (slot - c.translate([GAP, 0, 0]) - lv).volume(); lead = open_ < 0.02 or (slot - c.translate([GAP + 0.3, 0, 0]) - lv).volume() < 0.02
        ok(f"slider {w}, lever {n}", (c ^ S).volume() < 1e-3 and lead and v > .1, f"covers y {q[1]:.1f}..{q[4]:.1f}, z {q[2]:.2f}..{q[5]:.2f} (slot 11.5..15.9, 3.75..6.35), squeezed {v:.2f} mm3")
        ok("   free of stopper, weighing plate, power icon", c.min_gap(U, 5) > .2 and c.min_gap(PL, 6) > 1.5 and (c ^ icon).volume() < 1e-3, f"gaps {c.min_gap(U, 5):.2f}, {c.min_gap(PL, 6):.2f}")
        if i == 2 and n == "front": tri(c).export(f"{W}/tpu_slider.off"); print(f"      stands {XW - q[0]:.2f} mm out of the wall; the lever tip {XW + 53.1:.2f}, the old cap 3.58, the USB stopper {XW - U.bounding_box()[0]:.2f}")
objs = []
for row, (k, name, sizes) in enumerate((("st", "usb_stopper", hs), ("sl", "switch_slider", wd))):
    for i, sz in enumerate(sizes, 1):
        m = R[f"{k}{i}"]; b = m.bounding_box(); m = m.translate([(i - 1)*14 - b[0], row*24 - b[1], -b[2]]); t = tri(m); ok(f"{name} {sz}: one closed body", t.is_watertight and len([q for q in m.decompose() if q.volume() > .001]) == 1, " x ".join(f"{x:.1f}" for x in t.extents) + f" mm, {m.volume()/1000*1.21:.2f} g")
        thin = [f"z {z:.1f}" for z in np.arange(.1, t.extents[2], .2) if thin_at(t, z)]; ok("   nothing thinner than 0.42 mm", not thin, " ".join(thin))
        t.export(f"{H}/../print/stl/flat2_tpu_{name}_{sz}.stl"); objs.append(w3.mesh_xml(len(objs) + 1, f"{name}_{sz} - TPU", t))
with zipfile.ZipFile(f"{H}/../print/flat2_tpu_set.3mf", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", w3.CT); z.writestr("_rels/.rels", w3.RELS)
    z.writestr("3D/3dmodel.model", '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">' + f'<resources>{"".join(objs)}</resources><build>{"".join(f"""<item objectid="{i + 1}"/>""" for i in range(len(objs)))}</build></model>')
print("RESULT:", "FAIL" if bad else "PASS"); sys.exit(bad > 0)
