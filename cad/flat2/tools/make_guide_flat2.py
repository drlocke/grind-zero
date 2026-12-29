"""Step-by-step assembly guide of flat2: python tools/make_guide_flat2.py <dir>   (run from cad/flat2)
<dir> = exports of export.sh, check_tpu.py, make_tpu_flat2.py and check_sleeve_flat2.py. Writes ASSEMBLY_GUIDE.pdf and img/guide/.
Rendered shots are cached in <dir>/guide_cache; to fill the cache faster, start runs with GUIDE_JOB=0/6 .. 5/6 at the same time."""
import subprocess
from matplotlib.backends.backend_pdf import PdfPages
from guide_lib import *
W_ = sys.argv[1]
SWAP = True     # as GZ_KEYS_SWAPPED in firmware/include/Config.h: True = key T on J7, key P on J6 (short wires, away from the antenna)
W, NEW, PCB, TPU, MET, BAT, PETG, DARK, GLUE = "#ffffff", "#ffc83d", "#bfe0c6", "#8fb7dd", "#d3d7dc", "#e4e4e4", "#f0d9b0", "#5b6570", "#f5e6b8"
RED, BLK, WHT, BLU, GRN, YEL, GLASS = "#d23c32", "#222222", "#f4f4f4", "#2f6fc4", "#3f9b57", "#e7b416", "#20262c"
if not os.path.exists(f"{W_}/d_glue.off"):
    open(f"{W_}/glue.scad", "w").write(f'include <{os.path.abspath("flat2.scad")}>\npart = "none";\nd_glue();\n')
    subprocess.run(["openscad", "--backend", "manifold", "--export-format", "off", "-o", f"{W_}/d_glue.off", f"{W_}/glue.scad"], check=True, capture_output=True)
_m = {}
def g(n):
    if n not in _m:
        if n.startswith("sup_"):                                     # print position -> place in the shell
            m = trimesh.load(f"print/stl/flat2_full_{n}.stl", process=False); s = g("shell").bounds
            m.vertices = np.c_[m.vertices[:, 0] + s[0][0], s[1][1] - m.vertices[:, 1], 14.05 - m.vertices[:, 2]]; _m[n] = m
        else: _m[n] = trimesh.load(f"{W_}/{n}.off", process=False)
        if n in ("d_touch", "d_feet"): _m[n].merge_vertices()
    return _m[n]
F = lambda p: np.array([-p[0], p[1], -p[2]], float)                  # upside down, front still towards the viewer
fl = lambda n, d=(0, 0, 0): moved(g(n), d, flip=True)
def put(m, p): m = m.copy(); m.apply_translation(p); return m
off = lambda p, d: np.asarray(p, float) + np.asarray(d, float)
t = sorted(g("d_touch").split(only_watertight=False), key=lambda b: b.bounds[0][0]); keyT, keyP = t[0], t[-1]
feet = g("d_feet").split(only_watertight=False); assert len(feet) == 10
# positions from flat2.scad
SC4 = [(-45.1, -12), (45.1, -12)]
SC6 = [(-45.1, 37.9), (-45.1, 60), (-45.1, 82), (45.1, 20), (45.1, 40), (45.1, 60), (45.1, 82), (-0.6, 1), (-0.6, 35.8), (-17, 61), (17, 61), (0, 78), (-20, 95), (20, 95)]
HB = [(-11.4, 14.7), (-44.6, 32.2), (-11.7, -0.3)]; M3 = [(19.72, 46.41), (19.72, 52.41)]; LS = [(25.0, -14.6), (25.0, -6.8)]
b_ = g("d_screws").split(only_watertight=False); src = sorted(tuple(np.round(b.bounds.mean(0)[:2], 1)) for b in b_)
assert src == sorted(tuple(np.round(p, 1)) for p in SC4 + SC6), src
s_6 = screw(2, 6, "csk", 3.8, 0); s_4 = screw(2, 4, "csk", 3.8, 0); s_3 = screw(2, 3, "cap", 3.8, 2.0); s_m3 = screw(3, 6, "cap", 5.5, 3.0)
def shims(d=(0, 0, 0), z0=10.25, t_=1.9):
    b = lambda x0, y0, x1, y1: trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z0 + t_]])
    return put(trimesh.util.concatenate([b(-64, 40, -48.6, 90), b(48.6, 40, 64, 90), b(-32, 97, 32, 114)]), d)
def cellwires(end=True):                                             # already upside down
    out = []
    for i, (c, y) in enumerate(((RED, 28.31), (BLK, 25.77), (WHT, 23.23), (BLU, 20.69))):
        o = (1.5 - i)*0.8; p = [(-23 + o*.6, 40.6, -7), (-21.5 + o*.5, 38.6, -5), (-12, 37.6 + o*.6, -4), (-1, 39.2 + o*.3, -3.4)]
        p += [(5, 36 + o, -3.2), (8, y + 2, -4.4), (10.8, y, -6.6)] if end else [(6, 38 + o*2, 2), (10, 36 + o*4, 8)]
        out.append((tube(smooth(p), 0.42), c))
    return out
CELLW = [(tube(smooth([(21 + i*0.8, 44, 46), (22 + i*0.8, 42, 38), (22.4 + i*0.4, 43, 24), (22.6 + i*0.3, 43.6, 14), (23, 43, 8), (23, 41, 7)]), 0.42), c) for i, c in enumerate((RED, BLK, WHT, BLU))]
unit = [(g("d_plate"), MET), (g("d_cell"), W)]
whole = [(g("shell"), "#6b747e"), (g("bezel"), "#2f3942"), (g("inlay"), W), (g("d_plate"), "#e3e6ea"), (g("d_oled"), GLASS), (g("bottom"), "#aab2bb"), (g("d_feet"), "#333333")]
front = [(fl("shell"), W), (fl("d_oled"), PCB), (fl("d_glue"), GLUE), (fl("lid"), PETG)]
base = front + [(fl("d_touch"), PCB), (fl("d_cell"), MET)]           # shell upside down with display, keys and load cell
LX, LY = 80, T2
def step(n, name, scene, az, el, *a, tx=80, lines=(), fs=9, dy=4.6, **k):
    ax, O = half(); P = Pic(ax, shot(name, scene, az, el, *a, **k), PX, BOT + O, PWD); num(ax, 13, T2 + O, n); text(ax, tx, T2 + O, list(lines), fs=fs, dy=dy); return ax, O, P

# ================= page 1: cover =================
a = page()
a.text(PW/2, 272, "GRIND ZERO", fontsize=44, fontweight="bold", ha="center", va="center"); a.text(PW/2, 257, "Assembly guide · flat scale, second design (flat2)", fontsize=14, ha="center", va="center")
Pic(a, shot("cover", whole, -28, 34, size=(1500, 1000)), 15, 130, 180)
warn(a, 20, 107, 10); text(a, 36, 119, ["!Prototype. No part has been printed yet.", "The paths of the rigid parts are checked in the 3D model only. Wires are not modelled.", "Do a dry fit of all steps first, and only then use glue."])
warn(a, 20, 82, 10); text(a, 36, 94, ["!Test everything on the bench before step 1.", "Display, both keys (through 0.6 mm plastic + tape + 1.0 mm bezel), load cell, link to GaggiMate.", "Hold the display 3 mm and key T 2.5 mm from the antenna, as in the scale: the link must stay stable."])
warn(a, 20, 57, 10); text(a, 36, 69, ["!LiPo battery: it goes in near the end (step 11).", "Never cut, bend or press it. Check the polarity of the plug with a multimeter.", "A wrong or damaged plug can cause a fire."])
text(a, 20, 45, ["Tools: screwdrivers for the M2 and M3 screws, side cutters, tweezers, soldering iron, multimeter, knife.",
                 "Glue: hot glue (low-temperature gun), super glue, thin double-sided tape (0.1 mm).",
                 "Also: a soft cloth and card, up to 1.9 mm thick in all."], fs=9)
a.text(PW/2, 24, "BY DRLOCKE", fontsize=9, ha="center", color="#555")

# ================= page 2: parts =================
a = page(); a.text(14, 287, "What you need", fontsize=22, fontweight="bold", va="top")
a.text(14, 274, "Printed parts", fontsize=12, fontweight="bold", va="top"); a.text(14, 180, "Bought parts", fontsize=12, fontweight="bold", va="top")
def cell(col, y, name, scene, az, el, n, lab, sub, pad=1.08):
    x = 14 + col*46.5; Pic(a, shot("p_" + name, scene, az, el, size=(800, 480), lw=0.9, pad=pad), x, y, 43)
    a.text(x, y - 5.5, n, fontsize=13, fontweight="bold", va="center"); a.text(x + 9.5, y - 3.8, lab, fontsize=8, va="center", fontweight="bold"); a.text(x + 9.5, y - 7.6, sub, fontsize=6.6, va="center", color="#444")
sleeve = trimesh.load(f"{W_}/sleeve_sleeve_fit.off", process=False)
cell(0, 239, "shell", [(fl("shell"), W)], -25, 48, "1×", "Shell", "PLA, PETG block + supports")
cell(1, 239, "plate", [(g("bottom"), W)], -25, 48, "1×", "Bottom plate", "PLA")
cell(2, 239, "bezel", [(g("bezel"), DARK), (g("inlay"), W)], -20, 50, "1×", "Bezel with inlay", "two colours", 1.15)
cell(3, 239, "sleeve", [(sleeve, W)], -25, 40, "1×", "Sleeve", "PETG", 1.1)
cell(0, 200, "lid", [(g("lid"), W)], -25, 48, "1×", "Display lid", "PLA", 1.3)
cell(1, 200, "cradle", [(g("cradle"), W)], -35, 35, "1×", "USB cradle", "PLA, 7 mm small", 2.2)
cell(2, 200, "shutter", [(g("shutter"), W)], -55, 20, "1×", "Switch shutter", "PLA, + 1 spare", 2.4)
cell(3, 200, "tpu", [(g("tpu_stopper"), W), (put(g("tpu_slider"), (0, 6, 0)), W)], -60, 25, "1+1", "USB stopper, slider", "TPU, take the best size", 1.6)
cell(0, 146, "board", [(fl("d_board"), PCB)], 25, 48, "1×", "Board C", "+ SW1 and J4, by hand")
cell(1, 146, "batt", [(g("d_batt"), BAT)], -25, 40, "1×", "LiPo 803040", "with JST-PH plug, 2.0 mm", 1.5)
cell(2, 146, "unit", [(fl("d_plate"), MET), (fl("d_cell"), W)], -25, 45, "1×", "Plate + load cell", "donor scale, as one unit")
cell(3, 146, "oled", [(fl("d_oled"), PCB)], -25, 45, "1×", "Display 0.91\"", "SSD1306, back shown", 1.4)
cell(0, 109, "touch", [(moved(keyP, flip=True), PCB), (moved(keyP, (-19, 0, 0), flip=True), PCB)], -25, 45, "2×", "Touch key TTP223", "15 × 11 mm", 1.5)
fc = feet[0].bounds.mean(0)
cell(1, 109, "foot", [(moved(put(feet[0], (-fc[0] + (i % 5)*12, -fc[1] + (i//5)*12, -fc[2])), flip=True), "#777777") for i in range(10)], -20, 40, "10×", " Rubber feet 8 × 3", " self-adhesive", 1.4)
text(a, 110, 131, ["Wires: thin and flexible, at most 1 mm thick with insulation.", "Length about 120 mm each (assumed), cut them when you solder.", "Between the radio module and the plate there are only 2 mm."], fs=8, dy=4.4)
a.text(14, 90, "Screws, true size (print this page at 100 %)", fontsize=12, fontweight="bold", va="top")
for x, k_, n, l in ((28, CSK6, "14×", "M2 × 6\ncountersunk\nstep 14"), (72, CSK4, "4×", "M2 × 4\ncountersunk\nsteps 3, 14"), (116, H13, "3×", "M2 × 3\nDIN 912\nstep 9"), (160, M3S, "2×", "M3 × 6\nDIN 912\nstep 6")): scr(a, x, 77, *k_, n, l)
a.plot([28, 78], [38, 38], lw=1, color="#111"); [a.plot([28 + i*10]*2, [37, 39], lw=1, color="#111") for i in range(6)]; a.text(80, 38, "50 mm (check with a ruler)", fontsize=8, va="center")

# ================= steps =================
a, O, P = step(1, "s1", [(g("shell"), W), (put(g("sup_pla"), (0, 0, 32)), NEW), (put(g("sup_petg"), (0, 0, 32)), PETG)], -25, 38, tx=62, fs=8.6, lines=[
    "Shell right side up. Pull all supports straight up and out.", "11 small PLA pins hold the edge of the roof: snap them off and cut the stumps flat.",
    "Clear the USB-C hole (its top edge is a bridge and may sag), the switch slot,", "the picture window and all screw holes. The PETG block stays in the shell."])
for x in (-36, 36): arrow(a, P((x, 101, 18)), P((x, 101, 40)))
FV = (-25, 56, (0, -2, -6), 116)
a, O, P = step(2, "s2", [(fl("shell"), W), (fl("d_oled", (0, 0, -24)), NEW)], *FV, tx=52, fs=8.3, dy=4.5, lines=[
    "Solder 4 wires to the display, on its back. Solder and wires at most 1.0 mm high.", "Stick tape over the window from outside, so that no glue gets through.",
    "Turn the shell upside down. Lay the display in the tray: glass down, pins towards key T,", "between the ribs. It goes in a little towards the board bay, then to the front, then down.", "!Switch it on and check from outside: the picture is centred in the window."])
c = g("d_oled").bounds.mean(0); arrow(a, P(F(off(c, (0, 0, -20)))), P(F(off(c, (0, 0, -6)))))
q = P(F((-17, -10.5, c[2] - 24))); tag(a, q + [22, 10], "pins", q)
a, O, P = step(3, "s3", front[:3] + [(fl("lid", (0, 0, -20)), NEW)] + [(put(s_4, F((x, y, -21))), MET) for x, y in LS], *FV, tx=84, fs=8.3, dy=4.5, lines=[
    "Fill the tray with hot glue, in small portions, all round the glass", "and over the board. Press the display down until the glue is firm.", "While the last glue is still soft: hook the lid in at the pin side,", "press it down, wires out through its window, 2 screws.", "Take the tape off the window."])
for x, y in LS: dash(a, P(F((x, y, -15))), P(F((x, y, -13.2)))); dash(a, P(F((x, y, -11.6))), P(F((x, y, 7.4))))
bubble(a, 40, 126 + O, *CSK4, "2×", "M2 × 4 countersunk")
mT, mP = (18, 1.5, -26), (-4.2, 1.5, -26)
a, O, P = step(4, "s4", front + [(moved(keyT, mT, flip=True), NEW), (moved(keyP, mP, flip=True), NEW)], -25, 56, (0, 0, -6), 122, tx=58, fs=8.6, lines=[
    "Solder 3 wires to each key. Thin double-sided tape on the sensor side.", "Put each key in beside its pocket, on the display side, then move it to the front and",
    "outwards into the pocket, until it sticks to the thin skin (0.6 mm).", "Key T is on the side with the USB-C hole."])
for k_, m_, l in ((keyT, mT, "T"), (keyP, mP, "P")):
    c = k_.bounds.mean(0); s = -1 if l == "T" else 1; e = (4.2*-s, 0, -5); arrow(a, P(F(off(c, off(m_, (0, 0, 3))))), P(F(off(c, off(e, (0, 0, 1)))))); dot(a, P(F(off(c, m_))), l)
a, O, P = step(5, "s5", [(g("shell"), W)] + [(put(m, (0, 0, 38)), c) for m, c in unit] + CELLW, -25, 26, tx=58, lines=[
    "Right side up. Thread the 4 wires of the load cell through the hole in the", "trough, one by one. Then lower the plate with the cell straight down.", "Do not pinch the wires, do not pull on them."])
for x in (-52, 52): arrow(a, P((x, 0, 48)), P((x, 0, 20)))
a, O, P = step(6, "s6", base + [(fl("d_plate"), MET), (moved(shims(), flip=True), NEW)] + [(put(s_m3, F((x, y, -20))), NEW) for x, y in M3] + cellwires(False), -25, 50, tx=71, fs=8.3, dy=4.5, lines=[
    "!Before you turn it over, push card (1.9 mm thick) into the gap on 3 sides.", "It carries the load while you press from below. Without it, you press on the", "500 g load cell and can damage it. The cards stay in until step 16.",
    "Turn over on a soft cloth. M3 screws: about 0.3 Nm, tighten again after a day.", "Then close the wire hole from the bay side with hot glue (water stop)."])
for x, y in M3: dash(a, P(F((x, y, -11))), P(F((x, y, 0.4))))
bubble(a, 32, 126 + O, *M3S, "2×", "M3 × 6 DIN 912")
for p, d, l in (((-58, 62, 11), (14, 8), "card"), ((58, 62, 11), (-14, 8), "card"), ((-20, 109, 11), (17, 2), "card"), ((23, 40.4, 6.5), (-34, -22), "hot glue")): q = P(F(p)); tag(a, q + d, l, q)
# 7 board
s7 = [(fl("d_board"), PCB), (fl("shutter", (-9, 0, 0)), NEW)]; R = view_matrix(32, 40); v = np.vstack([m.vertices @ R.T for m, c in s7]); lo, hi = v.min(0), v.max(0); wd = (hi[1] - lo[1])*1500/825*1.13
a, O, P = step(7, "s7", s7, 32, 40, tuple((R.T @ ((lo + hi)/2 - [wd*0.115, 0, 0])).round(3)), round(float(wd), 3), tx=50, fs=8.3, dy=4.5, lines=[
    "If not done yet: solder SW1 (flat on the board), J4 and the 4 shell legs of the USB-C socket.", "For the 1000 mAh cell, the solder jumper \"800mAh+\" is closed.", "Cut the leads on the back. Write down which switch position is ON.", "Push the shutter over the lever, right up to the switch body."])
q = P(F((-59.5, 12.7, 5.05))); arrow(a, P(F((-60.5, 12.7, 5.05))) + [6, 3], P(F((-54, 12.7, 5.05))) + [6, 3]); tag(a, q + [4, -13], "shutter", q + [0, -1])
for p, d, l in (((-17, 36.5, 2.3), (-6, 14), "J4"), ((-46, 13.7, 3.2), (2, 22), "SW1"), ((-46, 3.2, 3.9), (-26, -14), "USB-C")): q = P(F(p)); tag(a, q + d, l, q)
x0, y0 = 15, 30 + O; a.text(x0, y0 + 27, "Back of the board", fontsize=8.5, fontweight="bold")
a.add_patch(Rectangle((x0, y0 + 19), 46, 5, fc=PCB, ec="#111", lw=1))
for x, h, l in ((x0 + 9, 6, "SW1, J4\nmax. 1.0 mm"), (x0 + 33, 3.6, "USB-C legs\nmax. 0.6 mm")): a.add_patch(Rectangle((x, y0 + 19 - h), 2.2, h, fc="#bbb", ec="#111", lw=0.8)); a.plot([x - 5, x + 7], [y0 + 19 - h]*2, lw=1.4, color=ACC); a.text(x + 1, y0 + 10, l, fontsize=8, ha="center", va="top")
# 8 board in
ins = (6.0, 0, -26)
a, O, P = step(8, "s8", base + [(fl("d_board", ins), NEW), (fl("shutter", ins), "#ff9a3d")], -25, 50, (12, 14, 0), 138, tx=90, fs=8.3, dy=4.5, lines=[
    "The shell stays upside down, parts of the board facing you.", "Lay all wires over the battery side, out of the way.", "1  Lower the board 6 mm beside its place, away from the USB-C wall.", "2  Slide it 6 mm to the wall: socket and lever go into their holes.", "!Hold it flat and use no force. If it sticks, go back and look."])
arrow(a, P(F((-20, 26, -20))), P(F((-20, 26, 0)))); dot(a, P(F((-20, 26, -23))), 1); arrow(a, P(F((-26, 5, -21))), P(F((-46, 5, -21)))); dot(a, P(F((-23, 5, -21))), 2)
a.add_patch(FancyBboxPatch((41, 126 + O), 44, 25, boxstyle="round,pad=0,rounding_size=4", fc="white", ec="#111", lw=1.1, zorder=7))
dot(a, (47, 145.5 + O), 1, 2.6); arrow(a, (53, 147 + O), (53, 133 + O), z=9); dot(a, (62, 145.5 + O), 2, 2.6); arrow(a, (60, 138 + O), (80, 138 + O), z=9); a.text(70, 129 + O, "6 mm", fontsize=8, zorder=9, ha="center")
sin = base + [(fl("d_board"), PCB), (fl("shutter"), "#ff9a3d")]
a, O, P = step(9, "s9", sin + [(put(s_3, F((x, y, -12))), NEW) for x, y in HB], -25, 50, (22, 17, -2), 122, tx=84, fs=8.3, dy=4.5, lines=[
    "Start all three screws, then plug in a USB cable (no battery yet).", "The plug must go in fully. Now tighten the screws gently:", "only 2 mm of thread in plastic. Unplug the cable.", "The switch must move freely in both directions."])
for x, y in HB: dash(a, P(F((x, y, -6.8))), P(F((x, y, 5.0))))
bubble(a, 44, 126 + O, *H13, "3×", "M2 × 3 DIN 912")
# 10 wiring
a, O = half()
P = Pic(a, shot("s10", sin, 0, 90, (30, 12.6, -5), 104), 24, 32 + O, 162); num(a, 13, T2 + O, 10)
text(a, 58, T2 + O, ["Solder the wires to the pads (shell upside down, seen from above).", "Go by the names printed on the board and on the modules, not by the wire colour.", "Keep the iron away from the plastic walls: PLA gets soft at about 60 °C."] + (["!Exception: the keys are crossed on purpose. Key T goes to J7 (pad PWR), key P to J6 (pad TARE).", "This needs the firmware with GZ_KEYS_SWAPPED 1 (default since 2026-12-23)."] if SWAP else []), fs=8.3, dy=4.5)
p0, p1 = P(F((-19.1, -13.4, 0))), P(F((-37.1, -6.75, 0))); a.add_patch(Rectangle(p0, *(p1 - p0), fc=ACC, alpha=0.35, ec=ACC, lw=1.4, zorder=6)); a.text(*((p0 + p1)/2), "ANTENNA\nno wires here", fontsize=7, fontweight="bold", ha="center", va="center", zorder=9)
def pads(lst, side, x, title, ys):
    ys = [y + O for y in ys]; a.text(x, ys[0] + 5.5, title, fontsize=8.8, fontweight="bold", ha="left" if side > 0 else "right", zorder=8, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    for (l, p, c), y in zip(lst, ys):
        q = P(F((-p[0], p[1], 0))); a.plot([x - side*1.5, q[0]], [y, q[1]], lw=2.6, color="#111", zorder=6); a.plot([x - side*1.5, q[0]], [y, q[1]], lw=1.7, color=c, zorder=6.1)
        a.add_patch(Circle(q, 1.0, fc=c, ec="#111", lw=0.8, zorder=7)); a.text(x, y, l, fontsize=7.8, ha="left" if side > 0 else "right", va="center", zorder=8, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
kT, kP = ("key P", "key T") if SWAP else ("key T", "key P")
pads([("E+  red", (10.8, 28.31), RED), ("E−  black", (10.8, 25.77), BLK), ("A−  white", (10.8, 23.23), WHT), ("A+  blue", (10.8, 20.69), BLU)], -1, 42, "J8 load cell", (110, 104, 98, 92))
pads([("TARE = I/O", (18.84, 8.7), YEL), ("G", (16.3, 8.7), BLK), ("VCC", (13.76, 8.7), RED)], -1, 42, "J6 " + kT, (78, 72, 66))
pads([("SCL", (45.95, 28.51), YEL), ("SDA", (45.95, 25.97), GRN), ("G", (45.95, 23.43), BLK), ("VCC", (45.95, 20.89), RED)], 1, 166, "J5 display", (112, 106, 100, 94))
pads([("VCC", (41.81, -5.85), RED), ("G", (44.35, -5.85), BLK), ("PWR = I/O", (46.89, -5.85), YEL)], 1, 166, "J7 " + kP, (62, 56, 50))
text(a, 14, 30 + O, ["The lines show which wire goes where, not its route. Lay the wires flat: over the metal can of the radio module, never over the antenna or a screw post.",
                 "Cell colours: only blue = A+ is documented for this cell; red, black and white are the usual convention, so check them on the bench."], fs=6.9, dy=3.6)
# 11 battery
wr = lambda c, y, o: (tube(smooth([(-1.9, 17 + o, -4.5), (2, 20 + o, -2.6), (5, 27 + o, -1.4), (12, 31 + o*.4, -1.0), (22, 31.6 + o*.4, -1.0), (27.5 - o*.6, 33.5, -2.4), (26, y, -4.6), (21, y, -4.6)]), 0.6), c)
a, O, P = step(11, "s11", sin + cellwires() + [(fl("d_batt", (0, 0, -24)), NEW)] + [wr(RED, 35.5, 1), wr(BLK, 37.5, -1)], -25, 52, (4, 22, -4), 128, tx=54, fs=8.3, dy=4.5, lines=[
    "!Switch OFF, USB unplugged. Check the polarity first: + is the J4 pin nearer to the front", "!(marked + on the board). A wrong plug can cause a fire.", "Battery flat between the ribs, wires towards the board, held by a strip of double-sided tape.",
    "Then push the plug into J4; it goes in from the USB-C side.", "!Test before you close it: display, both keys, weight, GaggiMate, charging."])
warn(a, 42, 142 + O, 8); arrow(a, P(F((22, 18, -21))), P(F((22, 18, -5)))); q = P(F((-15, 36.5, 2.3))); tag(a, q + [6, 17], "J4", q)
# 12 cradle
a, O, P = step(12, "s12", [(g("bottom"), W), (put(g("cradle"), (0, 0, 14)), NEW)], -38, 42, (-28, 6, 4), 78, tx=58, lines=[
    "Bottom plate with the foot recesses down and the two grooves on top. Super-glue", "the USB cradle on it: its ribs go into the grooves, the high edge towards the middle.", "Press it down fully and wipe off surplus glue."])
arrow(a, P((-43.6, 3.2, 13)), P((-43.6, 3.2, 5))); q = P((-41, 0, 19.2)); tag(a, q + [26, 9], "high edge", q); q = P((-28, -18, 1.4)); tag(a, q + [20, -6], "front tabs", q)
# 13 plate
def tilt(m, ang=16):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-ang), [1, 0, 0], [0, -17.6, 1.65])); return moved(m, flip=True)
cv = tilt(g("bottom")); assert cv.bounds[1][2] > 15
a, O, P = step(13, "s13", sin + [(fl("d_batt"), BAT), (fl("d_plate"), MET), (cv, NEW), (tilt(g("cradle")), "#ff9a3d")], -62, 20, tx=58, lines=[
    "1  Push the 5 tabs of the plate into the slots in the front wall.", "2  Swing it down. The USB cradle goes under the socket, two openings go over", "the drain spout and the collar of the load-cell screws.", "!No wire on the edge or on a post. The plate must lie flush without force."])
top = cv.vertices[cv.vertices[:, 1] > 90].mean(0); r0 = P(top + [0, 6, 0]) + [-8, 4]; arrow(a, r0, P(np.array([top[0], 103, 2])), rad=0.25); dot(a, P(F((-20, -21, 0))) + [0, -5], 1); dot(a, r0 + [0, 4], 2)
# 14 screws
clo = [(fl("shell"), W), (fl("bottom"), "#eef0f2"), (fl("d_plate"), MET), (fl("d_cscrews"), MET)]
a, O, P = step(14, "s14", clo + [(put(s_6, F((x, y, -11))), NEW) for x, y in SC6] + [(put(s_4, F((x, y, -11))), "#4d9be6") for x, y in SC4], -25, 50, tx=84, fs=8.3, dy=4.5, lines=[
    "!The two front corners get the short M2 × 4 screws (blue).", "!Their holes are only 4 mm deep: a 6 mm screw would crack the post.", "All others are M2 × 6. Start all 16 with a few turns, then tighten", "them crosswise and gently. No head may stand out."])
for x, y in SC6 + SC4: dash(a, P(F((x, y, -4.8))), P(F((x, y, 0.2))))
bubble(a, 44, 126 + O, *CSK6, "14×", "M2 × 6 countersunk"); bubble(a, 16, 28 + O, *CSK4, "2×", "M2 × 4, front corners")
for x, y in SC4: q = P(F((x, y, -11.4))); tag(a, q + [-18 if x > 0 else 20, -3], "M2 × 4", q)
# 15 feet
a, O, P = step(15, "s15", clo + [(put(s_6, F((x, y, 0.3))), MET) for x, y in SC6 + SC4] + [(fl("d_feet", (0, 0, -14)), NEW)], -25, 50, tx=84, lines=["Clean the 10 round recesses, peel off the foil,", "press one foot into each recess."])
for b in feet: x, y = b.bounds.mean(0)[:2]; dash(a, P(F((x, y, -13.0))), P(F((x, y, 0.4))))
a.text(48, T2 + O - 1, "10×", fontsize=20, fontweight="bold", va="top")
# 16 bezel
a, O, P = step(16, "s16", [(g("shell"), W), (g("d_plate"), MET), (put(g("bezel"), (0, 0, 20)), DARK), (put(g("inlay"), (0, 0, 20)), W), (shims(), NEW), (g("d_oled"), GLASS)], -20, 42, tx=58, lines=[
    "Right side up. Clean the glass. Thin double-sided tape on the back of the bezel,", "not over the window. Press the bezel into its recess while the cards are still in.", "Then pull out the 3 cards. The plate must move freely all round.", "Bezel already printed in (multicolor file)? Only clean the glass and pull out the cards."])
for x in (-48, 48): arrow(a, P((x, -14, 29)), P((x, -14, 16)))
for p, q in (((-62, 55, 11), (-79, 55, 11)), ((62, 66, 11), (79, 66, 11)), ((10, 112, 11), (10, 125, 11))): arrow(a, P(p), P(q))
# 17 TPU
a, O, P = step(17, "s17", [(g("shell"), W), (g("bezel"), DARK), (g("d_plate"), MET), (g("bottom"), "#aab2bb"), (g("d_board"), PCB), (g("d_feet"), "#333333"), (put(g("tpu_stopper"), (-20, 0, 0)), NEW), (put(g("tpu_slider"), (-16, 0, 0)), NEW)], -100, 24, (-55, 7.5, 3.5), 50, tx=58, lines=[
    "Push the TPU stopper into the USB-C socket. It keeps splashes out: leave it in", "whenever you do not charge. Push the TPU slider over the lever up to the wall;", "it is optional and moves with the lever.", "Take the size that holds well and still goes on easily."])
for (x, y, z), d, l in (((-71.5, 3.2, 5.3), (34, -4), "USB-C stopper"), ((-67.3, 12.7, 5.05), (-26, -4), "switch slider")):
    q = P((x, y, z)); arrow(a, q + [0, 5], P((-50.4, y, z)) + [0, 1]); tag(a, q + d, l, q + [np.sign(d[0])*4, 0])
# 18 final picture, check list, 19 sleeve
a, O, P = step(18, "s18", whole + [(g("tpu_slider"), "#333333"), (g("tpu_stopper"), "#333333")], -28, 40, tx=58, lines=["Done. Go through the check list on the next page."])
for p, d, l in (((-41, -11, 14), (-20, -14), "T: tare"), ((41, -10, 14), (22, -14), "Bean: power, sleep / wake"), ((-51, 3, 5), (-12, 22), "USB-C, switch")): q = P(p); tag(a, q + d, l, q)
a, O = half(); y0 = 143 + O
a.text(20, y0, "Final check", fontsize=14, fontweight="bold")
for i, l in enumerate(["Stands flat on its feet, no wobble", "2 mm gap under the plate edge", "T tares, the bean key switches off and on", "Tare, then check a known weight", "GaggiMate connects and stays connected", "USB-C plug goes in, nothing gives", "USB-C charges the battery", "Switch moves freely, off means off"]): a.add_patch(Rectangle((20, y0 - 13 - i*10), 5, 5, fc="white", ec="#111", lw=1)); a.text(29, y0 - 10.5 - i*10, l, fontsize=10.5, va="center")
a.text(112, y0, "Good to know", fontsize=14, fontweight="bold")
text(a, 112, y0 - 8, ["The scale is splash-proof at best, not waterproof.", "Water in the trough runs out through the small", "spout in the bottom: keep it clear.", "", "The load cell has no tested overload stop:", "do not press on the plate.", "", "USB socket still gives a little? Put a strip of", "tape on the cradle (step 12).", "", "Load-cell screws can be tightened from below", "without opening the scale. Do it with the cards", "in the gap (step 6)."], fs=9.5, dy=5.6)
sc = lambda n: put(g(n), (0, -78, 0))
a, O, P = step(19, "s19", [(sleeve, NEW)] + [(sc(n), c) for n, c in (("shell", "#6b747e"), ("bezel", "#2f3942"), ("inlay", W), ("d_plate", "#e3e6ea"), ("bottom", "#aab2bb"), ("d_feet", "#333333"), ("tpu_slider", "#333333"), ("tpu_stopper", "#333333"))], -34, 38, tx=58, lines=[
    "Sleeve for transport: slide the scale in rear end first, display up, until it clicks.", "To take it out, hold the scale at both side cut-outs and pull.", "The front stays open: the sleeve is not waterproof."])
arrow(a, P((20, -20, 26)), P((20, 12, 26)))

if JOB: sys.exit()
os.makedirs("img/guide", exist_ok=True)
with PdfPages("ASSEMBLY_GUIDE.pdf", metadata={"Title": "GRIND ZERO assembly guide, flat2", "Author": "DrLocke"}) as pdf:
    for i, f in enumerate(pages): pdf.savefig(f, dpi=220); f.savefig(f"img/guide/page_{i+1:02d}.png", dpi=110)
print("pages", len(pages))
