"""Stage 2 netlist check for GRIND ZERO variant B (SuperMini), copy of pcb/design/check_netlist.py.

1. Parses the netlist that KiCad exports from the schematic (pcb/kicad_b/grindzero_b.net.xml).
2. Compares it with circuit.py: every component, value, footprint, LCSC number and every pin -> net.
3. Compares every pin of every active part / connector with EXPECT, a second, hand-written table of what
   the datasheet requires (written independently of circuit.py); each line names its reason.
4. Recomputes the design values (charge currents, dividers, AVDD, thermal) from the netlist resistor values.

Writes checks/stage2_netlist_check.md and exits non-zero on any failure.
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

import circuit as C

HERE = os.path.dirname(os.path.abspath(__file__))
NETLIST = os.path.join(HERE, "..", "kicad_b", "grindzero_b.net.xml")
REPORT = os.path.join(HERE, "checks", "stage2_netlist_check.md")

NC = None
# ref: {pin: (expected net, reason)}
EXPECT = {
    "J1": {"1": ("BAT_P", "cell +"), "2": ("BAT_N", "cell -")},
    "Q1": {"1": ("RP_G", "gate: 1M to B+ (off), pulled to cell- by Q4 only for a correct cell"),
           "2": ("BPLUS", "source = internal B+"), "3": ("BAT_P", "drain = BAT+ pad (body diode drain->source conducts only for a correct cell)")},
    "Q4": {"1": ("RP_NG", "gate via 100k from the BAT+ pad"), "2": ("BAT_N", "source at the BAT- pad"),
           "3": ("RP_G", "drain pulls the Q1 gate down")},
    "U1": {"1": (NC, "VT: vendor test pin, not used by the application (DS pin table)"),
           "2": ("BAT_N", "GND = negative terminal of the cell (DS)"), "3": ("XB_VDD", "VDD via R1 100R, C1 0.1 uF to GND (DS fig. 1)"),
           "4": ("GND", "VM = pack negative = system GND (DS)"), "5": ("GND", "VM (both pins)")},
    "U2": {"1": ("GND", "TEMP grounded = temperature sensing disabled (DS pin 1)"), "2": ("PROG", "R_PROG to GND"),
           "3": ("GND", "GND"), "4": ("VBUS", "VCC = USB 5 V (SuperMini 5V pin)"), "5": ("BPLUS", "BAT to the cell + side"),
           "6": ("STDBY_N", "open drain, low = charge done -> GPIO10"), "7": ("CHG_N", "open drain, low = charging -> GPIO2"),
           "8": ("VBUS", "CE high = enabled (DS pin 8)"), "9": ("GND", "exposed pad = GND")},
    "JP1": {"1": ("PROG_HI", "4.7k in parallel"), "2": ("GND", "")},
    "Q2": {"1": ("SW_G", "gate: 1M to B+, switch to GND"), "2": ("BPLUS", "source = cell side"),
           "3": ("SYS", "drain = SuperMini B+ (body diode SYS -> B+ only)")},
    "J2": {"1": ("SW_ON", "ON throw -> Q2 gate via 10k"), "2": ("GND", "common"), "3": ("SW_OFF_N", "OFF throw -> sense GPIO12")},
    "D1": {"1": ("VBUS", "cathode on VBUS (5V pin)"), "2": ("SYS", "anode on SuperMini B+, parallel to its BAT60B")},
    "U3": {"5V": ("VBUS", "VBUS"), "3V3": ("3V3", "LDO output"), "GND": ("GND", "GND"), "BP": ("SYS", "B+ = TP4054 BAT / BAT60B anode"),
           "BN": ("GND", "B- = GND on the SuperMini"), "TX": ("UART_TX", "GPIO43"), "RX": ("UART_RX", "GPIO44"),
           "IO1": ("SDA", "I2C (rear row, OLED pads)"), "IO2": ("SCL", "I2C"),
           "IO3": ("USB_SENSE", "ADC1_CH2, shared with the SuperMini's USB_IN divider (GP3)"),
           "IO4": ("SW_OFF_N", "switch sense (rear row, switch pads)"), "IO5": ("HX_DOUT", "HX711 DOUT"),
           "IO6": ("HX_SCK", "HX711 PD_SCK"), "IO7": ("HX_RATE", "HX711 RATE"),
           "IO8": ("TOUCH_TARE", "touch tare (front row, front pads)"), "IO9": ("VBAT_ADC", "ADC1_CH8, factor 2.0"),
           "IO10": ("STDBY_N", "TP4056 STDBY"), "IO11": ("CHG_N", "TP4056 CHRG"), "IO12": (NC, "free (wire to the SuperMini pin if needed)"),
           "IO13": ("TOUCH_PWR", "touch power, RTC GPIO for deep-sleep wake")},
    "J3": {"1": ("3V3", "OLED VCC"), "2": ("GND", ""), "3": ("SDA", ""), "4": ("SCL", "")},
    "J4": {"1": ("3V3", ""), "2": ("GND", ""), "3": ("TOUCH_TARE", "GPIO8")},
    "J5": {"1": ("3V3", ""), "2": ("GND", ""), "3": ("TOUCH_PWR", "GPIO13")},
    "J6": {"1": ("UART_TX", "TXD0"), "2": ("UART_RX", "RXD0"), "3": ("GND", "")},
    "U4": {"1": ("3V3", "VSUP"), "16": ("3V3", "DVDD"), "3": ("AVDD", "AVDD regulated"), "4": ("VFB", "feedback divider"),
           "6": ("VBG", "bandgap bypass 0.1 uF"), "5": ("GND", "AGND"), "14": ("GND", "XI = 0: on-chip oscillator (DS)"),
           "13": (NC, "XO open with on-chip oscillator"), "2": ("HX_BASE", "BASE -> PNP base"),
           "8": ("INA_P", "A+"), "7": ("INA_N", "A-"), "10": (NC, "channel B unused [ASSUMED]"), "9": (NC, "channel B unused [ASSUMED]"),
           "11": ("HX_SCK", "PD_SCK"), "12": ("HX_DOUT", "DOUT"), "15": ("HX_RATE", "RATE 0 = 10 Hz, 1 = 80 Hz")},
    "Q3": {"1": ("HX_BASE", "S8550 base"), "2": ("3V3", "emitter to VSUP"), "3": ("AVDD", "collector = AVDD")},
    "J7": {"1": ("AVDD", "E+"), "2": ("GND", "E-"), "3": ("INA_N", "A-"), "4": ("INA_P", "A+")},
}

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
    # TP4056 DS p.9 R_PROG table (k -> mA); the 1100 V / R formula reads ~15 % low against it -> use the table
    tab = [(1.1, 1000), (1.2, 900), (1.4, 780), (1.6, 690), (2, 580), (3, 400), (4, 300), (5, 250), (10, 130), (20, 70), (30, 50)]

    def i_tab(rk):
        for (a, ia), (b, ib) in zip(tab, tab[1:]):
            if a <= rk <= b:
                return (ia + (ib - ia) * (rk - a) / (b - a)) / 1000
        raise ValueError(rk)
    i_lo = i_tab(r("R3") / 1000)
    i_hi = i_tab(par(r("R3"), r("R4")) / 1000)
    i_mini = 0.100                              # SuperMini TP4054, R_PROG 10k (schematic PR3) -> 1000 V / 10k [ASSUMED same board]
    calc.append(("TP4056 charge current, JP1 open (DS table)", f"{i_lo * 1000:.0f} mA (+100 SuperMini = {(i_lo + i_mini) * 1000:.0f} mA)", 100 <= i_lo * 1000 <= 140))
    calc.append(("TP4056 charge current, JP1 closed (R3 || R4, DS table)", f"{i_hi * 1000:.0f} mA (+100 = {(i_hi + i_mini) * 1000:.0f} mA)", 300 <= i_hi * 1000 <= 420))
    calc.append(("Total charge rate for a 400 mAh cell, JP1 open (<= 0.7 C)", f"{(i_lo + i_mini) / 0.4:.2f} C", (i_lo + i_mini) / 0.4 <= 0.7))
    calc.append(("Total charge rate for an 800 mAh cell, JP1 closed (<= 0.7 C; JP1 label '>=800mAh')", f"{(i_hi + i_mini) / 0.8:.2f} C", (i_hi + i_mini) / 0.8 <= 0.7))
    p_worst = (5.25 - 3.0) * i_hi
    calc.append(("TP4056 dissipation, JP1 closed, 5.25 V in, 3.0 V cell (thermal regulation above)", f"{p_worst:.2f} W", p_worst <= 0.9))
    calc.append(("TP4056 termination C/10 (JP1 open / closed)", f"{i_lo * 100:.0f} / {i_hi * 100:.0f} mA", True))
    vb = r("R9") / (r("R8") + r("R9"))
    calc.append(("VBAT_ADC at 4.30 V (protection limit), ADC 12 dB <= 3.1 V; factor 2.0 as in the firmware", f"{4.3 * vb:.2f} V, factor {1 / vb:.2f}", 4.3 * vb <= 3.1 and abs(1 / vb - 2.0) < 1e-6))
    us = r("R11") / (r("R10") + r("R11"))
    calc.append(("USB_SENSE at USB 4.75 V (min) / 5.25 V (max)", f"{4.75 * us:.2f} / {5.25 * us:.2f} V", 5.25 * us <= 3.1))
    calc.append(("USB_SENSE on battery: VBUS = 4.25 V cell - 0.1 V Schottky at light load", f"{(4.25 - 0.1) * us:.2f} V", True))
    calc.append(("USB_SENSE at a sagging USB port 4.4 V; firmware threshold 2.14 V with hysteresis lies between",
                 f"{4.4 * us:.2f} V", (4.25 - 0.1) * us < 2.14 < 4.4 * us))
    calc.append(("Divider drain (VBAT + USB sense, battery 4.2 V)", f"{4.2 / (r('R8') + r('R9')) * 1e6:.1f} + {4.0 / (r('R10') + r('R11')) * 1e6:.1f} uA", True))
    calc.append(("Q2 gate pull-up drain while ON (4.2 V / R5)", f"{4.2 / r('R5') * 1e6:.1f} uA", 4.2 / r("R5") < 10e-6))
    calc.append(("Q1 gate pull-up drain via Q4, always (4.2 V / R1)", f"{4.2 / r('R1') * 1e6:.1f} uA", 4.2 / r("R1") < 10e-6))
    calc.append(("Q2 soft start R6 x C12", f"{r('R6') * 100e-9 * 1000:.1f} ms", True))
    avdd = 1.25 * (r("R16") + r("R17")) / r("R17")
    calc.append(("HX711 AVDD = VBG*(R16+R17)/R17, needs <= VSUP - 0.1 V", f"{avdd:.3f} V", 2.6 <= avdd <= 3.2))
    calc.append(("XB5353A VDD filter R2/C1 = 100 R / 0.1 uF (DS fig. 1)", f"{r('R2'):.0f} Ohm", r("R2") == 100))
    calc.append(("I2C pull-ups", f"{r('R14'):.0f} / {r('R15'):.0f} Ohm", r("R14") == r("R15") == 4700))
    for name, val, ok in calc:
        if not ok:
            fails.append(f"computed value out of range: {name} = {val}")

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w") as f:
        f.write("# Stage 2 netlist check (variant B)\n\n")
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
