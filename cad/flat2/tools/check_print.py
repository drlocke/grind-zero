"""Checks of the finished print files: tools/check_print.py [full|test|full_multicolor|test_multicolor]   (reads print/flat2_<which>.3mf)"""
import sys, os, zipfile, re, numpy as np, trimesh, manifold3d as mf, xml.etree.ElementTree as ET
H = os.path.dirname(os.path.abspath(__file__)); NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"; bad = 0
def ok(n, c, t=""):
    global bad; bad += not c; print(("ok    " if c else "FAIL  ") + n + (f"  [{t}]" if t else ""))
for k in sys.argv[1:] or ["full", "test", "full_multicolor", "test_multicolor"]:
    print("==", k); root = ET.fromstring(zipfile.ZipFile(f"{H}/../print/flat2_{k}.3mf").read("3D/3dmodel.model")); P = {}; ids = {}
    for o in root.iter(NS + "object"):
        ids[o.get("id")] = o; m = o.find(NS + "mesh")
        if m is None: continue
        v = np.array([[float(q.get(a)) for a in "xyz"] for q in m.iter(NS + "vertex")]); f = np.array([[int(q.get(a)) for a in ("v1", "v2", "v3")] for q in m.iter(NS + "triangle")])
        t = trimesh.Trimesh(v, f, process=False); P[o.get("name")] = q = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
        ok(o.get("name"), t.is_watertight and t.volume > 0 and q.volume() > 0, f"{t.volume/1000:.2f} cm3")
    n = lambda s: next((m for q, m in P.items() if q.startswith(s)), None)
    top = [ids[i.get("objectid")] for i in root.find(NS + "build")]
    low = [min(P[ids[c.get("objectid")].get("name")].bounding_box()[2] for c in o.iter(NS + "component")) if o.find(NS + "mesh") is None else P[o.get("name")].bounding_box()[2] for o in top]
    ok(f"{len(top)} objects, each stands on the bed", all(abs(z) < 0.02 for z in low), ", ".join(o.get("name") for o in top))
    sh = n("shell_pla") + (n("block") or mf.Manifold()); sh = sh + n("bezel -") + n("bezel_inlay") if "multicolor" in k else sh; pl, pe = n("sup_pla"), n("sup_petg"); sup = pl + pe
    names = list(P); worst = max(((P[a] ^ P[b]).volume(), a, b) for i, a in enumerate(names) for b in names[i+1:]); ok("no two parts overlap", worst[0] < 0.05, f"largest {worst[0]:.3f} mm3: {worst[1]} / {worst[2]}")
    body = pl ^ mf.Manifold.cube([400, 400, 2.9]).translate([-100, -100, 0]); g = body.min_gap(sh, 2); ok("PLA support beside the shell (below the interface)", g > 0.2, f"gap {g:.2f} mm")
    hit = [(d, (sup.translate([0, 0, -d]) ^ sh).volume()) for d in np.arange(0.05, 14.5, 0.25)]; w = max(hit, key=lambda q: q[1]); ok("all supports come out towards the bed side", w[1] < 0.5, f"worst {w[1]:.2f} mm3 at {w[0]:.2f}")
    area = lambda m, z: m.slice(z).area(); print(f"      on the bed: shell {area(sh, .1):.0f} mm2, PLA support {area(pl, .1):.0f} mm2; supports in one piece each: {len([q for q in pl.decompose() if q.volume() > 1])} PLA, {len([q for q in pe.decompose() if q.volume() > .1])} PETG")
print("RESULT:", "FAIL" if bad else "PASS"); sys.exit(bad > 0)
