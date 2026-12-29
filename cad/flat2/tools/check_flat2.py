"""Checks of the flat2 concept: tools/check_flat2.py <dir from export.sh> [sections]
bodies, collisions in place, assembly paths, tightness (which openings lead into the dry bay), thin walls, screws"""
import sys, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon
W = sys.argv[1]; bad = []; ONLY = sys.argv[2:]          # sections: bodies places paths tight thin print (default: all; they can run side by side)
def on(n): return not ONLY or n in ONLY
def mani(m):
    r = mf.Manifold(mf.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64))); assert r.volume() > 0, 'empty body'; return r
def load(n):   # OFF keeps OpenSCAD's own vertices (an STL merges near-coincident ones and then looks open)
    return trimesh.load(f"{W}/{n}.off", process=False)
T = {n: load(n) for n in "shell shell_pla block bottom lid shutter cradle bezel inlay d_board d_batt d_oled d_touch d_cell d_plate d_feet d_screws d_bscrews d_lscrews d_cscrews".split()}
M = {n: mani(m) for n, m in T.items() if n != "d_board"}
def box(a, b): return mf.Manifold.cube([b[i] - a[i] for i in range(3)]).translate(a)
def sec(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return Polygon()
    p, _ = s.to_2D(to_2D=np.eye(4)); g = Polygon()
    for d in p.discrete:
        if len(d) >= 4: g = g.symmetric_difference(Polygon(d).buffer(0))
    return g
def ok(t, c, info=""):
    print(("ok    " if c else "FAIL  ") + t + (f"  [{info}]" if info else ""));  bad.append(t) if not c else None
def vol(a, b): return (a ^ b).volume()
def where(a, b): x = (a ^ b).bounding_box(); return "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (x[0], x[3], x[1], x[4], x[2], x[5])

S = M["shell"]
def bodies():
    print("== bodies")
    for n in ["shell", "shell_pla", "block", "bottom", "lid", "shutter", "cradle", "bezel"]:
        p = [q for q in M[n].decompose() if q.volume() > 1e-3]
        ok(n, T[n].is_watertight and len(p) == 1, f"watertight {T[n].is_watertight}, bodies {len(p)}, {M[n].volume()/1000:.1f} cm3")

# the board: convex pieces per component of the vendor model are too heavy and partly open, so every mesh piece counts as its box
raw = trimesh.load("../tools/board_c_parts.stl"); raw.merge_vertices(); bs = []   # the original file: OpenSCAD drops its open meshes (J4!)
for b in raw.split(only_watertight=False):
    q = b.vertices * [-1, 1, -1] + [46.9, -16.3, 10.7]; lo, hi = q.min(0), q.max(0)
    if lo[2] > 7.95: continue                      # leads: added below, trimmed
    hi[2] = min(hi[2], 7.99)
    if (hi - lo).max() < 0.05: continue
    bs.append((lo, hi))
parts = [box(list(lo), list(np.maximum(hi, lo + 0.01))) for lo, hi in bs if not (hi[0] - lo[0] > 30 and hi[1] - lo[1] > 30)]
o = [[89, 51], [95, 51], [95, 9], [56.1, 9], [56.1, 21], [59.25, 21], [59.25, 28], [56.1, 28], [56.1, 46.5], [59.5, 46.5], [59.5, 56.5], [89, 56.5]]
pcb = mf.CrossSection([[[46.9 - x, y - 16.3] for x, y in o][::-1]]).extrude(1.0).translate([0, 0, 7.0])
if pcb.volume() <= 0: pcb = mf.CrossSection([[[46.9 - x, y - 16.3] for x, y in o]]).extrude(1.0).translate([0, 0, 7.0])
# lever: 2 x 2 at both ends of its travel; leads: J4 and SW1 1.0, J1 legs 0.6 above the board (KiCad pads)
def lever(y): return box([-53.1, y - 1.0, 4.0], [-48.2, y + 1.0, 6.0])
lead = [(-14.7, 35.5, 1), (-14.7, 37.5, 1), (-45.9, 11.7, 1), (-45.9, 13.7, 1), (-45.9, 15.7, 1), (-45.9, 17.85, 1), (-45.9, 9.55, 1), (-42.63, -1.12, .6), (-46.84, -1.12, .6), (-42.63, 7.52, .6), (-46.84, 7.52, .6)]
leads = [box([x - .9, y - .9, 7.9], [x + .9, y + .9, 8 + h]) for x, y, h in lead]
sw = box([-48.2, 9.35, 3.0], [-43.1, 18.05, 7.0]);  usb = box([-49.43, 3.2 - 4.47, 5.27 - 1.6], [-42.1, 3.2 + 4.47, 7.0]);  antb = box([-37.1, -13.4, 6.2], [-19.1, -6.7, 7.0])
small = [p for p in parts if p.bounding_box()[0] > -43.0]
board = mf.Manifold.batch_boolean([pcb, sw, usb, antb] + leads + small, mf.OpType.Add)
board = board.translate([0, 0, 0.05]); antb = antb.translate([0, 0, 0.05]); _l = lever; lever = lambda y: _l(y).translate([0, 0, 0.05])
boardL = board + lever(12.7)
assert board.bounding_box()[2] < 2.3, "J4 missing"
if on("places"): print("board model: %d boxes, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (len(small), *[board.bounding_box()[i] for i in (0, 3, 1, 4, 2, 5)]))

def places():
    print("== collisions in place")
    global fixed
    fixed = {"shell": S, "bottom": M["bottom"], "lid": M["lid"], "bezel": M["bezel"], "board": boardL, "battery": M["d_batt"], "display": M["d_oled"], "keys": M["d_touch"],
         "cell": M["d_cell"], "alu plate": M["d_plate"], "feet": M["d_feet"], "shutter": M["shutter"], "cradle": M["cradle"], "lid screws": M["d_lscrews"], "board screws": M["d_bscrews"], "cell screws": M["d_cscrews"], "plate screws": M["d_screws"]}
    allow = {("shell", "plate screws"), ("shell", "lid screws"), ("shell", "board screws"), ("cell", "cell screws"), ("board", "board screws")}   # threads; the 2.2 board holes are not in the box model
    ok("shell between z 0 and the plate top", M["shell"].bounding_box()[2] > 0 and M["shell"].bounding_box()[5] < 14.06, f"z {M['shell'].bounding_box()[2]:.2f}..{M['shell'].bounding_box()[5]:.2f}")
    names = list(fixed); n = 0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in allow or (b, a) in allow: continue
            v = vol(fixed[a], fixed[b]); n += 1
            if v > 0.02: ok(f"{a} / {b}", False, f"{v:.2f} mm3, {where(fixed[a], fixed[b])}")
    print(f"      {n} pairs tested")
    for a, b, m in [("board", "shell", 3), ("board", "bottom", 3), ("board", "lid", 3), ("board", "display", 3), ("battery", "shell", 3), ("battery", "bottom", 3), ("alu plate", "shell", 3), ("board", "battery", 15), ("cell", "shell", 3)]:
        print(f"      gap {a} - {b}: {fixed[a].min_gap(fixed[b], m):.2f}")
    j1b = usb.translate([0, 0, 0.05]); print(f"      USB socket: cradle {j1b.min_gap(M['cradle'], 5):.2f}, wall hole {j1b.min_gap(S, 5):.2f}")
    print(f"      gap antenna - display {antb.min_gap(M['d_oled'], 20):.2f}, - plate screws {antb.min_gap(M['d_screws'], 40):.2f}, - lid screws {antb.min_gap(M['d_lscrews'], 60):.2f}, - alu plate {antb.min_gap(M['d_plate'], 40):.2f}, - key T {antb.min_gap(M['d_touch'], 40):.2f}, - battery {antb.min_gap(M['d_batt'], 60):.2f}")

def paths():
    print("== assembly paths")
    def path(name, mov, obst, poses):
        w = 0; at = None
        for p in poses:
            v = max(vol(mov(p), q) for q in obst)
            if v > w: w, at = v, p
        ok(name, w < 0.02, f"{len(poses)} poses, worst {w:.3f} mm3" + (f" at {np.round(at, 2)}" if w >= 0.02 else ""))
    tr = lambda m: (lambda p: m.translate(list(p)))
    up = lambda x, y, z0, z1: [(x, y, -z) for z in np.arange(z0, z1, 0.3)][::-1]
    go = lambda p, q: [tuple(np.array(p) + (np.array(q) - np.array(p))*t) for t in np.linspace(0, 1, 9)]
    path("display: up 0.9 back past the ledge, forward, up", tr(M["d_oled"]), [S], up(0, .9, 4.5, 14) + go((0, .9, -4.5), (0, 0, -4.5)) + up(0, 0, 0, 4.5))
    path("lid: up 1.3 right and 1.3 back, forward, up, left into the hook", tr(M["lid"]), [S, M["d_oled"]], up(1.3, 1.3, 3.5, 12) + go((1.3, 1.3, -3.5), (1.3, 0, -3.5)) + up(1.3, 0, 0.1, 3.5) + go((1.3, 0, -.1), (0, 0, -.1)) + [(0, 0, 0)])
    kk = sorted(M["d_touch"].decompose(), key=lambda q: q.bounding_box()[0])
    for nme, k, s in [("key T", kk[0], 1), ("key P", kk[-1], -1)]:
        path(nme + ": up 4.2 beside and 1.5 back, forward, then slanting into place", tr(k), [S, M["d_oled"], M["lid"]], up(s*4.2, 1.5, 4.2, 14) + go((s*4.2, 1.5, -4.2), (s*4.2, 0, -4.2)) + go((s*4.2, 0, -4.2), (0, 0, 0)))
    bsh = boardL + M["shutter"]
    obs = [S, M["d_oled"], M["lid"], M["d_touch"]]
    path("board with shutter: up 6.0 right of its place, 6.0 left (0.15 low), up", tr(bsh), obs, [(6.0, 0, -z - .15) for z in np.arange(0, 12, 0.3)][::-1] + [(d, 0, -.15) for d in np.arange(6.0, -.01, -.2)] + [(0, 0, -.08), (0, 0, 0)])
    b2 = board + lever(14.7) + M["shutter"].translate([0, 2.0, 0])
    ok("switch in its rear position", vol(b2, S) < 0.02, f"{vol(b2, S):.3f} mm3")
    path("battery from below", tr(M["d_batt"]), [S, bsh], [(0, 0, -z) for z in np.arange(0, 12, 0.5)])
    B = M["bottom"] + M["cradle"]
    def tilt(a): return B.translate([0, 17.6, -1.65]).rotate([-a, 0, 0]).translate([0, -17.6, 1.65])
    path("bottom plate with the USB cradle swings in on its front tabs", tilt, [S, bsh, M["d_batt"], M["lid"]], [a for a in np.arange(0, 5.1, 0.5)])

def tight():
    print("== tightness: which openings lead into the dry bay")
    glue = box([-19.4, -17.9, 10.5], [21.0, -4.0, 12.35])   # display cast in hot glue (assumed closed all round the glass)
    plugs = {"display window (glued glass)": glue, "USB-C hole": box([-50.0, -2.0, 3.0], [-48.0, 8.4, 7.4]), "switch slot": box([-49.4, 8.9, 2.9], [-48.0, 18.6, 7.2]), "load-cell cable hole": box([21, 40.3, 5], [25, 42.0, 9])}
    cl = S + M["bottom"].translate([0, 0, 0.01])
    def leaks(skip=None):
        solid = mf.Manifold.batch_boolean([cl] + [p for k, p in plugs.items() if k != skip], mf.OpType.Add)
        air = box([-70, -40, -20], [70, 120, 40]) - solid
        big = [q for q in air.decompose() if q.volume() > 5000]
        return len(big) == 1        # outside and bay are one volume
    ok("everything closed: bay separate from the outside and from the wet trough", not leaks())
    for k in plugs: print(f"      open only here -> bay reached: {k}: {leaks(k)}")

def thin():
    print("== thin walls (per 0.2 layer, printed upside down)")
    for nme, lim in [("shell", 0.42), ("shell", 0.8), ("bottom", 0.8), ("lid", 0.8), ("cradle", 1.2)]:
        m = T[nme]; z0, z1 = m.bounds[:, 2]; found = {}
        for z in np.arange(z0 + 0.103, z1, 0.2):
            g = sec(m, z); t = g.difference(g.buffer(-lim/2 + 0.005).buffer(lim/2 + 0.02))
            for q in getattr(t, "geoms", [t]):
                if q.area > 0.25: c = q.centroid; found.setdefault((round(c.x/3), round(c.y/3)), []).append((z, q.area, c.x, c.y))
        lst = [(len(v), v) for v in found.values()]
        print(f"  {nme} < {lim}: {len(lst)} spots"); 
        for k, v in sorted(lst, key=lambda q: -q[0])[:10]: print("      x %.1f y %.1f  z %.1f..%.1f  max %.1f mm2/layer" % (v[0][2], v[0][3], v[0][0], v[-1][0], max(a[1] for a in v)))
    # skins: vertical runs of the shell
    m = T["shell"]; gx, gy = np.meshgrid(np.arange(-49.9, 50, 0.73), np.arange(-19.1, 99.9, 0.71)); P = np.c_[gx.ravel(), gy.ravel(), np.full(gx.size, -5.0)]
    loc, ir, _ = m.ray.intersects_location(P, np.tile([0, 0, 1.0], (len(P), 1)), multiple_hits=True)
    run = []
    for r in np.unique(ir):
        z = np.sort(loc[ir == r, 2])
        for a, b in zip(z[::2], z[1::2]):
            if 0.02 < b - a < 1.15 and a > 1.7: run.append((round(b - a, 2), *P[r, :2], a))
    run.sort(); print("  skins (vertical) < 1.15:"); 
    for lo, hi in [(0, .5), (.5, .7), (.7, .95), (.95, 1.15)]:
        q = [r for r in run if lo <= r[0] < hi]
        if q: a = np.array(q); print(f"      {lo}-{hi}: {len(q)} rays, x {a[:,1].min():.0f}..{a[:,1].max():.0f} y {a[:,2].min():.0f}..{a[:,2].max():.0f} z from {a[:,3].min():.1f}; e.g. {[tuple(np.round(r, 1)) for r in q[:3]]}")

def screws():
    print("== screws and feet")
    scr = [(-45.1, -12), (45.1, -12), (-45.1, 37.9), (-45.1, 60), (-45.1, 82), (45.1, 20), (45.1, 40), (45.1, 60), (45.1, 82), (-.6, 1), (-.6, 35.8), (-17, 61), (17, 61), (0, 78), (-20, 95), (20, 95)]
    ft = [(-36.4, -12), (0, -10.8), (36.4, -12), (-43, 12), (43, 4), (-43, 49), (43, 50), (-43, 93), (0, 93), (43, 93)]
    d = min(np.hypot(a[0] - b[0], a[1] - b[1]) for a in scr for b in ft) - 4.2 - 2.1; ok("material between a foot recess and a countersink", d > 0.8, f"{d:.2f} mm")
    lowf = M["d_screws"].bounding_box()[2]; print(f"      screw heads: lowest point z {lowf:.2f}, load-cell screw heads z {M['d_cscrews'].bounding_box()[2]:.2f}; feet reach z {M['d_feet'].bounding_box()[2]:.2f} (rim z 0)")

def grid():
    print("== layer grid (0.2 from the top face)")
    m = T["shell"]; f = np.abs(m.face_normals[:, 2]) > 0.99999; z = 14.05 - m.triangles_center[f][:, 2]; A = m.area_faces[f]; off = {}
    for zz, a in zip(z, A):
        d = abs(zz/0.2 - round(zz/0.2))*0.2
        if d > 0.011: off[round(zz, 2)] = off.get(round(zz, 2), 0) + a
    print("      horizontal faces off the grid (print height: mm2):", {k: round(v, 1) for k, v in sorted(off.items()) if v > 3})
    s = [c for c, n in zip(m.triangles_center, m.face_normals) if n[2] > 0.9999 and 17 < c[0] < 23 and 46 < c[1] < 53 and 4 < c[2] < 5]
    zs = 14.05 - np.array(s)[:, 2]; print(f"      load-cell seat (tilted 0.34 deg): print height {zs.min():.3f}..{zs.max():.3f}"); v = T["shell"].vertices; w = v[(v[:, 0] > 15) & (v[:, 0] < 24) & (v[:, 1] > 45) & (v[:, 1] < 54) & (abs(v[:, 2] - 4.6) < .25)]; print("      seat corner heights:", sorted(set(np.round(14.05 - w[:, 2], 2))))

def printing():
    print("== printed upside down: ceilings (flatter than 45 deg) that no support from the bed can reach")
    m = T["shell"]; z0, z1 = 0.0, m.bounds[1][2]; ks = np.arange(0.1, z1, 0.2); L = [sec(m, z + 0.003) for z in ks]
    above = Polygon(); tot = 0; res = []
    for k in range(len(ks) - 2, -1, -1):                       # from the bed (use: top) upwards
        o = L[k].difference(L[k + 1].buffer(0.25)); above = above.union(L[k + 1].buffer(0.02))
        tot += o.area; inner = o.intersection(above).buffer(-0.4).buffer(0.4)
        for q in getattr(inner, "geoms", [inner]):
            if q.area > 1: b = q.bounds; res.append((min(b[2] - b[0], b[3] - b[1]), q.area, ks[k], b))
    print(f"      ceilings in all {tot:.0f} mm2 (nearly all outside, under the weighing plate)")
    for w, a, z, b in sorted(res, key=lambda r: -r[0]): print(f"      bridge {w:.1f} wide, {a:.0f} mm2, z {z:.1f}, x {b[0]:.1f}..{b[2]:.1f} y {b[1]:.1f}..{b[3]:.1f}")
    ok("no inner bridge wider than 5 mm", all(r[0] <= 5 for r in res))

for f in (bodies, places, paths, tight, thin, screws, grid, printing):
    if on(f.__name__): f()
print("\nRESULT:", "PASS" if not bad else "FAIL: " + "; ".join(bad))
