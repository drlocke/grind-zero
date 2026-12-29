"""Do the TPU parts of ../port_cover (USB stopper, switch cap) fit flat2, turned by half a turn about y?  tools/check_tpu.py <dir from export.sh>"""
import sys, os, subprocess, numpy as np, trimesh, manifold3d as mf
from concurrent.futures import ThreadPoolExecutor
W = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); bad = 0
def ok(n, c, t=""):
    global bad; bad += not c; print(("ok    " if c else "FAIL  ") + n + (f"  [{t}]" if t else ""))
def man(f): m = trimesh.load(f, process=False); r = mf.Manifold(mf.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64))); assert r.volume() > 0, f; return r
def scad(job):
    n, part, d = job; f = f"{W}/tpu_{n}.off"
    subprocess.run(["openscad", "--backend", "manifold", "-q", "-D", f'part="{part}"', "-D", d, "-o", f, f"{H}/../../port_cover/port_cover.scad"], check=True); return man(f)
turn = lambda m, z_old, z_new: m.rotate([0, 180, 0]).translate([0, 0, z_old + z_new])                      # x -> -x, z mirrored about the centre
box = lambda a, b: mf.Manifold.cube(list(np.subtract(b, a))).translate(list(a))
jobs = [(f"usb{h}", "usb", f"plug_h={h}") for h in (2.4, 2.5, 2.6)] + [(f"sw{w}_{y}", "switch", f"lev_w={w};lev_y={y}") for w in (1.8, 1.9, 2.0) for y in (12.7, 14.7)]
with ThreadPoolExecutor(6) as ex: R = dict(zip([j[0] for j in jobs], ex.map(scad, jobs)))
JZ, LZ = 5.325, 5.05                                                 # centres of socket and lever in flat2 (board model)
S, PL = man(f"{W}/shell.off"), man(f"{W}/d_plate.off"); BT = man(f"{W}/bottom.off"); FT = man(f"{W}/d_feet.off")
cs = lambda w, h: mf.CrossSection.circle(h/2, 48).translate((-(w - h)/2, 0)) + mf.CrossSection.circle(h/2, 48).translate(((w - h)/2, 0)) + mf.CrossSection.square((w - h, h), True)
ex_ = lambda c, x0, x1: mf.Manifold.extrude(c, x1 - x0).rotate((90, 0, 90)).translate((x0, 3.2, JZ))
sock = ex_(cs(8.94, 3.16) - cs(8.34, 2.56), -49.43, -43) + ex_(mf.CrossSection.square((6.7, .7), True), -49.08, -43)
usb = {h: turn(R[f"usb{h}"], 6.42, JZ) for h in (2.4, 2.5, 2.6)}; WL = S.translate([0.02, 0, 0])            # 0.02: faces that only touch
for h, u in usb.items():
    v1, v2 = (u ^ WL).volume(), (u ^ sock).volume(); ok(f"stopper {h}: wall and socket free", v1 < .05 and v2 < (.1 if h < 2.56 else 2), f"wall {v1:.3f}, socket {v2:.3f} mm3")
    w = max((u.translate([-d, 0, 0]) ^ S).volume() for d in np.arange(0.02, 4, .2)); ok("   pulls straight off", w < .05, f"{w:.3f} mm3")
u = usb[2.5]; b = u.bounding_box(); hole = box((-50.0, -1.52, 3.44), (-49.9, 7.92, 7.10)); ok("stopper covers the whole hole", (hole - u).volume() < 1e-3, f"stopper y {b[1]:.2f}..{b[4]:.2f}, z {b[2]:.2f}..{b[5]:.2f}, {-50.425 - b[0]:.2f} proud")
pocket = box((-50.42, -3.3, 1.87), (-49.83, 9.7, 8.77)) - S; ok("   fills the plug pocket", (u ^ pocket).volume()/pocket.volume() > .8, f"{100*(u ^ pocket).volume()/pocket.volume():.0f} %")
for n, m in (("weighing plate", PL), ("bottom plate", BT), ("feet", FT)): ok(f"stopper - {n}", u.min_gap(m, 6) > 1, f"gap {u.min_gap(m, 6):.2f} mm")
slot = box((-50.7, 11.5, 3.75), (-50.6, 15.9, 6.35))
for w in (1.8, 1.9, 2.0):
    for y in (12.7, 14.7):
        c = turn(R[f"sw{w}_{y}"], 6.7, LZ); lv = box((-53.1, y - 1, LZ - 1), (-47, y + 1, LZ + 1)); q = c.bounding_box(); v = (c ^ lv).volume()
        ok(f"cap {w} on the lever at y {y}", (c ^ S).volume() < 1e-3 and (v > .3 or w == 2.0) and v < 3 and q[1] <= 11.5 and q[4] >= 15.9 and q[2] < 3.75 and q[5] > 6.35,
           f"wall gap {c.min_gap(S, 3):.2f}, squeezed {v:.2f} mm3, covers y {q[1]:.1f}..{q[4]:.1f} (slot 11.5..15.9), gap to stopper {c.min_gap(u, 5):.2f}, to weighing plate {c.min_gap(PL, 6):.2f}")
        ok("   does not touch the stopper", (c ^ u).volume() < 1e-3 and c.min_gap(u, 5) > .2)
for n, m in (("stopper", u), ("cap", turn(R["sw1.9_12.7"], 6.7, LZ))):                                   # for images_flat2.py
    q = m.to_mesh64(); trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False).export(f"{W}/tpu_{n}.off")
print("RESULT:", "FAIL" if bad else "PASS"); sys.exit(bad > 0)
