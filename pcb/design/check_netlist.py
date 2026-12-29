"""Stage 2 netlist check for GRIND ZERO.

1. Parses the netlist that KiCad exports from the schematic (pcb/kicad/grindzero.net.xml).
2. Compares it with circuit.py: every component, value, footprint, LCSC number and every pin -> net.
3. Compares every pin of every active part / connector with EXPECT, a second, hand-written table of what
   the datasheet requires. EXPECT is written independently of circuit.py on purpose (two encodings of the
   same intent catch transcription errors); each line names its reason.
4. Recomputes the design values (charge current, timer, AVDD, dividers, RC) from the resistor values
   found in the netlist.

Writes checks/stage2_netlist_check.md and exits non-zero on any failure.
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

import circuit as C

HERE = os.path.dirname(os.path.abspath(__file__))
NETLIST = os.path.join(HERE, "..", "kicad", "grindzero.net.xml")
REPORT = os.path.join(HERE, "checks", "stage2_netlist_check.md")

NC = None
# ref: {pin: (expected net, reason)}
EXPECT = {
    "J1": {"A4B9": ("VBUS", "VBUS contact"), "B4A9": ("VBUS", "VBUS contact"),
           "A5": ("CC1", "CC1 -> 5.1k Rd (sink)"), "B5": ("CC2", "CC2 -> 5.1k Rd (sink)"),
           "A6": ("USB_DP", "D+ row A"), "B6": ("USB_DP", "D+ row B (both rows joined, plug flip)"),
           "A7": ("USB_DN", "D- row A"), "B7": ("USB_DN", "D- row B"),
           "A8": (NC, "SBU unused"), "B8": (NC, "SBU unused"),
           "A1B12": ("GND", "GND"), "B1A12": ("GND", "GND"), "13": ("GND", "shell"), "14": ("GND", "shell")},
    "U1": {"1": ("USB_DP", "USBLC6 I/O1 (flow-through pair 1/6)"), "6": ("USB_DP", "I/O1"),
           "3": ("USB_DN", "I/O2 (pair 3/4)"), "4": ("USB_DN", "I/O2"),
           "5": ("3V3", "rail pin to 3V3 (REPORT 1.1: no D+ to VBUS path)"), "2": ("GND", "GND")},
    "D1": {"1": ("VBUS", "TVS cathode on VBUS"), "2": ("GND", "anode GND")},
    "U2": {"13": ("VBUS", "IN"), "1": ("TS", "TS -> 10k / NTC jumper"), "2": ("BPLUS", "BAT"), "3": ("BPLUS", "BAT"),
           "4": ("CE", "~CE: low = charge on; GPIO10 + 100k pull-down"), "5": ("GND", "EN2 = 0"),
           "6": ("EN1", "EN1 via 100k from USB_ON: 0/1 -> USB100/USB500 (DS table 'EN2 EN1')"),
           "7": ("PGOOD_N", "~PGOOD open drain -> auto-on P-FET gate"), "8": ("GND", "VSS"),
           "9": ("CHG_N", "~CHG open drain -> LED + GPIO14"), "10": ("VSYS", "OUT"), "11": ("VSYS", "OUT"),
           "12": ("ILIM", "ILIM 1.5k"), "14": ("TMR", "TMR 70k"),
           "15": ("GND", "TD to VSS = termination enabled; must not float (DS pin table, '72/'73 only)"),
           "16": ("ISET", "ISET"), "17": ("GND", "thermal pad to VSS")},
    "Q1": {"1": ("ISET_HI", "gate = GPIO11"), "2": ("GND", "source GND"), "3": ("ISET_SW", "drain to 2nd ISET resistor")},
    "Q2": {"1": ("PGOOD_N", "gate from ~PGOOD"), "2": ("VSYS", "source VSYS"), "3": ("USB_ON", "drain = USB_ON")},
    "D2": {"2": ("LED_A", "anode via 1k from 3V3"), "1": ("CHG_N", "cathode sinks into ~CHG")},
    "JP1": {"1": ("ISET_SW", "1000 mAh jumper"), "2": ("GND", "")},
    "JP2": {"2": ("TS", "centre pad = TS"), "1": ("TS_10K", "default bridge 1-2 -> 10k"), "3": ("NTC", "NTC option")},
    "J2": {"1": ("NTC", "NTC wire"), "2": ("GND", "NTC return")},
    "J3": {"1": ("BAT_P", "cell +"), "2": ("BAT_N", "cell -")},
    "Q3": {"1": ("RP_GATE", "gate"), "2": ("BPLUS", "source = internal B+"), "3": ("BAT_P", "drain = BAT+ pad (body diode conducts for discharge)")},
    "Q4": {"1": ("RP_NG", "gate via 100k from BAT+ pad"), "2": ("BAT_N", "source = BAT- pad"), "3": ("RP_GATE", "pulls P gate down")},
    "U3": {"5": ("DW_VCC", "VCC via 100R"), "6": ("BAT_N", "GND = cell -"), "2": ("DW_VM", "VM via 1k to P-"),
           "4": (NC, "TD test pin, open"), "1": ("DW_OD", "OD -> discharge FET"), "3": ("DW_OC", "OC -> charge FET")},
    "D4": {"1": ("BPLUS", "anode: fast charge of C7 when B+ rises"), "2": ("BPLUS", "second anode, parallel"),
           "3": ("DW_VCC", "cathode on DW01A VCC: blocks while B+ collapses (hold-up via R25/C7 only)")},
    "Q5": {"6": ("DW_OD", "G1 = discharge FET"), "1": ("BAT_N", "S1 at cell -"), "4": ("DW_OC", "G2 = charge FET"),
           "3": ("GND", "S2 at P- = system GND"), "2": ("FS_D", "common drain"), "5": ("FS_D", "common drain")},
    "U4": {"3": ("BPLUS", "VDD from the cell"), "2": ("BPLUS", "CELL sense"), "1": ("GND", "CTG to GND (DS)"),
           "6": ("GND", "QSTRT to GND when unused (DS)"), "4": ("GND", "GND"), "9": ("GND", "EP to GND"),
           "8": ("SDA", "SDA"), "7": ("SCL", "SCL"), "5": ("ALRT_N", "~ALRT open drain -> GPIO1")},
    "Q6": {"1": ("VBD_G", "gate, 100k to B+"), "2": ("BPLUS", "source B+"), "3": ("VBAT_TOP", "drain to divider")},
    "Q7": {"1": ("VBAT_EN", "gate = GPIO15"), "2": ("GND", "source"), "3": ("VBD_G", "pulls P gate low")},
    "JP3": {"1": ("VBE_J", "via 10k from 3V3"), "2": ("VBAT_EN", "stock-firmware option")},
    "U5": {"1": ("VSYS", "IN"), "2": ("GND", "GND"), "3": ("LDO_EN", "EN from BAV70 OR"), "4": (NC, "NC"),
           "5": ("V3V3_LDO", "OUT before the measurement jumper")},
    "JP4": {"1": ("V3V3_LDO", ""), "2": ("3V3", "closed by default")},
    "D3": {"1": ("AUTO_A", "anode 1 = USB_ON via AUTO-ON jumper"), "2": ("SW_COM", "anode 2 = switch common"),
           "3": ("LDO_EN", "common cathode -> EN")},
    "JP5": {"1": ("USB_ON", ""), "2": ("AUTO_A", "closed by default")},
    "J4": {"1": ("SW_ON", "ON throw, VSYS via 10k"), "2": ("SW_COM", "common"), "3": ("GND", "OFF throw")},
    "Q8": {"1": ("SWS_G", "gate from SW_COM via 100k"), "2": ("GND", ""), "3": ("SW_SENSE", "low = switch ON")},
    "SW1": {"1": ("ESP_EN", "A"), "2": ("ESP_EN", "B (A-B internal)"), "3": ("GND", "C"), "4": ("GND", "D")},
    "SW2": {"1": ("BOOT", "A"), "2": ("BOOT", "B"), "3": ("GND", "C"), "4": ("GND", "D")},
    "J5": {"1": ("3V3", "OLED VCC"), "2": ("GND", ""), "3": ("SDA", ""), "4": ("SCL", "")},
    "J6": {"1": ("3V3", ""), "2": ("GND", ""), "3": ("TOUCH_TARE", "GPIO4")},
    "J7": {"1": ("3V3", ""), "2": ("GND", ""), "3": ("TOUCH_PWR", "GPIO3")},
    "J8": {"1": ("UART_TX", "TXD0"), "2": ("UART_RX", "RXD0"), "3": ("GND", "")},
    "J9": {"1": ("GPIO16", ""), "2": ("GPIO17", ""), "3": ("GPIO21", ""), "4": ("3V3", ""), "5": ("GND", "")},
    "U7": {"1": ("3V3", "VSUP"), "16": ("3V3", "DVDD"), "3": ("AVDD", "AVDD regulated"), "4": ("VFB", "feedback divider"),
           "6": ("VBG", "bandgap bypass 0.1 uF"), "5": ("GND", "AGND"), "14": ("GND", "XI = 0: on-chip oscillator (DS)"),
           "13": (NC, "XO open with on-chip oscillator"), "2": ("HX_BASE", "BASE -> PNP base"),
           "8": ("INA_P", "A+"), "7": ("INA_N", "A-"), "10": (NC, "channel B unused [ASSUMED]"), "9": (NC, "channel B unused [ASSUMED]"),
           "11": ("HX_SCK", "PD_SCK"), "12": ("HX_DOUT", "DOUT"), "15": ("HX_RATE", "RATE 0 = 10 Hz, 1 = 80 Hz")},
    "Q9": {"1": ("HX_BASE", "S8550 base"), "2": ("3V3", "emitter to VSUP"), "3": ("AVDD", "collector = AVDD")},
    "J10": {"1": ("AVDD", "E+"), "2": ("GND", "E-"), "3": ("INA_N", "A-"), "4": ("INA_P", "A+")},
}
# ESP32-S3-MINI-1: pad = GPIO + 4 for GPIO0..21 (datasheet table 3-1)
GPIO = {0: "BOOT", 1: "ALRT_N", 2: "USB_PRESENT", 3: "TOUCH_PWR", 4: "TOUCH_TARE", 5: "HX_DOUT", 6: "HX_SCK",
        7: "VBAT_ADC", 8: "SDA", 9: "SCL", 10: "CE", 11: "ISET_HI", 12: "HX_RATE", 13: "SW_SENSE", 14: "CHG_N",
        15: "VBAT_EN", 16: "GPIO16", 17: "GPIO17", 18: NC, 19: "USB_DN", 20: "USB_DP", 21: "GPIO21"}
EXPECT["U6"] = {str(g + 4): (n, f"GPIO{g}") for g, n in GPIO.items()}
EXPECT["U6"].update({"3": ("3V3", "3V3"), "45": ("ESP_EN", "EN (CHIP_PU) with 10k/1uF"), "39": ("UART_TX", "TXD0"),
                     "40": ("UART_RX", "RXD0"), "GND": ("GND", "EPAD")})
for p in ("26", "27", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "41", "44"):
    EXPECT["U6"][p] = (NC, "unused (IO26/47/33/34/48/35-42/45/46: PSRAM/strap pins left open)")
for p in (1, 2, 42, 43) + tuple(range(46, 61)):
    EXPECT["U6"][str(p)] = ("GND", "GND")


def load():
    root = ET.parse(NETLIST).getroot()
    comps = {}
    for c in root.find("components"):
        f = {x.get("name"): (x.text or "") for x in c.find("fields")} if c.find("fields") is not None else {}
        comps[c.get("ref")] = dict(value=c.findtext("value"), fp=c.findtext("footprint") or "", lcsc=f.get("LCSC", ""))
    pinnet = {}
    for n in root.find("nets"):
        name = n.get("name")
        name = None if name.startswith("unconnected-") else name.split("/")[-1]
        for node in n.findall("node"):
            pinnet[(node.get("ref"), node.get("pin"))] = name
    return comps, pinnet


def rvalue(ref, comps):
    v = comps[ref]["value"].replace(" ", "")
    mult = {"k": 1e3, "M": 1e6}
    if v[-1] in mult:
        return float(v[:-1]) * mult[v[-1]]
    if "k" in v:
        a, b = v.split("k")
        return float(a + "." + b) * 1e3
    return float(v)


def main():
    comps, pinnet = load()
    rows, fails = [], []

    # --- 1. netlist == circuit.py ---
    want = {c["ref"]: c for c in C.COMPONENTS if not C.PARTS[c["part"]].get("flag")}
    if set(want) != set(comps):
        fails.append(f"component set differs: missing {sorted(set(want) - set(comps))}, extra {sorted(set(comps) - set(want))}")
    for ref, c in want.items():
        k = comps.get(ref)
        if not k:
            continue
        for fld in ("value", "fp", "lcsc"):
            if (k[fld] or "") != (c[fld] or ""):
                fails.append(f"{ref} {fld}: netlist '{k[fld]}' vs circuit.py '{c[fld]}'")
        for pin, net in c["pins"].items():
            got = pinnet.get((ref, pin), "MISSING")
            if got != net:
                fails.append(f"{ref}.{pin}: netlist {got} vs circuit.py {net}")
    n1 = len(fails)

    # --- 2. datasheet expectations ---
    for ref, pins in sorted(EXPECT.items(), key=lambda kv: (kv[0].rstrip("0123456789"), int("0" + "".join(ch for ch in kv[0] if ch.isdigit())))):
        defined = {p[0]: p[1] for p in C.PARTS[want[ref]["part"]]["pins"]}
        if set(defined) != set(pins):
            fails.append(f"EXPECT {ref}: pin set incomplete ({sorted(set(defined) ^ set(pins))})")
        for pin in sorted(pins, key=lambda s: (len(s), s)):
            exp, why = pins[pin]
            got = pinnet.get((ref, pin), "MISSING")
            ok = got == exp
            rows.append(f"| {ref} | {want[ref]['value']} | {pin} | {defined.get(pin, '?')} | {exp or 'NC'} | {got or 'NC'} | "
                        f"{'OK' if ok else '**FAIL**'} | {why} |")
            if not ok:
                fails.append(f"datasheet expectation {ref}.{pin}: expected {exp}, netlist {got}")
    n2 = len(fails) - n1

    # --- 3. computed design values ---
    def par(a, b):
        return a * b / (a + b)

    r = lambda x: rvalue(x, comps)  # noqa: E731
    calc = []
    iset_lo = 890 / r("R4")
    iset_hi = 890 / par(r("R4"), r("R5"))
    calc.append(("Charge current, ISET_HI = 0 (K_ISET 890 A*Ohm typ.)", f"{iset_lo * 1000:.0f} mA", 230 <= iset_lo * 1000 <= 260))
    calc.append(("Charge current, ISET_HI = 1 (R4 || R5)", f"{iset_hi * 1000:.0f} mA", 470 <= iset_hi * 1000 <= 520))
    calc.append(("ILIM (K_ILIM 1550 A*Ohm typ., inactive in USB500)", f"{1550 / r('R3'):.2f} A", 0.9 <= 1550 / r("R3") <= 1.2))
    rtmr = r("R7")
    tmr_h = 10 * 0.048 * rtmr / 3600   # DS eq. 7: t_MAXCHG = 10 x K_TMR x R_TMR, K_TMR = 48 s/kOhm typ.
    pre_min = 0.048 * rtmr / 60         # DS eq. 6: t_PRECHG = K_TMR x R_TMR
    calc.append(("Safety timer R_TMR (18-72 k) / t_MAXCHG / t_PRECHG (K_TMR 48 s/kOhm typ.)",
                 f"{rtmr / 1000:.0f} k / {tmr_h:.2f} h / {pre_min:.0f} min", 18e3 < rtmr < 72e3 and tmr_h > 2.5))
    avdd = 1.25 * (r("R41") + r("R42")) / r("R42")
    calc.append(("HX711 AVDD = VBG*(R41+R42)/R42, needs <= VSUP - 0.1 V", f"{avdd:.3f} V", 2.6 <= avdd <= 3.2))
    up = r("R16"), r("R17") + r("R18")
    calc.append(("USB_PRESENT at USB_ON = OUT max 4.5 V (GPIO <= 3.6 V)", f"{4.5 * up[1] / sum(up):.2f} V", 4.5 * up[1] / sum(up) <= 3.6))
    calc.append(("USB_PRESENT at USB_ON 4.4 V (logic high >= 2.48 V)", f"{4.4 * up[1] / sum(up):.2f} V", 4.4 * up[1] / sum(up) >= 0.75 * 3.3))
    vb = r("R30") / (r("R29") + r("R30"))
    calc.append(("VBAT_ADC at 4.2 V (ADC atten. 12 dB, <= 3.1 V)", f"{4.2 * vb:.2f} V", 4.2 * vb <= 3.1))
    # C7 10 uF 10 V X5R 0603 at 3 V bias: ~6.6 uF typ, ~4.9 uF worst (x0.75 tolerance/temperature) [ASSUMED, review S2-D]
    for label, ceff in (("typ", 6.6e-6), ("worst", 4.9e-6)):
        ceff = 2 * ceff                       # C7 + C24
        v20 = 3.0 * math.exp(-0.020 / (r("R25") * ceff))
        calc.append((f"DW01A VCC hold-up R25 x (C7 + C24) ({label} C): VCC after T_EDI max 20 ms, 3.0 V cell, B+ shorted to 0 V; need >= 2.0 V",
                     f"tau {r('R25') * ceff * 1000:.0f} ms, {v20:.2f} V", v20 >= 1.995))
    calc.append(("DW01A overcharge-trip shift I_CC x R25 (3 uA typ / 6 uA max)",
                 f"+{3e-6 * r('R25') * 1000:.0f} / +{6e-6 * r('R25') * 1000:.0f} mV", 6e-6 * r("R25") <= 0.065))
    calc.append(("ESP EN RC (10k x 1 uF)", f"{r('R37') * 1e-6 * 1000:.0f} ms", r("R37") == 10e3))
    calc.append(("CC Rd 5.1k (Type-C sink 5.1k +-20 %)", f"{r('R1'):.0f} / {r('R2'):.0f} Ohm", r("R1") == r("R2") == 5100))
    calc.append(("I2C pull-ups", f"{r('R38'):.0f} / {r('R39'):.0f} Ohm", r("R38") == r("R39") == 2200))
    for name, val, ok in calc:
        if not ok:
            fails.append(f"computed value out of range: {name} = {val}")

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w") as f:
        f.write("# Stage 2 netlist check\n\n")
        f.write("Generated by `pcb/design/check_netlist.py` from the netlist that KiCad exports "
                "(`kicad-cli sch export netlist --format kicadxml`).\n\n")
        f.write(f"- Components in netlist: {len(comps)} (PWR_FLAG symbols are not part of the netlist)\n")
        f.write(f"- Netlist vs circuit.py (values, footprints, LCSC, every pin): {'PASS' if n1 == 0 else f'{n1} FAIL'}\n")
        f.write(f"- Datasheet expectation table ({len(rows)} pins of {len(EXPECT)} parts): {'PASS' if n2 == 0 else f'{n2} FAIL'}\n")
        f.write(f"- Computed design values: {'PASS' if all(c[2] for c in calc) else 'FAIL'}\n\n")
        if fails:
            f.write("## Failures\n\n" + "\n".join(f"- {x}" for x in fails) + "\n\n")
        f.write("## Computed design values\n\n| Quantity | Value | OK |\n|---|---|---|\n")
        f.write("\n".join(f"| {a} | {b} | {'OK' if c else '**FAIL**'} |" for a, b, c in calc) + "\n\n")
        f.write("## Pin table (Soll = datasheet expectation, Ist = KiCad netlist)\n\n")
        f.write("| Ref | Part | Pin | Pin name | Soll | Ist | Result | Reason |\n|---|---|---|---|---|---|---|---|\n")
        f.write("\n".join(rows) + "\n")
    print(f"netlist vs circuit.py: {n1} fail; datasheet table: {n2} fail; computed: "
          f"{sum(not c[2] for c in calc)} fail; rows {len(rows)}")
    for x in fails:
        print("FAIL", x)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
