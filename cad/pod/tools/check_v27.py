"""Geometry checks for cad/pod/grindzero_v27.scad, both battery options (A: cell in the pod, B: cell under the plate).

Usage: .venv/bin/python cad/pod/tools/check_v27.py <dir A exports> <dir B exports> [<dir v26 A> <dir v26 B>]
Exports (cad/pod/tools/export_parts.sh, 3MF) of grindzero_v27_battery_pod.scad (A) and _plate.scad (B):
  common: base base_pla base_petg base_sign lid_inplace inlays_inplace led_pipe_inplace usb_cover_inplace usb_cover
          frames_inplace clamp_inplace d_pcb d_switch d_screws d_batt d_oled d_touch plate_dummy d_cell d_cellheads seal_lip
          seal_lip_inplace gate_grommet_inplace gate_grommet d_fasteners switch_cap switch_cap_29 switch_cap_31
          touch_frame oled_clamp
  A only: pouch_tray_inplace pouch_tray          B only: bp_cover bp_gasket_inplace bp_gasket bp_tunnel
The v26 dirs (base, lid_inplace) are the reference for "new overhangs".
Wall thickness (>= 1.4 mm for structural walls) is checked separately by check_walls.py; the cell variants of option A
by check_cells.py. Writes cad/pod/tools/check_v27.md.
"""
import os
import sys

import numpy as np
import trimesh
from shapely.geometry import MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
DA, DB = sys.argv[1:3]
R25 = {"A": sys.argv[3], "B": sys.argv[4]} if len(sys.argv) > 4 else None
out, fails = [], []

# frame values of grindzero_v27.scad
PX0 = 51.325
PX1 = 97.325                     # pod outer face, right
Z_PU = 12.35                     # plate underside
PCB_DZ = 0.1                       # board 0.1 above the KiCad export (posts on the 0.2 layer grid)
USB_Y, USB_Z = 19.5, 2.7 + PCB_DZ + 1.0 + 0.15 + 3.16 / 2
PLUG = (12.0, 6.5)               # USB-C plug overmold (width along y, height), assumed envelope
SW_SLOT = (27.7, 32.3)           # switch-lever opening in y (TPU block of the lip ring: 0.05 interference per side)
LEVER = dict(y=(28.0, 30.0), z=(4.7 + PCB_DZ, 6.7 + PCB_DZ), tip=100.0, travel=2.0)   # SW1 lever (KiCad model), position y 29


def say(s=""):
    print(s)
    out.append(s)


def check(name, ok, detail):
    say(f"- {'OK' if ok else '**CHECK**'} – {name}: {detail}")
    if not ok:
        fails.append(name)


def L(d, n):
    return trimesh.load(os.path.join(d, n + ".3mf"), force="mesh", process=False)


def ovm(a, b):
    """overlap via manifold3d after merging vertices (the PLA/PETG split leaves zero-area faces that upset trimesh)"""
    import manifold3d as m3
    def mf(t):
        t = t.copy(); t.merge_vertices(digits_vertex=6)
        return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    return (mf(a) ^ mf(b)).volume()


def ov(a, b):
    i = trimesh.boolean.intersection([a, b], engine="manifold")
    return 0.0 if i.is_empty else i.volume


def gap(a, b, n=60000):
    p, _ = trimesh.sample.sample_surface_even(a, n, seed=5)
    p = np.vstack([p, a.vertices])
    lo, hi = b.bounds
    p = p[np.all((p >= lo - 4) & (p <= hi + 4), axis=1)]
    if not len(p):
        return float("inf"), None
    _, d, _ = trimesh.proximity.closest_point(b, p)      # unsigned; signed_distance returned 0 for some points
    k = int(np.argmin(d))
    return float(d[k]), np.round(p[k], 2).tolist()


def section(m, z, normal=(0, 0, 1)):
    n = np.array(normal, float)
    s = m.section(plane_origin=n * z, plane_normal=n)
    if s is None:
        return Polygon()
    if n[2] == 1:
        T = np.eye(4)
    elif n[0] == 1:                                   # (y, z)
        T = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -z], [0, 0, 0, 1.0]])
    else:                                             # (x, z)
        T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, -z], [0, 0, 0, 1.0]])
    p2, _ = s.to_2D(to_2D=T)
    return unary_union([Polygon(pg.exterior, pg.interiors) for pg in p2.polygons_full]).buffer(0)


def geoms(g):
    return list(g.geoms) if isinstance(g, MultiPolygon) else ([g] if not g.is_empty else [])


def thin(poly, w=0.42):
    return poly.difference(poly.buffer(-w / 2, join_style=2).buffer(w / 2, join_style=2)).buffer(-0.02).buffer(0.02)


def section_eo(m, z):
    """z section with even-odd filling of the loops (polygons_full can mis-nest a hole beside a degenerate loop)"""
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    g = Polygon()
    if s is None:
        return g
    for l_ in s.discrete:
        if len(l_) >= 3:
            g = g.symmetric_difference(Polygon(l_[:, :2]).buffer(0))
    return g.buffer(-0.005).buffer(0.005)


def thin_spots(m, ref=None):
    res = []
    for z in np.arange(m.bounds[0][2] + 0.1, m.bounds[1][2], 0.2):
        t = thin(section_eo(m, z))
        if ref is not None:
            t = t.difference(thin(section_eo(ref, z)).buffer(0.2))
        res += [(round(z, 1), round(g.area, 3), [round(v, 1) for v in g.bounds]) for g in geoms(t) if g.area > 0.02]
    return res


def overhangs(m, flip=False, ref=None):
    """faces steeper than 45° from vertical, in print orientation, that are not on the bed; with ref only new ones"""
    n, c = m.face_normals.copy(), m.triangles_center.copy()
    top = m.bounds[1][2]
    if flip:
        n[:, 2] *= -1
        c[:, 2] = top - c[:, 2]
    bad = (n[:, 2] < -np.cos(np.radians(45)) - 1e-3) & (c[:, 2] > 0.05)
    tri = m.triangles[bad]
    polys = [q for q in (Polygon(t[:, :2]) for t in tri) if q.is_valid and q.area > 1e-6]
    poly = unary_union(polys).buffer(0.05).buffer(-0.05) if polys else Polygon()
    if ref is not None:
        poly = poly.difference(overhangs(ref, flip)[0].buffer(0.3))
    return poly, float((m.area_faces[bad] * np.abs(n[bad, 2])).sum())


def screw_wall(m, x, y, z, r=0.85):
    """material around a screw (thread radius r) at height z: distance to the nearest void, the pilot filled in"""
    sec = section(m, z).union(Point(x, y).buffer(r + 0.1))
    g = [g for g in geoms(sec) if g.contains(Point(x, y))]
    return g[0].boundary.distance(Point(x, y)) - r if g else 0.0


def ray_z(m, x, y, z0, up=True):
    loc = m.ray.intersects_location([[x, y, z0]], [[0, 0, 1.0 if up else -1.0]])[0]
    return np.sort(loc[:, 2]) if len(loc) else np.array([])


def fasteners(m):
    pod, feet, roll, cover = [], [], [], []
    for b in m.split(only_watertight=False):
        lo, hi = b.bounds
        c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
        if lo[2] < -1.5:
            feet.append((c, hi[0] - lo[0], b))
        elif hi[0] - lo[0] < 3.3:          # roll-stop set screws (d 3.0, no head)
            roll.append((c, lo[2], hi[2], b))
        elif hi[2] > 7:                    # countersunk pod screws (tips z 8.1 / 10.1)
            pod.append((c, b))
        else:                              # option B countersunk cover screws (tips z 6.1)
            cover.append((c, b))
    return pod, feet, roll, cover


def run(tag, D):
    say(f"\n# Option {tag} ({'cell in the pod' if tag == 'A' else 'cell under the plate'})\n")
    printed = ["base", "base_pla", "base_petg", "base_sign", "lid_inplace", "inlays_inplace", "led_pipe_inplace", "usb_cover_inplace",
               "usb_cover", "frames_inplace", "clamp_inplace", "seal_lip", "seal_lip_inplace", "gate_grommet_inplace", "gate_grommet",
               "switch_cap", "switch_cap_29", "switch_cap_31", "touch_frame", "oled_clamp"]
    printed += ["pouch_tray_inplace", "pouch_tray"] if tag == "A" else ["bp_cover", "bp_gasket_inplace", "bp_gasket"]
    bought = ["d_pcb", "d_switch", "d_screws", "d_batt", "d_oled", "d_touch", "plate_dummy", "d_cell", "d_fasteners"]
    printed += ["sup_pla", "sup_petg"]   # built-in supports (taken out after printing)
    M = {n: L(D, n) for n in printed + bought + ["d_cellheads"] + (["bp_tunnel"] if tag == "B" else [])}
    base, lid = M["base"], M["lid_inplace"]

    say("## 1. Printed parts closed (watertight)\n")
    bad = [n for n in printed if not M[n].is_watertight]
    check("all printed parts watertight", not bad, f"{len(printed)} parts, not closed: {bad}")
    sheets = [n for n in printed if any(abs(b_.volume) < 1e-3 for b_ in M[n].split(only_watertight=False))]
    check("no zero-volume sheets in the printed parts (closed shells of no thickness pass the watertight test)", not sheets, f"parts with sheets: {sheets}")

    say("\n## 2. Overlaps (manifold booleans, mm³)\n")
    inplace = ["base", "lid_inplace", "led_pipe_inplace", "usb_cover_inplace", "clamp_inplace", "seal_lip_inplace",
               "gate_grommet_inplace", "switch_cap_29", "switch_cap_31"] + (["pouch_tray_inplace"] if tag == "A" else ["bp_cover", "bp_gasket_inplace"])
    expected = {("lid_inplace", "frames_inplace"): "snap nubs of the touch frames",
                ("lid_inplace", "d_oled"): "dummy glass 0.01 mm into the lip",
                ("base", "d_screws"): "board screws M2 x 3 in their pilots",
                ("lid_inplace", "gate_grommet_inplace"): "grommet 0.05 interference in the notch",
                ("lid_inplace", "usb_cover_inplace"): "USB cover 0.1 press fit on the sides and the top of the opening",
                ("lid_inplace", "d_fasteners"): "M2 x 10 threads in the 1.7 lid pilots",
                ("base", "d_fasteners"): "M3 roll-stop threads in the 2.5 pilots" + (", M2 x 6 cover-screw threads" if tag == "B" else ""),
                ("switch_cap_29", "d_switch"): "d_switch is the lever travel envelope (lever fit: section 6)",
                ("switch_cap_31", "d_switch"): "d_switch is the lever travel envelope (lever fit: section 6)",
                ("base", "seal_lip_inplace"): "TPU block of the lip ring 0.05 per side in the sill notch",
                ("lid_inplace", "seal_lip_inplace"): "lip fin drawn unbent 0.2 into the lid underside (section 4) + TPU block 0.05 per side in the lever opening",
                ("usb_cover_inplace", "seal_lip_inplace"): "lip fin drawn unbent 0.2 into the cover bottom (section 4)",
                ("seal_lip_inplace", "gate_grommet_inplace"): "lip fin drawn unbent 0.2 into the grommet bottom (section 4)",
                ("pouch_tray_inplace", "d_batt"): "tray only with the vape pouch, d_batt is the 803040 here (pouch: check_cells.py)",
                ("bp_gasket_inplace", "d_fasteners"): "M2 shanks through the d 1.5 punched gasket holes (the sponge stretches)"}
    pairs = [(a, b) for i, a in enumerate(inplace) for b in inplace[i + 1:] if not (a.startswith("switch_cap") and b.startswith("switch_cap"))]
    pairs += [("lid_inplace", "frames_inplace"), ("lid_inplace", "inlays_inplace"), ("base", "base_sign")]
    pairs += [(a, b) for a in inplace for b in bought]
    say("| A | B | overlap | |\n|---|---|---|---|")
    unexpected = []
    for a, b in pairs:
        v = ov(M[a], M[b])
        note = expected.get((a, b), "")
        if v >= 0.01:
            say(f"| {a} | {b} | {v:.3f} | {note or '**unexpected**'} |")
            if not note:
                unexpected.append((a, b, round(v, 3)))
    check("no unexpected overlaps", not unexpected, f"{len(pairs)} pairs, all others 0; unexpected {unexpected}")
    # fastener overlaps split: heads and feet (z < 0.2) must not touch any printed part
    fz = M["d_fasteners"]
    low = trimesh.boolean.intersection([fz, trimesh.creation.box(bounds=[[-80, -20, -5], [120, 120, 0.2]])], engine="manifold")
    v = sum(ov(low, M[n]) for n in ["base", "lid_inplace"] + (["bp_cover"] if tag == "B" else []))
    v += sum(ov(M["d_cellheads"], M[n]) for n in ["base", "lid_inplace"] + (["bp_cover"] if tag == "B" else []))
    check("screw heads (incl. the load-cell cap heads) and feet against the printed parts", v < 0.01, f"overlap {v:.3f} mm³")

    say("\n## 2a. PETG block in the PLA base (one print job, two nozzles)\n")
    bp_, be_, ba_ = M["base_pla"], M["base_petg"], base
    v_ = ovm(bp_, be_)
    def nonman(m):      # edges not shared by exactly two faces, as a set of rounded end-point pairs
        mm = trimesh.Trimesh(m.vertices, m.faces, process=False); mm.merge_vertices(digits_vertex=4)
        u, cnt = np.unique(np.sort(mm.edges, axis=1), axis=0, return_counts=True)
        return {tuple(sorted(map(tuple, np.round(mm.vertices[e], 3)))) for e in u[cnt != 2]}
    nb_ = nonman(M["base"])
    nm = {n: len(nonman(M[n]) - nb_) for n in ("base_pla", "base_petg")}
    check("PLA/PETG split clean: no non-manifold edges that the whole base does not have", nm["base_pla"] == 0 and nm["base_petg"] == 0,
          f"non-manifold edges not in the base: base_pla {nm['base_pla']}, base_petg {nm['base_petg']} (base itself {len(nb_)})")
    check("base_pla + base_petg = base, no overlap", abs(v_) < 0.01 and abs(bp_.volume + be_.volume - ba_.volume) < 0.5,
          f"PLA {bp_.volume:.0f} + PETG {be_.volume:.0f} = {bp_.volume + be_.volume:.0f} mm³ (base {ba_.volume:.0f}), overlap {v_:.3f}")
    # the screw preload path: ring under each cap head (d 3.3-5.5) from the recess ceiling up to the cell = PETG only
    hx = list(M["d_cellheads"].split(only_watertight=False))
    heads_ = [((b.bounds[0][0] + b.bounds[1][0]) / 2, (b.bounds[0][1] + b.bounds[1][1]) / 2, b.bounds[1][2]) for b in hx]
    assert len(heads_) == 2, "d_cellheads: expected two heads"
    worst_ = 1.0
    for x, y, zt in heads_:
        pts_ = np.array([(x + r * np.cos(a), y + r * np.sin(a), z) for r in (1.8, 2.2, 2.6) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)
                         for z in np.arange(3.25, 4.75, 0.25)])
        inb = ba_.contains(pts_)
        frac = be_.contains(pts_[inb]).mean() if inb.any() else 0.0
        worst_ = min(worst_, frac)
    check("material between the cap heads and the load cell is PETG", worst_ > 0.99, f"smallest PETG share in the clamp ring {worst_ * 100:.1f} %")
    # layer joint round the head recess: just below the recess ceiling (world z 2.80-2.84) the PETG ring that carries the
    # clamp layer must be >= 1.4 wide everywhere (FDM layers bond only over their contact width)
    def sec_eo(m, z):   # even-odd fill of the section loops (trimesh can mis-nest a hole when a degenerate loop runs beside the outline)
        g = Polygon()
        for l_ in m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).discrete:
            g = g.symmetric_difference(Polygon(l_[:, :2]).buffer(0))
        return g.buffer(-0.005).buffer(0.005)
    jw, nj, ceil_ = 99.0, 0, 0
    rec = lambda g: any(Polygon(h_).area > 15 for p_ in geoms(g) for h_ in p_.interiors)   # the head recess (not just a screw hole)
    for z0 in np.arange(2.9, 3.71, 0.2):   # consecutive print layers (mid-layer planes) round the recess ceiling (world z 3.20-3.24)
        lo, hi = sec_eo(be_, z0), sec_eo(be_, z0 + 0.2)
        joint = lo.intersection(hi)        # PETG in both layers
        for g in geoms(joint):
            for h_ in g.interiors:
                nj += 1
                jw = min(jw, min(Point(h_.interpolate(d)).distance(g.exterior) for d in np.linspace(0, h_.length, 400)))
        if rec(lo) and not rec(hi):
            ceil_ += 1
            if not rec(joint):
                jw = 0.0          # the layer pair at the recess ceiling must show a closed PETG ring round the recess (an open ring would pass unseen)
    jw = jw if ceil_ == 1 else 0.0   # exactly one layer pair holds the recess ceiling
    check("layer joint under the clamp layer: PETG round the head recess >= 1.4 wide (recess edge to the block's outside)",
          jw >= 1.4 - 1e-3 and nj >= 1, f"narrowest {jw:.2f} mm (layer pairs z 2.9-3.9, {nj} hole outlines: head recesses and screw holes)")
    # held by its shape: the PLA walls beside and behind the cell stand on the block's top edge, PLA beside it down to the
    # floor, PLA floor under it
    top = section(be_, 4.3)
    cy_ = top.centroid.y
    held = top.intersection(section(bp_, 5.0))
    hm = held.intersection(box(-100, -100, 200, cy_)).area; hp = held.intersection(box(-100, cy_, 200, 200)).area
    hx = held.intersection(box(top.bounds[2] - 1.0, -100, 200, 200)).area   # +x end (lifted when the plate load tilts the cell)
    cov_s, cyb = 1.0, None
    for zb in (1.6, 2.35, 3.5):            # band beside the block at several heights (bottom layers, flanges, clamp layer)
        oz = unary_union([Polygon(g.exterior) for g in geoms(section(be_, zb))])   # outer contour (the head recess is inside)
        cyb = oz.centroid.y if cyb is None else cyb
        outer = oz.buffer(0.7).difference(oz.buffer(0.05))
        outer = outer.difference(box(-100, cyb - 6.0, oz.bounds[0] + 1.0, cyb + 6.0))   # -x end face of the core only: open to the
                                                                     # free-end pocket by design (the -x ends of the side flanges stay in the band: they lock x)
        if tag == "B" and zb < 2.0:
            outer = outer.difference(box(-100, cyb + 6.5, 200, 200))   # B: the back flange is open to the battery cover recess below z 2.0
        cov_s = min(cov_s, outer.intersection(section(bp_, zb)).area / max(outer.area, 1e-6))
    foot = section(be_, 1.5)
    cov_b = foot.intersection(section(bp_, 1.3)).area / max(foot.area, 1e-6)
    check("PETG block held by its shape: PLA walls on its top edge on both sides and at the +x end, PLA beside it down to the floor, PLA floor under it",
          hm > 10 and hp > 10 and hx > 5 and cov_s > 0.95 and cov_b > 0.95,
          f"block top under PLA {hm:.0f} / {hp:.0f} mm² (-y / +y half), {hx:.0f} mm² at the +x end; band 0.05-0.7 beside the block at z 1.6 / 2.35 / 3.5 (except its -x end face; B: back flange below z 2.0) PLA >= {cov_s * 100:.0f} %; "
          f"block bottom ({foot.area:.0f} mm²) on PLA {cov_b * 100:.0f} % (not bonded; the head recess is open below)")

    say("\n## 2b. Built-in supports (Support_PLA + Support_interface_PETG; slicer supports off)\n")
    sp_, si_ = M["sup_pla"], M["sup_petg"]
    vo = ov(base, sp_) + ov(base, si_) + ov(sp_, si_)
    check("supports do not overlap the base or each other", vo < 0.01, f"overlap {vo:.4f} mm³")
    sw_ = [trimesh.boolean.union([m_.copy().apply_translation([0, 0, -k * 0.1]) for k in range(1, 121)], engine="manifold") for m_ in (sp_, si_)]
    vs_ = ov(base, sw_[0]) + ov(base, sw_[1])
    check("every support can be pulled out downwards (swept down 12 mm: no contact with the base)", vs_ < 0.01, f"overlap of the swept supports {vs_:.4f} mm³")
    check("first layer of the supports is PLA (the PETG interface starts at z 0.2)", sp_.bounds[0][2] < 0.01 and si_.bounds[0][2] > 0.19,
          f"PLA from z {sp_.bounds[0][2]:.2f}, PETG from z {si_.bounds[0][2]:.2f}")
    def sec2(m, z):
        g = Polygon()
        s_ = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s_ is None:
            return g
        for l_ in s_.discrete:
            if len(l_) >= 3:
                g = g.symmetric_difference(Polygon(l_[:, :2]).buffer(0))
        return g.buffer(-0.005).buffer(0.005)
    gap_, thin_ = {}, []
    for nm_, m_ in (("PLA", sp_), ("PETG", si_)):
        for wn_, wm_ in (("PLA", trimesh.util.concatenate([M["base_pla"], M["base_sign"]])), ("PETG", M["base_petg"])):
            mn_ = (9.0, None)
            for z in np.arange(0.1, m_.bounds[1][2], 0.2):      # every print layer (mid-layer planes)
                ss_, bs_ = sec2(m_, z), sec2(wm_, z)
                if bs_.is_empty:
                    continue
                for g in geoms(ss_):
                    d_ = g.distance(bs_)
                    if d_ < mn_[0]:
                        mn_ = (d_, (round(g.centroid.x, 1), round(g.centroid.y, 1), round(float(z), 1)))
            gap_[(nm_, wn_)] = mn_
        for z in np.arange(0.1, m_.bounds[1][2], 0.2):
            for g in geoms(sec2(m_, z)):
                # residue of an opening with a 0.42 disc, piece by piece: a convex 90° corner leaves ~0.01 mm²,
                # anything narrower than 0.42 (a sliver, a neck) leaves a larger piece
                for r_ in geoms(g.difference(g.buffer(-0.21, join_style=1).buffer(0.21, join_style=1))):
                    if r_.buffer(-0.02).area > 0.01:      # not the numerical hairlines along straight edges
                        thin_.append((nm_, round(float(z), 1), round(r_.centroid.x, 1), round(r_.centroid.y, 1), round(r_.area, 3)))
    need_ = {("PLA", "PLA"): 0.29, ("PLA", "PETG"): 0.19, ("PETG", "PLA"): 0.19, ("PETG", "PETG"): 0.29}
    check("side gaps to the walls: >= 0.3 to a wall of the same material (it would weld), >= 0.2 to the other one (no bond)",
          all(gap_[k][0] >= v for k, v in need_.items()),
          "; ".join(f"{a} support to {b} wall {gap_[(a, b)][0]:.3f} at {gap_[(a, b)][1]}" for a, b in need_))
    g1_ = sec2(sp_, 0.1).distance(unary_union([sec2(M["base_pla"], 0.1), sec2(M["base_sign"], 0.1)])) if not sec2(sp_, 0.1).is_empty else 9.0
    check("first layer of the supports >= 0.4 from the base (squish and a wider first line must not close the gap)", g1_ >= 0.39, f"{g1_:.3f} mm")
    check("no support feature < 0.42 mm in any layer", not thin_, f"{len(thin_)} {thin_[:3]}")
    # every top face of a support touches what it carries: a ceiling of the base, or (PLA bodies) the PETG interface on it
    tops_, loose_ = 0, []
    for nm_, m_, on_ in (("PETG", si_, [base]), ("PLA", sp_, [base, si_])):
        up_ = m_.face_normals[:, 2] > 0.99
        for c_ in m_.triangles_center[up_]:
            tops_ += 1
            hit = [z_ for o_ in on_ for z_ in ray_z(o_, c_[0], c_[1], c_[2] - 0.05) if z_ >= c_[2] - 0.06]
            g_ = (min(hit) - c_[2]) if hit else 99
            if g_ > 0.02:
                bs2 = sec2(base, c_[2] + 0.1)
                hole_ = [h_ for g2 in geoms(bs2) for h_ in g2.interiors if Polygon(h_).contains(Point(c_[0], c_[1]))]
                if hole_ and Polygon(hole_[0]).area < 10:
                    continue           # under a screw or pilot hole (d <= 3.3) that opens above the ceiling: nothing to carry
                if min(Point(c_[0], c_[1]).distance(sec2(base, c_[2] + dz_)) for dz_ in (0.1, 0.5, 1.0)) <= 0.35:
                    continue           # under the 0.3 gap between a taller support body and its wall
                loose_.append((nm_, round(float(c_[2]), 2), round(float(g_), 2)))
    check("support tops reach what they carry (interface top = ceiling of the base; PLA top = ceiling or PETG interface; open only under screw and pilot holes and under the 0.3 gap along the walls)", not loose_,
          f"{tops_} top faces; not touching: {len(loose_)} {loose_[:3]}")
    # ceilings over the bed, exact areas from sections: ceiling = base just above a layer boundary minus base just below;
    # only the ceiling regions that have a support under them (the 45° bottom chamfer steps, pilot-hole ends etc. are not)
    cov_, open_w = {}, 0.0
    sups = lambda z: unary_union([sec2(sp_, z), sec2(si_, z)])
    for zb in np.arange(0.4, max(sp_.bounds[1][2], si_.bounds[1][2]) + 0.25, 0.2):
        under = sups(zb - 0.1)
        if under.is_empty:
            continue
        ceil = sec2(base, zb + 0.1).difference(sec2(base, zb - 0.1))
        ceil = unary_union([g for g in geoms(ceil) if g.intersects(under)])
        if ceil.area < 1:
            continue
        cov_[round(float(zb), 1)] = (ceil.area, ceil.intersection(under).area, False)
        left = ceil.difference(under)
        open_w = max(open_w, left.buffer(-0.17).area)     # > 0: an open strip wider than 0.34 somewhere
    check("ceilings over the bed carried by the supports (exact section areas, >= 85 %; open only the 0.2-0.3 edge strips along the walls)",
          all(v[1] / v[0] >= 0.85 or v[2] for v in cov_.values()) and open_w < 0.05 and (2.0 in cov_ and 9.8 in cov_ if tag == "B" else 0.6 in cov_),
          "; ".join(f"z {k}: {v[1]:.0f} of {v[0]:.0f} mm² ({100 * v[1] / v[0]:.0f} %)" for k, v in sorted(cov_.items())) +
          f"; open strips wider than 0.34: {open_w:.3f} mm²")
    # every ceiling over air (layer by layer, the whole base): on a support, or a known small exception
    sg_ = M["base_sign"]
    other_, small_ = [], 0.0
    for zb in np.arange(0.2, base.bounds[1][2], 0.2):
        hi_, lo_ = sec2(base, zb + 0.1), sec2(base, zb - 0.1)
        ceil = hi_.difference(lo_)
        if ceil.area < 0.01:
            continue
        outline_ = unary_union([Polygon(g.exterior) for g in geoms(hi_)]).exterior if hi_.geom_type == "Polygon" else unary_union([Polygon(g.exterior) for g in geoms(hi_)]).boundary
        under = unary_union([sups(zb - 0.1), sec2(sg_, zb - 0.1)])
        for g in geoms(ceil):
            if g.area < 0.05 or g.intersects(under) or (zb < 0.7 and g.distance(outline_) < 0.05 and g.buffer(-0.3).is_empty):
                continue      # on a support / on the signature / a step of the 45° bottom chamfer along the outline
            if g.area <= 5.0:
                small_ += g.area   # pilot-hole ends and similar small bridges
            else:
                other_.append((round(float(zb), 1), round(g.centroid.x, 1), round(g.centroid.y, 1), round(g.area, 1)))
    check("no ceiling over air without a support (layer by layer; besides the bottom chamfer steps and the signature only bridges <= 5 mm²)",
          not other_, f"small bridges / slope steps {small_:.1f} mm² in all; larger unsupported ceilings: {other_[:4]}")

    say("\n## 3. Board C parts against the printed parts\n")
    parts = trimesh.load(os.path.join(HERE, "..", "..", "tools", "board_c_parts.stl"), force="mesh")
    parts.apply_translation([0, 0, PCB_DZ])
    pts, _ = trimesh.sample.sample_surface_even(parts, 120000, seed=1)
    pts = np.vstack([pts, parts.vertices])
    pts = pts[pts[:, 2] >= 2.7 + PCB_DZ - 1.0]          # THT leads trimmed to <= 1.0 mm under the board
    for n in ["base", "lid_inplace", "led_pipe_inplace", "gate_grommet_inplace", "switch_cap_29", "seal_lip_inplace"] + (["pouch_tray_inplace"] if tag == "A" else []):
        m = M[n]
        sel = np.all((pts >= m.bounds[0] - 1) & (pts <= m.bounds[1] + 1), axis=1)
        if n == "seal_lip_inplace":          # only the TPU block at the lever is near the board (the ring lies in the groove)
            sel &= (pts[:, 1] > SW_SLOT[0] - 3) & (pts[:, 1] < SW_SLOT[1] + 3) & (pts[:, 0] > PX1 - 6)
        p = pts[sel]
        if not len(p):
            say(f"- {n}: no board part nearby")
            continue
        inside = m.contains(p)
        if n == "switch_cap_29":      # the lever sits in the socket (0.05 interference per side): only outside the socket
            inside &= ~((p[:, 0] > PX1 - 0.01) & (p[:, 1] > LEVER["y"][0] - 0.1) & (p[:, 1] < LEVER["y"][1] + 0.1))
        d = trimesh.proximity.closest_point(m, p)[1]          # unsigned (signed_distance returned 0 for some points)
        k = int(np.argmin(np.where(inside, np.inf, d)))
        check(f"board parts against {n}", not inside.any(), f"{int(inside.sum())} samples inside; smallest gap {d[~inside].min():.2f} mm at {np.round(p[k], 2).tolist()}")
    # USB-C cover (TPU) grips the J1 shell: intended interference 0.05 top/bottom, 0.10 on the sides (normal variant)
    uc = M["usb_cover_inplace"]
    p = pts[(pts[:, 0] > uc.bounds[0][0] - 0.5) & (np.abs(pts[:, 1] - 19.5) < 5.5)]
    p = p[uc.contains(p)]
    pen = trimesh.proximity.closest_point(uc, p)[1] if len(p) else np.array([0.0])
    check("USB-C cover grip on the J1 shell (interference <= 0.12)", pen.max() <= 0.12, f"largest interference {pen.max():.3f} mm"
          + (f" at {np.round(p[int(np.argmax(pen))], 2).tolist()}" if len(p) else ""))

    # the lid is lowered straight down over the screwed board, the grommet and the cell: no lid material may lie under any
    # of them (v24-v26.0: the wall under the switch lever did - an in-place overlap check cannot see that)
    before = [pts, trimesh.sample.sample_surface_even(M["gate_grommet_inplace"], 20000, seed=3)[0]]
    lipq = trimesh.sample.sample_surface_even(M["seal_lip_inplace"], 30000, seed=3)[0]
    before.append(lipq[(lipq[:, 0] > PX1 - 2.1) & (lipq[:, 1] > SW_SLOT[0] + 0.1) & (lipq[:, 1] < SW_SLOT[1] - 0.1) & (lipq[:, 2] > 2.5)])   # TPU block (in the opening)
    if tag == "A":
        before.append(trimesh.sample.sample_surface_even(M["pouch_tray_inplace"], 20000, seed=3)[0])
    q = np.vstack(before)
    q = q[(q[:, 0] > PX0 - 1) & (q[:, 0] < PX1 + 5)]
    q = q[trimesh.proximity.closest_point(lid, q)[1] > 0.08]   # not the 0.05 grommet interference in the notch
    loc, idx, _ = lid.ray.intersects_location(q - [0, 0, 0.02], np.tile([0, 0, -1.0], (len(q), 1)))
    blk = np.unique(idx)
    check("lid can be lowered straight down over the fitted board, grommet, TPU switch block" + (" and pouch tray" if tag == "A" else ""),
          len(blk) == 0, f"{len(blk)} of {len(q)} sample points have lid material below them" + (f", e.g. {np.round(q[blk[:3]], 2).tolist()}" if len(blk) else ""))

    say("\n## 4. Pod seam: TPU lip ring\n")
    lip, lipf, gr, grp, usb = M["seal_lip_inplace"], M["seal_lip"], M["gate_grommet_inplace"], M["gate_grommet"], M["usb_cover_inplace"]
    say(f"- lip ring {lipf.volume * 1.21 / 1000:.2f} g TPU (flat print {np.round(lipf.extents, 1).tolist()} mm); grommet {gr.volume * 1.21 / 1000:.2f} g")
    blk = trimesh.creation.box(bounds=[[PX1 - 2.2, SW_SLOT[0] - 0.2, 1.0], [PX1 + 0.2, SW_SLOT[1] + 0.2, 5.0]])
    lipn = trimesh.boolean.difference([lip, blk], engine="manifold")       # ring without the TPU block at the lever
    for nm, m in [("grommet", gr), ("USB cover", usb)]:
        v_ = ov(m, base)
        check(f"{nm} against the base", v_ < 0.01, f"overlap {v_:.3f} mm³")
    outline = unary_union([Point(x_, y_).buffer(r_, 128) for x_, y_, r_ in                 # pod2d(): plate-side corners r 1.5, right PR 4.0
                           [(PX0 + 1.5, -0.7 + 1.5, 1.5), (PX0 + 1.5, 100.25 - 1.5, 1.5), (PX1 - 4.0, -0.7 + 4.0, 4.0), (PX1 - 4.0, 100.25 - 4.0, 4.0)]]).convex_hull
    # sections normal to the ring on the straight runs (corners left out), local frame (u, z): u from the pod outer face inwards
    # (planes 0.013 off the round values: a plane tangent to a hole or exactly on a face returns broken sections)
    st = [("front", 0, x_, -0.7, 1) for x_ in np.arange(PX0 + 3.013, PX1 - 6.0, 1.0)] + [("back", 0, x_, 100.25, -1) for x_ in np.arange(PX0 + 3.013, PX1 - 6.0, 1.0)]
    st += [("plate side", 1, y_, PX0, 1) for y_ in np.arange(2.313, 97.3, 0.5)] + [("right", 1, y_, PX1, -1) for y_ in np.arange(5.313, 94.3, 0.5)]
    # ramps and their feet every 0.1 (plate-side rise y 6.6-8.8 / 91.05-93.25, USB-C dip ramps)
    st += [("plate side", 1, y_, PX0, 1) for y_ in list(np.arange(6.013, 9.4, 0.1)) + list(np.arange(90.413, 93.9, 0.1))]
    st += [("right", 1, y_, PX1, -1) for y_ in list(np.arange(11.513, 14.6, 0.1)) + list(np.arange(24.013, 27.4, 0.1))]
    PADS = [(55.625, 3.6), (93.025, 3.6), (55.625, 96.0), (93.025, 96.0), (93.025, 58.0), (93.025, 80.5), (55.225, 24.5), (55.225, 50.0)]
    GATE = (36.9, 46.5) if tag == "B" else (41.5, 46.5)

    def xy_at(nm, v_, u_):
        return {"front": (v_, -0.7 + u_), "back": (v_, 100.25 - u_), "plate side": (PX0 + u_, v_), "right": (PX1 - u_, v_)}[nm]
    from shapely import affinity
    from shapely.geometry import LineString
    lifted = [m.copy().apply_translation([0, 0, 0.05]) for m in (lid, gr, usb)]   # as printed, before the screws pull the lid down

    def loc(m, a_, v_, h0, sg):
        nrm = (1, 0, 0) if a_ == 0 else (0, 1, 0)
        g = section(m, v_, nrm)
        if g.is_empty:
            return g
        g = g.intersection(box(min(h0 - 2 * sg, h0 + 5 * sg), -5, max(h0 - 2 * sg, h0 + 5 * sg), 30))
        return affinity.affine_transform(g, [sg, 0, 0, 1, -sg * h0, 0]).buffer(0)

    def ztop(g, u_):
        i = g.intersection(LineString([(u_, -5), (u_, 30)]))
        return i.bounds[3] if not i.is_empty else None

    def zbot_above(g, u_, z0):
        i = g.intersection(LineString([(u_, z0), (u_, 30)]))
        return i.bounds[1] if not i.is_empty else None

    leaks, noseal, rows, pinch, depth, depth0, strip, reb, broken, rampd = [], 0, 0, [], [], [], [], [], [], []
    for nm, a_, v_, h0, sg in st:
        lever = nm == "right" and SW_SLOT[0] - 0.4 < v_ < SW_SLOT[1] + 0.4      # TPU block of the ring (in the sill notch, up to z 4.4)
        ramp = (nm == "plate side" and (6.3 < v_ < 9.1 or 90.75 < v_ < 93.55)) or (nm == "right" and (11.8 < v_ < 14.3 or 24.3 < v_ < 27.1))   # 45° ramps (rise, USB-C dip), feet +-0.3
        good = False
        for dv in (0.0, 0.03, -0.03, 0.07):              # a section through mesh edges can come back incomplete: shift a little
            B = loc(base, a_, v_ + dv, h0, sg)
            P = loc(lip, a_, v_ + dv, h0, sg)
            if B.intersection(box(-1.0, -5, 4.0, 30)).area > 4.0 and (lever or P.intersection(B).area < 0.01):
                good = True
                break
        v_ += dv
        if not good or B.is_empty:
            broken.append(f"{nm} {v_:.2f}")
            continue
        if P.is_empty:
            leaks.append(f"{nm} {v_:.2f} (no lip)")
            continue
        Lt = unary_union([loc(m, a_, v_, h0, sg) for m in lifted])
        L0 = unary_union([loc(m, a_, v_, h0, sg) for m in (lid, gr, usb)])
        zst, zgb = ztop(B, 0.3), P.bounds[1]
        if zst is None:
            continue
        rows += 1
        bx = box(-1.5, zgb - 0.4, 4.0, zst + 0.59)
        def leaky(solid):
            for g in geoms(bx.difference(solid)):
                o_ = g.intersects(LineString([(-1.5, zgb - 0.4), (-1.5, zst + 0.59)])) or g.intersects(LineString([(-1.5, zst + 0.59), (0, zst + 0.59)]))
                i_ = g.intersects(LineString([(4.0, zgb - 0.4), (4.0, zst + 0.59)])) or g.intersects(LineString([(1.0, zst + 0.59), (4.0, zst + 0.59)]))
                if o_ and i_:
                    return True
            return False
        if leaky(unary_union([B, Lt, P.buffer(0.01)])):     # TPU on a face seals: 0.01 closes mesh slivers where the foot lies on the groove bottom
            leaks.append(f"{nm} {v_:.2f}")
        if not leaky(unary_union([B, Lt])):
            noseal += 1                                        # closed even without the lip (TPU block, grommet on the rib ...)
        flat = abs((P.bounds[3] - P.bounds[1]) - 1.0) < 0.03 and not ramp and not lever   # profile at its true size (not on or at a ramp)
        if flat:
            d_ = P.intersection(Lt)
            depth.append((d_.bounds[3] - d_.bounds[1] if not d_.is_empty else 0.0, f"{nm} {v_:.2f}"))
            d0 = P.intersection(L0)
            depth0.append(d0.bounds[3] - d0.bounds[1] if not d0.is_empty else 0.0)
            zs = ztop(B, 1.95)
            strip.append(((zs - zst) if zs is not None else 0.0, f"{nm} {v_:.2f}"))
            zl = zbot_above(L0, 1.95, zs + 0.001) if zs is not None else None
            reb.append((nm, v_, zl - zs if zl is not None else 9.0, xy_at(nm, v_, 1.95)))
            # pinching: swing the fin inwards (as the lid bends it) about its root corners and centre, each swing stopped where
            # it meets the base; it must not reach a crevice (lid, grommet or USB-C cover within 0.06 of the base, drawn).
            # Only the fin above its lowest 0.25 swings (the root is bonded to the foot and cannot lift)
            fin = P.intersection(box(-2, zgb + 0.2 + 1e-3, 5, zgb + 2))
            fup = fin.intersection(box(-2, zgb + 0.45, 5, zgb + 2))
            r_ = fin.intersection(box(-2, zgb + 0.2, 5, zgb + 0.2 + 0.02)).bounds
            crev = L0.buffer(0.06).intersection(B.buffer(0.06))
            base0 = fup.intersection(B).area
            sw = []
            for hu in (r_[0], (r_[0] + r_[2]) / 2, r_[2]):
                for ang in range(0, 91, 2):
                    rf = affinity.rotate(fup, -ang, origin=(hu, zgb + 0.2))
                    if rf.intersection(B).area > base0 + 0.002:
                        break
                    sw.append(rf)
            hit = unary_union(sw).intersection(crev)
            if hit.area > 1e-4:
                pinch.append(f"{nm} {v_:.1f} ({np.round(hit.bounds, 2).tolist()})")
        elif ramp:
            d_ = P.intersection(Lt)
            rampd.append((d_.bounds[3] - d_.bounds[1] if not d_.is_empty else 0.0, f"{nm} {v_:.2f}"))
    check("seam closed by the lip all along the straight runs (lid, grommet and USB-C cover as printed 0.05 high: no PLA contact counts; "
          "seam zone up to 0.59 above the sill - the lever slot above the TPU block is closed by the switch cap, section 6)",
          not leaks and not broken and rows > 300, f"{rows} sections normal to the ring (front/back every 1 mm, sides every 0.5 mm, ramps every 0.1, corners left out; "
          f"{len(broken)} unusable {broken[:4]}): "
          f"{len(leaks)} with a path from outside into the pod {leaks[:6]}; {noseal} closed without the lip as well")
    check("fin top pressed down by lid, grommet and USB-C cover: 0.15 as printed (0.05 high), 0.2 with the lid screwed down",
          len(depth) > 200 and 0.13 <= min(d for d, _ in depth) and max(depth0) <= 0.22, f"{len(depth)} flat sections: interference {min(d for d, _ in depth):.2f}-{max(d for d, _ in depth):.2f} as printed "
          f"(below 0.13 at {[w for d, w in depth if d < 0.13][:6]}), "
          f"{min(depth0):.2f}-{max(depth0):.2f} drawn")
    nos = [w for r, w in strip if r < 0.35]
    okr = [r for r, _ in strip if r >= 0.35]
    check("raised inner sill 0.4 above the sill top" + (" (option A: none at the back between the rear domes, x 55.6-93.0)" if tag == "A" else ""),
          all(abs(r - 0.4) < 0.02 for r in okr) and all(w.startswith("back") and 55.6 < float(w.split()[1]) < 93.0 for w in nos) and (tag == "A" or not nos),
          f"{len(okr)} flat sections at {min(okr):.2f}-{max(okr):.2f}, {len(nos)} without it {nos[:3]}{' ... ' + nos[-1] if len(nos) > 3 else ''}")
    rr = [r for r in reb if r[2] < 9.0]
    def padok(n_, xy):
        return any(np.hypot(xy[0] - px_, xy[1] - py_) < 2.9 for px_, py_ in PADS) or (n_ == "plate side" and GATE[0] - 0.3 < xy[1] < GATE[1] + 0.3)
    small = sorted({(n_, round(float(v__), 1)) for n_, v__, g_, xy in rr if g_ < 0.15})
    wrong = [f"{n_} {v__:.1f}" for n_, v__, g_, xy in rr if g_ < 0.199 and not (g_ < 0.01 and padok(n_, xy))]
    check("lid stepped back over the raised inner sill: >= 0.2 above it (0 only on the dome and boss pads and under the TPU grommet, checked by position)",
          not wrong, f"{len(rr)} sections, gap {min(g_ for _, _, g_, _ in rr):.2f}-{max(g_ for _, _, g_, _ in rr if g_ < 9):.2f}; "
          f"0 at {len(small)} (all at pads/grommet: {not wrong}) {small[:4]}; elsewhere < 0.2: {wrong[:4]}")
    check("lip still pressed on the ramps and their feet (lid, grommet, cover 0.05 high as printed; vertical overlap >= 0.08)",
          len(rampd) > 40 and min(d for d, _ in rampd) >= 0.08, f"{len(rampd)} ramp sections: {min(d for d, _ in rampd):.2f}-{max(d for d, _ in rampd):.2f} "
          f"(lowest at {sorted(rampd)[:3]}); normal to a 45° ramp the overlap is about 0.7 x this")
    check("fin cannot get pinched: swung inwards about its root (stopped where it meets the base) it reaches no lid/base crevice",
          not pinch, f"{len(depth)} flat sections, swing 0-90° about 3 root points; pinch possible at {len(pinch)} {pinch[:3]}")
    # groove bottom = bottom of the lip foot (for the material check below)
    pts_, fi = trimesh.sample.sample_surface_even(lip, 60000, seed=1)
    bot = pts_[lip.face_normals[fi][:, 2] < -0.99]
    bot = bot[~((bot[:, 0] > PX1 - 2.2) & (bot[:, 1] > SW_SLOT[0] - 0.3) & (bot[:, 1] < SW_SLOT[1] + 0.3))]   # TPU block
    bot = bot[trimesh.proximity.closest_point(base, bot)[1] < 0.03]          # foot bottom only (on the groove bottom)
    du = np.array([outline.exterior.distance(Point(x_, y_)) for x_, y_ in bot[:, :2]]) - 0.55
    bot = bot[(du > 0.1) & (du < 0.7)]                                      # outer half of the foot (as v26: groove centre line)
    # material under the groove (centre line): from the foot bottom down to the next void
    loc, idx, _ = base.ray.intersects_location(bot - [0, 0, 0.01], np.tile([0, 0, -1.0], (len(bot), 1)))
    th = np.full(len(bot), np.inf)
    for z, i in zip(loc[:, 2], idx):
        th[i] = min(th[i], bot[i, 2] - 0.01 - z)
    check("material under the groove >= 0.4 mm", th.min() >= 0.4,
          f"min {th.min():.2f} at {np.round(bot[int(np.argmin(th)), :2], 1).tolist()}, 5 % quantile {np.quantile(th, 0.05):.2f}, median {np.median(th):.2f}")
    # TPU block at the lever: fills the opening between the sill notch and 0.4 under the lever, 0.05 interference per side
    sb = section(lip, PX1 - 0.25, (1, 0, 0))
    gb = max(geoms(sb), key=lambda g: g.area) if geoms(sb) else Polygon()
    check("TPU block at the lever: y 27.65-32.35, top 0.4 under the lever (z 4.4 inside / 4.1 outside)",
          abs(gb.bounds[0] - (SW_SLOT[0] - 0.05)) < 0.02 and abs(gb.bounds[2] - (SW_SLOT[1] + 0.05)) < 0.02 and gb.bounds[3] <= LEVER["z"][0] - 0.35,
          f"block y {gb.bounds[0]:.2f}-{gb.bounds[2]:.2f}, z {gb.bounds[1]:.2f}-{gb.bounds[3]:.2f} at x {PX1 - 0.25:.2f}")
    t = thin_spots(lipf)
    # the fin is drawn in 0.2 layers (as sliced), so its steps are flat ledges: check the layers instead, each must lie within
    # 0.2 of the one below (45°)
    secs = [section(lipf, 0.1 + 0.2 * k) for k in range(int(lipf.bounds[1][2] / 0.2))]
    free = unary_union([secs[k].difference(secs[k - 1].buffer(0.2)) for k in range(1, len(secs))])
    check("lip ring printable flat (one height on the bed): no features < 0.42, every layer within 0.2 (45°) of the one below", not t and free.area < 0.01 and lipf.bounds[0][2] > -1e-6,
          f"{len(t)} thin {t[:2]}, {len(secs)} layers, unsupported {free.area:.3f} mm², bed face z {lipf.bounds[0][2]:.2f}")
    bed = section(lipf, 0.1)
    check("lip ring: one closed ring on the bed", len(geoms(bed)) == 1 and len(geoms(bed)[0].interiors) == 1,
          f"{len(geoms(bed))} piece(s) on the bed, {sum(len(g.interiors) for g in geoms(bed))} hole(s)")
    ch = ray_z(base, 51.0, 44.0, 12.0, up=False)[-1]
    hb = ray_z(gr, 52.3, 44.0, 5.0)[0]       # from inside the grommet (bottom z 4.6) up to the hole
    check("load-cell cable hole bottom 0-0.4 above the open channel floor", 0 <= hb - ch <= 0.4, f"channel floor z {ch:.2f}, hole bottom z {hb:.2f}")
    if tag == "B":
        tun = M["bp_tunnel"]
        mouth = tun.vertices[tun.vertices[:, 0] > tun.bounds[1][0] - 0.05]
        hole = ray_z(gr, 52.3, 39.3, 5.0)
        tun_in = trimesh.boolean.intersection([tun, trimesh.creation.box(bounds=[[-100, 0, 0], [51.175, 100, 20]])], engine="manifold")  # cutter overrun past the bridge face
        check("battery tunnel ends in the grommet hole", ov(tun_in, gr) < 0.01 and mouth[:, 2].min() >= hole.min() - 0.05,
              f"tunnel mouth z {mouth[:, 2].min():.2f}-{mouth[:, 2].max():.2f}, hole bottom z {hole.min():.2f}")
    t = thin_spots(grp)
    check("grommet: no features < 0.42 mm (printed flange down)", not t, f"{len(t)} {t[:3]}")
    oh, _ = overhangs(grp)
    check("grommet: no overhang > 45° (printed flange down)", oh.area < 0.5, f"{oh.area:.2f} mm²")

    say("\n## 5. Screws, feet, roll stops\n")
    pod, feet, roll, cover = fasteners(fz)
    check("fastener dummy complete", len(pod) == 8 and len(roll) == 2 and len(feet) == (14 if tag == "A" else 13) and len(cover) == (0 if tag == "A" else 7),
          f"{len(pod)} pod screws, {len(feet)} feet, {len(roll)} roll-stop set screws, {len(cover)} cover screws")
    for (x, y), b in pod:
        tip = b.bounds[1][2]
        zl = ray_z(lid, x, y, 4.0)
        pilot_end = zl[0] if len(zl) else np.inf
        walls = [screw_wall(lid, x, y, z, r=1.0) for z in np.arange(5.0, tip, 0.25)]      # from the cut thread (d 2.0)
        ring = Point(x, y).buffer(1.75).difference(Point(x, y).buffer(1.2))
        hz = b.bounds[0][2]                                              # countersunk head top (z 0.1)
        ring = Point(x, y).buffer(1.9).difference(Point(x, y).buffer(1.5))   # countersink wall 0.55 above the head top: r 1.35
        under = ring.difference(section(base, hz + 0.55)).area
        clear = section(base, hz + 0.55).intersection(Point(x, y).buffer(1.3)).area
        margin = 0.25 if tip < 9 else 0.5           # the M2 x 8 next to the T touch pocket: pilot end fixed at 8.4
        check(f"pod screw M2 x {tip - hz:.0f} countersunk at ({x:.2f}, {y:.2f})", min(walls) >= 1.4 and pilot_end - 1.05 <= tip <= pilot_end - margin and under < 0.05 and clear < 0.01,
              f"thread wall in the lid (from d 2.0) >= {min(walls):.2f} mm (z 5-{tip:.0f}), tip z {tip:.1f}, pilot end z {pilot_end:.2f}, "
              f"countersink wall at z {hz + 0.55:.2f} carries the head cone: {ring.area - under:.2f} of {ring.area:.2f} mm², hole clear inside r 1.3")
    base_low = section(base, 0.25)
    if tag == "B":
        base_low = base_low.union(section(M["bp_cover"], 0.25))
    heads = [Point(c).buffer(1.75) for c, _ in pod] + [Point(c).buffer(1.75) for c, _ in cover]
    worst = (np.inf, None)
    rec_ = section(base, 0.65)     # the feet's flat faces bear on the recess ceilings (z 0.6)
    for (x, y), dia, _ in feet:
        f = Point(x, y).buffer(dia / 2 - 0.01)
        miss = f.difference(rec_).area
        hd = min(h.distance(f) for h in heads)
        if hd < worst[0]:
            worst = (hd, (x, y))
        check(f"foot at ({x:.1f}, {y:.1f}) stands on full material", miss < 0.05, f"{miss:.2f} mm² of the d {dia:.1f} foot face not on material at z 0.65 (recess ceiling z 0.6)")
    check("feet clear of the screw heads (countersinks, foot recesses beside them)", worst[0] >= 0.5, f"smallest gap {worst[0]:.2f} mm (foot at ({float(worst[1][0]):.1f}, {float(worst[1][1]):.1f}))")
    flo = min(b.bounds[0][2] for _, _, b in feet)
    olo = min([b.bounds[0][2] for _, b in pod] + [b.bounds[0][2] for _, b in cover] + [M["d_cellheads"].bounds[0][2]])
    check("every screw head inside the underside (pod, cover, load cell: >= 0.1 above z 0; the feet stand 1.9 proud, ~1.4 pressed)", olo >= 0.09 and olo - flo >= 1.9,
          f"feet down to z {flo:.2f}, lowest head z {olo:.2f}: {olo - flo:.2f} mm above the table")
    for (x, y), z0, z1, b in roll:
        gp, _ = gap(b, M["plate_dummy"])
        boss_top = ray_z(base, x + 1.4, y, 2.0)[0]
        walls = [screw_wall(base, x, y, z, r=1.5) for z in list(np.arange(2.0, boss_top - 0.2, 0.5)) + [boss_top - 0.1]]   # incl. the top layer under the rim rounding
        check(f"roll stop M3 x 10 at ({x:.1f}, {y:.1f})", z0 >= 0 and abs(gp - 0.5) < 0.05 and min(walls) >= 1.4 and boss_top - z0 >= 6,
              f"set screw z {z0:.2f}-{z1:.2f} (not below the underside), air to the plate {gp:.2f} (set 0.5), "
              f"thread {boss_top - z0:.1f} mm in the boss (top z {boss_top:.2f}), wall round the thread >= {min(walls):.2f}")
    band = trimesh.util.concatenate([trimesh.creation.box(bounds=b_) for b_ in ([[-60, -5, 0], [47, 6, 30]], [[-60, 94, 0], [47, 106, 30]], [[-60, -5, 0], [-44, 106, 30]])])
    rim = trimesh.boolean.intersection([base, trimesh.boolean.union(band.split(), engine="manifold")], engine="manifold")
    if tag == "B":                                    # the battery hump (top 11.2) is not rim: reported in section 8
        rim = trimesh.boolean.difference([rim, trimesh.creation.box(bounds=[[-11.5, 55, 0], [47, 106, 30]])], engine="manifold")
    gpl, atp = gap(M["plate_dummy"], rim)
    check("no drip skirt: plate 2.0 above the rim (front, back, left)", gpl >= 1.9, f"smallest gap plate -> base under the plate {gpl:.2f} mm at {atp}")
    if tag == "B":
        for (x, y), b in cover:
            tip = b.bounds[1][2]                       # countersunk M2 x 6: head top z 0.1, tip z 6.1
            z = ray_z(base, x, y, 2.1)
            ptop, skin = (z[0], z[1] - z[0]) if len(z) > 1 else (np.inf, 0.0)
            walls = [screw_wall(base, x, y, zz, r=1.0) for zz in np.arange(2.5, tip + 0.6 + 0.01, 0.25)]      # from the cut thread (d 2.0)
            check(f"cover screw M2 x {tip - b.bounds[0][2]:.0f} countersunk at ({x:.1f}, {y:.1f})",
                  ptop >= tip + 0.6 + 0.5 and skin >= 1.4 and min(walls) >= 1.4 - 0.005,
                  f"pilot top {ptop:.2f} (tip {tip:.1f}, {tip + 0.6:.1f} with the foam crushed), material above {skin:.2f}, thread wall >= {min(walls):.2f}")

    say("\n## 6. Switch lever cap (TPU)\n")
    slot = None
    for g in geoms(section(lid, PX1 - 0.3, (1, 0, 0)).union(section(M["seal_lip_inplace"], PX1 - 0.3, (1, 0, 0)))):   # opening = lid + TPU block under the lever
        for h in g.interiors:
            hp = Polygon(h)
            if hp.contains(Point(30.0, 6.0)):
                slot = hp
    check("lever opening found (lid + TPU block)", slot is not None, f"slot y {slot.bounds[0]:.2f}-{slot.bounds[2]:.2f}, z {slot.bounds[1]:.2f}-{slot.bounds[3]:.2f}" if slot else "")
    plug = trimesh.creation.box(bounds=[[96.6, USB_Y - PLUG[0] / 2, USB_Z - PLUG[1] / 2], [PX1 + 30, USB_Y + PLUG[0] / 2, USB_Z + PLUG[1] / 2]])
    for n, ly in [("switch_cap_29", 29.0), ("switch_cap_31", 31.0)]:
        cap = M[n]
        fl = max(geoms(section(cap, PX1 + 0.4, (1, 0, 0))), key=lambda g: g.area)
        fl = Polygon(fl.exterior)                     # flange outline (socket filled)
        cover_m = min(fl.exterior.distance(Point(p)) if fl.contains(Point(p)) else -1 for p in slot.exterior.coords) if slot else -1
        v, g_ = ov(cap, lid), gap(cap, plug)[0]
        check(f"{n}: flange covers the slot by >= 0.1 (with the plug clearance it adds up to 0.2: 1.7 web between slot and USB-C opening), no overlap with the lid, clear of a {PLUG[0]} x {PLUG[1]} USB-C plug",
              cover_m >= 0.1 - 1e-3 and v < 0.01 and ov(cap, plug) < 0.01, f"flange beyond the slot edge >= {cover_m:.2f} mm, overlap lid {v:.3f}, gap to the plug {g_:.2f} mm")
    sock_depth = 3.6      # straight part, then a 45° roof
    prot = LEVER["tip"] - PX1
    check("lever in the socket", prot <= sock_depth - 0.5, f"lever 2.0 x 2.0 (KiCad model) in a 1.9 socket (0.05 interference per side), "
          f"sticks out {prot:.2f} mm, socket depth {sock_depth}")
    t = thin_spots(M["switch_cap"])
    oh, _ = overhangs(M["switch_cap"])
    check("cap printable (flange down): no features < 0.42, no overhang > 45°", not t and oh.area < 0.2, f"{len(t)} thin, overhang {oh.area:.2f} mm²")

    say("\n## 7. Print checks (base bottom down, lid upside down)\n")
    # sliced model: base layers from z 0, lid layers from its top down (0.2 mm, each layer = the section at its mid-height);
    # the lid settles onto its screw pads (z 2.4 nominal: the sliced pads end 0.05 lower than drawn -> lid 0.05 down)
    base_, lid_ = M["base"], M["lid_inplace"]
    ztop = lid_.bounds[1][2]
    worst = (0.0, None)
    for k in range(int(1.6 / 0.2), int(5.0 / 0.2)):
        b0 = 0.2 * k
        sb = section(base_, b0 + 0.1)
        for j in range(int((ztop - 5.2) / 0.2), int((ztop - 2.0) / 0.2) + 1):
            l1 = ztop - 0.2 * j; l0 = l1 - 0.2
            if min(b0 + 0.2, l1 - 0.05) - max(b0, l0 - 0.05) < 0.01:
                continue
            sl_ = section(lid_, l1 - 0.1)
            a_ = sb.intersection(sl_).area
            if a_ > worst[0]:
                c_ = sb.intersection(sl_).centroid
                worst = (a_, [round(c_.x, 2), round(c_.y, 2), round(b0, 2)])
    check("sliced base and lid (0.2 layers, lid settled 0.05) do not overlap at the seam", worst[0] < 0.05,
          f"largest overlap in one layer band {worst[0]:.3f} mm² at {worst[1]}")
    # USB-C cover (TPU, printed on its face: not stepped in z) against the sliced base in the dip
    uc = M["usb_cover_inplace"]
    wu = max(section(base_, 0.2 * k + 0.1).intersection(section(uc, z_)).area
             for k in range(3, 13) for z_ in np.arange(0.2 * k + 0.01, 0.2 * k + 0.2, 0.06))
    check("USB-C cover against the sliced base (dip ramps)", wu < 0.02, f"largest overlap in one layer {wu:.3f} mm²")
    # slicers cut each 0.2 layer at its mid-height: a horizontal face exactly there prints 0.1 up or down, at random
    for n, flip in [("base", False), ("lid_inplace", True)]:
        m = M[n]
        hz = m.triangles_center[np.abs(m.face_normals[:, 2]) > 0.999][:, 2]
        ar = m.area_faces[np.abs(m.face_normals[:, 2]) > 0.999]
        hp = (m.bounds[1][2] - hz) if flip else hz
        off = np.abs(((hp - 0.1) / 0.2) - np.round((hp - 0.1) / 0.2)) * 0.2
        xy = m.triangles_center[np.abs(m.face_normals[:, 2]) > 0.999][:, :2]
        ring = np.minimum.reduce([xy[:, 0] - PX0, PX1 - xy[:, 0], xy[:, 1] + 0.7, 100.25 - xy[:, 1]])
        seam = (ring > -0.1) & (ring < 2.05) & (hz > 0.7) & (hz < 4.7)       # seam band under the 2.0 lid wall: sill, groove bottoms, wall bottoms
        amb = off < 0.02
        zs = sorted({round(float(z), 2) for z, a_ in zip(hz[amb], ar[amb]) if a_ > 0.01})
        say(f"- {n}: horizontal faces within 0.02 of a slicing plane (they print 0.1 higher or lower; fine where nothing mates): "
            + ", ".join(f"z {z}" for z in zs))
        bad = amb & seam & (ar > 0.01)
        check(f"{n}: seam faces (sill, groove bottoms, wall bottoms) not on a slicing plane (0.2 layers, cut at mid-layer)",
              ar[bad].sum() < 0.5, f"{ar[bad].sum():.2f} mm² at z {sorted({round(float(z), 2) for z in hz[bad]})}")
    for n in ("base_pla", "base_petg"):
        t = thin_spots(M[n], M["base"])
        check(f"{n}: no features < 0.42 mm that the whole base does not have (each material on its own)", not t, f"{len(t)} {t[:4]}")
    for n, flip in [("base", False), ("lid_inplace", True)]:
        m = M[n]
        ref = L(R25[tag], n) if R25 else None
        mp = m.copy()
        if flip:
            mp.apply_transform(np.diag([1, 1, -1, 1.0]))
            if mp.volume < 0:          # trimesh may already re-order the faces of a mirrored mesh
                mp.invert()
            mp.apply_translation([0, 0, m.bounds[1][2]])
            if ref is not None:
                ref = ref.copy()
                ref.apply_transform(np.diag([1, 1, -1, 1.0]))
                if ref.volume < 0:
                    ref.invert()
                ref.apply_translation([0, 0, m.bounds[1][2]])
        t = thin_spots(mp, ref)
        check(f"{n}: no new features < 0.42 mm (vs v26)" if ref is not None else f"{n}: features < 0.42 mm", not t, f"{len(t)} {t[:4]}")
        oh, area = overhangs(mp, False, ref)
        big = [(round(g.area, 2), [round(v, 1) for v in g.bounds]) for g in geoms(oh) if g.area > 0.3]
        # an overhang over the open underside of the base is a bed support (allowed); report the rest
        say(f"- {n}: overhang faces > 45° {area:.0f} mm² in total; new compared with v26: {oh.area:.2f} mm² {big[:6]}")
    for n in ["usb_cover", "touch_frame", "oled_clamp", "switch_cap"] + (["pouch_tray"] if tag == "A" else ["bp_cover"]):
        m = M[n]
        t = thin_spots(m)
        oh, _ = overhangs(m)
        say(f"- {n}: {len(t)} spots < 0.42 mm {t[:2]}; overhang > 45° {oh.area:.2f} mm² (print orientation of the export)")

    if tag == "B":
        say("\n## 8. Option B: cell, cover, gasket, tunnel\n")
        pairs = [("d_batt", "base"), ("d_batt", "bp_cover"), ("bp_cover", "base"), ("bp_gasket_inplace", "base"),
                 ("bp_gasket_inplace", "bp_cover"), ("plate_dummy", "base"), ("d_cell", "base"), ("bp_tunnel", "lid_inplace"),
                 ("d_batt", "lid_inplace"), ("d_cellheads", "bp_cover"), ("bp_tunnel", "bp_cover")]
        say("| A | B | overlap mm³ | smallest gap mm | at |\n|---|---|---|---|---|")
        res = {}
        for a, b in pairs:
            v = ov(M[a], M[b])
            g, at = gap(M[a], M[b])
            res[(a, b)] = (v, g)
            say(f"| {a} | {b} | {v:.3f} | {g:.2f} | {at} |")
        check("cell, cover, gasket, tunnel: no overlaps", all(v < 0.01 for v, g in res.values()), "see table")
        check("plate (incl. hill) >= 1.0 above the hump", res[("plate_dummy", "base")][1] >= 1.0, f"{res[('plate_dummy', 'base')][1]:.2f} mm")
        check("load-cell M3 heads >= 0.3 from the cover", res[("d_cellheads", "bp_cover")][1] >= 0.3, f"{res[('d_cellheads', 'bp_cover')][1]:.2f} mm")
        cell = M["d_batt"]
        zc = cell.bounds[1][2]
        r = ray_z(base, 18.0, 78.0, zc - 0.5)
        check("air above the cell 0.3-0.6 mm (803450 dummy incl. its thickness tolerance), skin above >= 1.4", 0.3 <= r[0] - zc <= 0.6 and r[1] - r[0] >= 1.4 - 0.005,
              f"cell top z {zc:.2f}, pocket ceiling z {r[0]:.2f}, skin {r[1] - r[0]:.2f} mm")
        g1 = geoms(section(M["bp_gasket_inplace"], M["bp_gasket_inplace"].bounds[:, 2].mean()))
        check("cover gasket: one closed band with 7 screw holes + the pocket opening", len(g1) == 1 and len(g1[0].interiors) == 8,
              f"{len(g1)} piece(s), {sum(len(g.interiors) for g in g1)} holes")
        gw = g1[0].buffer(-0.45).buffer(0.45)
        check("cover gasket: every strip >= 0.9 mm (cut by hand)", gw.symmetric_difference(g1[0]).area < 0.5, f"{gw.symmetric_difference(g1[0]).area:.2f} mm² lost by a 0.45 opening")
        sec = section(base, 2.25)
        rec = section(M["bp_cover"], 0.75).buffer(0.1)
        hole = [g for g in geoms(rec.difference(sec).buffer(-0.05)) if g.area > 0.05 and not any(Point(c).distance(g) < 1.0 for c, _ in cover)]
        pocket = box(-5.7, 59.3, 49.9, 93.9).buffer(0.05)
        hole = [g for g in hole if not pocket.contains(g)]
        check("no opening through the base under the cover (z 2.25)", not hole, f"{len(hole)} {[np.round(g.bounds, 1).tolist() for g in hole[:3]]}")
        # wires in the tunnel: section 2.6 wide, 0.7 + 50° roof
        sec_t = Polygon([(-1.3, 0), (1.3, 0), (1.3, 0.7), (0, 0.7 + 0.6 * 2.6), (-1.3, 0.7)])
        for wires in [[(-0.5, 0.5, 0.5), (0.5, 0.5, 0.5)], [(-0.5, 0.5, 0.5), (0.5, 0.5, 0.5), (-0.25, 1.27, 0.25), (0.25, 1.27, 0.25)]]:
            wall = min(sec_t.exterior.distance(Point(x_, y_)) - r_ for x_, y_, r_ in wires)
            pair = min(np.hypot(a[0] - b[0], a[1] - b[1]) - a[2] - b[2] for i, a in enumerate(wires) for b in wires[i + 1:])
            ok = wall >= -1e-6 and pair >= -1e-6 and all(sec_t.contains(Point(x_, y_)) for x_, y_, _ in wires)
            say(f"- tunnel section 2.6 x 0.7 + 50° roof: {len(wires)} wires ({', '.join(f'd {2 * r_:.1f}' for _, _, r_ in wires)}) fit: {ok} "
                f"(smallest air to the wall {wall:.2f}, between wires {pair:.2f} mm)")
        check("tunnel takes 2 x d 1.0 (cell) + 2 x d 0.5 (NTC pair)", ok, "wire centres placed on the floor / above")


run("A", DA)
run("B", DB)
say(f"\nResult: {'PASS' if not fails else str(len(fails)) + ' items to check: ' + '; '.join(fails)}")
with open(os.path.join(HERE, "check_v27.md"), "w") as f:
    f.write("# v27 geometry checks (options A and B)\n" + "\n".join(out) + "\n")
