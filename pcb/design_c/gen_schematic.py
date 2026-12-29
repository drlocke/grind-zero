"""Generate the GRIND ZERO variant C KiCad project (schematic only) from circuit.py (copy of pcb/design_b/gen_schematic.py).

Output: pcb/kicad_c/grindzero_c.kicad_pro, grindzero_c.kicad_sch (root) + one sub-sheet per SHEETS entry,
sym-lib-table, fp-lib-table, and the symbol library pcb/lib/grindzero_c_sch.kicad_sym.

Style: every pin ends in a net label (local label for nets on one sheet, global label for nets that
cross sheets) or a no-connect flag. Every pin has its own row and a 2.54 mm wire stub
before its label, so pin numbers stay readable. Of several pins with the same name only the first keeps a
driving type (power_out/output); the others are passive, so ERC sees one driver. Re-running is deterministic
(UUIDs are derived from names).
"""
import math
import os
import uuid

import circuit as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "kicad_c")
LIB = os.path.join(HERE, "..", "lib")
LIBNAME = "grindzero_c_sch"
PROJECT = "grindzero_c"
SCH_VERSION = "20250114"
SYM_VERSION = "20241209"
G = 2.54
NS = uuid.UUID("6b1f3c2e-8d7a-4f0e-9a51-0c2d6e9b7c13")


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(map(str, parts))))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def snap(v):
    return round(round(v / 1.27) * 1.27, 4)


def font(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})){extra})"


# --------------------------------------------------------------------------------------
# Symbol geometry
# --------------------------------------------------------------------------------------
TWO_PIN = {"R", "C", "SJ2"}
PITCH = 3.81   # pin row pitch: leaves room between a global-label box and a local label in the next row


def pin_len(part):
    longest = max(len(p[0]) for p in C.PARTS[part]["pins"])
    return 5.08 if longest > 2 else G


def prefix_for(part):
    for c in C.COMPONENTS:
        if c["part"] == part:
            return "".join(ch for ch in c["ref"].lstrip("#") if ch.isalpha())
    return "U"


def geometry(part):
    """Return dict: pins -> (x, y, angle) in library coords (y up), body rect, flags."""
    pdef = C.PARTS[part]["pins"]
    pins = {}
    if part in TWO_PIN:
        pins[pdef[0][0]] = (-5.08, 0.0, 0)
        pins[pdef[1][0]] = (5.08, 0.0, 180)
        return dict(pins=pins, rect=(-2.54, 1.016, 2.54, -1.016), names=False, top=1.016, bottom=-1.016, stacked=set())
    left = [p for p in pdef if p[3] == "L"]
    right = [p for p in pdef if p[3] == "R"]

    def slots(side):
        order = [p[0] for p in side]
        return order, {n: i for i, n in enumerate(order)}

    lo, li = slots(left)
    ro, ri = slots(right)
    rows = max(len(lo), len(ro), 1)
    maxl = max([len(p[1]) for p in left] + [0])
    maxr = max([len(p[1]) for p in right] + [0])
    hw = math.ceil(((maxl + maxr) * 1.0 + 3.0) / 2 / G) * G
    hw = max(hw, 2 * G)
    top = round((rows - 1) * PITCH / 2 / 1.27) * 1.27
    plen = pin_len(part)
    stacked = set()
    for side, idx, x, ang in ((left, li, -(hw + plen), 0), (right, ri, hw + plen, 180)):
        first = {}
        for p in side:
            y = round(top - idx[p[0]] * PITCH, 4)
            pins[p[0]] = (x, y, ang)
            if p[1] in first:
                stacked.add(p[0])      # same name as an earlier pin: duplicate (not stacked any more)
            else:
                first[p[1]] = p[0]
    ytop = top + G
    ybot = round(top - (rows - 1) * PITCH - G, 4)
    return dict(pins=pins, rect=(-hw, ytop, hw, ybot), names=True, top=ytop, bottom=ybot, stacked=stacked)


def pin_type(part, num, geo):
    for p in C.PARTS[part]["pins"]:
        if p[0] == num:
            t = p[2]
            # stacked duplicates of a driving pin become passive (one driver per stack)
            if num in geo["stacked"] and t in ("power_out", "output"):
                return "passive"
            return t
    raise KeyError(num)


def lib_symbol(part, full_name):
    geo = geometry(part)
    pdef = C.PARTS[part]
    flag = pdef.get("flag", False)
    pre = "#FLG" if flag else prefix_for(part)
    bom = "no" if (flag or not pdef.get("bom", True)) else "yes"
    board = "no" if flag else "yes"
    short = full_name.split(":")[-1]
    x0, y0, x1, y1 = geo["rect"]
    out = [f"(symbol {q(full_name)}"]
    if not geo["names"] or flag:
        out.append("(pin_names (offset 0) (hide yes))")
    else:
        out.append("(pin_names (offset 0.508))")
    if part in TWO_PIN or flag or part == "TP":
        out.append("(pin_numbers (hide yes))")
    out.append(f"(exclude_from_sim no) (in_bom {bom}) (on_board {board})")
    out.append(f'(property "Reference" {q(pre)} (at 0 {geo["top"] + 1.27:.2f} 0) {font()})')
    out.append(f'(property "Value" {q(short)} (at 0 {geo["bottom"] - 1.27:.2f} 0) {font()})')
    out.append(f'(property "Footprint" {q(pdef.get("fp", ""))} (at 0 0 0) (hide yes) {font()})')
    out.append(f'(property "Datasheet" "" (at 0 0 0) (hide yes) {font()})')
    out.append(f'(property "Description" {q(pdef.get("ds", ""))} (at 0 0 0) (hide yes) {font()})')
    out.append(f'(symbol {q(short + "_0_1")}')
    if part == "C":
        out.append("(polyline (pts (xy -0.508 -1.524) (xy -0.508 1.524)) (stroke (width 0.3048) (type default)) (fill (type none)))")
        out.append("(polyline (pts (xy 0.508 -1.524) (xy 0.508 1.524)) (stroke (width 0.3048) (type default)) (fill (type none)))")
        out.append("(polyline (pts (xy -2.54 0) (xy -0.508 0)) (stroke (width 0) (type default)) (fill (type none)))")
        out.append("(polyline (pts (xy 0.508 0) (xy 2.54 0)) (stroke (width 0) (type default)) (fill (type none)))")
    elif flag:
        out.append("(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) "
                   "(stroke (width 0) (type default)) (fill (type none)))")
    else:
        out.append(f"(rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.254) (type default)) "
                   f"(fill (type {'background' if geo['names'] else 'none'})))")
    out.append(")")
    out.append(f'(symbol {q(short + "_1_1")}')
    for p in pdef["pins"]:
        num, name = p[0], p[1]
        x, y, ang = geo["pins"][num]
        if flag:
            x, y, ang = 0.0, 0.0, 90
        length = 0 if flag else (G if part in TWO_PIN else pin_len(part))
        out.append(f"(pin {pin_type(part, num, geo)} line (at {x:.2f} {y:.2f} {ang}) (length {length}) "
                   f"(name {q(name)} {font()}) (number {q(num)} {font()}))")
    out.append(")")
    out.append("(embedded_fonts no))")
    return "\n".join(out), geo


# --------------------------------------------------------------------------------------
# Sheet layout
# --------------------------------------------------------------------------------------
PAPER = {"A3": (420.0, 297.0), "A2": (594.0, 420.0)}


def net_scope():
    sheets_of = {}
    for c in C.COMPONENTS:
        for net in c["pins"].values():
            if net:
                sheets_of.setdefault(net, set()).add(c["sheet"])
    return {n: ("global" if len(s) > 1 else "local") for n, s in sheets_of.items()}


SCOPE = net_scope()


def label_len(net):
    return len(net) * 1.05 + (4.5 if SCOPE[net] == "global" else 1.5)


STUB = 2.54


def extents(comp, geo):
    left = right = 2.0 + STUB
    for num, net in comp["pins"].items():
        x, y, ang = geo["pins"][num]
        ln = label_len(net) + STUB if net else 1.5
        if x < 0:
            left = max(left, ln)
        else:
            right = max(right, ln)
    x0, y0, x1, y1 = geo["rect"]
    w = (x1 - x0) + 2 * (G if comp["part"] in TWO_PIN else pin_len(comp["part"])) + left + right
    h = (y0 - y1) + 6.0
    return w, h, left


def layout(sheet, geos):
    comps = [c for c in C.COMPONENTS if c["sheet"] == sheet]
    for paper in ("A3", "A2"):
        W, H = PAPER[paper]
        xmin, xmax, y = 12.7, W - 12.7, 22.86
        x, rowh, placed, ok = xmin, 0.0, [], True
        for c in comps:
            w, h, left = extents(c, geos[c["part"]])
            if x + w > xmax:
                x, y, rowh = xmin, y + rowh + 3.81, 0.0
            geo = geos[c["part"]]
            plen = G if c["part"] in TWO_PIN else pin_len(c["part"])
            ox = snap(x + left + plen - geo["rect"][0])
            oy = snap(y + 3.0 + geo["rect"][1])
            placed.append((c, ox, oy))
            x += w + 5.08
            rowh = max(rowh, h)
        if y + rowh < H - 60:      # keep room for the notes block and title block
            return paper, placed, y + rowh
    raise RuntimeError(f"sheet {sheet} does not fit on A2")


# --------------------------------------------------------------------------------------
# Writers
# --------------------------------------------------------------------------------------
def sym_instance(comp, ox, oy, full_name, path, geo):
    ref = comp["ref"]
    flag = C.PARTS[comp["part"]].get("flag", False)
    x0, y0, x1, y1 = geo["rect"]
    out = [f"(symbol (lib_id {q(full_name)}) (at {ox} {oy} 0) (unit 1)",
           f"(exclude_from_sim no) (in_bom {'no' if (flag or not comp['bom']) else 'yes'}) "
           f"(on_board {'no' if flag else 'yes'}) (dnp no) (fields_autoplaced yes)",
           f"(uuid {q(uid('sym', ref))})",
           f'(property "Reference" {q(ref)} (at {ox} {snap(oy - geo["top"] - 1.27)} 0) {font()})',
           f'(property "Value" {q(comp["value"])} (at {ox} {snap(oy - geo["bottom"] + 1.27)} 0) {font()})',
           f'(property "Footprint" {q(comp["fp"])} (at {ox} {oy} 0) (hide yes) {font()})',
           f'(property "Datasheet" "" (at {ox} {oy} 0) (hide yes) {font()})',
           f'(property "Description" {q(C.PARTS[comp["part"]].get("ds", ""))} (at {ox} {oy} 0) (hide yes) {font()})',
           f'(property "LCSC" {q(comp["lcsc"])} (at {ox} {oy} 0) (hide yes) {font()})',
           f'(property "Note" {q(comp["note"])} (at {ox} {oy} 0) (hide yes) {font()})']
    if flag:
        out[4] = f'(property "Value" {q(comp["value"])} (at {ox} {snap(oy - 3.81)} 0) {font()})'
        out[3] = out[3].replace(f"(at {ox} {snap(oy - geo['top'] - 1.27)} 0) {font()}",
                                f"(at {ox} {oy} 0) (hide yes) {font()}")
    for num in comp["pins"]:
        out.append(f"(pin {q(num)} (uuid {q(uid('pin', ref, num))}))")
    out.append(f'(instances (project {q(PROJECT)} (path {q(path)} (reference {q(ref)}) (unit 1))))')
    out.append(")")
    return "\n".join(out)


def pin_abs(geo, num, ox, oy, flag=False):
    if flag:
        return ox, oy, 90
    x, y, ang = geo["pins"][num]
    return snap(ox + x), snap(oy - y), ang


def label_at(net, x, y, side, key):
    """side: 'L' text extends left, 'R' right, 'U' up."""
    ang = {"L": 180, "R": 0, "U": 90, "D": 270}[side]
    just = {"L": "right", "R": "left", "U": "left", "D": "right"}[side]
    if SCOPE[net] == "global":
        return (f"(global_label {q(net)} (shape passive) (at {x} {y} {ang}) (fields_autoplaced yes) "
                f"(effects (font (size 1.27 1.27)) (justify {just})) (uuid {q(uid('gl', key))}) "
                f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) (hide yes) '
                f"(effects (font (size 1.27 1.27)) (justify {just}))))")
    return (f"(label {q(net)} (at {x} {y} {ang}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) "
            f"(uuid {q(uid('lb', key))}))")


def header(paper, sheet_uuid, title, page_title):
    return "\n".join([
        "(kicad_sch", f"(version {SCH_VERSION})", '(generator "eeschema")', '(generator_version "9.0")',
        f"(uuid {q(sheet_uuid)})", f"(paper {q(paper)})",
        "(title_block", f"(title {q(title)})", '(date "2026-12-04")', '(rev "C-S2-1")',
        f'(comment 1 {q(page_title)})', '(comment 2 "Generated by pcb/design_c/gen_schematic.py from circuit.py - do not edit by hand")',
        '(comment 3 "Signature: DrLocke")', ")"])


def notes_block(sheet, y, key):
    lines = [f"{c['ref']}: {c['note']}" for c in C.COMPONENTS if c["sheet"] == sheet and c["note"]]
    text = "Notes:\\n" + "\\n".join(l.replace('"', "'") for l in lines)
    return (f'(text "{text}" (exclude_from_sim no) (at 12.7 {snap(y + 7.62)} 0) '
            f"(effects (font (size 1.27 1.27)) (justify left top)) (uuid {q(uid('notes', key))}))")


def main():
    os.makedirs(OUT, exist_ok=True)
    parts_used = sorted({c["part"] for c in C.COMPONENTS})
    libsyms, geos = {}, {}
    for part in parts_used:
        txt, geo = lib_symbol(part, f"{LIBNAME}:{part}")
        libsyms[part] = txt
        geos[part] = geo

    # symbol library file (same content, unprefixed names)
    lib_txt = ["(kicad_symbol_lib", f"(version {SYM_VERSION})", '(generator "gen_schematic.py")', '(generator_version "1.0")']
    for part in parts_used:
        lib_txt.append(lib_symbol(part, part)[0])
    lib_txt.append(")")
    with open(os.path.join(LIB, f"{LIBNAME}.kicad_sym"), "w") as f:
        f.write("\n".join(lib_txt) + "\n")

    root_uuid = uid("root")
    sheet_syms = []
    for i, (sheet, title) in enumerate(C.SHEETS):
        sheet_uuid = uid("sheet", sheet)
        sym_uuid = uid("sheetsym", sheet)
        path = f"/{root_uuid}/{sym_uuid}"
        paper, placed, ybottom = layout(sheet, geos)
        used = sorted({c["part"] for c, _, _ in placed})
        body = [header(paper, sheet_uuid, "GRIND ZERO C (ESP32-C3)", f"Sheet {i + 2}: {title}"),
                "(lib_symbols", *[libsyms[p] for p in used], ")"]
        for c, ox, oy in placed:
            geo = geos[c["part"]]
            flag = C.PARTS[c["part"]].get("flag", False)
            body.append(sym_instance(c, ox, oy, f"{LIBNAME}:{c['part']}", path, geo))
            done = set()
            for num, net in c["pins"].items():
                x, y, ang = pin_abs(geo, num, ox, oy, flag)
                if (x, y) in done:
                    continue          # stacked pin: one label serves the stack
                done.add((x, y))
                key = f"{c['ref']}.{num}"
                if net is None:
                    body.append(f"(no_connect (at {x} {y}) (uuid {q(uid('nc', key))}))")
                else:
                    side = "D" if flag else ("L" if ang == 0 else "R")
                    if flag:
                        y2 = snap(y + STUB)
                        body.append(f"(wire (pts (xy {x} {y}) (xy {x} {y2})) (stroke (width 0) (type default)) "
                                    f"(uuid {q(uid('wire', key))}))")
                        y = y2
                    else:
                        x2 = snap(x - STUB) if side == "L" else snap(x + STUB)
                        body.append(f"(wire (pts (xy {x} {y}) (xy {x2} {y})) (stroke (width 0) (type default)) "
                                    f"(uuid {q(uid('wire', key))}))")
                        x = x2
                    body.append(label_at(net, x, y, side, key))
        body.append(notes_block(sheet, ybottom, sheet))
        body.append('(sheet_instances (path "/" (page "1")))')
        body.append("(embedded_fonts no)")
        body.append(")")
        with open(os.path.join(OUT, f"{sheet}.kicad_sch"), "w") as f:
            f.write("\n".join(body) + "\n")
        # root sheet symbol
        x, y = 30.48 + (i % 3) * 120.65, 50.8 + (i // 3) * 60.96
        sheet_syms.append("\n".join([
            f"(sheet (at {x} {y}) (size 101.6 30.48) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)",
            "(fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))",
            f"(uuid {q(sym_uuid)})",
            f'(property "Sheetname" {q(title)} (at {x} {snap(y - 0.7)} 0) (effects (font (size 1.27 1.27) (bold yes)) (justify left bottom)))',
            f'(property "Sheetfile" {q(sheet + ".kicad_sch")} (at {x} {snap(y + 31.18)} 0) (effects (font (size 1.27 1.27)) (justify left top)))',
            f'(instances (project {q(PROJECT)} (path {q("/" + root_uuid)} (page {q(str(i + 2))}))))',
            ")"]))

    root = [header("A4", root_uuid, "GRIND ZERO C (ESP32-C3)", "Sheet 1: overview"), "(lib_symbols)",
            f'(text "GRIND ZERO main board, variant C (ESP32-C3-WROOM-02, Economic PCBA) - schematic stage 2\\nConcept: docs/VARIANT_C_CONCEPT.md, report pcb/design_c/STAGE2_REPORT.md\\n'
            f'Single source of truth: pcb/design_c/circuit.py\\nNets that cross sheets use global labels." '
            f"(exclude_from_sim no) (at 30.48 30.48 0) (effects (font (size 1.778 1.778)) (justify left top)) (uuid {q(uid('roottext'))}))",
            *sheet_syms, '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
    with open(os.path.join(OUT, f"{PROJECT}.kicad_sch"), "w") as f:
        f.write("\n".join(root) + "\n")

    with open(os.path.join(OUT, "sym-lib-table"), "w") as f:
        f.write(f'(sym_lib_table\n  (version 7)\n  (lib (name "{LIBNAME}")(type "KiCad")(uri "${{KIPRJMOD}}/../lib/{LIBNAME}.kicad_sym")(options "")(descr "GRIND ZERO generated symbols"))\n)\n')
    with open(os.path.join(OUT, "fp-lib-table"), "w") as f:
        std = "".join(f'  (lib (name "{n}")(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{n}.pretty")(options "")(descr "KiCad stock"))\n'
                      for n in ("Resistor_SMD", "Capacitor_SMD", "Jumper", "TestPoint", "MountingHole", "Fiducial", "LED_SMD", "Connector_JST"))
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "grindzero")(type "KiCad")(uri "${KIPRJMOD}/../lib/grindzero.pretty")(options "")(descr "GRIND ZERO footprints"))\n' + std + ')\n')
    pro = os.path.join(OUT, f"{PROJECT}.kicad_pro")
    if not os.path.exists(pro):
        with open(pro, "w") as f:
            f.write('{\n  "meta": {\n    "filename": "grindzero_c.kicad_pro",\n    "version": 3\n  }\n}\n')
    print("written:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    errs = C.self_check()
    if errs:
        raise SystemExit("\n".join(errs))
    main()
