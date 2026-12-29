"""Rendering and page helpers of the flat2 assembly guide (taken from ../../tools/make_guide.py, which belongs to the first design)."""
import sys, os, hashlib, pickle, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, FancyBboxPatch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
from lineart import Shot, moved, tube, smooth, screw, view_matrix
CACHE = os.path.join(sys.argv[1], "guide_cache"); os.makedirs(CACHE, exist_ok=True)
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "pdf.fonttype": 42})
ACC = "#d2301f"
JOB = os.environ.get("GUIDE_JOB"); _n = [0]
class Blank:
    size = (15, 10); img = np.ones((10, 15, 3)); px = staticmethod(lambda p: np.array([7., 5.]))
def shot(name, scene, az, el, centre=None, width=None, size=(1500, 825), fit=None, pad=1.04, **k):
    """centre None: frame the whole scene (or the meshes in fit)"""
    if centre is None:

        R = view_matrix(az, el); q = np.vstack([m.vertices @ R.T for m in (fit or [m for m, c in scene])]); lo, hi = q.min(0), q.max(0)
        centre = tuple((R.T @ ((lo + hi)/2)).round(3)); width = round(float(max(hi[0] - lo[0], (hi[1] - lo[1])*size[0]/size[1])*pad), 3)
    a = (az, el, centre, width); k["size"] = size; _n[0] += 1        # counted before the cache, so all jobs split alike
    h = hashlib.md5(repr((a, sorted(k.items()), [(c, m.vertices.shape, m.vertices.sum(0).round(3).tolist(), m.vertices.std(0).round(3).tolist()) for m, c in scene])).encode()).hexdigest()[:12]
    f = os.path.join(CACHE, f"{name}_{h}.pkl")
    if os.path.exists(f):
        s = Shot.__new__(Shot); s.img, s.size, s.a = pickle.load(open(f, "rb"))

        az, el, c, wd = s.a; R = view_matrix(az, el); c = R @ np.asarray(c, float); q = s.size[0]/wd
        s.f = lambda p: np.array([(R[0] @ p - c[0])*q + s.size[0]/2, s.size[1]/2 - (R[1] @ p - c[1])*q]); return s
    if JOB and _n[0] % int(JOB.split("/")[1]) != int(JOB.split("/")[0]): return Blank()
    s = Shot(scene, *a, **k); s.a = a[:4]; pickle.dump((s.img, s.size, s.a), open(f"{f}.{os.getpid()}", "wb")); os.replace(f"{f}.{os.getpid()}", f); print("rendered", name, flush=True); return s

# --- page helpers (axes in page mm, A4 portrait) ------------------------
PW, PH = 210, 297; pages = []
def page():
    f = plt.figure(figsize=(PW/25.4, PH/25.4)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, PW); a.set_ylim(0, PH); a.axis("off"); pages.append(f)
    if len(pages) > 1: a.text(PW/2, 8, str(len(pages)), ha="center", va="center", fontsize=9, color="#555")
    a.text(12, 8, "GRIND ZERO · flat2", fontsize=7, color="#888", va="center"); return a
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
CSK6 = ("csk", 2, 6, 3.8, 0); CSK4 = ("csk", 2, 4, 3.8, 0); H13 = ("cap", 2, 3, 3.8, 2); M3S = ("cap", 3, 6, 5.5, 3)
PX, PWD = 14, 182                       # two steps per page: text band 24 mm, picture 100 mm, one note line
BOT = 25; T2 = 151   # lower half; the upper half is O = 137 higher
def rule(a): a.plot([12, PW - 12], [154, 154], lw=0.7, color="#bbb")
_h = [0]
def half():
    """next half page: (axes, y offset)"""
    _h[0] += 1
    if _h[0] % 2: _h.append(page()); rule(_h[-1]); return _h[-1], 137
    return _h[-1], 0
