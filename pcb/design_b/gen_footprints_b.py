"""Footprint for the hand-soldered ESP32-S3 SuperMini (HW-747) on GRIND ZERO variant B -> pcb/lib/grindzero.pretty.

Dimensions (researched 2026-12-04, no caliper measurement):
  - nologo dimension drawing (web.archive.org capture 2025-06-02 of nologo.tech .../esp32s3supermini/dimension.jpg),
    measured on the 1600 px image at 30.71 px/mm: board 23.48 mm long (drawing: 23.50), pin span 20.32 mm centred
    (first pin 1.59 mm from the USB end), 18.00 mm between the castellated half-hole centres = board edges
    (user caliper value in docs/PARTS.md: 18.15 incl. burrs), inner full holes 1.27 mm inside the edge;
  - HW-747 product photo of the underside (user, 2026-12-04), scaled by the 2.54 mm pin pitch (~49 px/mm, +-0.3 mm):
    B+ / B- pads 1.8 x 1.7 mm, centres 1.84 mm from the USB end, top view x +2.0 (B+) / -1.6 (B-) from the centre;
    USB-C shell legs go through the SuperMini at x +-4.3, y 1.1 and 5.2 mm from the USB end -> clearance holes here.
Local frame (top view, KiCad Y down): origin = SuperMini outline centre, USB end at -Y, left row (TX, RX, 1-7) at -X.
Pads:
  - edge pins: SMD pads 2.6 x 1.5 mm, 1.0 mm outside the board edge for the soldering iron, 1.6 mm inside over the
    inner hole row,
  - B+/B-: plated holes 1.0 mm (a 0.6-0.8 mm wire fits), 1.5 mm ring on the top side (inside the 1.8 x 1.7 mm SuperMini pad),
    2.0 mm pad on the bottom side for the iron (>= 0.5 mm to the USB-leg clearance holes); the user fills the hole from below.
"""
import os
import uuid

import circuit as C

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "grindzero.pretty")
NS = uuid.UUID("0f6c9a2b-31d4-4e8a-9b7c-5e1d2a3f4b61")
W, H = 18.0, 23.5
PITCH, FIRST = 2.54, (23.5 - 8 * 2.54) / 2   # pin pitch, first pin centre from the USB end (centred, 1.59 mm)
BAT_Y, BN_X, BP_X = 1.84, -1.6, 2.0          # B+/B- pad centres (photo, +-0.3 mm)
LEG_X, LEG_Y = 4.3, (1.1, 5.2)               # USB-C shell legs through the SuperMini (photo)


def uid(*p):
    return str(uuid.uuid5(NS, "/".join(map(str, p))))


def main():
    name = "SuperMini_ESP32-S3_HW747"
    left, right = C.SUPERMINI_PINS
    out = [f'(footprint "{name}"', '(version 20241229)', '(generator "gen_footprints_b.py")', '(layer "F.Cu")',
           '(descr "ESP32-S3 SuperMini HW-747, hand-soldered via castellated edge pins; B+/B- through plated holes. '
           'positions from the nologo drawing and the HW-747 photo")',
           '(attr smd board_only exclude_from_pos_files exclude_from_bom)',
           f'(fp_text reference "REF**" (at 0 {-H / 2 - 1.5:.2f}) (layer "F.SilkS") (uuid "{uid(name, "ref")}") (effects (font (size 1 1) (thickness 0.15))))',
           f'(fp_text value "{name}" (at 0 {H / 2 + 1.5:.2f}) (layer "F.Fab") (uuid "{uid(name, "val")}") (effects (font (size 1 1) (thickness 0.15))))']
    y0 = -H / 2
    for row, x_edge, sgn in ((left, -W / 2, -1), (right, W / 2, 1)):
        for i, pin in enumerate(row):
            y = y0 + FIRST + i * PITCH
            cx = x_edge + sgn * (1.0 - 2.6 / 2)          # pad 2.6 long: 1.0 mm outside the edge, 1.6 mm inside (covers the inner hole)
            out.append(f'(pad "{pin}" smd roundrect (at {cx:.3f} {y:.3f}) (size 2.6 1.5) (layers "F.Cu" "F.Mask") '
                       f'(roundrect_rratio 0.2) (uuid "{uid(name, pin)}"))')
    for pin, x in (("BN", BN_X), ("BP", BP_X)):
        out.append(f'(pad "{pin}" thru_hole circle (at {x:.3f} {y0 + BAT_Y:.3f}) (size 1.5 1.5) (drill 1.0) (layers "*.Cu" "*.Mask") '
                   f'(uuid "{uid(name, pin, "pth")}"))')
        out.append(f'(pad "{pin}" smd circle (at {x:.3f} {y0 + BAT_Y:.3f}) (size 2.0 2.0) (layers "B.Cu" "B.Mask") '
                   f'(uuid "{uid(name, pin, "bot")}"))')
        out.append(f'(fp_text user "{"B-" if pin == "BN" else "B+"}" (at {x:.3f} {y0 + BAT_Y + 2.4:.3f}) (layer "B.SilkS") '
                   f'(uuid "{uid(name, pin, "txt")}") (effects (font (size 1.0 1.0) (thickness 0.16)) (justify mirror)))')
    for i, (sx, sy) in enumerate((sx, sy) for sx in (-LEG_X, LEG_X) for sy in LEG_Y):
        out.append(f'(pad "" np_thru_hole oval (at {sx:.3f} {y0 + sy:.3f}) (size 1.6 2.4) (drill oval 1.6 2.4) (layers "*.Cu" "*.Mask") '
                   f'(uuid "{uid(name, "leg", i)}"))')
    # outline of the SuperMini (fab + courtyard), USB-C overhang 1.7 mm (docs/PARTS.md, user caliper; the drawing shows ~2.2 mm)
    pts = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
    for k in range(4):
        (xa, ya), (xb, yb) = pts[k], pts[(k + 1) % 4]
        out.append(f'(fp_line (start {xa:.3f} {ya:.3f}) (end {xb:.3f} {yb:.3f}) (stroke (width 0.1) (type solid)) (layer "F.Fab") '
                   f'(uuid "{uid(name, "fab", k)}"))')
    out.append(f'(fp_rect (start -4.5 {-H / 2 - 1.7:.3f}) (end 4.5 {-H / 2 + 5.8:.3f}) (stroke (width 0.1) (type dash)) (layer "F.Fab") '
               f'(uuid "{uid(name, "usb")}"))')
    out.append(f'(fp_text user "USB-C" (at 0 {-H / 2 + 1.5:.2f}) (layer "F.Fab") (uuid "{uid(name, "usbtxt")}") '
               '(effects (font (size 0.8 0.8) (thickness 0.12))))')
    out.append(f'(fp_rect (start {-W / 2 - 1.25:.3f} {-H / 2 - 1.95:.3f}) (end {W / 2 + 1.25:.3f} {H / 2 + 0.25:.3f}) '
               f'(stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "{uid(name, "crt")}"))')
    out.append(f'(fp_text user "pin 1 rows: TX..7 left, 5V..8 right" (at 0 0) (layer "F.Fab") (uuid "{uid(name, "note")}") '
               '(effects (font (size 0.7 0.7) (thickness 0.1))))')
    out.append(")")
    with open(os.path.join(LIB, name + ".kicad_mod"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("written", name)


if __name__ == "__main__":
    main()
