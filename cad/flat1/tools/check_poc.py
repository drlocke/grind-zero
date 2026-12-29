#!/usr/bin/env python3
"""Checks for the front-panel PoC (both variants): tools/check_poc.py <work dir> [out.md]

<work dir> holds the exports of tools/export.sh (<variant>/<part>.stl). Checks:
  fit        – overlaps between the printed parts and every bought part / dummy, clearances that matter
  antenna    – the WROOM-02 antenna is outside the plate's shadow; distance to the plate, display and touch key
  seal       – the bay is closed upwards: above the bay ceiling and in the panel top the shell is solid
               (the only openings are the intended ones: display window, USB-C, switch lever, cell-wire grommet)
  print      – downward faces of the shell in print orientation (bottom on the bed) that are steeper than 45° and
               not on the bed, grouped by height: these need supports or bridges
  cover      – TPU lip ring closed and on the recess wall, screw holes over pilots with walls round them,
               countersunk heads below the underside, front tabs in their slots
  feet       – recess walls, proud height against the cover screws
  assembly   – board + sled along the slide-in path (up 6.1 left / 1.5 forward / 0.2 under their place, back 1.5,
               right 6.1, up 0.2): no overlap with the shell at any step, also with 0.2 play sideways and, on the
               slides, 0.05 and 0.099 down (resting on the ledge) / 0.15 up
Writes a Markdown report (default: tools/check_poc.md next to this script).
"""
import sys, os, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union

W = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_poc.md")
lines, fails = [], []
# board C outline (KiCad frame, cad/tools/board_c.json) and the PoC shift b_dx/b_dy of flat1.scad
BOARD = [(89, 51), (95, 51), (95, 9), (56.1, 9), (56.1, 21), (59.25, 21), (59.25, 28), (56.1, 28), (56.1, 46.5), (59.5, 46.5),
         (59.5, 56.5), (89, 56.5)]

def L(v, n):
    m = trimesh.load(os.path.join(W, v, n + ".stl"), process=False)
    if isinstance(m, trimesh.Scene): m = m.dump(concatenate=True)
    m.merge_vertices(digits_vertex=4)
    if n in ("shell", "cover", "bay"):   # drop zero-area slivers OpenSCAD leaves on coincident faces
        bodies = [b for b in m.split(only_watertight=False) if abs(b.volume) > 0.01]
        if len(bodies) != 1: fails.append(f"{v}/{n}: {len(bodies)} bodies"); lines.append(f"- **CHECK** – {v}/{n} is {len(bodies)} bodies, not one")
        m = max(bodies, key=lambda b: abs(b.volume))
    return m

def ov(a, b):
    if not a.is_watertight and b.is_watertight:   # parts soup (board): volume of its watertight bodies inside b, others by points
        tot = 0.0
        for p in a.split(only_watertight=False):
            if p.is_watertight and p.volume > 1e-6:
                tot += ov(p, b)
            else:
                pts = p.vertices
                if len(pts) and b.contains(pts).any():
                    tot += 0.001 * b.contains(pts).sum()
        return tot
    try:
        i = trimesh.boolean.intersection([a, b], engine="manifold")
        return i.volume if i is not None and len(i.vertices) else 0.0
    except Exception:
        return -1.0

def pen(a, b, n=20000):
    """deepest penetration (mm) of a's surface into b and of b's surface into a (0 when they only touch)"""
    d1 = trimesh.proximity.signed_distance(b, a.sample(n)).max() if b.is_watertight else 0.0
    d2 = trimesh.proximity.signed_distance(a, b.sample(n)).max() if a.is_watertight else 0.0
    return float(max(d1, d2, 0.0))

def dist(a, b, n=6000):
    pa = a.sample(n) if len(a.faces) else a.vertices
    q = trimesh.proximity.ProximityQuery(b)
    d = np.abs(q.signed_distance(pa))
    pb = b.sample(n)
    d2 = np.abs(trimesh.proximity.ProximityQuery(a).signed_distance(pb))
    return float(min(d.min(), d2.min()))

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDE = (6.1, 1.5)                      # flat1.scad slide
SDZ = 0.2                               # slide_dz: the slides run 0.2 under the place, the H2 screw pulls the board up
BDZ = 1.0                               # b_dz: board underside z 2.7 + BDZ = 3.7
# cover screws and front tabs (flat1.scad cs_ear, cs_inner, cs_sled, tabs_x)
CS_EAR = [(0, 10), (0, 24), (0, 37), (-9.8, 62), (-9.8, 85), (5, 91.65), (25, 91.65), (40.95, 85), (40.95, 62)]
CS_INNER = [(-44.6, -5.0), (-30, -5.0), (-21, -5.0), (-3, -5.0)]
CS_SLED = [(44.6, 37.6)]
TABS = {"angled": [-41.5, -28, -14.5, -1, 12.5, 26, 34.5], "flat": [-34.5, -20.7, -6.9, 6.9, 20.7, 34.5]}
def to_mf(t):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
def mbox(x0, y0, z0, x1, y1, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def moving_set(sled):
    """board C as solids for the path check: PCB slab from the outline, the watertight parts of board_c_parts.stl (leads
    trimmed 1.0 under the board, as d_board), J1 and SW1 (open meshes in the STL) as boxes from their extents, the sled"""
    raw = trimesh.load(os.path.join(HERE, "..", "..", "tools", "board_c_parts.stl")); raw.merge_vertices()
    raw.apply_translation([-46.9, -16.3, BDZ])
    parts = [to_mf(b) for b in raw.split(only_watertight=False) if b.is_watertight and b.volume > 1e-6]
    pts = np.vstack([b.vertices for b in raw.split(only_watertight=False) if not b.is_watertight and len(b.faces) <= 50])
    z0 = 2.7 + BDZ                       # board underside; leads trimmed 1.0 under it (assembly step, README)
    m = mf.Manifold.batch_boolean(parts, mf.OpType.Add) ^ mbox(-100, -100, z0 - 1.0, 100, 100, 30)
    ring = [(x - 46.9, y - 16.3) for x, y in BOARD]
    if Polygon(ring).exterior.is_ccw is False: ring = ring[::-1]                # CrossSection fills counter-clockwise rings only
    pcb = mf.Manifold.extrude(mf.CrossSection([ring]), 1.0).translate([0, 0, z0])
    d = BDZ - 0.8                         # box heights below were measured with the board at b_dz 0.8
    boxes = [mbox(42.03, -1.27, z0 + 1.0, 48.4, 7.67, 7.81 + d),     # J1 behind the wall, from the board top (in the board: PCB, legs)
             mbox(48.4, -1.27, 4.65 + d, 49.43, 7.67, 7.81 + d),     # J1 shell in the wall hole
             mbox(43.6, 9.35, 4.245 + d, 48.2, 18.05, 8.5 + d),      # SW1 body (its housing reaches 0.25 into the board edge zone)
             mbox(48.2, 11.7, 5.5 + d, 53.1, 13.7, 7.5 + d),         # SW1 lever (reaches x 53.1)
             mbox(45.1, 8.9, z0 - 1.0, 46.7, 18.5, z0),              # SW1 leads and tabs (trimmed)
             mbox(41.7, -1.72, z0 - 0.6, 47.6, -0.52, z0),           # J1 shell legs (slots 41.8-47.5, not in the STL; trimmed to 0.6)
             mbox(41.7, 6.92, z0 - 0.6, 47.6, 8.12, z0),
             mf.Manifold.cylinder(0.6, 0.35, 0.35, 16).translate([43.16, 0.31, z0 - 0.6]),   # J1 pegs (0.6 under the board, assumed)
             mf.Manifold.cylinder(0.6, 0.35, 0.35, 16).translate([43.16, 6.09, z0 - 0.6]),
             mbox(19.1, -13.4, 3.69 + BDZ, 37.1, -7.3, 4.49 + BDZ)]   # antenna overhang (WROOM-02)
    for hx, hy in ((58.3, 31.0), (58.6, 16.0)):                          # H1, H3: M2 ISO 7380 heads on the board top
        boxes.append(mf.Manifold.cylinder(1.3, 1.75, 1.75, 32).translate([hx - 46.9, hy - 16.3, z0 + 1.0]))
    boxes += [
             mbox(14.1, 34.6, z0 - 1.0, 15.3, 38.4, z0)]             # J4 leads (trimmed)
    out = mf.Manifold.batch_boolean([m, pcb, to_mf(sled)] + boxes, mf.OpType.Add)
    assert m.volume() > 500 and pcb.volume() > 1500 and out.volume() > m.volume() + pcb.volume(), "moving set incomplete"
    h2 = mf.Manifold.cylinder(1.3, 1.75, 1.75, 32).translate([91.5 - 46.9, 48.5 - 16.3, z0 - 1.3])   # H2 head under the board (lift only)
    return out, pts, h2

def check(name, ok, detail):
    lines.append(f"- {'OK' if ok else '**CHECK**'} – {name}: {detail}")
    if not ok: fails.append(name)

def filled(g):
    return unary_union([Polygon(q.exterior) for q in getattr(g, "geoms", [g]) if not q.is_empty])

def sec(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return Polygon()
    p, _ = s.to_planar(to_2D=np.eye(4))
    g = unary_union([Polygon(x.exterior, [h for h in x.interiors]) for x in p.polygons_full]) if p.polygons_full else Polygon()
    return g

for v in os.environ.get("VARIANTS", "angled flat").split():
    lines.append(f"\n## Variant {v}\n")
    M = {n: L(v, n) for n in ("shell", "cover", "sled", "seal_pressed", "seal", "inlay", "bay", "recess", "bezel", "d_board", "d_batt", "d_oled", "d_touch", "d_cell", "d_block", "d_hill", "plate", "d_feet", "d_antenna")}
    sh = M["shell"]
    ext = sh.bounds
    fp = (ext[1][0] - ext[0][0], ext[1][1] - ext[0][1])
    lines.append(f"Shell {fp[0]:.2f} x {fp[1]:.2f} mm (footprint {fp[0]*fp[1]:.0f} mm², v27 147.75 x 100.95 = 14915 mm²: "
                 f"{(fp[0]*fp[1]/14915 - 1)*100:+.0f} %), shell {sh.volume/1000:.1f} cm³, cover {M['cover'].volume/1000:.1f} cm³; "
                 f"shell watertight {sh.is_watertight}, cover watertight {M['cover'].is_watertight}.\n")
    # --- fit
    lines.append("### Fit")
    # d_block is the PETG zone of the same base print (two materials, one part, as v27): it must lie inside the shell
    bi = trimesh.boolean.intersection([M["d_block"], sh], engine="manifold").volume
    check("PETG clamp block inside the shell", abs(M["d_block"].volume - bi) < 0.01, f"outside {M['d_block'].volume - bi:.3f} mm³")
    for d in ("d_board", "d_batt", "d_oled", "d_touch", "d_cell", "d_feet", "d_antenna", "d_hill", "plate"):
        for p in ("shell", "cover"):
            vv = ov(M[d], M[p]); pp = pen(M[d], M[p]) if d != "d_board" else None   # board: triangle soup, overlap by vertices only
            lim = 0.0005 if d == "d_board" else 0.01   # board: no vertex at all inside
            check(f"{d} against {p}: no overlap", -0.001 < vv < lim and (pp is None or pp < 0.05),
                  f"overlap {vv:.3f} mm³, penetration " + ("not measured (soup)" if pp is None else f"{pp:.2f} mm"))
    for a, b in (("d_board", "d_batt"), ("d_board", "d_oled"), ("d_board", "d_touch"), ("d_oled", "d_touch"), ("d_batt", "d_cell"), ("d_board", "d_cell")):
        vv = ov(M[a], M[b])
        check(f"{a} against {b}: no overlap", 0 <= vv < 0.001, f"overlap {vv:.3f} mm³")
    # board outline against the bay walls, in the slab below the posts (z 4.0; the posts sit on the board top)
    gb = Polygon([(x - 46.9, y - 16.3) for x, y in BOARD]); gs = sec(sh, 4.0)
    dd = gb.distance(gs) if not gb.intersects(gs) else 0.0
    check("board outline -> bay walls >= 0.2 at board height (z 4.0)", dd >= 0.2 - 0.01, f"{dd:.2f} mm")
    # sled: printed part between board and cover
    for d in ("d_batt", "d_cell", "d_feet", "d_antenna", "d_oled", "d_touch"):
        vv = ov(M[d], M["sled"]); check(f"{d} against sled: no overlap", -0.001 < vv < 0.01, f"overlap {vv:.3f} mm³")
    for p in ("shell", "cover"):
        vv = ov(M["sled"], M[p]); check(f"sled against {p}: no overlap", -0.001 < vv < 0.01, f"overlap {vv:.3f} mm³")
    vv = ov(M["d_board"], M["sled"])
    check("board (parts, leads) against sled: no overlap (the board only rests on it)", -0.001 < vv < 0.0005, f"overlap {vv:.4f} mm³")
    for a, b, lim in (("sled", "shell", 0.25), ("sled", "cover", 0.08)):
        dd = dist(M[a], M[b]); check(f"clearance {a} -> {b} >= {lim}", dd >= lim - 0.02, f"{dd:.2f} mm")
    vv = ov(M["cover"], sh); check("cover against shell: no overlap", -0.001 < vv < 0.01, f"overlap {vv:.3f} mm³")
    # --- display clamps, inlays, load-cell cable
    lines.append("\n### Display clamps, inlays, load-cell cable")
    if v == "angled":
        cl = M["clamps"] = L(v, "clamps")
        for d in ("shell", "cover", "d_touch", "d_antenna"):
            vv = ov(cl, M[d]); check(f"display clamps against {d}: no overlap", -0.001 < vv < 0.01, f"overlap {vv:.3f} mm³")
        vv = ov(M["d_board"], cl); check("display clamps against d_board: no overlap", -0.001 < vv < 0.0005, f"overlap {vv:.4f} mm³")
        dd = dist(cl, M["seal_pressed"]); check("display clamps -> TPU frame >= 0.3", dd >= 0.3, f"{dd:.2f} mm")
        vv = ov(cl, M["d_oled"]); dd = dist(cl, M["d_oled"])
        check("display clamp pads on the board back: no overlap, 0.02 nominal gap (tightening closes it)", -0.001 < vv < 0.01 and dd < 0.05, f"overlap {vv:.3f} mm³, gap {dd:.3f} mm")
        dd = dist(cl, sh); check("display clamps -> shell >= 0.24 (flange 0.3 under its boss before tightening, 0.25 to the back wall)", dd >= 0.235, f"{dd:.2f} mm")
        for x in (-40.0, -14.2):   # screw head d 3.8 at z 8.6 down: free screwdriver path to the cover
            hp = Point(x, -5.8).buffer(1.9 + 0.3)
            free = all(not sec(sh, z).intersects(hp) for z in np.arange(1.6, 8.5, 0.5))
            check(f"display clamp screw x {x}: head and screwdriver path from below free (r 2.2, z 1.6-8.5)", free, "free" if free else "blocked")
    if v == "flat":
        cl = M["clamps"] = L(v, "clamps")
        for d in ("shell", "cover", "d_touch", "d_antenna"):
            vv = ov(cl, M[d]); check(f"display clamp against {d}: no overlap", -0.001 < vv < 0.01, f"overlap {vv:.3f} mm³")
        vv = ov(M["d_board"], cl); check("display clamp against d_board: no overlap", -0.001 < vv < 0.0005, f"overlap {vv:.4f} mm³")
        dd = dist(cl, M["seal_pressed"]); check("display clamp -> TPU frame >= 0.3", dd >= 0.3, f"{dd:.2f} mm")
        dd = dist(cl, M["cover"]); check("display clamp -> cover >= 0.35", dd >= 0.35, f"{dd:.2f} mm")
        dd = dist(cl, sh); check("display clamp -> shell >= 0.29 (0.3 under the shelf before tightening)", dd >= 0.285, f"{dd:.2f} mm")
        vv = ov(cl, M["d_oled"]); dd = dist(cl, M["d_oled"])
        check("display clamp posts on the board back: no overlap, 0.02 nominal gap", -0.001 < vv < 0.01 and dd < 0.05, f"overlap {vv:.3f} mm³, gap {dd:.3f} mm")
        for x in (-8.5, -1.0):   # M2 x 6 countersunk, head flush at z 1.8, up to 0.3 higher when the gap is closed
            scr = trimesh.creation.cylinder(radius=1.0, height=1.0, sections=32); scr.apply_translation([x, -12.2, 7.6])     # tip z 8.1
            dd = dist(scr, M["d_oled"]); check(f"display clamp screw x {x}: tip (z 8.1 at most) -> parts on the display board >= 0.4", dd >= 0.4, f"{dd:.2f} mm")
            free = all(not sec(sh, z).intersects(Point(x, -12.2).buffer(2.2)) for z in np.arange(0.2, 4.7, 0.5))
            check(f"display clamp screw x {x}: screwdriver path from below free (r 2.2)", free, "free" if free else "blocked")
            g = sec(sh, 6.0); ring = Point(x, -12.2).buffer(0.8 + 1.4).difference(Point(x, -12.2).buffer(0.85))
            check(f"display clamp screw x {x}: 1.4 wall round the pilot", g.buffer(0.01).contains(ring), "")
    il = M["inlay"]
    vv = ov(il, sh); check("inlays against shell: no overlap (they fill their recesses)", -0.001 < vv < 0.05, f"overlap {vv:.3f} mm³")
    gi = sec(il, 9.0) if v == "flat" else Polygon()
    lines.append(f"- inlay volume {il.volume:.0f} mm³")
    hole_c = Point(12.0, 42.0)
    ok_h = not sh.contains([[12.0, 42.0, 7.0]])[0] and not sh.contains([[12.0, 40.4, 7.0]])[0] is False
    check("load-cell cable: channel 2.5 in front of the cell open (x -31..25, z 5-10), hole x 23 z 7 into the bay",
          not sh.contains([[x, 43.0, z] for x in (-30, -10, 0, 12.5, 18, 23.5) for z in (5.1, 9.0)] + [[23.0, 41.0, 7.0], [23.0, 40.6, 7.0]]).any(), "")
    sol = sh.contains([[x, y, z] for x in np.arange(2.0, 14.0, 0.5) for y in (41.95, 42.5, 43.2) for z in (3.6, 4.2, 4.8)])   # (y 43.5: deck top 4.6, solid below, groove only to y 42)
    check("load-cell cable channel: solid under its floor (z 3.6-4.8) above the cover groove", sol.all(), f"{int((~sol).sum())} open points")
    s7 = sec(sh, 7.0); wall = s7.intersection(box(1.0, 40.5, 24.0, 41.9)).area; exp = (24.0 - 1.0) * 1.4 - 3.4 * 1.4   # beside the bay (left of x 1 the deck is lower than z 7)
    vb = M["d_board"].vertices; nb = ((np.hypot(vb[:, 0] - 23.0, vb[:, 2] - 7.0) < 1.7 + 0.2) & (vb[:, 1] > 37.5)).sum()
    check("cable hole: no board part in line behind it (y > 37.5, r 1.9)", nb == 0, f"{int(nb)} part vertices")
    check("1.4 bay wall between channel and bay at z 7 (closed except the cable hole)", wall > exp - 3.0, f"wall {wall:.1f} mm², expected about {exp:.1f}")
    dd = dist(M["d_block"], sh) if False else None
    # --- cover: seal, screws, tabs
    lines.append("\n### Cover (TPU lip seal, screws, front tabs)")
    sp = M["seal_pressed"]
    vv = ov(sp, sh); pp = pen(sp, sh)
    check("TPU lip (in place) against shell: touching only (rounding of the offsets)", -0.001 < vv < 0.5 and pp < 0.03, f"overlap {vv:.3f} mm³, penetration {pp:.3f} mm")
    for d in ("sled", "d_board", "d_batt", "cover", "d_cell"):
        if d == "cover":
            vv = ov(sp, M[d]); check("TPU frame against cover: no overlap (glued on its top)", -0.001 < vv < 0.01, f"overlap {vv:.3f} mm³")
        else:
            dd = dist(sp, M[d]); lim = 0.3 if d in ("sled", "d_board") else 0.2
            check(f"clearance TPU frame -> {d} >= {lim}", dd >= lim - 0.02, f"{dd:.2f} mm")
    for z in (2.6, 3.1):
        ring = sec(sp, z); wall = sec(sh, z)
        closed = ring.geom_type == "Polygon" and len(ring.interiors) >= 1
        gap = max((Point(c).distance(wall) for c in list(ring.exterior.coords)[::3]), default=9) if ring.geom_type == "Polygon" else 9
        check(f"TPU lip a closed ring at z {z}, outer face on the recess wall (gap <= 0.02)", closed and gap <= 0.02,
              f"{ring.geom_type}, {len(ring.interiors) if closed else '-'} holes, worst gap {gap:.3f} mm")
    fr = sec(M["seal"], 3.1 - 1.4); fp_ = sec(sp, 3.1)   # free lip (print part, base at z 0) vs pressed
    dd = fr.exterior.hausdorff_distance(fp_.exterior) if fr.geom_type == fp_.geom_type == "Polygon" else 9
    check("free lip 0.4 beyond the recess wall (interference)", abs(dd - 0.4) < 0.06, f"{dd:.2f} mm")
    co = sec(M["cover"], 0.7); sl25 = sec(M["sled"], 2.5)
    for kind, pts, hz in (("shell", CS_EAR + CS_INNER, 3.0), ("sled", CS_SLED, 2.5)):
        for (x, y) in pts:
            body = sec(sh, hz) if kind == "shell" else sl25
            ok_p = not body.contains(Point(x, y)) and body.contains(Point(x, y).buffer(0.8 + 0.6).difference(Point(x, y).buffer(0.85)))
            c0 = sec(M["cover"], 0.05)
            ok_c = c0.contains(Point(x, y).buffer(2.1 + 0.42).difference(Point(x, y).buffer(2.1))) and not co.contains(Point(x, y))
            hd = not sec(M["cover"], 0.15).contains(Point(x + 1.85, y))
            check(f"cover screw ({x}, {y}) into the {kind}: pilot with >= 0.6 wall, cover rim >= 0.42 round the countersink",
                  ok_p and ok_c and hd, f"pilot {ok_p}, rim {ok_c}, countersink {hd}")
    cb = M["cover"].bounds
    check("countersunk heads (d 3.8, 90°) 0.2 above the cover underside, nothing below z 0", cb[0][2] > -0.001, f"cover lowest z {cb[0][2]:.3f}")
    yf_ = sh.bounds[0][1]; s07 = sec(sh, 0.7); s04 = sec(sh, 0.4); c07 = sec(M["cover"], 1.1)
    RF = 3.95 if v == "angled" else 2.35; off = RF - 2.35   # rec_f: angled recess face 1.6 further back
    for x in TABS[v]:
        tab = c07.intersection(box(x - 4, yf_, x + 4, yf_ + RF))
        hold = s04.intersection(box(x - 4, yf_ + 1.4 + off, x + 4, yf_ + 1.6 + off)).area   # shell under the tab tip
        dd = tab.distance(sec(sh, 1.1)) if not tab.is_empty else 0
        tip = tab.bounds[1] - yf_ if not tab.is_empty else 9
        check(f"front tab x {x}: tip {1.55 + off:.2f} behind the front face (0.8 into the slot), play >= 0.08, shell under the tip",
              abs(tip - 1.55 - off) < 0.05 and dd >= 0.075 and hold > 1.0, f"tip {tip:.2f}, play {dd:.2f} mm, shell under the tip {hold:.1f} mm²")
    rg = sec(M["cover"], 2.5).distance(sec(M["sled"], 2.5))   # cover ribs <-> sled side faces (worst case ~0.56 at the rear rib)
    check("cover ribs -> sled >= 0.8 (play of cover, screws and the turns about H2 and H1/H3)", rg >= 0.79, f"{rg:.2f} mm")
    # M2 ISO 7380 heads (d 3.5, 1.1-1.3 high) on the board top at H1 and H3: no part within r 2.0 below z 4.5 + 1.5
    raw = M["d_board"]; vt = raw.vertices
    for n, (hx, hy) in (("H1", (58.3, 31.0)), ("H3", (58.6, 16.0))):
        c = (hx - 46.9, hy - 16.3); near = (np.hypot(vt[:, 0] - c[0], vt[:, 1] - c[1]) < 2.0) & (vt[:, 2] > 3.75 + BDZ) & (vt[:, 2] < 5.2 + BDZ)
        check(f"screw head room on the board top at {n} (r 2.0)", not near.any(), f"{int(near.sum())} part vertices inside")
    for a, b, lim in ( ("d_batt", "shell", 0.25), ("d_hill", "shell", 0.4), ("plate", "shell", 1.0), ("d_board", "cover", 0.15)):   # cover: the rib ends 0.3 under the board; leads 1.3 above the cover
        dd = dist(M[a], M[b])
        check(f"clearance {a} -> {b} >= {lim}", dd >= lim - 0.02, f"{dd:.2f} mm")
    # air under the plate (level plate, underside z 12.35; v27: 2.0 at the plate edge, water and crumbs must not bridge;
    # 1.15 over the hump inside as v27 option B): rays straight down on a 0.25 grid over the plate outline
    pl = M["plate"]; zpu = pl.bounds[0][2]; ppoly = sec(pl, zpu + 0.5)
    gx, gy = np.meshgrid(np.arange(-50.0, 50.01, 0.25), np.arange(0.1, 100.2, 0.25))
    pts = [(x, y) for x, y in zip(gx.ravel(), gy.ravel()) if ppoly.contains(Point(x, y))]
    org = np.array([[x, y, zpu - 0.01] for x, y in pts]); dn = np.tile([0, 0, -1.0], (len(org), 1))
    loc, ri, _ = sh.ray.intersects_location(org, dn, multiple_hits=False)
    gap = np.full(len(org), 99.0); gap[ri] = org[ri, 2] - loc[:, 2] + 0.01
    edge = np.array([ppoly.exterior.distance(Point(x, y)) <= 1.0 for x, y in pts])
    hill = np.array([(-30.4 <= x <= -9.4) and (33.7 <= y <= 65.2) for x, y in pts])   # plate hill (own check above)
    ge = gap[edge].min(); gi = gap[~edge & ~hill].min(); k = np.where(~edge & ~hill)[0][np.argmin(gap[~edge & ~hill])]
    ke = np.where(edge)[0][np.argmin(gap[edge])]
    check("air under the plate edge (outer 1.0 mm of the plate) >= 2.0", ge >= 1.99, f"{ge:.2f} mm at x {pts[ke][0]:.1f}, y {pts[ke][1]:.1f}")
    check("air under the plate elsewhere (hump over the bay) >= 1.15", gi >= 1.14, f"{gi:.2f} mm at x {pts[k][0]:.1f}, y {pts[k][1]:.1f}")
    # even wall top: shell top along both side walls (x ±49.6 flat part, ±50.2 on the r 1.0 round), y 0.5-99.5
    spread = []
    for x0 in (-50.2, -49.6, 49.6, 50.2):
        o = np.array([[x0, y, 20.0] for y in np.arange(5.0, 95.1, 0.5)])   # clear of the rounded body corners
        l2, _, _ = sh.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)), multiple_hits=False)
        spread.append((l2[:, 2].max() - l2[:, 2].min(), x0, l2[:, 2].min(), l2[:, 2].max()))
    w_ = max(spread)
    check("side wall tops even along y (x ±49.6, ±50.2; y 5-95): spread <= 0.02", w_[0] <= 0.02,
          ", ".join(f"x {x0}: z {a:.2f}..{b:.2f}" for _, x0, a, b in spread))
    # --- assembly path
    lines.append("\n### Assembly path (board + sled slide in)")
    mv, pts, h2 = moving_set(M["sled"])
    shm = to_mf(sh) ^ mbox(-5, -30, -1, 56, 45, 12.5)
    up = [(-SLIDE[0], -SLIDE[1], dz) for dz in np.arange(-11.0, -SDZ + 0.001, 0.2)]
    back = [(-SLIDE[0], -SLIDE[1] + t, -SDZ) for t in np.arange(0.0, SLIDE[1] + 0.001, 0.1)]
    right = [(-SLIDE[0] + t, 0.0, -SDZ) for t in np.arange(0.0, SLIDE[0] + 0.001, 0.1)]
    lift = [(0.0, 0.0, -SDZ + t) for t in np.arange(0.0, SDZ + 0.001, 0.05)]
    path = up + back + right + lift
    seg = ["up"] * len(up) + ["back"] * len(back) + ["right"] * len(right) + ["lift"] * len(lift)
    worst = {}
    for (px, py, pz), sg in zip(path, seg):
        # play: 0.2 sideways; on the slides also 0.05 and 0.099 down (tongue resting on the ledge) and 0.15 up (touching faces count as a collision there)
        offs = [(0, 0, 0), (0.2, 0, 0), (-0.2, 0, 0), (0, 0.2, 0), (0, -0.2, 0)] if sg in ("up", "lift") else \
               [(0, 0, 0), (0.2, 0, 0), (-0.2, 0, 0), (0, 0, -0.05), (0, 0, -0.099), (0, 0, 0.15)] if sg == "back" else \
               [(0, 0, 0), (0, 0.2, 0), (0, -0.2, 0), (0, 0, -0.05), (0, 0, -0.099), (0, 0, 0.15)]
        for o in offs:
            mo = (mv + h2) if sg == "lift" else mv
            vol = (mo.translate([px + o[0], py + o[1], pz + o[2]]) ^ shm).volume()
            pin = sh.contains(pts + [px + o[0], py + o[1], pz + o[2]]).sum() if o == (0, 0, 0) else 0
            k = (sg, o == (0, 0, 0))
            if vol > worst.get(k, (0, None))[0] or pin: worst[k] = (max(vol, worst.get(k, (0, None))[0]), (px + o[0], py + o[1], pz + o[2]), pin)
    for sg, txt in (("up", f"up from below, {SLIDE[0]} left / {SLIDE[1]} forward of the place, {SDZ} low"), ("back", f"{SLIDE[1]} back"),
                    ("right", f"{SLIDE[0]} right"), ("lift", f"{SDZ} up into place (H2 screw)")):
        for exact in (True, False):
            w_ = worst.get((sg, exact))
            check(f"path '{txt}': no overlap with the shell" + ("" if exact else " with 0.2 play sideways" + (", 0.05/0.099 down, 0.15 up" if sg in ("back", "right") else "")),
                  w_ is None or (w_[0] < 0.001 and not w_[2]),
                  "free" if w_ is None else f"overlap {w_[0]:.3f} mm³ at offset {tuple(round(float(q), 2) for q in w_[1])}, small-part points inside {w_[2]}")
    vol = (mv ^ shm).volume()
    check("final place: board + sled against the shell (contact at the H2 post only)", vol < 0.001, f"overlap {vol:.4f} mm³")
    # --- antenna
    lines.append("\n### Antenna (WROOM-02 PCB antenna)")
    an = M["d_antenna"]; ab = an.bounds
    plate = M["plate"]; pb = plate.bounds
    under = not (ab[1][1] <= pb[0][1] or ab[0][1] >= pb[1][1])
    check("antenna not under the alu plate", not under, f"antenna y {ab[0][1]:.2f}..{ab[1][1]:.2f}, plate y {pb[0][1]:.2f}..{pb[1][1]:.2f}")
    for d, lim in (("plate", 5.0), ("d_oled", 4.0), ("d_touch", 4.0)):   # layout D: display 2.6 left of it, P beside / over its end
        dd = dist(an, M[d])
        check(f"antenna -> {d} >= {lim} (assumed; Espressif asks for no metal near the antenna, verify with an RSSI test)", dd >= lim, f"{dd:.1f} mm")
    dd = dist(an, sh)
    check("antenna -> shell inside >= 0.3", dd >= 0.3, f"{dd:.2f} mm")
    # --- seal: the bay footprint is solid in the hump skin and the panel top skin
    lines.append("\n### Seal (bay closed upwards)")
    bay = M["bay"]
    bay_fp = sec(bay, 8.0).buffer(-0.2).intersection(box(-100, -1.2, 100, 200))   # under the plate (the panel inside goes higher)
    # ceiling 9.8, falling 45° to 8.95 outside 1.58 of the plate outline (right wall, plate front edge); the hump
    # top 11.2 falls the same way to the even wall top 10.35, 1.4 normal above the slopes
    for z, fp in ((10.2, bay_fp), (10.9, bay_fp.intersection(box(-100, 2.45, 47.575, 200)))):
        s = sec(sh, z)
        hole = fp.difference(s)
        check(f"hump skin over the bay solid at z {z}" + (" (where the ceiling is at 9.8)" if z > 10.5 else ""), hole.area < 0.5, f"open area {hole.area:.2f} mm²")
    # skin normal to the two ceiling slopes: rays from the slope faces outwards along their normals
    s2 = np.sqrt(2); org = []
    for y in np.arange(5.0, 38.0, 1.0):
        for t in np.linspace(0.05, 0.8, 4): org.append(([48.545 - t, y, 8.95 + t], [1 / s2, 0, 1 / s2]))
    for x in np.arange(5.0, 46.0, 1.0):
        for t in np.linspace(0.05, 0.8, 4): org.append(([x, 1.58 + t, 8.95 + t], [0, -1 / s2, 1 / s2]))
    o = np.array([a for a, _ in org]) - 0.02 * np.array([d for _, d in org]); dd = np.array([d for _, d in org])
    inside = sh.contains(o + 0.05 * dd)
    loc, ri, _ = sh.ray.intersects_location(o + 0.03 * dd, dd, multiple_hits=False)
    th = np.full(len(o), 0.0); th[ri] = np.linalg.norm(loc - o[ri], axis=1)
    th = th[inside] if inside.any() else th
    check("skin over the 45° ceiling slopes (right wall, plate front edge) >= 1.4 normal", inside.all() and th.min() >= 1.39,
          f"thinnest {th.min():.2f} mm, {int((~inside).sum())} ray starts not in the shell")
    zc = 13.3 if v == "angled" else 12.6   # flat: under the bezel recess (z 12.95), in the window lip (12.15-12.95)
    s = sec(sh, zc)
    strip_fp = sec(bay, 11.5 if v == "angled" else 11.0).buffer(-0.2)
    hole = strip_fp.difference(s).area
    exp = (25.0 + 0.6) * (9.1 + 0.6) if v == "flat" else 0.0    # flat: the display window (0.3 wider than the bezel's) lies in the top skin
    check(f"panel top skin over the front strip closed except the display window (z {zc})", abs(hole - exp) < 2.0,
          f"open {hole:.1f} mm², expected {exp:.1f} mm²")
    # --- print orientation: downward faces
    lines.append("\n### Print (shell bottom-down, overhangs > 45° not on the bed)")
    n = sh.face_normals; c = sh.triangles_center; a = sh.area_faces
    down = (n[:, 2] < -np.cos(np.radians(45)) - 1e-6) & (c[:, 2] > 0.05)
    zs = np.round(c[down, 2], 1)
    groups = {}
    for z, ar in zip(zs, a[down]):
        groups[z] = groups.get(z, 0) + ar
    big = sorted([(z, ar) for z, ar in groups.items() if ar > 1.0])
    for z, ar in big:
        what = {3.4: "lip groove roof: 0.2 steps per 0.2 layer (45°)", 3.6: "lip groove roof (45°)", 3.8: "lip groove roof (45°)", 4.0: "lip groove roof (45°)",
                4.2: "lip groove roof (45°)", 4.4: "lip groove roof (45°)", 4.6: "lip groove roof (45°)", 4.8: "lip groove roof (45°)",
                1.4: "screw boss ends (the cover bears on them; on supports from the bed)", 1.9: "inner boss webs (on supports from the bed)",
                3.0: "load-cell screw head recess ceiling", 5.0: "small flats where the groove roof meets bosses (on supports from the bed)",
                1.5: "front tab slot roofs (bridges 8.3, 0.95 deep)", 6.7: "cover screw pilot ends (small)", 1.2: "foot recess ceilings (8.4 bridges)",
                9.8: "bay ceiling under the plate (support)", 9.9: "USB-C plug pocket top (bridge 13)", 9.5: "H2 pilot hole top (small)", 11.6: "angled: display window, upper edge (horizontal bridge 25)", 4.7: "H2 post end, hanging from the bay ceiling (printed on its support)",
                7.4: "cell-wire grommet hole (small bridge)", 7.5: "cell-wire grommet hole (small bridge)", 8.3: "J1 hole top (bridge 9.6)",
                8.6: "switch-lever slot top (bridge 4.6)", 13.3: "flat: touch-key pocket ceiling and window lip (0.8 skins)", 12.4: "panel top inside (support or bridge)",
                12.5: "panel top inside (support or bridge)"}.get(z, "")
        lines.append(f"- z {z:5.1f}: {ar:8.1f} mm² {what}")
    lines.append(f"- total downward area > 45° (not on the bed): {sum(groups.values()):.0f} mm²")
    # --- feet
    # designed-in supports (../tools/make_supports.py, run after export.sh): no overlap with the shell, PLA and PETG apart
    sp = os.path.join(W, v, "sup_pla.ply")
    if os.path.exists(sp) and os.path.getmtime(sp) >= os.path.getmtime(os.path.join(W, v, "shell.stl")):
        su = {n: trimesh.load(os.path.join(W, v, n + ".ply"), process=False) for n in ("sup_pla", "sup_petg")}
        for n, t in su.items():
            ov = (to_mf(t) ^ to_mf(sh)).volume()
            check(f"designed-in support {n}: watertight, no overlap with the shell", t.is_watertight and ov < 0.05, f"overlap {ov:.3f} mm³")
        ov = (to_mf(su["sup_pla"]) ^ to_mf(su["sup_petg"])).volume()
        check("support PLA and PETG interface do not overlap (only touch)", ov < 0.5, f"overlap {ov:.3f} mm³")
    else:
        check("designed-in supports present and newer than the shell export (run ../tools/make_supports.py)", False, "missing or stale")
    lines.append("\n### Feet (d 8 x 3 domed, recess 1.2)")
    fz = M["d_feet"].bounds[0][2]
    check("feet stand 1.8 proud (v27: same feet 2.4 proud in 0.6 recesses)", abs(fz + 1.8) < 0.05, f"lowest point z {fz:.2f}")
    check("feet stand >= 1.5 further down than any screw head (countersunk, 0.2 inside the cover)", -fz - (-0.2) >= 1.5, f"margin {-fz + 0.2:.2f} mm")
    s0 = sec(sh, 0.3).intersection(sec(sh, 0.6)).intersection(sec(sh, 0.9))   # the ring must be there at every height
    feet = [g for g in M["d_feet"].split(only_watertight=False)]
    wmax = 0
    for f in feet:
        cx, cy = (f.bounds[0][0] + f.bounds[1][0]) / 2, (f.bounds[0][1] + f.bounds[1][1]) / 2
        ring = Point(cx, cy).buffer(4.2 + 1.4).difference(Point(cx, cy).buffer(4.2 + 0.01))
        miss = ring.difference(s0).area
        wmax = max(wmax, miss)
    check("1.4 of shell round every foot recess (sections z 0.3-0.9)", wmax < 0.5, f"worst missing area {wmax:.2f} mm²")
    hmax = 0
    for f in feet:
        cx, cy = (f.bounds[0][0] + f.bounds[1][0]) / 2, (f.bounds[0][1] + f.bounds[1][1]) / 2
        disk = Point(cx, cy).buffer(4.2 + 1.4)
        for z in (1.25, 1.6, 2.0, 2.5, 3.0, 3.35):
            sl = sec(sh, z)
            hmax = max(hmax, disk.intersection(filled(sl)).difference(sl).area)   # inside the body outline only
    check("solid above every foot recess up to the board/ledge (z 1.25-3.35, d 11.2)", hmax < 0.5, f"worst open area {hmax:.2f} mm²")
    # front panel corners: wall between the panel interior and the outside in the two front corner quadrants
    # (slices where J1 / SW1 / window connect the interior to the outside cannot be measured this way and are skipped)
    yf = sh.bounds[0][1]; meas = []
    for z in np.arange(3.6, 12.3, 0.4):
        sl = sec(sh, z); fl_ = filled(sl); ext = box(-80, -40, 80, 140).difference(fl_); void = fl_.difference(sl)
        rc = sec(M["recess"], z)   # the bezel recess is outside (in a slice its lower edge looks like a closed void)
        ext = ext.union(rc); void = void.difference(rc.buffer(0.02))
        for sx in (1, -1):
            vq = void.intersection(box(min(sx*45.9, sx*51), yf - 1, max(sx*45.9, sx*51), yf + 4.5))
            if not vq.is_empty: meas.append(vq.distance(ext))
    # face wall behind the bezel recess: rays from the recess floor inwards along the face normal, at x where no key,
    # window or display is behind it; thickness = distance to the first exit from the shell
    yfr = sh.bounds[0][1]; s2 = np.sqrt(2); RD = 1.1; RB = 1.6
    if v == "angled":
        fl_len = (14.05 - 3.0) * s2; s_lo, s_hi = RB, fl_len - RB; xs = (-47.0, -22.4, 24.0, 47.3)
        P = lambda x, s_: [x, yfr + (s_ + RD) / s2, 3.0 + (s_ - RD) / s2]; nd = [0, 1 / s2, -1 / s2]
    else:
        fl_len = (-2.8) - (yfr + 1.6); s_lo, s_hi = RB - 1.6, fl_len + 1.6 - RB; xs = (-46.5, -23.0, 26.0, 47.5)
        P = lambda x, s_: [x, yfr + 1.6 + s_, 14.05 - RD]; nd = [0, 0, -1]
    org = np.array([P(x, s_) for x in xs for s_ in np.linspace(s_lo + 0.3, s_hi - 0.3, 25)]) + 0.01 * np.array(nd)
    loc, ri, _ = sh.ray.intersects_location(org, np.tile(nd, (len(org), 1)), multiple_hits=False)
    th = np.full(len(org), 99.0); th[ri] = np.linalg.norm(loc - org[ri], axis=1) + 0.01
    k = int(np.argmin(th))
    check(f"face wall behind the bezel recess >= 1.4 (normal rays at x {', '.join(str(x) for x in xs)})", th.min() >= 1.39,
          f"thinnest {th.min():.2f} mm at x {org[k][0]:.1f}, y {org[k][1]:.1f}, z {org[k][2]:.1f}")
    check("front panel corner walls >= 1.4 (z 3.6-12.2)", meas and min(meas) >= 1.39,
          f"thinnest {min(meas):.2f} mm in {len(meas)} measured corner slices" if meas else "nothing measured")

res = "PASS" if not fails else f"{len(fails)} items to check: " + "; ".join(fails)
txt = "# Front-panel PoC – checks (tools/check_poc.py)\n\nGeometry checks of the PoC model. Not a print release; the PoC simplifies the tray (flat deck, no slopes), " \
      "the load-cell clamp (v27 block as a box) and the cover screws.\n" + "\n".join(lines) + f"\n\nResult: {res}\n"
open(OUT, "w").write(txt)
print(txt)
