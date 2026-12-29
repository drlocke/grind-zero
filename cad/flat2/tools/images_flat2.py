"""Images of flat2: tools/images_flat2.py <work dir>   (run from cad/flat2; writes img/)"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; BG = (250, 250, 250)
F = lambda n, b=False: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", n, index=1 if b else 0)
K = 0.39782   # orthographic height per camera distance (22.5 deg)
def shot(name, part, c, rot, h, size, extra=(), persp=False, src="flat2.scad"):
    d = h/K
    a = ["openscad", "--backend", "manifold", "--render", f"--imgsize={size[0]},{size[1]}", "--colorscheme=Tomorrow", "-o", f"{W}/{name}.png", "-D", f'part="{part}"',
         "--camera=" + ",".join(map(str, [*c, *rot, d])), "--projection=" + ("p" if persp else "o")]
    for e in extra: a += ["-D", e]
    r = subprocess.run(a + [src], capture_output=True, text=True); assert r.returncode == 0, r.stderr
X = lambda at: ['sec="x"', f"at={at}"]; Y = lambda at: ['sec="y"', f"at={at}"]; Z = lambda at: ['sec="z"', f"at={at}"]
jobs = [("hero", "assembly", (0, 38, 4), (48, 0, -30), 168, (2400, 1500), (), True), ("top", "assembly", (0, 38, 5), (38, 0, -22), 150, (1500, 1300), (), True), ("under", "assembly", (0, 40, 5), (180, 0, 0), 128, (1300, 1500)),
        ("inside", "open", (0, 40, 5), (180, 0, 0), 128, (1300, 1500)), ("left", "assembly", (-50, 6, 6), (78, 0, -62), 62, (1500, 900), (), True),
        ("face", "assembly", (0, -10.4, 14), (0, 0, 0), 24, (2000, 440)), ("face2", "assembly", (0, -10.4, 14), (0, 0, 0), 24, (2000, 440), ['layout="split"']),
        ("s_disp", "section", (0, -8.5, 6.6), (90, 0, 90), 19, (1500, 1140), X(-5)), ("s_disp2", "section", (3, -11, 7.4), (90, 0, 0), 18, (2100, 700), Y(-15.6)),
        ("s_sw", "section", (-45.5, 13.7, 5), (0, 0, 0), 17, (1300, 1100), Z(5.0)), ("s_joint", "section", (-44, 60, 5.2), (90, 0, 0), 14.5, (1300, 1000), Y(60)),
        ("s_foot", "section", (-43, 49, 5.2), (90, 0, 0), 16.5, (1300, 1000), Y(49)), ("s_cell", "section", (0, 49, 6), (90, 0, 0), 19, (2100, 560), Y(49.4)),
        ]
for i, p in enumerate(["tray0", "tray", "tray_glue", "tray_lid"]): jobs.append((f"t{i}", p, (2, -8, 9), (214, 0, 14), 40, (1000, 760), (), True))
C = {"shell_pla": "#aab2bb", "block": "#e08a2c", "sup_pla": "#7fb8e6", "sup_petg": "#f0c419", "bottom_plate": "#8d98a5", "display_lid": "#7a5cc4", "usb_cradle": "#c0392b", "switch_shutter": "#ff7a1a", "switch_shutter_spare": "#ff7a1a", "bezel": "#2e5a7a", "bezel_inlay": "#f0f0f0"}
for k, c, h in (("full", (102, 71, 0), 178), ("test", (82, 31, 0), 92)):
    f = [n for n in C if os.path.exists(f"print/stl/flat2_{k}_{n}.stl")]
    open(f"{W}/plate_{k}.scad", "w").write("".join(f'color("{C[n]}") import("{os.path.abspath("print/stl")}/flat2_{k}_{n}.stl", convexity = 10);\n' for n in f))
    jobs.append((f"plate_{k}", "", c, (42, 0, 12), h, (1800, 1250 if k == "full" else 850), (), True, f"{W}/plate_{k}.scad"))
jobs.append(("plate_bed", "", (50, 60, 4), (214, 0, 16), 150, (1500, 1250), (), True, f"{W}/plate_full.scad"))
if os.path.exists(f"{W}/tpu_slider.off"):                    # written by tools/check_tpu.py and make_tpu_flat2.py
    open(f"{W}/tpu.scad", "w").write(f'include <{os.path.abspath("flat2.scad")}>\ncolor("#e8452c") import("{W}/tpu_stopper.off");\ncolor("#ffb000") import(str("{W}/tpu_", sw, ".off"));\nsw = "slider";\n')
    jobs += [("tpu", "assembly", (-50, 6, 6), (72, 0, -58), 40, (1500, 1000), (), True, f"{W}/tpu.scad"), ("tpu1", "assembly", (-50, 6, 6), (72, 0, -58), 40, (1500, 1000), ['sw="cap"'], True, f"{W}/tpu.scad")]
jobs += [("u_board", "usb_view", (-20, 8, 4), (52, 0, -38), 62, (1500, 1150), (), True), ("u_plate", "usb_view0", (-38, 5, 3), (48, 0, -38), 34, (1500, 1150), (), True),
         ("s_usb", "section", (-42, 3.2, 6), (90, 0, 0), 17, (1900, 1100), Y(3.2)), ("s_h1", "section", (-11.4, 14.7, 6), (90, 0, 0), 15, (1000, 1100), Y(14.7))]
if os.path.exists(f"{W}/sleeve_sleeve_fit.off"):             # written by tools/check_sleeve_flat2.py
    scale = "".join(f'color("{c}") cut() translate([0, -out, 0]) import("{W}/{n}.off", convexity = 10);\n' for n, c in (("shell", "#4a5058"), ("bottom", "#a9b2bc"), ("bezel", "#2e5a7a"), ("inlay", "#f0f0f0"), ("d_plate", "#c8ccd2"), ("d_feet", "#c0392b"), ("tpu_stopper", "#e8452c"), ("tpu_slider", "#ffb000"), ("d_batt", "#c9b458"), ("d_board", "#1f6f3a"), ("lid", "#7a5cc4")))
    open(f"{W}/sleeve.scad", "w").write('out = 0; sec = ""; at = 0;\nmodule cut() if (sec == "") children(); else intersection() { children(); if (sec == "y") translate([-100, at, -50]) cube([200, 0.6, 100]); else translate([at, -150, -50]) cube([0.6, 400, 100]); }\n'
        f'color("#d8a13a") cut() import("{W}/sleeve_sleeve_fit.off", convexity = 10);\n' + scale)
    V = f"{W}/sleeve.scad"
    jobs += [("v_out", "", (-5, 5, 5), (52, 0, -36), 210, (1700, 1150), ["out=75"], True, V), ("v_in", "", (-3, 40, 5), (60, 0, -28), 150, (1500, 1000), (), True, V),
             ("v_under", "", (-1, 38, 5), (232, 0, -160), 170, (1500, 1000), (), True, V), ("v_y60", "", (-1, 60, 6), (90, 0, 0), 26, (2500, 560), ['sec="y"', "at=60"], False, V),
             ("v_y5", "", (-1, 5, 6), (90, 0, 0), 26, (2500, 560), ['sec="y"', "at=12.5"], False, V), ("v_x8", "", (8, 39, 6), (90, 0, 90), 28, (2700, 560), ['sec="x"', "at=8"], False, V)]
with ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: shot(*j), jobs))
def im(n): return Image.open(f"{W}/{n}.png").convert("RGB")
def sheet(w, h, title):
    s = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(s); d.text((40, 28), title, font=F(40, True), fill=(20, 24, 28)); return s, d
def mark(d, p, q, t, f=26, col=(200, 40, 30), anchor="lm"):   # p: point, q: text position
    d.line([p, q], fill=col, width=3); d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=col)
    bb = d.multiline_textbbox(q, t, font=F(f, True), anchor=anchor); d.rectangle([bb[0] - 8, bb[1] - 6, bb[2] + 8, bb[3] + 6], fill=(255, 255, 255), outline=col, width=2)
    d.multiline_text(q, t, font=F(f, True), fill=(30, 30, 30), anchor=anchor)

# 0 title picture
h = im("hero"); bg = h.getpixel((2, 2)); from PIL import ImageChops
b = ImageChops.difference(h, Image.new("RGB", h.size, bg)).getbbox(); m = 90
h.crop((max(0, b[0] - m), max(0, b[1] - m), min(h.width, b[2] + m), min(h.height, b[3] + m))).save("img/flat2_title.png")

# 1 overview
s, d = sheet(2700, 2050, "GRIND ZERO flat2 - overview")
s.paste(im("top").resize((1300, 1127)), (30, 110)); s.paste(im("under").resize((1127, 1300)), (1480, 110))
s.paste(im("left").resize((1300, 780)), (30, 1240))
d.text((60, 100), "Top: picture-size window, USB-C and switch on the left", font=F(28, True), fill=(40, 40, 40))
d.text((1500, 100), "Underside: one plate, 16 screws, 10 feet (front edge at the top)", font=F(28, True), fill=(40, 40, 40))
s.paste(im("face").resize((1230, 271)), (1430, 1480)); s.paste(im("face2").resize((1230, 271)), (1430, 1770))
d.text((1440, 1440), "Lettering A (default)", font=F(28, True), fill=(40, 40, 40)); d.text((1440, 1742), "Lettering B (layout = \"split\")", font=F(28, True), fill=(40, 40, 40))
s.save("img/flat2_overview.png")

# 2 inside, seen from below: px = (x)*k + cx, y down = +y
s, d = sheet(2300, 1750, "Inside, bottom plate off, seen from below (front edge at the top)")
a = im("inside"); s.paste(a, (500, 130)); k = 1500/128
P = lambda x, y: (500 + 650 + x*k, 130 + 750 + (y - 40)*k)
L = [((-44.4, -5.85), (60, 330), "J7 touch pads"), ((-49.5, 3.2), (60, 420), "USB-C (left wall)"), ((-51, 12.7), (60, 560), "Switch SW1"), ((-45.95, 24), (60, 700), "J5 display pads"),
     ((-33.4, 37.7), (60, 900), "J3 battery pads"), ((-17, 36.5), (60, 1010), "J4 battery plug"), ((-27.5, 49.4), (60, 1130), "Drain of the\nload-cell trough"), ((-28, -11.5), (60, 200), "Antenna, in front\nof the alu plate"),
     ((-41, -14.5), (640, 100), "Touch key T"), ((-13, -13.5), (900, 100), "Display lid"), ((45.1, -12), (1880, 210), "New: screw boss\nfront right"), ((41, -6), (1880, 330), "Touch key P"), ((22, 18), (1880, 560), "Battery 803040"),
     ((-10.8, 24.5), (1880, 760), "J8 load-cell pads"), ((-16.3, 8.7), (1880, 450), "J6 touch pads"), ((-11.4, 14.7), (1880, 660), "Board screws H1-H3\n(M2 x 3, from below)"), ((19.7, 49.4), (1880, 960), "Load-cell screws\n(reachable from outside)"), ((0, 78), (1880, 1200), "Screw bosses in\nthe middle")]
for p, q, t in L: mark(d, P(*p), q, t)
s.save("img/flat2_inside.png")

# 3 display
s, d = sheet(2700, 2050, "Display: tray, hot glue, lid (seen from below)")
for i, t in enumerate(["1  Tray with the exact window, prints without supports", "2  Display laid in: ribs locate the board", "3  Fill with hot glue (free ring round the glass)", "4  Lid: hook it in at the left, 2 screws M2 x 4 at the right"]):
    x, y = 30 + (i % 2)*1330, 150 + (i//2)*560; s.paste(im(f"t{i}").resize((1310, 996)).crop((0, 220, 1310, 720)), (x, y)); d.text((x + 16, y - 36), t, font=F(28, True), fill=(40, 40, 40))
s.paste(im("s_disp").resize((1000, 760)), (30, 1270)); d.text((46, 1236), "Section front to back", font=F(28, True), fill=(40, 40, 40))
s.paste(im("s_disp2").resize((1610, 537)), (1060, 1380)); d.text((1076, 1340), "Section left to right, behind the front wall", font=F(28, True), fill=(40, 40, 40))
kk = 760/19; Q = lambda y, z: (30 + 500 + (y + 8.5)*kk, 1270 + 380 - (z - 6.6)*kk)
for p, q, t in [((-10.4, 12.6), (330, 1300), "Window = picture + 0.2 mm"), ((-13, 11.6), (60, 1560), "Glass"), ((-16.9, 8.0), (60, 1880), "Lid 1.1"), ((-4.6, 9.3), (700, 1560), "Hot glue"), ((-3.4, 1.0), (690, 1960), "Bottom plate 1.4")]: mark(d, Q(*p), q, t, 24)
s.save("img/flat2_display.png")

# 4 switch and joint
s, d = sheet(2700, 1950, "Switch shutter, plate joint, load cell (sections)")
s.paste(im("s_sw").crop((0, 0, 1300, 1040)), (30, 130)); k = 1100/17; Q = lambda x, y: (30 + 650 + (x + 45.5)*k, 130 + 550 - (y - 13.7)*k)
d.text((46, 100), "Switch from above, cut at lever height", font=F(28, True), fill=(40, 40, 40))
for p, q, t in [((-52.4, 12.7), (60, 860), "Lever"), ((-48.8, 9.4), (300, 1120), "Shutter 0.6 on the lever, moves with it"), ((-50.0, 16.6), (60, 220), "Wall, slot 4.4 mm"), ((-45.5, 13.7), (900, 620), "Switch housing\nholds the shutter")]: mark(d, Q(*p), q, t, 26)
s.paste(im("s_joint").resize((1300, 1000)), (1370, 130)); k = 1000/14.5; Q = lambda x, z: (1370 + 650 + (x + 44)*k, 130 + 500 - (z - 5.2)*k)
d.text((1386, 100), "Left wall with a plate screw", font=F(28, True), fill=(40, 40, 40))
for p, q, t in [((-49.6, 0.1), (1400, 1080), "Rim stands 0.2 lower: drip edge"), ((-47.9, 1.8), (1400, 700), "Plate rests\non a ledge"), ((-45.1, 4.5), (2150, 560), "M2 x 6 in a 1.4 mm boss"), ((-41, 1.0), (2250, 1000), "Plate 1.4 mm")]: mark(d, Q(*p), q, t, 26)
s.paste(im("s_cell").resize((2640, 704)), (30, 1246)); d.text((46, 1206), "Load cell: wet trough with its own drain through the plate, closed towards the electronics", font=F(28, True), fill=(40, 40, 40))
s.save("img/flat2_details.png")

# 5 board fixing
s, d = sheet(2700, 2330, "Board C: 3 screws in the roof, USB-C socket carried from above, below and behind")
s.paste(im("u_board").resize((1300, 997)), (30, 150)); k = 997/1150; Q = lambda x, y: (30 + x*1300/1500, 150 + y*k)
d.text((46, 104), "Board on its screws (roof hidden, front edge at the lower right)", font=F(28, True), fill=(40, 40, 40))
for p, q, t in [((114, 458), (60, 300), "H2"), ((797, 385), (640, 330), "H1"), ((973, 513), (1010, 480), "H3"), ((339, 852), (60, 1060), "USB-C, cradle below it")]: mark(d, Q(*p), q, t, 26)
s.paste(im("s_h1").resize((1090, 1199)).crop((0, 60, 1090, 1057)), (1500, 150)); k = 1199/15; Q = lambda x, z: (1500 + 545 + (x + 11.4)*k, 150 + 600 - 60 - (z - 6)*k)
d.text((1516, 104), "Section through H1 (H2 and H3 are the same)", font=F(28, True), fill=(40, 40, 40))
for p, q, t in [((-13.6, 8.6), (1520, 640), "Post 6 mm wide,\npart of the roof"), ((-9.4, 7.5), (2200, 660), "Board, 1.0 mm"), ((-11.4, 5.8), (2200, 850), "M2 x 3 DIN 912, from below,\n2 mm of thread in the post"), ((-15.5, 1.0), (1520, 1000), "Bottom plate")]: mark(d, Q(*p), q, t, 26)
s.paste(im("s_usb"), (30, 1230)); k = 1100/17; Q = lambda x, z: (30 + 950 + (x + 42)*k, 1230 + 550 - (z - 6)*k)
d.text((46, 1184), "Section through the USB-C socket", font=F(28, True), fill=(40, 40, 40))
for p, q, t in [((-44, 8.5), (1010, 1420), "Pad of the roof right over the socket: stops lifting"), ((-41, 5.0), (1240, 1850), "Stop behind the socket (0.15 mm): takes the push of the plug"), ((-44.5, 2.8), (1240, 1970), "Cradle, super-glued to the plate; 0.1 mm below the socket"), ((-45.9, 1.45), (1240, 2090), "Two ribs in grooves, across the plug direction"), ((-49, 2.0), (60, 2270), "Left wall")]: mark(d, Q(*p), q, t, 26)
s.paste(im("u_plate").resize((720, 552)), (1960, 1230)); d.text((1976, 1184), "Cradle on the bottom plate", font=F(28, True), fill=(40, 40, 40))
s.save("img/flat2_board_fixing.png")

# 6 print plates
s, d = sheet(2700, 2150, "Print files (print position, slicer supports off)")
s.paste(im("plate_full").resize((1560, 1083)), (30, 170)); d.text((46, 110), "flat2_full.3mf - everything", font=F(30, True), fill=(40, 40, 40))
s.paste(im("plate_bed").resize((1060, 883)), (1610, 170)); d.text((1626, 110), "Shell from the bed side: designed-in supports", font=F(30, True), fill=(40, 40, 40))
s.paste(im("plate_test").resize((1700, 803)), (30, 1310)); d.text((46, 1264), "flat2_test.3mf - front left corner, print this first", font=F(30, True), fill=(40, 40, 40))
for i, (n, t) in enumerate([("shell_pla", "Shell - PLA"), ("block", "Load-cell block - PETG (full only)"), ("sup_pla", "Supports - PLA"), ("sup_petg", "Support interface - PETG"), ("bottom_plate", "Bottom plate - PLA"), ("display_lid", "Display lid - PLA"), ("usb_cradle", "USB cradle - PLA"), ("switch_shutter", "Switch shutter + spare - PLA"), ("bezel", "Bezel + inlay - 2 colours (full only)")]):
    y = 1330 + i*72; d.rectangle([1800, y, 1850, y + 44], fill=C[n], outline=(60, 60, 60)); d.text((1870, y + 6), t, font=F(30), fill=(30, 30, 30))
s.save("img/flat2_print.png")

# 7 TPU parts
if os.path.exists(f"{W}/tpu_slider.off"):
    s, d = sheet(2700, 1030, "TPU parts on flat2: USB-C stopper and flat switch slider")
    s.paste(im("tpu1").resize((1310, 873)), (30, 140)); s.paste(im("tpu").resize((1310, 873)), (1360, 140))
    d.text((46, 98), "Before: cap over the whole lever, 3.6 mm proud", font=F(28, True), fill=(40, 40, 40)); d.text((1376, 98), "Now: flat slider, 0.8 mm thick, 0.9 mm proud, lever free", font=F(28, True), fill=(40, 40, 40))
    s.save("img/flat2_tpu.png")

# 8 sleeve
if os.path.exists(f"{W}/sleeve_sleeve_fit.off"):
    s, d = sheet(2700, 1120, "Protective sleeve for flat2")
    s.paste(im("v_out").resize((1560, 1055)).crop((0, 60, 1560, 1055)), (30, 110)); s.paste(im("v_in").resize((1040, 693)).crop((0, 100, 1040, 600)), (1630, 110)); s.paste(im("v_under").resize((1040, 693)).crop((0, 100, 1040, 600)), (1630, 620))
    d.text((60, 104), "Slide it in rear end first, display up", font=F(28, True), fill=(40, 40, 40)); d.text((1650, 104), "Seated", font=F(28, True), fill=(40, 40, 40)); d.text((1650, 614), "From below: catch tongue in the floor", font=F(28, True), fill=(40, 40, 40))
    s.save("img/flat2_sleeve.png")
    s, d = sheet(2700, 2010, "Sleeve sections (sleeve in ochre)")
    k = 560/26; X0 = 100 + 1250
    for i, (n, t) in enumerate((("v_y60", "Across, y 60: the rails carry the scale, fins between body and weighing plate hold it down"), ("v_y5", "Across, y 12.5: lane on the left for USB-C stopper and switch"))):
        s.paste(im(n), (100, 150 + i*620)); d.text((116, 112 + i*620), t, font=F(28, True), fill=(40, 40, 40))
    s.paste(im("v_x8"), (0, 1400)); d.text((116, 1356), "Along, x 8: one of the two catches at the mouth (left), stop at the closed end (right)", font=F(28, True), fill=(40, 40, 40))
    s.save("img/flat2_sleeve_sections.png")
