"""Step-by-step assembly guide of the flat variant: python tools/make_guide.py <dir>
<dir> = exports of export.sh + make_supports.py (run with the repository .venv). Writes ASSEMBLY_GUIDE.pdf and
img/guide/page_*.png. Rendered shots are cached in <dir>/guide_cache (keyed by the meshes). To fill the cache faster, start
several runs with GUIDE_JOB=0/4 … 3/4 at the same time (they only render), then one run without it."""
import sys, os, hashlib, pickle, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Rectangle, Polygon, FancyBboxPatch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
from lineart import Shot, moved, tube, smooth, screw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); D = os.path.join(sys.argv[1], "flat")
CACHE = os.path.join(sys.argv[1], "guide_cache"); os.makedirs(CACHE, exist_ok=True)
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "pdf.fonttype": 42})
W, NEW, PCB, TPU, MET, BAT, PETG, DARK = "#ffffff", "#ffc83d", "#bfe0c6", "#8fb7dd", "#d3d7dc", "#e4e4e4", "#f0d9b0", "#5b6570"
RED, BLK, WHT, BLU, ACC = "#d23c32", "#222222", "#f4f4f4", "#2f6fc4", "#d2301f"
_m = {}
def g(n):
    if n not in _m:
        p = os.path.join(D, n + (".ply" if n.startswith("sup_") else ".stl")); _m[n] = trimesh.load(p, process=False)
        if n in ("d_touch", "d_feet"): _m[n].merge_vertices()          # split() needs shared vertices
    return _m[n]
F = lambda p: np.array([-p[0], p[1], -p[2]], float)                      # upside down, front still towards the viewer
fl = lambda n, d=(0, 0, 0): moved(g(n), d, flip=True)
def put(m, p): m = m.copy(); m.apply_translation(p); return m
JOB = os.environ.get("GUIDE_JOB"); _n = [0]
class Blank:
    size = (15, 10); img = np.ones((10, 15, 3)); px = staticmethod(lambda p: np.array([7., 5.]))
def shot(name, scene, az, el, centre=None, width=None, size=(1500, 825), fit=None, pad=1.04, **k):
    """centre None: frame the whole scene (or the meshes in fit)"""
    if centre is None:
        from lineart import view_matrix
        R = view_matrix(az, el); q = np.vstack([m.vertices @ R.T for m in (fit or [m for m, c in scene])]); lo, hi = q.min(0), q.max(0)
        centre = tuple((R.T @ ((lo + hi)/2)).round(3)); width = round(float(max(hi[0] - lo[0], (hi[1] - lo[1])*size[0]/size[1])*pad), 3)
    a = (az, el, centre, width); k["size"] = size; _n[0] += 1        # counted before the cache, so all jobs split alike
    h = hashlib.md5(repr((a, sorted(k.items()), [(c, m.vertices.shape, m.vertices.sum(0).round(3).tolist(), m.vertices.std(0).round(3).tolist()) for m, c in scene])).encode()).hexdigest()[:12]
    f = os.path.join(CACHE, f"{name}_{h}.pkl")
    if os.path.exists(f):
        s = Shot.__new__(Shot); s.img, s.size, s.a = pickle.load(open(f, "rb"))
        from lineart import view_matrix
        az, el, c, wd = s.a; R = view_matrix(az, el); c = R @ np.asarray(c, float); q = s.size[0]/wd
        s.f = lambda p: np.array([(R[0] @ p - c[0])*q + s.size[0]/2, s.size[1]/2 - (R[1] @ p - c[1])*q]); return s
    if JOB and _n[0] % int(JOB.split("/")[1]) != int(JOB.split("/")[0]): return Blank()
    s = Shot(scene, *a, **k); s.a = a[:4]; pickle.dump((s.img, s.size, s.a), open(f"{f}.{os.getpid()}", "wb")); os.replace(f"{f}.{os.getpid()}", f); print("rendered", name, flush=True); return s

# --- parts in place ---------------------------------------------------
t = sorted(g("d_touch").split(only_watertight=False), key=lambda b: b.bounds[0][0]); keyT, keyP = t[0], t[-1]
CS = [(0, 10), (0, 24), (0, 37), (-9.8, 62), (-9.8, 85), (5, 91.65), (25, 91.65), (40.95, 85), (40.95, 62), (-44.6, -5), (-30, -5), (-21, -5), (-3, -5), (44.6, 37.6)]
FEET = [(-44, -13.9 - 0), (-44, 28), (-44, 50), (-44, 94), (44.8, 94.65), (44.8, 47), (44.8, -13.9)]
H1, H3, H2 = (11.4, 14.7), (11.7, -0.3), (44.6, 32.2); M3 = [(19.72, 46.41), (19.72, 52.41)]; HOLE = (23.0, 41.2, 7.0)
s_csk = screw(2, 6, "csk", 3.8, 0); s_h13 = screw(2, 3, "cap", 3.8, 2.0); s_h2 = screw(2, 5, "button", 3.5, 1.1); s_m3 = screw(3, 6, "cap", 5.5, 3.0)
def shims(z0=10.4, t_=1.9):
    b = lambda x0, y0, x1, y1: trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z0 + t_]])
    return trimesh.util.concatenate([b(-62, 30, -47, 90), b(47, 48, 62, 92), b(-32, 97, 32, 112)])
def cellwires(end):
    out = []
    for i, c in enumerate((RED, BLK, WHT, BLU)):
        o = (i - 1.5)*0.75
        p = [(20.5 + o, 44.2, 8.0), (21.5 + o, 43.0, 7.4), (23 + o*0.9, 41.2, 7.0 + (i % 2 - .5)*0.9), (23 + o, 38, 6.4), (end[0] + o*3, end[1], end[2])]
        out.append((tube(smooth(p), 0.42), c))
    return out
def flw(ws): return [(moved(m, flip=True), c) for m, c in ws]

# --- page helpers (axes in page mm, A4 portrait) ------------------------
PW, PH = 210, 297; pages = []
def page():
    f = plt.figure(figsize=(PW/25.4, PH/25.4)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, PW); a.set_ylim(0, PH); a.axis("off"); pages.append(f)
    if len(pages) > 1: a.text(PW/2, 8, str(len(pages)), ha="center", va="center", fontsize=9, color="#555")
    a.text(12, 8, "GRIND ZERO · flat front panel (PoC)", fontsize=7, color="#888", va="center"); return a
class Pic:
    def __init__(s, a, sh, x, y, w):
        s.a, s.sh = a, sh; s.w = w; s.h = w*sh.size[1]/sh.size[0]; s.x, s.y = x, y
        a.imshow(sh.img.clip(0, 1), extent=(x, x + w, y, y + s.h), aspect="auto", interpolation="lanczos", zorder=1); a.set_xlim(0, PW); a.set_ylim(0, PH)
    def __call__(s, p):
        u = s.sh.px(p); return np.array([s.x + u[0]/s.sh.size[0]*s.w, s.y + s.h - u[1]/s.sh.size[1]*s.h])
def arrow(a, p, q, c=ACC, lw=2.6, rad=0.0, z=6):
    a.annotate("", xy=q, xytext=p, zorder=z, arrowprops=dict(arrowstyle="-|>,head_width=0.38,head_length=0.75", lw=lw, color=c, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))
def dash(a, p, q): a.plot([p[0], q[0]], [p[1], q[1]], ls=(0, (3, 2.5)), lw=0.8, color="#333", zorder=5)
def num(a, x, y, n): a.text(x, y, str(n), fontsize=46, fontweight="bold", va="top", ha="left", zorder=8)
def tag(a, p, txt, q=None, fs=8.5, ha="center", bold=True):
    if q is not None: a.plot([p[0], q[0]], [p[1], q[1]], lw=0.8, color="#111", zorder=6); a.add_patch(Circle(q, 0.7, color="#111", zorder=6))
    a.text(p[0], p[1], txt, fontsize=fs, ha=ha, va="center", zorder=9, fontweight="bold" if bold else "normal", bbox=dict(boxstyle="round,pad=0.28", fc="white", ec="#111", lw=0.8))
def dot(a, p, n, r=3.1): a.add_patch(Circle(p, r, fc=ACC, ec="white", lw=1, zorder=9)); a.text(p[0], p[1] - 0.15, str(n), color="white", fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=10)
def text(a, x, y, lines, fs=9, dy=4.6):
    for i, l in enumerate(lines):
        b = l.startswith("!"); a.text(x, y - i*dy, l.lstrip("!"), fontsize=fs, va="top", color=ACC if b else "#111", fontweight="bold" if b else "normal", zorder=8)
def warn(a, x, y, s=7):
    a.add_patch(Polygon([(x, y), (x + s, y), (x + s/2, y + s*0.88)], fc="#ffd400", ec="#111", lw=1.3, zorder=8)); a.text(x + s/2, y + s*0.13, "!", ha="center", va="bottom", fontsize=s*1.75, fontweight="bold", zorder=9)
def scr(a, x, y, kind, d, l, dk, k, n=None, label=None, s=1.0, lx=0):
    """side view of a screw, head up, at (x, y) = top of the head; s = 1 is true size"""
    d, l, dk, k = d*s, l*s, dk*s, k*s; st = dict(fc="#d9dce0", ec="#111", lw=0.9, zorder=8)
    if kind == "csk": a.add_patch(Polygon([(x - dk/2, y), (x + dk/2, y), (x + d/2, y - (dk - d)/2), (x + d/2, y - l), (x - d/2, y - l), (x - d/2, y - (dk - d)/2)], **st)); y1 = y - l
    else:
        if kind == "cap": a.add_patch(Rectangle((x - dk/2, y - k), dk, k, **st))
        else: a.add_patch(FancyBboxPatch((x - dk/2 + .3*s, y - k + .3*s), dk - .6*s, k - .6*s, boxstyle=f"round,pad={.3*s}", **st))
        a.add_patch(Rectangle((x - d/2, y - k - l), d, l, **st)); y1 = y - k - l
    top = y - (0 if kind != "csk" else (dk - d)/2)
    for q in np.arange((y - k if kind != "csk" else top) - 0.7*s, y1 + 0.2*s, -0.7*s): a.plot([x - d/2, x + d/2], [q, q - 0.25*s], lw=0.45, color="#444", zorder=9)
    if n: a.text(x + dk/2 + 2 + lx, (y + y1)/2, n, fontsize=15, fontweight="bold", va="center", zorder=9)
    if label: a.text(x, y1 - 2.2, label, fontsize=8, ha="center", va="top", zorder=9)
def bubble(a, x, y, kind, d, l, dk, k, n, label):
    a.add_patch(FancyBboxPatch((x, y), 34, 25, boxstyle="round,pad=0,rounding_size=4", fc="white", ec="#111", lw=1.1, zorder=7))
    scr(a, x + 10, y + 22, kind, d, l, dk, k, n, None, s=1.6 if d < 3 else 1.3); a.text(x + 17, y + 2, label, fontsize=7.5, ha="center", va="bottom", zorder=9)
CSK = ("csk", 2, 6, 3.8, 0); H13 = ("cap", 2, 3, 3.8, 2); H2S = ("button", 2, 5, 3.5, 1.1); M3S = ("cap", 3, 6, 5.5, 3)
PX, PWD = 14, 182                       # two steps per page: text band 24 mm, picture 100 mm, one note line
BOT = 25; T2 = 151   # lower half; the upper half is O = 137 higher
def rule(a): a.plot([12, PW - 12], [154, 154], lw=0.7, color="#bbb")
_h = [0]
def half():
    """next half page: (axes, y offset)"""
    _h[0] += 1
    if _h[0] % 2: _h.append(page()); rule(_h[-1]); return _h[-1], 137
    return _h[-1], 0
CX = (-8.5, -1.0)                                                         # display clamp screws
GLASS = "#20262c"
whole = [(g("shell"), "#6b747e"), (g("bezel"), "#2f3942"), (g("inlay"), W), (g("plate"), "#e3e6ea"), (g("d_oled"), GLASS), (g("d_feet"), "#333333")]

# ================= page 1: cover =================
a = page()
a.text(PW/2, 272, "GRIND ZERO", fontsize=44, fontweight="bold", ha="center", va="center"); a.text(PW/2, 257, "Assembly guide · flat front panel (PoC)", fontsize=14, ha="center", va="center")
Pic(a, shot("cover", whole, -28, 34, size=(1500, 1000)), 15, 130, 180)
warn(a, 20, 107, 10); text(a, 36, 119, ["!Prototype. No part has been printed yet.", "The paths of the rigid parts are checked in the 3D model only. Wires are not modelled.", "Print the parts, do a dry fit of all steps first, and only then use glue."])
warn(a, 20, 82, 10); text(a, 36, 94, ["!Test everything on the bench before step 1.", "Board, display, both keys, load cell and the link to GaggiMate, with the plate held above the board.", "Test the keys through 0.6 mm of plastic + tape + 1.0 mm bezel."])
warn(a, 20, 57, 10); text(a, 36, 69, ["!LiPo battery: it goes in near the end (step 12).", "Never cut, bend or press it. Check the polarity of the plug with a multimeter.", "Later: unplug the battery before you flash the firmware."])
text(a, 20, 45, ["Tools: screwdrivers for the M2 and M3 screws, side cutters, tweezers, soldering iron, multimeter.",
                 "Glue: super glue, hot glue, thin double-sided tape (0.1 mm). Also: a soft cloth, card up to 1.9 mm thick."], fs=9)
a.text(PW/2, 24, "BY DRLOCKE", fontsize=9, ha="center", color="#555")

# ================= page 2: parts =================
a = page(); a.text(14, 285, "What you need", fontsize=22, fontweight="bold", va="top")
a.text(14, 271, "Printed parts", fontsize=12, fontweight="bold", va="top"); a.text(14, 178, "Bought parts", fontsize=12, fontweight="bold", va="top")
def cell(col, y, name, scene, az, el, n, lab, sub, pad=1.08):
    x = 14 + col*62; Pic(a, shot("p_" + name, scene, az, el, size=(800, 480), lw=0.9, pad=pad), x + 2, y, 54)
    a.text(x + 2, y - 5.5, n, fontsize=15, fontweight="bold", va="center"); a.text(x + 13, y - 3.8, lab, fontsize=8.8, va="center", fontweight="bold"); a.text(x + 13, y - 7.8, sub, fontsize=7.3, va="center", color="#444")
cell(0, 233, "shell", [(fl("shell"), W)], -25, 48, "1×", "Shell", "PLA + PETG block + supports")
cell(1, 233, "cover", [(g("cover"), W)], -25, 48, "1×", "Cover", "PLA")
cell(2, 233, "bezel", [(g("bezel"), DARK), (g("inlay"), W)], -20, 50, "1×", "Bezel with inlay", "two colours", 1.15)
cell(0, 190, "seal", [(g("seal"), TPU)], -25, 48, "1×", "Seal frame", "TPU")
cell(1, 190, "sled", [(g("sled"), PETG)], -25, 48, "1×", "Sled", "PETG", 1.2)
cell(2, 190, "clamp", [(g("clamps"), PETG)], -25, 40, "1×", "Display clamp", "PETG", 1.4)
cell(0, 139, "board", [(g("d_board"), PCB)], -25, 48, "1×", "Board C", "+ SW1 and J4, solder by hand")
cell(1, 139, "batt", [(g("d_batt"), BAT)], -25, 40, "1×", "LiPo 803040", "with JST-PH plug, 2.0 mm", 1.5)
unit = [(g("plate"), MET), (g("d_hill"), MET), (g("d_cell"), W)]
cell(2, 139, "unit", [(fl(n), c) for n, c in (("plate", MET), ("d_hill", MET), ("d_cell", W))], -25, 45, "1×", "Plate with load cell", "from the donor scale, as one unit")
cell(0, 95, "oled", [(fl("d_oled"), PCB)], -25, 45, "1×", "Display 0.91\"", "SSD1306, back side shown", 1.4)
cell(1, 95, "touch", [(moved(keyP, flip=True), PCB), (moved(keyP, (-19, 0, 0), flip=True), PCB)], -25, 45, "2×", "Touch key TTP223", "15 × 11 mm", 1.5)
feet = sorted(g("d_feet").split(only_watertight=False), key=lambda b: b.bounds[0][1]); fc = feet[0].bounds.mean(0)
cell(2, 95, "foot", [(moved(put(feet[0], (-fc[0] + (i % 4)*12, -fc[1] + (i//4)*12, -fc[2])), flip=True), "#777777") for i in range(7)], -20, 40, "7×", "Rubber feet 8 × 3 mm", "self-adhesive", 1.4)
a.text(14, 79, "Screws, true size (print this page at 100 %)", fontsize=12, fontweight="bold", va="top")
for x, k_, n, l in ((28, CSK, "16×", "M2 × 6\ncountersunk\nsteps 4, 14"), (72, H13, "2×", "M2 × 3\nDIN 912\nstep 6"), (116, H2S, "1×", "M2 × 5\nISO 7380\nstep 11"), (160, M3S, "2×", "M3 × 6\nDIN 912\nstep 8")): scr(a, x, 64, *k_, n, l)
a.plot([28, 78], [24, 24], lw=1, color="#111"); [a.plot([28 + i*10]*2, [23, 25], lw=1, color="#111") for i in range(6)]; a.text(80, 24, "50 mm (check with a ruler)", fontsize=8, va="center")

# ================= steps =================
# 1 supports
a, O = half()
P = Pic(a, shot("s1", [(fl("shell"), W), (fl("sup_pla", (0, 0, -34)), NEW), (fl("sup_petg", (0, 0, -34)), PETG)], -25, 38), PX, BOT + O, PWD); num(a, 13, T2 + O, 1)
for x in (-34, 34): arrow(a, P((x, -20, 20)), P((x, -20, 46)))
text(a, 80, T2 + O, ["Turn the shell upside down. Pull all supports straight out.", "Over the two front foot recesses, break them out in pieces.", "One small strip stands on the shelf behind the front wall:", "pull it out towards the back. Clear the screw holes and the seal groove."])
# 2 seal on cover
a, O = half()
P = Pic(a, shot("s2", [(g("cover"), W), (put(g("seal_pressed"), (0, 0, 20)), NEW)], -25, 42), PX, BOT + O, PWD); num(a, 13, T2 + O, 2)
for x, y in ((-48, -17), (48, -17), (-8, 94)): arrow(a, P((x, y, 18)), P((x, y, 4)))
text(a, 80, T2 + O, ["Glue the TPU frame on the cover with a little super glue:", "frame base against the small ridge, lip outwards.", "!No glue on the lip. Leave no gap: this is the seal."])
# 3 display + keys
a, O = half()
off = lambda p, d: np.asarray(p, float) + np.asarray(d, float)
P = Pic(a, shot("s3", [(fl("shell"), W), (moved(keyT, (45, 8, -30), flip=True), NEW), (fl("d_oled"), NEW), (moved(keyP, flip=True), NEW)], -25, 64, (0, 7, -4), 138), PX, BOT + O, PWD); num(a, 13, T2 + O, 3)
cT, cD, cP = keyT.bounds.mean(0), g("d_oled").bounds.mean(0), keyP.bounds.mean(0)
arrow(a, P(F(off(cT, (45, 8, -27)))), P(F(off(cT, (45, 8, -8))))); arrow(a, P(F(off(cT, (45, 0, -4)))), P(F(off(cT, (2, 0, -4)))), rad=0.14)
dot(a, P(F(off(cT, (45, 8, -33)))), 1); dot(a, P(F(off(cD, (-6, 0, 0)))), 2); dot(a, P(F(off(cP, (-7, 3, 0)))), 3)
text(a, 58, T2 + O, ["Solder the wires to the modules first (about 80 mm long, assumed). Put each module in", "through the board bay, move it to the front, then sideways:  1 key T   2 display   3 key P.", "Keys: double-sided tape on the thin skin, sensor side to the skin.", "Display: glass towards the window, pins on the T side. Thin bead of glue round the glass = seal.", "Go straight on with step 4: the clamp presses the glass on the bead."], fs=8.3, dy=4.5)
# 4 display clamp
a, O = half()
P = Pic(a, shot("s_clamp", [(fl("shell"), W), (fl("d_oled"), PCB), (fl("d_touch"), PCB), (fl("clamps", (0, 0, -24)), NEW)] + [(put(s_csk, F((x, -12.2, -36))), MET) for x in CX], -25, 50, (4, 0, 6), 92), PX, BOT + O, PWD); num(a, 13, T2 + O, 4)
for x in CX: dash(a, P(F((x, -12.2, -30))), P(F((x, -12.2, -22.2)))); dash(a, P(F((x, -12.2, -19.4))), P(F((x, -12.2, 4.8))))
bubble(a, 40, 126 + O, *CSK, "2×", "M2 × 6 countersunk")
text(a, 84, T2 + O, ["Put the clamp under the display: the two posts go on the bare ends", "of the display board, the flat side stays on the outside.", "Lead the wires behind the clamp, not under the posts.", "Tighten both screws in turn, gently, until the glass sits firmly.", "!Check from the front: the picture area is centred in the window."], fs=8.3, dy=4.5)
# 5 solder and trim
a, O = half()
P = Pic(a, shot("s4", [(g("d_board"), PCB)], -25, 42), PX - 22, BOT + O, 165); num(a, 13, T2 + O, 5)
for p, d, l in (((17, 36, 9), (-4, 17), "J4"), ((46, 13.7, 7.5), (24, 16), "SW1"), ((44, 3, 6.5), (30, 5), "J1: 4 shell legs")): q = P(p); tag(a, q + d, l, q)
text(a, 58, T2 + O, ["Solder SW1 (flat on the board), J4, and the 4 shell legs of the USB-C socket J1.", "Then cut the leads under the board."])
x0, y0 = 150, 30 + O; a.text(x0, y0 + 27, "Under the board", fontsize=8.5, fontweight="bold")
a.add_patch(Rectangle((x0, y0 + 19), 46, 5, fc=PCB, ec="#111", lw=1))
for x, h, l in ((x0 + 9, 6, "SW1, J4\nmax. 1.0 mm"), (x0 + 33, 3.6, "J1 legs\nmax. 0.6 mm")): a.add_patch(Rectangle((x, y0 + 19 - h), 2.2, h, fc="#bbb", ec="#111", lw=0.8)); a.plot([x - 5, x + 7], [y0 + 19 - h]*2, lw=1.4, color=ACC); a.text(x + 1, y0 + 10, l, fontsize=8, ha="center", va="top")
# 6 sled
a, O = half()
sb = [(put(g("d_board"), (0, 0, 14)), PCB), (g("sled"), NEW)] + [(put(s_h13, (x, y, 31)), MET) for x, y in (H1, H3)]
P = Pic(a, shot("s5", sb, -25, 40), PX, BOT + O, PWD); num(a, 13, T2 + O, 6)
for x, y in (H1, H3): dash(a, P((x, y, 26)), P((x, y, 18.7))); dash(a, P((x, y, 16.6)), P((x, y, 4)))
bubble(a, 40, 126 + O, *H13, "2×", "M2 × 3 DIN 912")
text(a, 84, T2 + O, ["Screw the board on the sled, from the top.", "Use only these two holes. The third one stays free until step 11.", "Tighten gently: only 2 mm of thread in plastic."])
# 7 plate unit
a, O = half()
P = Pic(a, shot("s6", [(g("shell"), W)] + [(put(m, (0, 0, 38)), c) for m, c in unit] + [(tube(smooth([(21 + i*0.8, 44, 46), (22 + i*0.8, 42, 38), (22.4 + i*0.4, 43, 24), (22.6 + i*0.3, 43.6, 14), (23, 43, 8), (23, 41, 7)]), 0.42), c) for i, c in enumerate((RED, BLK, WHT, BLU))], -25, 26), PX, BOT + O, PWD); num(a, 13, T2 + O, 7)
for x in (-52, 52): arrow(a, P((x, 0, 48)), P((x, 0, 20)))
text(a, 58, T2 + O, ["Right side up. Thread the 4 cell wires through the hole into the board bay, one by one.", "Then lower the plate with the cell straight down into the shell.", "Do not pinch the wires, do not pull on them."])
# 8 cell screws + shims
a, O = half()
s7 = [(fl("shell"), W), (fl("plate"), MET), (fl("d_cell"), MET), (moved(shims(), flip=True), NEW), (fl("d_oled"), PCB), (fl("d_touch"), PCB), (fl("clamps"), PETG)]
P = Pic(a, shot("s7", s7 + [(put(s_m3, F((x, y, -22))), NEW) for x, y in M3] + flw(cellwires((24, 24, -8))), -25, 50), PX, BOT + O, PWD); num(a, 13, T2 + O, 8)
for x, y in M3: dash(a, P(F((x, y, -13))), P(F((x, y, 1.5))))
bubble(a, 32, 126 + O, *M3S, "2×", "M3 × 6 DIN 912")
for p, d, l in (((-57, 60, 11), (17, 4), "card"), ((57, 72, 11), (-17, 6), "card"), ((-20, 107, 11), (17, 0), "card"), ((23.5, 39, 6), (-42, -20), "hot glue")): q = P(F(p)); tag(a, q + d, l, q)
text(a, 71, T2 + O, ["!Before you turn it over, push card (max. 1.9 mm thick) into the gap on 3 sides.", "It carries the load while you press from below. Without it, you press on the", "500 g load cell and can damage it. Turn over on a soft cloth.", "M3 screws: about 0.3 Nm, tighten once more after a day.", "Then close the wire hole from the bay side with hot glue, max. 1 mm high."], fs=8.3, dy=4.5)
# 9 wiring
a, O = half()
P = Pic(a, shot("s8", [(g("d_board"), PCB), (g("sled"), PETG)], 0, 90, (30, 13.4, 5), 104), 24, 32 + O, 162); num(a, 13, T2 + O, 9)
text(a, 58, T2 + O, ["Solder the wires to the pads (board seen from above).", "Go by the names printed on the board and on the modules, not by the wire colour."])
def pads(lst, side, x, title, ys):
    ys = [y + O for y in ys]
    a.text(x, ys[0] + 6, title, fontsize=8.8, fontweight="bold", ha="left" if side > 0 else "right")
    for (l, p, c), y in zip(lst, ys):
        q = P((p[0], p[1], 9)); a.plot([x - side*1.5, q[0]], [y, q[1]], lw=2.6, color="#111", zorder=6); a.plot([x - side*1.5, q[0]], [y, q[1]], lw=1.7, color=c, zorder=6.1)
        a.add_patch(Circle(q, 1.0, fc=c, ec="#111", lw=0.8, zorder=7)); a.text(x, y, l, fontsize=7.8, ha="left" if side > 0 else "right", va="center", zorder=8)
GRN, YEL = "#3f9b57", "#e7b416"
pads([("E+  red", (10.8, 28.31), RED), ("E−  black", (10.8, 25.77), BLK), ("A−  white", (10.8, 23.23), WHT), ("A+  blue", (10.8, 20.69), BLU)], -1, 42, "J8 load cell", (110, 104, 98, 92))
pads([("TARE = I/O", (18.84, 8.7), YEL), ("G", (16.3, 8.7), BLK), ("VCC", (13.76, 8.7), RED)], -1, 42, "J6 key T", (78, 72, 66))
pads([("SCL", (45.95, 28.51), YEL), ("SDA", (45.95, 25.97), GRN), ("G", (45.95, 23.43), BLK), ("VCC", (45.95, 20.89), RED)], 1, 166, "J5 display", (112, 106, 100, 94))
pads([("VCC", (41.81, -5.85), RED), ("G", (44.35, -5.85), BLK), ("PWR = I/O", (46.89, -5.85), YEL)], 1, 166, "J7 key P", (62, 56, 50))
text(a, 14, 30 + O, ["Cell colours: only blue = A+ is documented for this cell; red, black and white are the usual convention, so check them on the bench.",
                 "Keep the wires off the antenna (front), the hole at the right rear and J4, and out of the area under the left board edge (the cover ribs go there)."], fs=7.4, dy=3.8)
# 10 slide in
a, O = half()
ins = (-6.1, -1.5, -26)
P = Pic(a, shot("s9", [(fl("shell"), W), (fl("d_oled"), PCB), (fl("d_touch"), PCB), (fl("clamps"), PETG), (fl("d_board", ins), PCB), (fl("sled", ins), NEW)], -25, 50, (0, 22, 0), 150), PX, BOT + O, PWD); num(a, 13, T2 + O, 10)
arrow(a, P(F((-1, 14, -24))), P(F((-1, 14, -6)))); dot(a, P(F((-1, 14, -28))), 1)
q = P(F((24, 14, -26))); e = lambda d: (P(F((24 + d[0], 14 + d[1], -26))) - q)
a.add_patch(FancyBboxPatch((41, 126 + O), 44, 25, boxstyle="round,pad=0,rounding_size=4", fc="white", ec="#111", lw=1.1, zorder=7))
u = e((0, 10)); u = u/(np.linalg.norm(u) + 1e-9)*10; v = e((10, 0)); v = v/(np.linalg.norm(v) + 1e-9)*14
dot(a, (46.5, 146 + O), 2, 2.6); arrow(a, (56, 133.5 + O), (56 + u[0], 133.5 + O + u[1]), z=9); a.text(53, 128 + O, "1.5 mm", fontsize=7.5, zorder=9, ha="center")
dot(a, (65, 146 + O), 3, 2.6); arrow(a, (82, 141 + O), (82 + v[0], 141 + O + v[1]), z=9); a.text(74, 128 + O, "6.1 mm", fontsize=7.5, zorder=9, ha="center")
text(a, 90, T2 + O, ["The shell stays upside down. Fold the wires beside the board.", "1  Lower the board into the bay, a little inwards and towards the front.", "2  Move it back.   3  Move it towards the outer wall: USB-C goes into its", "hole and the switch lever through its slot.", "!Hold it flat and use no force. If it sticks, go back and look."], fs=8.3, dy=4.5)
# 11 H2
a, O = half()
sin = [(fl("shell"), W), (fl("d_oled"), PCB), (fl("d_touch"), PCB), (fl("clamps"), PETG), (fl("d_board"), PCB), (fl("sled"), PETG)]
P = Pic(a, shot("s10", sin + [(put(s_h2, F((*H2, -16))), NEW)], -40, 45, (-26, 17, -4), 92), PX, BOT + O, PWD); num(a, 13, T2 + O, 11)
dash(a, P(F((*H2, -9.5))), P(F((*H2, 2.5)))); bubble(a, 44, 126 + O, *H2S, "1×", "M2 × 5 ISO 7380")
text(a, 84, T2 + O, ["This screw pulls the board up by 0.2 mm and holds it against the USB plug.", "Test: plug in a USB cable. It must go in fully, and the board must not move.", "Unplug it again."])
# 12 battery: J4 opens towards the outer wall; the wires come from the channel behind the board
a, O = half()
wr = lambda c, o: (tube(smooth([(33, 80 + o, -16), (36.5, 78 + o, -17), (37.5 + o*.5, 68, -12), (36 + o*.6, 55, 0), (32 + o*.6, 45, 6), (28, 38 + o*.6, 7), (23, 36.5 + o*.6, 7)]), 0.6), c)
P = Pic(a, shot("s11", sin + [(fl("d_batt", (0, 0, -24)), NEW)] + flw([wr(RED, -1), wr(BLK, 1)]), -25, 48), PX, BOT + O, PWD); num(a, 13, T2 + O, 12)
arrow(a, P(F((-12, 58, -22))), P(F((-12, 58, -4)))); warn(a, 42, 142 + O, 8); q = P(F((25, 39.5, 3))); tag(a, q + [-58, -8], "J4, under the board", q)
text(a, 54, T2 + O, ["!Switch off, USB unplugged. Check the polarity first: + is the J4 pin nearer to the front", "!(marked + on the board). A wrong plug can cause a fire.", "Plug into J4 with tweezers, through the channel behind the board. Lay the battery flat, wires in", "the slot beside it. Switch on for a short test before you close the cover.", "!Access to J4 is not checked. If it does not work in the dry fit: plug in before step 10."], fs=8.3, dy=4.5)
# 13 cover
a, O = half()
full = sin + [(fl("d_batt"), BAT)]
def tilt(ms, ang=16):
    T = trimesh.transformations.rotation_matrix(np.radians(-ang), [1, 0, 0], [0, -18, 1.0]); o = []
    for m in ms: m = m.copy(); m.apply_transform(T); o.append(moved(m, flip=True))
    return o
cv = tilt([g("cover"), g("seal_pressed")])
if cv[0].bounds[1][2] < 5: cv = tilt([g("cover"), g("seal_pressed")], -16)
P = Pic(a, shot("s12", full + [(cv[0], NEW), (cv[1], TPU)], -62, 20), PX, BOT + O, PWD); num(a, 13, T2 + O, 13)
top = cv[0].vertices[cv[0].vertices[:, 1] > 90].mean(0); r0 = P(top + [0, 6, 0]) + [-8, 4]; r1 = P(np.array([top[0], 101, 3])); arrow(a, r0, r1, rad=0.25)
dot(a, P((-20, -21, 2)) + [0, -5], 1); dot(a, r0 + [0, 4], 2)
text(a, 58, T2 + O, ["1  Push the 6 tabs into the slots in the front wall.", "2  Swing the cover down. Guide the TPU lip in all round with a flat plastic tool.", "!No wire on the edge. The cover must lie flush."])
# 14 screws
a, O = half()
clo = [(fl("shell"), W), (fl("cover"), "#eef0f2")]
P = Pic(a, shot("s13", clo + [(put(s_csk, F((x, y, -12))), NEW) for x, y in CS], -25, 50), PX, BOT + O, PWD); num(a, 13, T2 + O, 14)
for x, y in CS: dash(a, P(F((x, y, -5.8))), P(F((x, y, 0))))
bubble(a, 44, 126 + O, *CSK, "14×", "M2 × 6 countersunk")
text(a, 84, T2 + O, ["Start all 14 screws with a few turns, then tighten them", "crosswise and gently. No screw head may stand out."])
# 15 feet
a, O = half()
P = Pic(a, shot("s14", clo + [(put(s_csk, F((x, y, 0.2))), MET) for x, y in CS] + [(fl("d_feet", (0, 0, -14)), NEW)], -25, 50), PX, BOT + O, PWD); num(a, 13, T2 + O, 15)
for b_ in feet:
    x, y = b_.bounds.mean(0)[:2]; dash(a, P(F((x, y, -12.6))), P(F((x, y, 0))))
a.text(48, T2 + O - 1, "7×", fontsize=20, fontweight="bold", va="top"); text(a, 84, T2 + O, ["Clean the 7 round recesses, peel off the foil,", "press one foot into each recess."])
# 16 bezel
a, O = half()
P = Pic(a, shot("s15", [(g("shell"), W), (g("plate"), MET), (put(g("bezel"), (0, 0, 22)), DARK), (put(g("inlay"), (0, 0, 22)), W), (shims(), NEW), (g("d_oled"), GLASS)], -20, 42), PX, BOT + O, PWD); num(a, 13, T2 + O, 16)
for x in (-48, 48): arrow(a, P((x, -14, 31)), P((x, -14, 17)))
for p, q in (((-60, 55, 11), (-78, 55, 11)), ((60, 66, 11), (78, 66, 11)), ((10, 110, 11), (10, 122, 11))): arrow(a, P(p), P(q))
text(a, 58, T2 + O, ["Right side up. Put thin double-sided tape on the back of the bezel, not over the window.", "Press the bezel into its recess while the cards are still in.", "Then pull out the 3 cards. The plate must move freely all round."])
# 17 check (whole page)
a, O = half()
P = Pic(a, shot("s16", whole, -28, 40), PX, BOT + O, PWD); num(a, 13, T2 + O, 17)
for p, d, l in (((-31, -11, 14), (-28, -12), "T: tare"), ((41, -10, 14), (22, -14), "P: sleep / wake")): q = P(p); tag(a, q + d, l, q)
a.text(20, 143, "Final check", fontsize=14, fontweight="bold")
for i, l in enumerate(["Stands flat on all 7 feet", "2 mm gap under the plate edge", "Both keys react, display is lit", "Tare, then check a known weight", "GaggiMate connects", "USB-C charges the battery"]): a.add_patch(Rectangle((20, 130 - i*10), 5, 5, fc="white", ec="#111", lw=1)); a.text(29, 132.5 - i*10, l, fontsize=10.5, va="center")
a.text(112, 143, "Not finished yet", fontsize=14, fontweight="bold")
text(a, 112, 135, ["USB-C socket and switch lever: cap and boot are", "not designed, so both openings are not water-tight.", "", "Load cell: no overload stop in this version,", "so do not press on the plate.", "", "Firmware: the display picture must be turned by 180°."], fs=9.5, dy=5.6)

if JOB: sys.exit()
out = os.path.join(ROOT, "ASSEMBLY_GUIDE.pdf"); os.makedirs(os.path.join(ROOT, "img", "guide"), exist_ok=True)
with PdfPages(out, metadata={"Title": "GRIND ZERO assembly guide, flat front panel (PoC)", "Author": "DrLocke"}) as pdf:
    for i, f in enumerate(pages): pdf.savefig(f, dpi=220); f.savefig(os.path.join(ROOT, "img", "guide", f"page_{i+1:02d}.png"), dpi=110)
print("pages", len(pages))
