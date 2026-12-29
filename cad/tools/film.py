"""Product film: cad/tools/film.py <work dir> [--stills t t ...] [--fps n]
Every picture comes from tools/render.cpp, the display shows frames recorded from the running firmware (web/media/display.json,
see firmware/host/record.cpp). Writes web/media/film.mp4, film.webp (first picture) and docs/img/film.webp (preview for the README).
Needs a C++ compiler, OpenSCAD, Pillow and ffmpeg."""
import base64, json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from render_models import CAD, FLAT2, HERO, HERE, ROOT, SCHEMES, W, backdrop, build, mesh, part, render, split_lever

SIZE, FPS, SPP = (1280, 720), int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 24, 64
_, SH, BZ, IL = SCHEMES["copper"]; INK, COPPER = (38, 35, 33), (176, 92, 44)
END = 21.0

# ---------------------------------------------------------------- cup and coffee
def revolve(name, prof, n=96):
    """Closed ring of the profile [(r, z)] round the z axis."""
    V = [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for i in range(n) for r, z in prof]; m = len(prof); F = []
    for i in range(n):
        for k in range(m):
            a, b, c, d = i*m + k, ((i + 1) % n)*m + k, ((i + 1) % n)*m + (k + 1) % m, i*m + (k + 1) % m; F += [(a, b, c), (a, c, d)]
    f = f"{W}/parts/{name}.off"; open(f, "w").write(f"OFF\n{len(V)} {len(F)} 0\n" + "".join("%.4f %.4f %.4f\n" % v for v in V) + "".join("3 %d %d %d\n" % t for t in F)); return f
R_IN = lambda z: 15.5 + 11*math.sin(min(1, max(0, (z - 4)/42))*math.pi/2)**0.8      # inside of the cup
def cup():
    z = [4 + 45*i/24 for i in range(25)]; T = z[-1]; R = R_IN(T); lip = [(R + 1.3 - 1.3*math.cos(a), T + 1.3*math.sin(a)) for a in [math.pi*i/12 for i in range(13)]]   # inside to outside
    body = revolve("cup_out", [(0.01, 1.2), (13.5, 1.2), (14, 0), (16.5, 0), (17.9, 3)] + [(R_IN(h) + 2.6, h) for h in z[1:]] + lip[8:][::-1][1:] + [(R_IN(h) + 1.4, h) for h in z[::-1]] + [(0.01, 2.6)])
    liner = revolve("cup_in", [(0.01, 4), (R_IN(4) - 2, 4)] + [(R_IN(h), h) for h in z[1:]] + lip[1:9] + [(R_IN(h) + 1.3, h) for h in z[:0:-1]] + [(R_IN(4), 3), (0.01, 3)])
    V, F, n, m = [], [], 40, 16                                            # handle
    for i in range(n + 1):
        a = math.radians(-105 + 210*i/n); h = 28 + 12.5*math.sin(a); c = (R_IN(h) + 2.2 + 15*(math.cos(a) + 0.2588)/1.2588, h); d = (math.cos(a), math.sin(a))
        for k in range(m): b = 2*math.pi*k/m; r = 2.6*math.cos(b); V.append((c[0] + d[0]*r, 3.6*math.sin(b), c[1] + d[1]*r))
    for i in range(n):
        for k in range(m): a, b, c, d = i*m + k, i*m + (k + 1) % m, (i + 1)*m + (k + 1) % m, (i + 1)*m + k; F += [(a, b, c), (a, c, d)]
    f = f"{W}/parts/cup_handle.off"; open(f, "w").write(f"OFF\n{len(V)} {len(F)} 0\n" + "".join("%.4f %.4f %.4f\n" % v for v in V) + "".join("3 %d %d %d\n" % t for t in F))
    return body, liner, f
def level(ml):
    z, v = 4.0, 0.0
    while v < ml*1000 and z < 46: v += math.pi*R_IN(z)**2*0.05; z += 0.05
    return z

# ---------------------------------------------------------------- time
def ease(a, b, t): x = min(1, max(0, (t - a)/(b - a))); return x*x*x*(x*(6*x - 15) + 10)
def path(keys, t):
    """Values between (time, values): soft start and stop at every key."""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b: k = ease(a, b, t); return [x + (y - x)*k for x, y in zip(p, q)]
    return keys[-1][1]
#        time   centre x, y, z     tilt  turn  distance
CAMERA = [(0.0, (0, -10.5, 12,      27, -16, 118)), (2.7, (0, -10.5, 12,   30, -8, 128)), (4.5, (-34, 38, 4, 45, -26, 440)), (6.0, (-34, 38, 4, 45, -24, 440)),
          (7.7, (12, 40, 62,       63, -38, 760)), (10.2, (12, 40, 62,     62, -22, 760)), (12.0, (-34, 36, 20, 42, 12, 455)), (12.6, (-34, 36, 20, 42, 12, 455)), (18.3, (-32, 36, 22, 39, -10, 410)), (END, (-34, 40, 18, 42, -25, 470))]
LIFT = {"bottom": 0, "feet": 0, "board": 38, "batt": 38, "cell": 38, "oled": 78, "shell": 78, "tpu": 78, "bezel": 106, "plate": 134}
def lift(n, t):
    d = 0.35*(1 - LIFT[n]/134)
    return LIFT[n]*(ease(6.0 + d*0.6, 7.5 + d, t) - ease(10.0 + d, 11.4 + d*0.6, t))

CLIPS = {}
for n, c in json.load(open(ROOT + "/web/media/display.json")).items():
    raw, last, L = base64.b64decode(c["f"]), bytes(512), []
    for i in range(len(c["t"]) - 1): last = bytes(a ^ b for a, b in zip(last, raw[512*i:512*i + 512])); L.append(last)
    CLIPS[n] = (c["t"], L)
def clip(n, ms): T, L = CLIPS[n]; i = max([k for k in range(len(L)) if T[k] <= ms] or [0]); return ["".join(str(L[i][x + (y//8)*128] >> (y % 8) & 1) for x in range(128)) for y in range(32)]
# the shot, story of host/record.cpp: recording starts at 3.5 s and runs 3 x as fast; cup on at 4.5 s, tare 6.5 s, coffee 9 to 33 s
SHOT0, POUR = 12.35, lambda s: SHOT0 + (s - 4.5)/3/1.45
def story(t): return 4.5 + (t - SHOT0)*3*1.45
def poured(s):
    if s < 9: return 0
    b = min(s, 33) - 9; q = 1.519; g = q*b*b/4 if b < 2 else q*(b - 1)
    if s > 33: d = min(s - 33, 4); g += q*0.35*(d - d*d/8)
    return g
def display(t):
    if t < 0.35: return ["0"*128]*32
    if t < 6: return clip("boot", (t - 0.35)*1000*0.62)
    if t < SHOT0: return clip("boot", 1e9)
    T = CLIPS["shot"][0]; ms = (story(t) - 3.5)*1000/3
    return clip("shot", ms if ms < T[-1] - 4600 else T[-1] - 4600 + (t - (SHOT0 + ((T[-1] - 4600)*3/1000 - 1.0)/3/1.45))*1000)

# ---------------------------------------------------------------- pictures
def F(n, s): return ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", s, index={"r": 0, "b": 1, "m": 10}[n])
def text(im, xy, s, f, col, a):
    if a <= 0: return
    o = Image.new("RGBA", im.size, (*col, 0)); ImageDraw.Draw(o).text(xy, s, font=f, fill=(*col, round(255*a))); im.alpha_composite(o)
def fade(t, a, b): return min(ease(a, a + 0.5, t), 1 - ease(b - 0.4, b, t))
def project(p, cam):
    (cx, cy, cz, tl, tn, dist), D = cam, math.pi/180; T, U = tl*D, tn*D; b = (math.sin(T)*math.sin(U), -math.sin(T)*math.cos(U), math.cos(T)); r = (math.cos(U), math.sin(U), 0)
    u = (b[1]*r[2] - b[2]*r[1], b[2]*r[0] - b[0]*r[2], b[0]*r[1] - b[1]*r[0]); q = [p[0] - cx, p[1] - cy, p[2] - cz]; dot = lambda a: sum(x*y for x, y in zip(a, q))
    k = SIZE[1]/2/math.tan(HERO[6]*D/2)/(dist - dot(b)); return SIZE[0]/2 + dot(r)*k, SIZE[1]/2 - dot(u)*k
LABELS = [("plate", (50, 50, 12.5), "Weighing plate", "1.7 mm aluminium, from a pocket scale"), ("bezel", (48.7, -10, 13.6), "Bezel", "own colour, glued in or printed in place"),
          ("shell", (50.4, -10, 6), "Body", "PLA, block under the load cell PETG"), ("batt", (45, 20, 5), "Board C, load cell, battery", "side by side under the plate"), ("bottom", (48.3, 40, 1), "Bottom plate", "sixteen screws, ten feet")]
def picture(i, t):
    cam = path(CAMERA, t); L = []; at = lambda n: (0, 0, lift(n, t)); add = lambda n, *a, **k: L.append(mesh(*a, at=at(n), **k)); lever, pcb = split_lever()
    add("shell", part(FLAT2, "shell"), SH); add("bottom", part(FLAT2, "bottom"), SH); add("feet", part(FLAT2, "d_feet"), "1a1a1a", 0.8); add("bezel", part(FLAT2, "bezel_mc"), BZ, 0.5); add("bezel", part(FLAT2, "inlay"), IL, 0.5)
    add("plate", part(FLAT2, "d_plate"), "c4c6c9", 0.5, 1, 1); add("oled", part(FLAT2, "d_oled"), "050608", 0.12); add("board", pcb, "1f5a36", 0.5); add("board", lever, "151515", 0.4)
    add("batt", part(FLAT2, "d_batt"), "b9bcc0", 0.42); add("cell", part(FLAT2, "d_cell"), "a9adb2", 0.4, 1)
    for n in ("stopper", "slider"): add("tpu", f"{HERE}/in_place/flat2_tpu_{n}.off", SH, 0.65)
    s = story(t); g = poured(s) if t > SHOT0 else 0
    if t > 11.2:                                                          # cup comes down, coffee runs
        x, y, z = 0, 52, 14.1 + 190*(1 - ease(11.2, SHOT0, t))**1.2; body, liner, handle = cup(); turn = (0, 0, 28)
        for f, c, r in ((body, "141414", 0.32), (handle, "141414", 0.32), (liner, "efe9df", 0.35)): L.append(mesh(f, c, r, at=(x, y, z), turn=turn))
        if g > 0.05: h = level(g*1.12); L.append(mesh(revolve(f"crema_{i}", [(0.01, h - 0.5), (R_IN(h) + 0.05, h - 0.5), (R_IN(h) + 0.05, h), (0.01, h)], 64), "b9783f" if g > 3 else "8a5226", 0.3, at=(x, y, z)))
        t0, t1 = POUR(8.6), POUR(33.6); top, low = 330 - 300*max(0, (t - t1)/0.35)**2, 330 - 330*min(1, max(0, (t - t0)/0.35))**2; low = max(low, level(g*1.12) - 0.4)
        if t > t0 and top > low + 1:
            for k, dx in enumerate((-6, 6)): w = 1.25 + 0.12*math.sin(40*t + 2*k); L.append(mesh(revolve(f"stream_{i}_{k}", [(0.01, low), (w*0.72, low), (w, top), (0.01, top)], 20), "4a2510", 0.18, at=(x + dx, y, z)))
    rows = display(t); f = f"{W}/film/screen_{i}.txt"; open(f, "w").write("\n".join(rows)); L.append(f"screen {f} -11.19 -13.19 11.19 -7.61 {12.25 + lift('oled', t)} dff1ff 2.6")
    im = backdrop(render(f"film/f{i:04}", L, (*cam, HERO[6]), SIZE, SPP, denoise=True)).convert("RGBA")
    for n in (f"crema_{i}", f"stream_{i}_0", f"stream_{i}_1"):
        if os.path.exists(f"{W}/parts/{n}.off"): os.remove(f"{W}/parts/{n}.off")
    a = fade(t, 4.0, 6.3); text(im, (64, 56), "Grind Zero", F("b", 60), INK, a); text(im, (66, 130), "A flat espresso scale", F("r", 27), INK, a); text(im, (66, 164), "you build yourself", F("r", 27), INK, a)
    P = [project((p[0], p[1], p[2] + lift(n, t)), cam) for n, p, _, _ in LABELS]; Y = [P[0][1]]            # names of the layers, at least 58 px apart
    for q in P[1:]: Y.append(max(q[1], Y[-1] + 58))
    for k, ((x, y), Yk, (_, _, head, sub)) in enumerate(zip(P, Y, LABELS)):
        a = fade(t, 7.5 + 0.12*k, 10.1); X = 900; c = (*COPPER, round(255*a))
        if a > 0:
            o = Image.new("RGBA", im.size, (*COPPER, 0)); d = ImageDraw.Draw(o); d.line([(x, y), (X - 50, Yk), (X - 14, Yk)], fill=c, width=2); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=c); im.alpha_composite(o)
            text(im, (X, Yk - 17), head, F("b", 23), INK, a); text(im, (X, Yk + 11), sub, F("r", 17), (96, 90, 85), a)
    a = fade(t, 12.8, 18.1); text(im, (64, 56), "Watches the shot", F("b", 44), INK, a); text(im, (66, 112), "Timer starts with the first drops.", F("r", 25), INK, a); text(im, (66, 144), "0.01 g, 90 readings a second.", F("r", 25), INK, a)
    a = ease(18.3, 18.9, t); text(im, (64, 56), "36 g in 24 s", F("b", 44), INK, a); text(im, (66, 112), "Open source. Print it, build it,", F("r", 25), INK, a); text(im, (66, 144), "flash it in the browser.", F("r", 25), INK, a)
    im.convert("RGB").save(f"{W}/film/{i:04}.png", compress_level=1); os.remove(f"{W}/film/f{i:04}.txt"); os.remove(f)
    return i

def preview(src, out, width=800, fps=12):
    """Animated picture for the README. Every picture is stored whole (kmax=1): stored as changes only, WebP leaves blocks of older pictures behind."""
    n = round(END*fps); size = (width, round(width*SIZE[1]/SIZE[0])); load = lambda k: Image.open(f"{src}/{round(k*FPS/fps):04}.png").convert("RGB").resize(size, Image.LANCZOS)
    with ThreadPoolExecutor(6) as ex: im = list(ex.map(load, range(n)))
    im[0].save(out, save_all=True, append_images=im[1:], duration=[round((k + 1)*1000/fps) - round(k*1000/fps) for k in range(n)], loop=0, quality=80, method=4, kmin=0, kmax=1, minimize_size=False, allow_mixed=False)

if __name__ == "__main__":
    os.makedirs(W + "/film", exist_ok=True); build(); split_lever()
    for n in ("shell", "bottom", "d_feet", "bezel_mc", "inlay", "d_plate", "d_oled", "d_batt", "d_cell"): part(FLAT2, n)
    if "--stills" in sys.argv:
        for x in sys.argv[sys.argv.index("--stills") + 1:]: picture(9000 + round(float(x)*10), float(x))
        sys.exit()
    todo = [i for i in range(round(END*FPS)) if not os.path.exists(f"{W}/film/{i:04}.png")]
    cup()
    with ThreadPoolExecutor(3) as ex:
        for k in ex.map(lambda i: picture(i, i/FPS), todo): print(k, end=" ", flush=True)
    ff = ["ffmpeg", "-y", "-loglevel", "error"]; src = ["-framerate", str(FPS), "-i", W + "/film/%04d.png"]; out = ROOT + "/web/media/film"
    subprocess.run(ff + src + ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "iec61966-2-1",   # colours as in the page
                    "-c:v", "libx264", "-preset", "veryslow", "-crf", "21", "-movflags", "+faststart", "-map_metadata", "-1", out + ".mp4"], check=True)
    Image.open(f"{W}/film/{round(5.4*FPS):04}.png").save(out + ".webp", quality=88, method=6)
    preview(f"{W}/film", ROOT + "/docs/img/film.webp")
    for f in (out + ".mp4", out + ".webp", ROOT + "/docs/img/film.webp"): print("\n" + os.path.relpath(f, ROOT), os.path.getsize(f)//1024, "kB", end="")
