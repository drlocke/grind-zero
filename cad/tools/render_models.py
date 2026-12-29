"""Pictures of all models and variants in one style: cad/tools/render_models.py <work dir> [picture ...] [--fast]
Exports the parts with OpenSCAD into the work dir, renders them with tools/render.cpp (needs a C++ compiler and Pillow).
Default: every picture in PICTURES. The colours are the scheme "Black and copper"; other schemes in SCHEMES."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); CAD = os.path.join(HERE, ".."); ROOT = os.path.join(CAD, "..")
W = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "."; os.makedirs(W + "/parts", exist_ok=True)
FAST = "--fast" in sys.argv
#            name                  shell     bezel     lettering
SCHEMES = {"copper":   ("Black and copper",   "161617", "111112", "d07a45"),
           "stealth":  ("Stealth",            "161718", "101112", "f4f2ec"),
           "espresso": ("Espresso and crema", "211a17", "452a1d", "f2d6a4"),
           "white":    ("Barista white",      "f4f1ea", "141516", "f6f3ec"),
           "green":    ("Racing green",       "1b1e1d", "123f30", "f3ead4"),
           "blue":     ("Workshop blue",      "2f3338", "24557a", "f7f7f5")}
FLAT2, FLAT1, POD = "flat2/flat2.scad", "flat1/flat1.scad", "pod/grindzero_%s.scad"

def part(src, name, *defs):
    """Exported part of a model (cached in the work dir)."""
    tag = "_".join([src.replace("/", "-").replace(".scad", ""), name, *(d.replace('"', "").replace("=", "") for d in defs)]); out = f"{W}/parts/{tag}.off"
    if not os.path.exists(out):
        a = ["openscad", "--backend", "manifold", "--export-format", "off", "-o", out + ".tmp", "-D", f'part="{name}"']
        for d in defs: a += ["-D", d]
        r = subprocess.run(a + [os.path.join(CAD, src)], capture_output=True, text=True); assert r.returncode == 0, (src, name, r.stderr[-400:]); os.rename(out + ".tmp", out)
    return out
def split_lever():
    """The switch lever of board C as its own part: it is black, the board green."""
    a, b = f"{W}/parts/lever.off", f"{W}/parts/pcb.off"
    if not os.path.exists(b):
        L = open(part(FLAT2, "d_board")).read().split("\n"); nv, nf = map(int, (L[0].split()[1:3] if len(L[0].split()) > 1 else L[1].split()[:2])); i = 1 if len(L[0].split()) > 1 else 2
        v, f = L[i:i + nv], L[i + nv:i + nv + nf]; q = [tuple(map(float, s.split()[:2])) for s in v]
        lever = [all(q[int(k)][0] < -47 and q[int(k)][1] > 9 for k in s.split()[1:4]) for s in f]
        for n, w in ((a, True), (b, False)): g = [s for s, l in zip(f, lever) if l == w]; open(n, "w").write(f"OFF\n{nv} {len(g)} 0\n" + "\n".join(v + g) + "\n")
    return a, b
def mesh(file, col, rough=0.55, metal=0, brushed=0, at=(0, 0, 0), turn=(0, 0, 0)):
    return f"mesh {file} {col} {rough} {metal} {brushed} " + " ".join(f"{x:.4f}" for x in (*at, *turn))
def screen_file(rows, name="screen"):
    f = f"{W}/{name}.txt"; open(f, "w").write("\n".join(rows)); return f
def screen_png(png):
    im = Image.open(png).convert("L"); return ["".join("1" if im.getpixel((8 + x*6, 8 + y*6)) > 128 else "0" for x in range(128)) for y in range(32)]

def flat2(scheme="copper", rows=None, multicolor=False, lift={}, hide=(), layout=None, tpu=True, light=2.6, at=(0, 0, 0)):
    """The finished flat2; lift = {part: mm} for exploded views."""
    _, sh, bz, il = SCHEMES[scheme]; d = [f'layout="{layout}"'] if layout else []
    P = lambda n: at if n not in lift else (at[0], at[1], at[2] + lift[n]); L = []
    def add(n, file, *a, **k):
        if n not in hide: L.append(mesh(file, *a, at=P(n), **k))
    add("shell", part(FLAT2, "shell"), sh); add("bottom", part(FLAT2, "bottom"), sh); add("feet", part(FLAT2, "d_feet"), "1a1a1a", 0.8)
    add("bezel", part(FLAT2, "bezel_mc" if multicolor else "bezel", *d), bz, 0.5); add("bezel", part(FLAT2, "inlay", *d), il, 0.5)
    add("plate", part(FLAT2, "d_plate"), "c4c6c9", 0.5, 1, 1); add("oled", part(FLAT2, "d_oled"), "050608", 0.12)
    lever, pcb = split_lever(); add("board", pcb, "1f5a36", 0.5); add("board", lever, "151515", 0.4)
    if tpu:
        for n in ("stopper", "slider"): add("tpu", f"{HERE}/in_place/flat2_tpu_{n}.off", sh, 0.65)   # written by flat2/tools/check_tpu.py and make_tpu_flat2.py
    if rows and "oled" not in hide:
        z = 12.25 + P("oled")[2]; L.append(f"screen {screen_file(rows, 'screen_' + str(abs(hash(tuple(rows))) % 10**8))} {-11.19 + at[0]} {-13.19 + at[1]} {11.19 + at[0]} {-7.61 + at[1]} {z} dff1ff {light}")
    return L
def render(name, lines, camera, size=(1200, 900), samples=400, ground=-2.15, exposure=0.6, lights=1.0, denoise=True):
    if FAST: size, samples = (size[0]//2, size[1]//2), 64
    s = f"{W}/{name}.txt"; open(s, "w").write("\n".join([f"size {size[0]} {size[1]} {samples}", "camera " + " ".join(map(str, camera)), f"ground {ground}", f"exposure {exposure}", f"lights {lights}", f"denoise {int(denoise)}", *lines]) + "\n")
    subprocess.run([W + "/render", s, f"{W}/{name}.rgba"], check=True, stderr=subprocess.DEVNULL)
    im = Image.frombytes("RGBA", size, open(f"{W}/{name}.rgba", "rb").read()); os.remove(f"{W}/{name}.rgba"); return im
def backdrop(im, top=(248, 247, 245), bottom=(226, 224, 220)):
    w, h = im.size; g = Image.new("RGB", (1, h))
    for y in range(h): g.putpixel((0, y), tuple(round(a + (b - a)*y/(h - 1)) for a, b in zip(top, bottom)))
    b = g.resize((w, h)).convert("RGBA"); b.alpha_composite(im); return b.convert("RGB")
def build():
    exe = W + "/render"; src = HERE + "/render.cpp"
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src): subprocess.run(["c++", "-std=c++17", "-O3", "-ffast-math", "-pthread", src, "-o", exe], check=True)

def bounds(lines):
    """Box round all meshes of a scene (after moving and turning)."""
    import math, struct
    lo, hi = [1e9]*3, [-1e9]*3
    for l in lines:
        w = l.split()
        if w[0] != "mesh": continue
        m, a = [float(x) for x in w[6:9]], [math.radians(float(x)) for x in w[9:12]]
        if w[1].endswith(".stl"): b = open(w[1], "rb").read(); n = struct.unpack("<I", b[80:84])[0]; P = [struct.unpack("<3f", b[84 + 50*i + 12*k:96 + 50*i + 12*k]) for i in range(n) for k in (1, 2, 3)]
        else: L = open(w[1]).read().split("\n"); h = L[0].split(); n = int(h[1] if len(h) > 1 else L[1].split()[0]); s = 1 if len(h) > 1 else 2; P = [tuple(map(float, q.split())) for q in L[s:s + n]]
        for x, y, z in P:
            if a[0]: y, z = y*math.cos(a[0]) - z*math.sin(a[0]), y*math.sin(a[0]) + z*math.cos(a[0])
            if a[1]: z, x = z*math.cos(a[1]) - x*math.sin(a[1]), z*math.sin(a[1]) + x*math.cos(a[1])
            if a[2]: x, y = x*math.cos(a[2]) - y*math.sin(a[2]), x*math.sin(a[2]) + y*math.cos(a[2])
            for k, v in enumerate((x + m[0], y + m[1], z + m[2])): lo[k] = min(lo[k], v); hi[k] = max(hi[k], v)
    return lo, hi
def card(name, lines, height=None, tilt=46, turn=-26, size=(1200, 860), samples=196, margin=1.16):
    """Catalogue picture: parallel view, fitted to the model, or height = picture height in mm to compare sizes."""
    import math
    lo, hi = bounds(lines); c = [(a + b)/2 for a, b in zip(lo, hi)]; T, U = math.radians(tilt), math.radians(turn); r = (math.cos(U), math.sin(U), 0); b = (math.sin(T)*math.sin(U), -math.sin(T)*math.cos(U), math.cos(T))
    up = (b[1]*r[2] - b[2]*r[1], b[2]*r[0] - b[0]*r[2], b[0]*r[1] - b[1]*r[0]); K = [[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    ext = lambda v: max(sum(p*q for p, q in zip(k, v)) for k in K) - min(sum(p*q for p, q in zip(k, v)) for k in K)
    h = height or margin*max(ext(up), ext(r)*size[1]/size[0])
    return backdrop(render(name, lines, (*c, tilt, turn, 600, -h), size, samples, ground=lo[2]))
def save(im, path, q=90):
    path = os.path.join(ROOT, path); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, quality=q, method=6) if path.endswith(".webp") else im.save(path, optimize=True); print(os.path.relpath(path, ROOT), im.size, os.path.getsize(path)//1024, "kB")

SHOT = lambda: screen_png(ROOT + "/firmware/img/preview/main_shot.png")
HERO = (0, 37, 3, 44, -24, 412, 19.5)
_, SH, BZ, IL = SCHEMES["copper"]; UP = (180, 0, 0)
def pod(version, option=None, under=False, lift=0, hide=()):
    """Pod enclosures; option plate / pod = battery place from v25; under = seen from below."""
    src = POD % (version if not option else f"{version}_battery_{option}"); v = int(version[1:]); t = UP if under else (0, 0, 0); L = []
    def add(name, col, *a, z=0): L.append(mesh(part(src, name), col, *a, at=(0, 0, -z if under else z), turn=t))
    add("base", SH); add("plate_dummy", "c4c6c9", 0.5, 1, 1)
    if "lid" not in hide: add("lid_inplace", BZ, 0.5, z=lift if not under else 0); add("inlays_inplace", IL, 0.5, z=lift if not under else 0); add("d_oled", "050608", 0.12, z=lift if not under else 0)
    if v >= 24: add("d_pcb", "1f5a36"); add("d_parts", "8a8f94", 0.4)
    else: add("d_xiao", "1f5a36"); add("d_hx", "1f5a36")
    add("d_batt", "b9a14a", 0.45)
    if v >= 26: add("d_fasteners", "9aa0a6", 0.35, 1)
    if option == "plate": add("bp_cover", SH, z=-lift if under else 0)
    return L
def sheet(cells, cols, size, gap=16, label=34):
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", label, index=1); rows = (len(cells) + cols - 1)//cols
    s = Image.new("RGB", (cols*size[0] + (cols - 1)*gap, rows*size[1] + (rows - 1)*gap), "white"); d = ImageDraw.Draw(s)
    for i, (im, t) in enumerate(cells): x, y = (i % cols)*(size[0] + gap), (i//cols)*(size[1] + gap); s.paste(im.resize(size, Image.LANCZOS), (x, y)); d.text((x + 24, y + 20), t, font=f, fill=(50, 48, 46))
    return s

M = "docs/img/models/"; F1 = "flat1/flat1.scad"
def flat1(variant): v = f'variant="{variant}"'; return [mesh(part(F1, "shell", v), SH), mesh(part(F1, "cover", v), SH), mesh(part(F1, "bezel", v), BZ, 0.5), mesh(part(F1, "inlay", v), IL, 0.5), mesh(part(F1, "plate", v), "c4c6c9", 0.5, 1, 1), mesh(part(F1, "d_oled", v), "050608", 0.12), mesh(part(F1, "d_feet", v), "1a1a1a", 0.8)]
def stl(n, col, *a, **k): return mesh(f"{CAD}/{n}", col, *a, **k)
def scale_in(scheme="copper", dy=0): return flat2(scheme, SHOT(), at=(0, dy, 0))
def test_piece():
    """Test piece of flat2 as it stands on the table, its small parts beside it."""
    q = "flat2/print/stl/flat2_test_"; L = [stl(q + "shell_pla.stl", "f4f1ea", turn=UP)]; (x0, y0, z0), (x1, y1, z1) = bounds(L); L = [stl(q + "shell_pla.stl", "f4f1ea", turn=UP, at=(-x0, -y0, -z0))]; x = 0
    for n in ("bottom_plate", "display_lid", "switch_shutter", "usb_cradle"):
        (a0, b0, c0), (a1, b1, c1) = bounds([stl(q + n + ".stl", IL)]); L.append(stl(q + n + ".stl", IL, at=(x - a0, -8 - b1, -c0))); x += a1 - a0 + 8
    return L
def board(d):
    """KiCad's view of a board, the background carried on at the sides."""
    im = Image.open(f"{ROOT}/pcb/{d}/img/stage3_render_iso.png").convert("RGB"); k = 717/im.height; im = im.resize((round(im.width*k), 717), Image.LANCZOS); x = (1000 - im.width)//2
    s = im.crop((0, 0, 1, 717)).resize((1000, 717)); s.paste(im, (x, 0)); return s
PICTURES = {
    "title":      lambda: save(backdrop(render("title", flat2(rows=SHOT(), multicolor=True), HERO, (1800, 1300), 400)), "docs/img/title.webp", 92),
    "layers":     lambda: [save(render("layer_" + n, [l for l in flat2(rows=SHOT(), multicolor=True, hide=h) if n == "body" or not l.startswith("screen")] + x, (0, 40, 7, 58, -32, 600, -128), (1200, 900), 225, ground=-2.15 if n == "bottom" else "none"), f"web/media/layer_{n}.webp", 88) for n, h, x in LAYERS()],   # parallel view: the page only has to move them up
    "schemes":    lambda: [save(render("scheme_" + k, flat2(k, SHOT(), multicolor=True), HERO, (1200, 930), 225), f"web/media/scheme_{k}.webp", 86) for k in SCHEMES],
    "flat2":      lambda: save(card("flat2", flat2(rows=SHOT())), M + "flat2.webp"),
    "separate":   lambda: save(card("separate", flat2("white", SHOT(), lift={"bezel": 16}, hide=("plate",))), M + "flat2_bezel_separate.webp"),
    "multicolor": lambda: save(card("multicolor", flat2("white", SHOT(), multicolor=True, hide=("plate",))), M + "flat2_bezel_multicolor.webp"),
    "lettering":  lambda: save(card("lettering", flat2(rows=SHOT(), layout="split")), M + "flat2_lettering_split.webp"),
    "test":       lambda: save(card("test", test_piece()), M + "flat2_test.webp"),
    "tpu":        lambda: save(card("tpu", [stl(f"flat2/print/stl/flat2_tpu_usb_stopper_{a}.stl", IL, 0.65, at=(16*i, 0, 0)) for i, a in enumerate(("2.4", "2.5", "2.6"))] + [stl(f"flat2/print/stl/flat2_tpu_switch_slider_{a}.stl", IL, 0.65, at=(16*i, 14, 0)) for i, a in enumerate(("1.7", "1.8", "1.9"))]), M + "flat2_tpu.webp"),
    "sleeve":     lambda: save(card("sleeve", [mesh(part("flat2/sleeve_flat2.scad", "sleeve"), IL, 0.6), *scale_in(dy=-62)]), M + "flat2_sleeve.webp"),
    "flat1":      lambda: save(card("flat1", flat1("flat")), M + "flat1.webp"),
    "flat1_angled": lambda: save(card("flat1_angled", flat1("angled")), M + "flat1_angled.webp"),
    "port_cover": lambda: save(card("port_cover", [stl("port_cover/print/usb_2_2.5.stl", IL, 0.65), stl("port_cover/print/switch_2_1.9.stl", IL, 0.65, at=(20, 0, 0))]), M + "port_cover.webp"),
    "sleeve_test": lambda: save(card("sleeve_test", [mesh(part("flat2/sleeve_flat2.scad", "test"), IL, 0.6)]), M + "flat2_sleeve_fit_test.webp"),
    "schemes_sheet": lambda: save(sheet([(backdrop(Image.open(ROOT + f"/web/media/scheme_{k}.webp").convert("RGBA")), s[0]) for k, s in SCHEMES.items()], 3, (600, 465), label=26), M + "colour_schemes.webp"),
    "pod_v23":    lambda: save(card("pod_v23", pod("v23", lift=26)), M + "pod_v23.webp"),
    "pod_v24":    lambda: save(card("pod_v24", pod("v24", lift=26)), M + "pod_v24.webp"),
    "pod_v25":    lambda: save(card("pod_v25", pod("v25", "pod", lift=26)), M + "pod_v25.webp"),
    "pod_v26":    lambda: save(card("pod_v26", pod("v26", "pod", lift=26)), M + "pod_v26.webp"),
    "pod_v27":    lambda: save(card("pod_v27", pod("v27", "pod", lift=26)), M + "pod_v27.webp"),
    "pod_b":      lambda: save(card("pod_b", pod("v27", "plate", under=True, lift=22)), M + "pod_battery_b.webp"),
    "boards":     lambda: [save(board(d), M + f"board_{n}.webp") for n, d in (("a", "design"), ("b", "design_b"), ("c", "design_c"))],
    "versions":   lambda: [save(card("v_" + n, l, 190, size=(900, 700)), f"docs/img/version_{n}.webp") for n, l in (("flat2", flat2(rows=SHOT())), ("flat1", flat1("flat")), ("pod_v27", pod("v27", "pod")), ("pod_v23", pod("v23")))],
}
if __name__ == "__main__":
    build()
    for n in [a for a in sys.argv[2:] if a != "--fast"] or PICTURES: PICTURES[n]()
