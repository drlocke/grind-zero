"""Image of the flat display clamp: python tools/image_clamp.py <dir>  (exports of export.sh) -> img/flat1_flat_clamp.png"""
import sys, os, numpy as np, trimesh, manifold3d as mf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
from lineart import Shot, moved, screw
D = os.path.join(sys.argv[1], "flat"); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", "flat1_flat_clamp.png")
g = lambda n: trimesh.load(os.path.join(D, n + ".stl"))
def cut(m, a, b):
    m = m.copy(); m.merge_vertices(); M = mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
    r = (M ^ mf.Manifold.cube([b[i] - a[i] for i in range(3)]).translate(list(a))).to_mesh(); return trimesh.Trimesh(r.vert_properties[:, :3], r.tri_verts)
def bolt(x): m = screw(2, 6, "csk", 3.8, 0); m.vertices = m.vertices*[1, -1, -1]; m.invert(); m.apply_translation([x, -12.2, 1.8]); return m
C = dict(shell="#e9ebee", cover="#c9d2dc", d_oled="#9fd0ab", clamps="#ffc83d", d_touch="#9fd0ab", bezel="#5b6570", seal_pressed="#6fa3d0")
# seen from +x, so the cut face is the +x end of the slice
def sec(x): return [(cut(g(n), (x - 9, -30, -5), (x, 6, 20)), c) for n, c in C.items() if n != "d_touch"] + ([(cut(bolt(-1.0), (x - 9, -30, -5), (x, 6, 20)), "#aab0b8")] if x < 0 else [])
F = lambda m, d=(0, 0, 0): moved(m, d, flip=True)
sh = [Shot([(F(g("shell")), "#ffffff"), (F(g("d_oled")), C["d_oled"]), (F(g("d_touch")), C["d_touch"]), (F(g("clamps")), C["clamps"])] + [(F(bolt(x)), "#aab0b8") for x in (-8.5, -1.0)], -20, 58, (3, -4, -6), 74, (1300, 850)),
      Shot([(g("clamps"), C["clamps"])] , -25, 35, (-3.5, -11.5, 5.5), 40, (1300, 850)),
      Shot(sec(-1.0), 90, 0, (0, -8.5, 6.5), 28, (1300, 850)), Shot(sec(8.8), 90, 0, (0, -8.5, 6.5), 28, (1300, 850))]
T = ["From below, cover off: the clamp under the display board", "The clamp (PETG), prints as it stands, no supports", "Section x −1.0: M2 × 6 from below through the bar into the shelf\n(0.3 mm gap closes when tightened)", "Section x 8.8: post on the bare end of the display board"]
f, ax = plt.subplots(2, 2, figsize=(14, 10))
for a, s, t in zip(ax.flat, sh, T): a.imshow(s.img.clip(0, 1)); a.set_title(t, fontsize=11); a.axis("off")
f.suptitle("GRIND ZERO PoC flat – display clamp", fontsize=14, fontweight="bold"); f.tight_layout(); f.savefig(O, dpi=100)
