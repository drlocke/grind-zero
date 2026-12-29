"""Assembly paths of the flat variant that check_poc.py does not cover: python tools/check_modules.py <dir>  (exports of
export.sh, run with the repository .venv; writes tools/check_modules.md)
Moves the display, both touch keys, the battery and the plate + load cell along the paths of the assembly guide in
0.1 mm steps against the shell and the parts already in place, and the board + sled against the installed modules."""
import sys, os, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, "check_poc.py")).read().split("\nfor v in ")[0].replace("__file__", repr(os.path.join(HERE, "check_poc.py"))), "check_poc", "exec"))
V = "flat"; rows = []; bad = 0
def M(n): return to_mf(L(V, n))
def walk(way, step=0.1):
    """way: offsets (dx, dy, dz) from the final place, last one (0, 0, 0)"""
    for a, b in zip(way[:-1], way[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.ceil(np.abs(b - a).max() / step)))
        for i in range(n + 1): yield a + (b - a) * i / n
def run(name, part, way, obst):
    global bad
    ob = mf.Manifold.batch_boolean(obst, mf.OpType.Add); w = (0.0, None)
    for p in walk(way):
        v = (part.translate(list(p)) ^ ob).volume()
        if v > w[0]: w = (v, p.round(2).tolist())
    ok = w[0] < 0.01; bad += not ok
    rows.append(f"- {'OK' if ok else '**CHECK**'} – {name}: largest overlap {w[0]:.3f} mm³" + (f" at offset {w[1]}" if w[1] else ""))
shell = M("shell"); t = L(V, "d_touch").split(only_watertight=False); t.sort(key=lambda b: b.bounds[0][0])
T, P = map(to_mf, t); D = M("d_oled"); C = M("clamps")
way_T = [(45, 8, -14), (45, 8, -3.65), (45, 0, -3.65), (45, 0, -1.05), (0, 0, -1.05), (0, 0, 0)]
way_D = [(24.5, 8, -14), (24.5, 8, -3.45), (24.5, 0, -3.45), (24.5, 0, -0.85), (0, 0, -0.85), (0, 0, 0)]
way_P = [(-10, 8, -14), (-10, 8, -3.65), (-10, 0, -3.65), (-10, 0, -1.05), (0, 0, -1.05), (0, 0, 0)]
run("1 key T: up through the board bay, forward, up, 45 left over the screw bosses, up", T, way_T, [shell])
run("2 display: the same way, 24.5 left over the bosses", D, way_D, [shell, T])
run("3 key P: up, forward, up, 10 right over the foot island", P, way_P, [shell, T, D])
run("4 display clamp straight up, display and keys in place", C, [(0, 0, -14), (0, 0, 0)], [shell, T, D, P])
if __name__ == "__main__":
    unit = mf.Manifold.batch_boolean([M("plate"), M("d_hill"), M("d_cell")], mf.OpType.Add)
    run("plate + hill + load cell straight down from above", unit, [(0, 0, 25), (0, 0, 0)], [shell])
    mv, pts, h2 = moving_set(L(V, "sled"))
    sl = [(-6.1, -1.5, -14), (-6.1, -1.5, -0.2), (-6.1, 0, -0.2), (0, 0, -0.2), (0, 0, 0)]
    run("board + sled past the installed display, keys and display clamp", mv, sl, [T, D, P, C])
    glue = mbox(20.8, 39.5, 5.0, 25.2, 40.5, 9.0)
    run("board + sled past a 1.0 mm hot-glue blob over the wire hole on the bay side (x 23, z 7)", mv, sl, [glue])
    heads = mf.Manifold.batch_boolean([mf.Manifold.cylinder(2.0, 1.9, 1.9, 32).translate([x - 46.9, y - 16.3, 4.7]) for x, y in ((58.3, 31.0), (58.6, 16.0))], mf.OpType.Add)
    run("DIN 912 heads (3.8 x 2.0) at H1 / H3 on the board's way", heads, sl, [shell, T, D, P, C])
    run("battery straight up, board in place", M("d_batt"), [(0, 0, -14), (0, 0, 0)], [shell, mv])
    head = ["# Assembly paths of display, keys, battery, plate (flat)", "", "`tools/check_modules.py`; rigid parts without wires, nominal sizes.", ""]
    open(os.path.join(HERE, "check_modules.md"), "w").write("\n".join(head + rows) + "\n"); print("\n".join(rows)); print("FAIL" if bad else "PASS")
