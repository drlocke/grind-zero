"""Print files of flat2: tools/make_print_flat2.py <dir from export.sh> [names]   (run from cad/flat2; writes print/; default: all)
  flat2_full.3mf  everything, in print position; flat2_test.3mf  front left corner (display tray, USB-C, switch, key T)
  flat2_full_multicolor.3mf, flat2_test_multicolor.3mf  the same with the bezel printed into the shell: one object, one colour per
  part. Their STL files are only the parts that differ (bezel, inlay, supports), in the position of flat2_full_shell_pla.stl.
The shell stands on its top face. Its supports come from ../tools/make_supports.py (PLA bodies, two layers of PETG right
under every PLA ceiling). PLA does not stick to that PETG, and only the front strip touches the bed: small PLA anchors
through the PETG hold the edge of the roof down (snap them off; hidden under the weighing plate)."""
import sys, os, subprocess, zipfile, numpy as np, trimesh, manifold3d as mf
from concurrent.futures import ThreadPoolExecutor
W = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../tools"); import make_3mf as w3; O = os.path.join(H, "..", "print"); os.makedirs(O + "/stl", exist_ok=True)
ZT = 14.05; ROOF = 3.8                                   # print height of the roof
def man(m): r = mf.Manifold(mf.Mesh64(np.asarray(m.vertices, np.float64), np.asarray(m.faces, np.uint64))); assert r.volume() > 0; return r
def tri(m): q = m.to_mesh64(); return trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
P = {n: man(trimesh.load(f"{W}/{n}.off", process=False)) for n in "shell shell_pla block bottom lid shutter cradle bezel bezel_mc inlay".split()}
flip = lambda m, z: m.rotate([180, 0, 0]).translate([0, 0, z])
cut = mf.Manifold.cube([90, 60, 60]).translate([-61, -38.5, -20])          # test piece: x < 29, y < 21.5
MC = "_multicolor"
def job(k):
    c = (lambda m: m ^ cut) if k.startswith("test") else (lambda m: m)
    j = {"shell_pla": flip(c(P["shell"]), ZT)} if k.startswith("test") else {"shell_pla": flip(P["shell_pla"], ZT), "block": flip(P["block"], ZT)}
    if k.endswith(MC): j["bezel"] = flip(c(P["bezel_mc"]), ZT); j["bezel_inlay"] = flip(c(P["inlay"]), ZT)
    return j
jobs = {k: job(k) for k in sys.argv[2:] or ["full", "test", "full" + MC, "test" + MC]}
anchors = {"full": [(-48, 97.8), (-24, 98.2), (0, 98.2), (24, 98.2), (48, 97.8), (-48.4, 74), (48.4, 74), (-48.4, 50), (48.4, 50), (-48.4, 26), (48.4, 26)], "test": [(-48.4, 19), (-28, 19.5), (-8, 19.5)]}
def supports(k):
    d = f"{W}/sup_{k}/flat"; os.makedirs(d, exist_ok=True); j = jobs[k]
    pla = j["shell_pla"] + j["bezel"] + j["bezel_inlay"] if "bezel" in j else j["shell_pla"]
    whole = pla + j["block"] if "block" in j else pla
    for n, m in (("shell", whole), ("shell_pla", pla), ("block", j.get("block", mf.Manifold.cube([1, 1, 1])))): tri(m).export(f"{d}/{n}.stl")
    r = subprocess.run([sys.executable, "-W", "ignore", f"{H}/../../tools/make_supports.py", f"{W}/sup_{k}", "flat"], capture_output=True, text=True); assert r.returncode == 0, r.stderr
    pl, pe = (man(trimesh.load(f"{d}/{n}.ply", process=False)) for n in ("sup_pla", "sup_petg"))
    a = mf.Manifold.batch_boolean([mf.Manifold.cylinder(0.6, 0.8, 0.8, 24).translate([x, -y, ROOF - 0.6]) for x, y in anchors[k.replace(MC, "")]], mf.OpType.Add)
    top = a ^ mf.Manifold.cube([300, 300, ROOF - 0.0]).translate([-150, -150, 0])
    n = len([q for q in (top ^ pe).decompose() if q.volume() > 0.3]); assert n == len(a.decompose()), (k, "anchors that meet the interface", n)
    j["sup_petg"] = pe - top.scale([1, 1, 1]); j["sup_pla"] = pl + top
    return f"--- {k}: {n} anchors\n" + r.stdout
with ThreadPoolExecutor(4) as ex: rep = list(ex.map(supports, jobs))
print("\n".join(rep))
flat = lambda m: m.translate([0, 0, -m.bounding_box()[2]])
shut = flat(P["shutter"].rotate([0, 90, 0]))
def small(cutit):
    b = P["bottom"] ^ cut if cutit else P["bottom"]
    return {"bottom_plate": flat(flip(b, 0)), "display_lid": flat(P["lid"]), "usb_cradle": flat(P["cradle"].rotate([90, 0, 0])), "switch_shutter": shut, "switch_shutter_spare": shut}
mat = {"block": "PETG", "sup_petg": "PETG", "bezel": "colour 2", "bezel_inlay": "colour 3"}
for k, j in jobs.items():
    parts = dict(j); parts.update(small(k.startswith("test"))); onep = k.endswith(MC)
    if k == "full": parts["bezel"] = flip(P["bezel"], ZT); parts["bezel_inlay"] = flip(P["inlay"], ZT)
    # layout: shell group left, plate right of it, small parts in a row behind
    s0 = parts["shell_pla"].bounding_box(); g = ("shell_pla", "block", "sup_pla", "sup_petg") + (("bezel", "bezel_inlay") if onep else ()); off = [-s0[0], -s0[1], 0]
    x1 = s0[3] - s0[0] + 8; yr = s0[4] - s0[1] + 8; xr = 0; objs, items, comp = [], [], {"shell": [], "bezel": []}; bed = None
    for n, m in parts.items():
        if n in g: m = m.translate(off)
        elif n == "bottom_plate": b = m.bounding_box(); m = m.translate([x1 - b[0], -b[1], 0])
        elif n == "bezel_inlay": m = m.translate(tb)
        else:
            b = m.bounding_box(); t = [xr - b[0], yr - b[1], -b[2] if n != "bezel" else 0]; xr += b[3] - b[0] + 6; m = m.translate(t)
            if n == "bezel": tb = t
        t = tri(m); assert t.is_watertight, (k, n); b = m.bounding_box(); assert b[2] > -0.02, (k, n, b[2])
        if not onep or (n in g and n not in ("shell_pla", "block") and k == "full" + MC): t.export(f"{O}/stl/flat2_{k}_{n}.stl")
        objs.append(w3.mesh_xml(len(objs) + 1, f"{n} - {mat.get(n, 'PLA')}", t))
        if n in g: comp["shell"].append(len(objs))
        elif n.startswith("bezel"): comp["bezel"].append(len(objs))
        else: items.append(len(objs))
        bed = b if bed is None else [min(bed[i], b[i]) if i < 3 else max(bed[i], b[i]) for i in range(6)]
        print(f"{k:16s} {n:22s}{mat.get(n, 'PLA'):9s}{m.volume()/1000:6.2f} cm3  z {b[2]:.2f}..{b[5]:.2f}")
    for n, ids in comp.items():                              # shell with its supports = one object, bezel with its inlay = one object
        if ids: objs.append(f'<object id="{len(objs) + 1}" name="{n}" type="model"><components>' + "".join(f'<component objectid="{i}"/>' for i in ids) + "</components></object>"); items.append(len(objs))
    with zipfile.ZipFile(f"{O}/flat2_{k}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", w3.CT); z.writestr("_rels/.rels", w3.RELS)
        z.writestr("3D/3dmodel.model", '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
                   f'<resources>{"".join(objs)}</resources><build>{"".join(f'<item objectid="{i}"/>' for i in items)}</build></model>')
    print(f"{k}: needs {bed[3]-bed[0]:.0f} x {bed[4]-bed[1]:.0f} mm of the bed")
