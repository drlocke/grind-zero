"""Small line-art renderer for the assembly guide (numpy only): orthographic z-buffer, then ink lines where the part, the
surface direction or the depth changes. Scene = list of (mesh, colour); camera = azimuth / elevation in degrees."""
import numpy as np, trimesh
from scipy import ndimage as ndi

def view_matrix(az, el):
    a, e = np.radians(az), np.radians(el)
    right = np.array([np.cos(a), np.sin(a), 0]); fwd = np.array([-np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), -np.sin(e)])
    return np.array([right, np.cross(right, fwd), fwd])          # rows: screen x, screen y (up), depth (away)

class Shot:
    """render(scene, az, el, centre, width_mm, (w, h) px) -> .img (h, w, 3) and .px(point) for overlays"""
    def __init__(self, scene, az, el, centre, width, size=(1500, 1000), ss=2, lw=1.0):
        W, H = size[0]*ss, size[1]*ss; R = view_matrix(az, el); k = W/width; c = R @ np.asarray(centre, float)
        self.f = lambda p: np.array([(R[0] @ p - c[0])*k + W/2, H/2 - (R[1] @ p - c[1])*k])/ss
        self.size = size
        tris, pid, cols = [], [], []
        for i, (m, col) in enumerate(scene):
            t = m.triangles @ R.T; tris.append(t); pid.append(np.full(len(t), i)); cols.append(col)
        t = np.concatenate(tris); pid = np.concatenate(pid)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-9
        t, pid, n = t[ok], pid[ok], n[ok]/ln[ok, None]; n[n[:, 2] > 0] *= -1        # towards the viewer
        X = np.stack([(t[..., 0] - c[0])*k + W/2, H/2 - (t[..., 1] - c[1])*k], -1); Z = t[..., 2]
        lo = np.floor(X.min(1)).astype(int); hi = np.ceil(X.max(1)).astype(int)
        ok = (hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < W) & (lo[:, 1] < H); X, Z, lo, hi, n, pid = X[ok], Z[ok], lo[ok], hi[ok], n[ok], pid[ok]
        den = (X[:, 1, 0]-X[:, 0, 0])*(X[:, 2, 1]-X[:, 0, 1]) - (X[:, 2, 0]-X[:, 0, 0])*(X[:, 1, 1]-X[:, 0, 1])
        zb = np.full(W*H, np.inf); tb = np.full(W*H, -1)
        def put(ix, gx, gy):
            x0, y0 = X[ix, 0, 0][:, None], X[ix, 0, 1][:, None]; d = den[ix][:, None]
            b = ((gx-x0)*(X[ix, 2, 1][:, None]-y0) - (X[ix, 2, 0][:, None]-x0)*(gy-y0))/d
            g = ((X[ix, 1, 0][:, None]-x0)*(gy-y0) - (gx-x0)*(X[ix, 1, 1][:, None]-y0))/d
            z = Z[ix, 0][:, None]*(1-b-g) + Z[ix, 1][:, None]*b + Z[ix, 2][:, None]*g
            m = (b >= -1e-6) & (g >= -1e-6) & (b+g <= 1+1e-6) & (gx >= 0) & (gx < W) & (gy >= 0) & (gy < H)
            f = (gy*W + gx)[m]; zz = z[m]; ti = np.broadcast_to(ix[:, None], m.shape)[m]
            np.minimum.at(zb, f, zz); win = zz == zb[f]; tb[f[win]] = ti[win]
        size_ = (hi - lo).max(1); good = np.abs(den) > 1e-9; prev = -1
        for s in (3, 6, 12, 24, 48, 96):
            idx = np.where(good & (size_ > prev) & (size_ <= s))[0]; prev = s
            oy, ox = np.mgrid[0:s+1, 0:s+1]; ox, oy = ox.ravel(), oy.ravel(); ch = max(1, 3_000_000//len(ox))
            for a in range(0, len(idx), ch):
                ix = idx[a:a+ch]; put(ix, lo[ix, 0][:, None] + ox, lo[ix, 1][:, None] + oy)
        for i in np.where(good & (size_ > 96))[0]:
            x0, y0 = np.maximum(lo[i], 0); x1, y1 = min(hi[i, 0], W-1), min(hi[i, 1], H-1)
            gy, gx = np.mgrid[y0:y1+1, x0:x1+1]; put(np.array([i]), gx.ravel()[None], gy.ravel()[None])
        zb, tb = zb.reshape(H, W), tb.reshape(H, W); hit = tb >= 0
        N = np.where(hit[..., None], n[tb], 0.0); P = np.where(hit, pid[tb], -1)
        with np.errstate(all="ignore"):
            gxz = np.where(hit, -N[..., 0]/np.minimum(N[..., 2], -0.08), 0)/k; gyz = np.where(hit, N[..., 1]/np.minimum(N[..., 2], -0.08), 0)/k
        zz = np.where(hit, zb, 1e6); thick = np.zeros((H, W), bool); thin = np.zeros((H, W), bool)
        for ax, sl in ((1, gxz), (0, gyz)):
            a = [slice(None)]*2; b = [slice(None)]*2; a[ax] = slice(None, -1); b[ax] = slice(1, None); a, b = tuple(a), tuple(b)
            thick[a] |= P[a] != P[b]
            dz = zz[b] - zz[a]; jump = (np.abs(dz - sl[a]) > 0.3) & (np.abs(dz - sl[b]) > 0.3); both = hit[a] & hit[b]
            thin[a] |= both & (((N[a]*N[b]).sum(-1) < np.cos(np.radians(26))) | jump)
        L = np.array([-0.35, 0.75, -0.55]); L /= np.linalg.norm(L); sh = 0.80 + 0.20*np.clip(N @ L, 0, 1)
        C = np.array([[int(c_[i:i+2], 16)/255 for i in (1, 3, 5)] for c_ in cols] + [[1, 1, 1]])
        img = C[P]*np.where(hit, sh, 1.0)[..., None]
        r1, r2 = lw*ss*0.55, lw*ss*1.0
        d1 = ndi.distance_transform_edt(~thin) if thin.any() else np.full((H, W), 99.); d2 = ndi.distance_transform_edt(~thick) if thick.any() else np.full((H, W), 99.)
        img[(d1 <= r1)] = 0.25; img[(d2 <= r2)] = 0.05
        self.img = img.reshape(size[1], ss, size[0], ss, 3).mean((1, 3))
    def px(self, p): return self.f(np.asarray(p, float))

def moved(m, d=(0, 0, 0), flip=False):
    m = m.copy(); m.apply_translation(d)
    if flip: m.vertices = m.vertices*np.array([-1, 1, -1])       # upside down, front still towards the viewer
    return m
def tube(pts, r=0.45, n=10):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        out.append(trimesh.creation.cylinder(radius=r, segment=[a, b], sections=n)); out.append(trimesh.creation.icosphere(1, r).apply_translation(b))
    return trimesh.util.concatenate(out)
def smooth(pts, n=10):
    p = np.asarray(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(p)-2):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5*((2*p[i]) + (p[i+1]-p[i-1])*t + (2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t + (3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    return np.array(out + [p[-2]])
def screw(d, l, kind, dk, k):
    """head top at z 0, shank towards -z; kind cap | csk | button"""
    s = trimesh.creation.cylinder(radius=d/2, height=l, sections=24)
    if kind == "csk":
        s.apply_translation([0, 0, -l/2]); h = trimesh.creation.revolve([[0, 0], [dk/2, 0], [d/2, -(dk-d)/2], [0, -(dk-d)/2]][::-1], sections=32)
    else:
        s.apply_translation([0, 0, -k - l/2]); h = trimesh.creation.cylinder(radius=dk/2, height=k, sections=32); h.apply_translation([0, 0, -k/2])
    hx = trimesh.creation.cylinder(radius=d*0.42, height=0.05, sections=6); hx.apply_translation([0, 0, 0.03])
    return trimesh.util.concatenate([s, h, hx])
