#!/usr/bin/env python3
"""Print files for a look in the slicer: tools/make_print.py <work dir>   (exports of tools/export.sh)
Writes print/poc_<variant>_<part>.stl (print orientation, zero-area slivers removed) and print/poc_<variant>.3mf
(shell, bezel with its inlay in place, cover, sled, TPU frame, display clamp(s) side by side). Shell, cover and sled print
bottom-down as modelled; the shell as four parts in place (as v27: PLA shell, PETG block of the load-cell clamp,
designed-in PLA supports and their PETG interface from ../tools/make_supports.py; assemble them into one object in the
slicer, slicer supports off); the bezel prints face down (its inlays are the first two layers); the TPU frame (part 'seal')
is exported base-down at z 0."""
import sys, os, trimesh
W = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "print"); os.makedirs(O, exist_ok=True)
for v in os.environ.get("VARIANTS", "angled flat").split():
    sc = trimesh.Scene(); x = 0.0
    grp = ("shell_pla", "block", "sup_pla", "sup_petg")
    for n in grp + ("bezel_print", "inlay_print", "cover", "sled", "seal") + ("clamp_print",):
        m = trimesh.load(os.path.join(W, v, n + ".ply"), process=False) if n.startswith("sup") else trimesh.load(os.path.join(W, v, n + ".stl"))
        if not n.startswith("sup"):   # supports: manifold3d output as is (pinch points of touching columns stay split,
                                      # which the indexed 3MF keeps; their STL files show them as edges with 4 faces)
            m.merge_vertices(digits_vertex=4)
            m = trimesh.util.concatenate([b for b in m.split(only_watertight=False) if b.area > 1.0])
        assert m.is_watertight, (v, n)
        if n == "inlay_print": m.apply_translation(t_bez)   # stays in its recess: second colour of the bezel (assemble in the slicer)
        elif n in grp[1:]: m.apply_translation(t_sh)          # in place in the shell
        else:
            t = [x - m.bounds[0][0], -m.bounds[0][1], -m.bounds[0][2]]; m.apply_translation(t); x = m.bounds[1][0] + 10
            if n == "bezel_print": t_bez = t
            if n == "shell_pla": t_sh = t
        m.export(os.path.join(O, f"poc_{v}_{n}.stl")); sc.add_geometry(m, geom_name=f"poc_{v}_{n}")
        print(v, n, f"{m.volume/1000:.2f} cm³", "watertight", m.is_watertight)
    sc.export(os.path.join(O, f"poc_{v}.3mf"))
