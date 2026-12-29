"""Generate the GRIND ZERO wire-pad footprints into pcb/lib/grindzero.pretty.

PRELIMINARY (stage 2): pad sizes follow pcb/concept_a/REPORT.md (battery pads >= 1.5 x 2 mm,
BAT pad area 8.5 x 4.0 mm). Final sizes, silkscreen and placement are fixed in stage 3 (layout).
All pads are SMD on F.Cu: the board is assembled single-sided and wires are soldered from the top.
"""
import os
import uuid

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "grindzero.pretty")
NS = uuid.UUID("0f6c9a2b-31d4-4e8a-9b7c-5e1d2a3f4b60")


def uid(*p):
    return str(uuid.uuid5(NS, "/".join(map(str, p))))


def footprint(name, descr, n, pitch, w, h, labels, side=-1):
    """side -1: labels on the local -Y side of the pads, +1: on the +Y side (chosen per connector so the
    labels face the board interior, never the board edge)."""
    x0 = -(n - 1) * pitch / 2
    out = [f'(footprint "{name}"', "(version 20241229)", '(generator "gen_footprints.py")', '(generator_version "1.0")',
           '(layer "F.Cu")', f'(descr "{descr}")', '(tags "wire solder pad")', "(attr smd exclude_from_bom)",
           f'(property "Reference" "REF**" (at 0 {-(h / 2 + 1.2):.2f} 0) (layer "F.SilkS") (uuid "{uid(name, "ref")}") '
           "(effects (font (size 0.8 0.8) (thickness 0.12))))",
           f'(property "Value" "{name}" (at 0 {h / 2 + 1.2:.2f} 0) (layer "F.Fab") (uuid "{uid(name, "val")}") '
           "(effects (font (size 0.8 0.8) (thickness 0.12))))"]
    for i in range(n):
        x = x0 + i * pitch
        out.append(f'(pad "{i + 1}" smd rect (at {x:.3f} 0) (size {w} {h}) (layers "F.Cu" "F.Mask" "F.Paste") '
                   f'(uuid "{uid(name, "pad", i)}"))')
        if side == 0:      # labels on the bottom silkscreen under the pad (no room on top), mirrored for bottom reading
            out.append(f'(fp_text user "{labels[i]}" (at {x:.3f} 0 90) (layer "B.SilkS") (uuid "{uid(name, "lbl", i)}") '
                       '(effects (font (size 1.0 1.0) (thickness 0.15)) (justify mirror)))')
            continue
        out.append(f'(fp_text user "{labels[i]}" (at {x:.3f} {side * (h / 2 + 0.85):.2f} 0) (layer "F.SilkS") '
                   f'(uuid "{uid(name, "lbl", i)}") (effects (font (size 1.0 1.0) (thickness 0.15))))')
    cx = (n - 1) * pitch / 2 + w / 2 + 0.25
    cy = h / 2 + 0.25
    out.append(f'(fp_rect (start {-cx:.3f} {-cy:.3f}) (end {cx:.3f} {cy:.3f}) (stroke (width 0.05) (type default)) '
               f'(fill no) (layer "F.CrtYd") (uuid "{uid(name, "crt")}"))')
    out.append(")")
    with open(os.path.join(LIB, f"{name}.kicad_mod"), "w") as f:
        f.write("\n".join(out) + "\n")


def led_sideview():
    """Lite-On LTST-S270KRKT side-view LED. Land per datasheet p.7: 2 pads 1.10 x 1.10 mm, gap 0.90 mm.
    Pad 1 = cathode (matches the schematic symbol), pad 2 = anode. Package p.1: body 1.65 x 0.68 with the
    lens (0.47 mm) on one long side; here the lens side is local -Y (F.Fab shows it, silkscreen arrow points
    the light direction). The JLC rotation must be checked against this in stage 4."""
    name = "LED_SideView_LTST-S270_LiteOn"
    out = [f'(footprint "{name}"', "(version 20241229)", '(generator "gen_footprints.py")', '(generator_version "1.0")',
           '(layer "F.Cu")', '(descr "Lite-On LTST-S270KRKT side-view LED, land 1.10x1.10 gap 0.90 (datasheet p.7); lens towards -Y")',
           '(tags "LED side view")', "(attr smd)",
           f'(property "Reference" "REF**" (at 0 1.6 0) (layer "F.SilkS") (uuid "{uid(name, "ref")}") (effects (font (size 0.6 0.6) (thickness 0.1))))',
           f'(property "Value" "{name}" (at 0 2.4 0) (layer "F.Fab") (uuid "{uid(name, "val")}") (effects (font (size 0.5 0.5) (thickness 0.08))))']
    for num, x in (("1", -1.0), ("2", 1.0)):
        out.append(f'(pad "{num}" smd rect (at {x} 0) (size 1.1 1.1) (layers "F.Cu" "F.Mask" "F.Paste") (uuid "{uid(name, "pad", num)}"))')
    # body 1.65 x 0.68 centred on the terminals, lens 0.47 deep on the -Y side
    out.append(f'(fp_rect (start -0.825 -0.34) (end 0.825 0.34) (stroke (width 0.08) (type default)) (fill no) (layer "F.Fab") (uuid "{uid(name, "body")}"))')
    out.append(f'(fp_rect (start -0.6 -0.81) (end 0.6 -0.34) (stroke (width 0.08) (type default)) (fill no) (layer "F.Fab") (uuid "{uid(name, "lens")}"))')
    out.append(f'(fp_text user "K" (at -1.0 1.5 0) (layer "F.SilkS") (uuid "{uid(name, "k")}") (effects (font (size 1.0 1.0) (thickness 0.15))))')
    out.append(f'(fp_poly (pts (xy 0 0.85) (xy -0.3 1.25) (xy 0.3 1.25)) (stroke (width 0.08) (type solid)) (fill yes) (layer "F.SilkS") (uuid "{uid(name, "arrow")}"))')
    out.append(f'(fp_rect (start -1.8 -1.3) (end 1.8 0.8) (stroke (width 0.05) (type default)) (fill no) (layer "F.CrtYd") (uuid "{uid(name, "crt")}"))')
    out.append(")")
    with open(os.path.join(LIB, f"{name}.kicad_mod"), "w") as f:
        f.write("\n".join(out) + "\n")


def mouse_bite(n=5, d=0.6, pitch=1.0):
    """Mouse-bite (stamp-hole) row for JLCPCB break-off tabs: n NPTH of d mm at pitch mm (JLC guide: 5-8 holes of
    0.6 mm, 0.35-0.4 mm web between holes)."""
    name = f"MouseBite_{n}x{d}_P{pitch}"
    out = [f'(footprint "{name}"', "(version 20241229)", '(generator "gen_footprints.py")', '(generator_version "1.0")',
           '(layer "F.Cu")', f'(descr "Mouse-bite row, {n} NPTH d {d} mm, pitch {pitch} mm")', '(tags "panel mouse bite")',
           "(attr board_only exclude_from_pos_files exclude_from_bom)",
           f'(property "Reference" "MB**" (at 0 -1 0) (layer "F.Fab") (uuid "{uid(name, "ref")}") (effects (font (size 0.5 0.5) (thickness 0.08))))',
           f'(property "Value" "{name}" (at 0 1 0) (layer "F.Fab") (uuid "{uid(name, "val")}") (effects (font (size 0.5 0.5) (thickness 0.08))))']
    x0 = -(n - 1) * pitch / 2
    for i in range(n):
        out.append(f'(pad "" np_thru_hole circle (at {x0 + i * pitch:.3f} 0) (size {d} {d}) (drill {d}) (layers "*.Cu" "*.Mask") '
                   f'(uuid "{uid(name, "h", i)}"))')
    out.append(")")
    with open(os.path.join(LIB, f"{name}.kicad_mod"), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    mouse_bite()
    led_sideview()
    footprint("WirePads_1x2", "2 SMD wire pads 1.5x2.0 mm, pitch 2.54 mm (preliminary)", 2, 2.54, 1.5, 2.0, ["1", "2"])
    footprint("WirePads_1x3", "3 SMD wire pads 1.5x2.0 mm, pitch 2.54 mm (preliminary)", 3, 2.54, 1.5, 2.0, ["1", "2", "3"])
    footprint("WirePads_1x4", "4 SMD wire pads 1.5x2.0 mm, pitch 2.54 mm (preliminary)", 4, 2.54, 1.5, 2.0, ["1", "2", "3", "4"])
    footprint("WirePads_1x5", "5 SMD wire pads 1.5x2.0 mm, pitch 2.54 mm (preliminary)", 5, 2.54, 1.5, 2.0, ["1", "2", "3", "4", "5"])
    footprint("ServicePads_1x3_P1.8", "3 SMD service pads 1.1x1.8 mm, pitch 1.8 mm (UART)", 3, 1.8, 1.1, 1.8, ["TX", "RX", "G"])
    footprint("ServicePads_1x5_P1.8", "5 SMD service pads 1.1x1.8 mm, pitch 1.8 mm (spare GPIO)", 5, 1.8, 1.1, 1.8,
              ["16", "17", "21", "3V", "G"])
    # connector-specific pad sets: functional labels, label side towards the board interior (see gen_board placement)
    footprint("Pads_LoadCell", "Load cell wire pads E+ E- A- A+, 1.5x2.0 mm, pitch 2.54", 4, 2.54, 1.5, 2.0, ["E+", "E-", "A-", "A+"], 0)
    footprint("Pads_Switch", "Slide switch wire pads ON / COM / OFF, 1.5x2.0 mm, pitch 2.54", 3, 2.54, 1.5, 2.0, ["ON", "C", "OF"], 1)
    footprint("Pads_NTC", "NTC wire pads, 1.5x2.0 mm, pitch 2.54", 2, 2.54, 1.5, 2.0, ["NTC", "G"], 0)
    footprint("Pads_OLED", "OLED wire pads 3V3 G SDA SCL, 1.5x2.0 mm, pitch 2.54", 4, 2.54, 1.5, 2.0, ["3V3", "G", "SDA", "SCL"], 0)
    footprint("Pads_TouchT", "Touch (tare) wire pads, 1.5x2.0 mm, pitch 2.54", 3, 2.54, 1.5, 2.0, ["V", "G", "T"], 0)
    footprint("Pads_TouchP", "Touch (power) wire pads, 1.5x2.0 mm, pitch 2.54", 3, 2.54, 1.5, 2.0, ["V", "G", "P"], 0)
    footprint("Pads_UART", "UART service pads, 1.1x1.8 mm, pitch 1.8", 3, 1.8, 1.1, 1.8, ["TX", "RX", "G"], -1)
    footprint("Pads_Spare", "Spare GPIO service pads, 1.1x1.8 mm, pitch 1.8", 5, 1.8, 1.1, 1.8, ["16", "17", "21", "3V", "G"], 0)
    footprint("Pads_Battery", "Battery pads 3.0x3.5 mm, pitch 4.5 (BAT+ / BAT-)", 2, 4.5, 3.0, 3.5, ["BAT+", "BAT-"], 0)
    footprint("WirePads_1x2_Battery", "Battery SMD pads 3.0x3.5 mm, pitch 4.5 mm, fits the 8.5x4.0 mm BAT area (preliminary)",
              2, 4.5, 3.0, 3.5, ["+", "-"])
    print("ok")
