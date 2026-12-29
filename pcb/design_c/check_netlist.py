"""Stage 2 netlist check for GRIND ZERO variant C (ESP32-C3-WROOM-02), copy of pcb/design_b/check_netlist.py.

1. Parses the netlist that KiCad exports from the schematic (pcb/kicad_c/grindzero_c.net.xml).
2. Compares it with circuit.py: every component, value, footprint, LCSC number and every pin -> net.
3. Compares every pin of every active part / connector with EXPECT, a second, hand-written table of what
   the datasheet and the concept (docs/VARIANT_C_CONCEPT.md §2) require (written independently of circuit.py); each line names its reason.
4. Recomputes the design values (charge current, timers, dividers, logic levels, AVDD, NTC window) from the
   netlist resistor values.

Writes checks/stage2_netlist_check.md and exits non-zero on any failure.
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

import circuit as C

HERE = os.path.dirname(os.path.abspath(__file__))
NETLIST = os.path.join(HERE, "..", "kicad_c", "grindzero_c.net.xml")
REPORT = os.path.join(HERE, "checks", "stage2_netlist_check.md")

NC = None
# ref: {pin: (expected net, reason)}
EXPECT = {
    "J1": {"A4B9": ("VBUS", "VBUS"), "B4A9": ("VBUS", "VBUS"), "A5": ("CC1", "CC1 -> 5.1k Rd"), "B5": ("CC2", "CC2 -> 5.1k Rd"),
           "A6": ("USBC_DP", "D+ both orientations"), "B6": ("USBC_DP", "D+"), "A7": ("USBC_DN", "D-"), "B7": ("USBC_DN", "D-"),
           "A8": (NC, "SBU unused"), "B8": (NC, "SBU unused"), "A1B12": ("GND", "GND"), "B1A12": ("GND", "GND"),
           "13": ("GND", "shell"), "14": ("GND", "shell")},
    "U1": {"1": ("USBC_DP", "I/O1 on D+ at the connector"), "6": ("USBC_DP", "I/O1"), "3": ("USBC_DN", "I/O2 on D-"),
           "4": ("USBC_DN", "I/O2"), "5": ("3V3", "rail pin on 3V3, not VBUS (variant A REPORT 1.1)"), "2": ("GND", "GND")},
    "U2": {"13": ("VBUS", "IN = USB 5 V"), "4": ("CE", "CE: low = charge enabled; GPIO20 + 2.2k pull-down"),
           "6": ("EN1", "EN1 via 100k from USB_ON"), "5": ("GND", "EN2 = 0 -> with EN1 = 1: USB500 (DS table 2)"),
           "1": ("TS", "TS to the NTC jumper"), "15": ("GND", "TD = 0: termination enabled"), "14": ("TMR", "TMR resistor"),
           "12": ("ILIM", "ILIM resistor (mandatory)"), "16": ("ISET", "ISET resistor"), "10": ("VSYS", "OUT = system rail"),
           "11": ("VSYS", "OUT"), "2": ("BPLUS", "BAT to the cell side of the protection"), "3": ("BPLUS", "BAT"),
           "7": ("PGOOD_N", "open drain -> auto-on P-FET gate"), "9": ("CHG_N", "open drain -> LED + GPIO10"),
           "8": ("GND", "VSS"), "17": ("GND", "exposed pad = VSS")},
    "JP2": {"1": ("TS_NTC", "on-board NTC"), "2": ("TS", "BQ TS pin (centre pad)"), "3": ("TS_EXT", "wired NTC pads")},
    "RT1": {"1": ("TS_NTC", "NTC from TS to GND (DS fig. TS)"), "2": ("GND", "")},
    "J2": {"1": ("TS_EXT", "wired NTC"), "2": ("GND", "")},
    "JP1": {"1": ("ISET_HI", "4.7k in parallel"), "2": ("GND", "")},
    "Q1": {"1": ("PGOOD_N", "gate = PGOOD (low with USB)"), "2": ("VSYS", "source = VSYS"), "3": ("USB_ON", "drain = USB_ON")},
    "D1": {"2": ("LED_A", "anode via 1k from 3V3"), "1": ("CHG_N", "cathode pulled low by CHG while charging")},
    "J3": {"1": ("BAT_P", "cell +"), "2": ("BAT_N", "cell -")},
    "J4": {"1": ("BAT_P", "PH pin 1 = + (silkscreen)"), "2": ("BAT_N", "PH pin 2 = -")},
    "Q2": {"1": ("RP_G", "gate: 1M to BPLUS, pulled down by Q3 only for a correct cell"), "2": ("BPLUS", "source = internal B+"),
           "3": ("BAT_P", "drain = cell +, body diode conducts only for a correct cell")},
    "Q3": {"1": ("RP_NG", "gate via 100k from cell +"), "2": ("BAT_N", "source = cell -"), "3": ("RP_G", "drain pulls the Q2 gate")},
    "U3": {"1": (NC, "VT test pin open (DS)"), "2": ("BAT_N", "GND = cell - (DS)"), "3": ("XB_VDD", "VDD via 100R / 0.1 uF (DS fig. 1)"),
           "4": ("GND", "VM = pack - = system GND"), "5": ("GND", "VM")},
    "U4": {"3": ("BPLUS", "VDD from the cell (DS: 2.5-4.5 V)"), "2": ("BPLUS", "CELL sense = cell"), "1": ("GND", "CTG to GND (DS)"),
           "6": ("GND", "QSTRT to GND when unused (DS)"), "4": ("GND", "GND"), "9": ("GND", "EP to GND"),
           "8": ("SDA", "I2C"), "7": ("SCL", "I2C"), "5": (NC, "ALRT unused (concept §2, firmware polls)")},
    "U5": {"1": ("VSYS", "VIN = VSYS 4.4 V (max 5.5 V)"), "3": ("LDO_EN", "EN = BAV70 OR"), "2": ("GND", "GND"),
           "5": ("V3V3_LDO", "VOUT via the measurement jumper"), "4": (NC, "NC")},
    "D2": {"1": ("USB_ON", "anode 1: auto-on from USB"), "2": ("SW_COM", "anode 2: switch common"), "3": ("LDO_EN", "common cathode -> EN")},
    "SW1": {"1": ("SW_ON", "ON throw: VSYS via 10k"), "2": ("SW_COM", "common -> OR + sense"), "3": ("GND", "OFF throw = GND"),
            "4": ("GND", "mounting tab"), "5": ("GND", "mounting tab")},
    "Q4": {"1": ("SWS_G", "gate from the switch common via 100k"), "2": ("GND", "source"), "3": ("SWS_D", "drain -> 10k -> GPIO21")},
    "U6": {"1": ("3V3", "3V3"), "2": ("ESP_EN", "EN with RC + discharge diode"), "18": ("XTAL_P", "GPIO0 = XTAL_32K_P"),
           "17": ("XTAL_N", "GPIO1 = XTAL_32K_N"), "16": ("HX_RATE", "GPIO2 strap, pulled up -> RATE 80 SPS"),
           "15": ("TOUCH_TARE", "GPIO3 deep-sleep wake"), "3": ("TOUCH_PWR", "GPIO4 deep-sleep wake"),
           "4": ("USB_PRESENT", "GPIO5 deep-sleep wake"), "5": ("HX_DOUT", "GPIO6"), "6": ("HX_SCK", "GPIO7"),
           "7": ("SDA", "GPIO8 strap high via pull-up"), "8": ("SCL", "GPIO9 = BOOT strap high via pull-up"),
           "10": ("CHG_N", "GPIO10 charge status"), "13": ("USB_DN", "GPIO18 = USB D-"), "14": ("USB_DP", "GPIO19 = USB D+"),
           "11": ("CE", "GPIO20 (U0RXD) -> charger CE"), "12": ("SW_SENSE", "GPIO21 (U0TXD) <- switch sense via 10k"),
           "9": ("GND", "GND"), "19": ("GND", "EPAD = GND")},
    "D3": {"2": ("ESP_EN", "anode on EN"), "1": ("3V3", "cathode on 3V3: discharges C on power-down")},
    "Y1": {"1": ("XTAL_P_X", "crystal via 0R to GPIO0"), "2": ("XTAL_N_X", "crystal via 0R to GPIO1")},
    "J5": {"1": ("3V3", "OLED VCC"), "2": ("GND", ""), "3": ("SDA", ""), "4": ("SCL", "")},
    "J6": {"1": ("3V3", ""), "2": ("GND", ""), "3": ("TOUCH_TARE", "GPIO3")},
    "J7": {"1": ("3V3", ""), "2": ("GND", ""), "3": ("TOUCH_PWR", "GPIO4")},
    "U7": {"1": ("3V3", "VSUP"), "16": ("3V3", "DVDD"), "3": ("AVDD", "AVDD regulated"), "4": ("VFB", "feedback divider"),
           "6": ("VBG", "bandgap bypass 0.1 uF"), "5": ("GND", "AGND"), "14": ("GND", "XI = 0: on-chip oscillator (DS)"),
           "13": (NC, "XO open with on-chip oscillator"), "2": ("HX_BASE", "BASE -> PNP base"),
           "8": ("INA_P", "A+"), "7": ("INA_N", "A-"), "10": (NC, "channel B unused [ASSUMED]"), "9": (NC, "channel B unused [ASSUMED]"),
           "11": ("HX_SCK", "PD_SCK"), "12": ("HX_DOUT", "DOUT"), "15": ("HX_RATE", "RATE 0 = 10 Hz, 1 = 80 Hz")},
    "Q5": {"1": ("HX_BASE", "S8550 base"), "2": ("3V3", "emitter to VSUP"), "3": ("AVDD", "collector = AVDD")},
    "J8": {"1": ("AVDD", "E+"), "2": ("GND", "E-"), "3": ("INA_N", "A-"), "4": ("INA_P", "A+")},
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
    V3 = 3.3 * 1.02                    # RT9080 +2 % worst case
    VIH, VIL_BQ = 0.75 * V3, 0.4       # ESP32-C3 VIH = 0.75 VDD; BQ24073 logic VIL 0.4 V (SLUS810)
    RPULL = 45e3                       # ESP32-C3 internal pull-up / pull-down, typ (no min/max in the DS)
    K_ISET = (797, 890, 975)           # A*Ohm (SLUS810)
    i_lo = [k / r("R6") for k in K_ISET]
    i_hi = [k / par(r("R6"), r("R7")) for k in K_ISET]
    calc.append(("Charge current, JP1 open (K_ISET 797/890/975)", " / ".join(f"{x * 1000:.0f}" for x in i_lo) + " mA",
                 0.2 <= i_lo[1] <= 0.3))
    calc.append(("Charge current, JP1 closed (R6 || R7); USB500 limits the input to 450-500 mA", " / ".join(f"{x * 1000:.0f}" for x in i_hi) + " mA",
                 i_hi[1] <= 0.5))
    calc.append(("Charge rate 1000 mAh cell, JP1 open (<= 0.5 C)", f"{i_lo[2] / 1.0:.2f} C", i_lo[2] / 1.0 <= 0.5))
    calc.append(("Charge rate 800 mAh cell, JP1 closed (<= 0.7 C; JP1 label '>=800mAh')", f"{i_hi[2] / 0.8:.2f} C", i_hi[2] / 0.8 <= 0.7))
    p = (4.4 - 3.0) * i_lo[1] + (5.0 - 4.4) * (i_lo[1] + 0.05)
    calc.append(("BQ24073 dissipation, JP1 open, 3.0 V cell, 50 mA system load", f"{p:.2f} W", p <= 0.7))
    K_TMR = (36, 48, 60)               # s/kOhm (SLUS810)
    t_pre = [k * r("R8") / 1000 / 60 for k in K_TMR]
    t_max = [10 * x / 60 for x in t_pre]
    calc.append(("Precharge timer t_PRECHG = K_TMR x R8 (min / typ / max)", " / ".join(f"{x:.0f}" for x in t_pre) + " min", True))
    calc.append(("Fast-charge timer t_MAXCHG = 10 x t_PRECHG (min / typ / max)", " / ".join(f"{x:.1f}" for x in t_max) + " h", True))
    t_need = 0.85 * 1.2 / i_lo[0] + 1.0
    calc.append(("1200 mAh 903040 at the minimum current: 85 % CC + 1 h CV < t_MAXCHG min", f"{t_need:.1f} h < {t_max[0]:.1f} h",
                 t_need < t_max[0]))
    k = r("R13") / (r("R12") + r("R13"))
    up_max = 4.5 * k
    up_min_pd = 4.3 * par(r("R13"), RPULL) / (r("R12") + par(r("R13"), RPULL))
    calc.append(("USB_PRESENT at VSYS 4.5 V (<= 3.6 V, C3 abs. max VDD + 0.3)", f"{up_max:.2f} V", up_max <= 3.6))
    calc.append(("USB_PRESENT at VSYS 4.3 V with the 45k wake pull-down (>= VIH 0.75 x 3.37 V)", f"{up_min_pd:.2f} V >= {VIH:.2f} V", up_min_pd >= VIH))
    calc.append(("USB_PRESENT divider current while USB is present", f"{4.4 / (r('R12') + r('R13')) * 1e6:.0f} uA", True))
    ce = V3 * r("R9") / (r("R9") + RPULL)
    ce_w = V3 * r("R9") / (r("R9") + 22e3)
    calc.append(("CE with the U0RXD reset pull-up 45k typ / 22k (<= VIL 0.4 V of the BQ)", f"{ce:.2f} / {ce_w:.2f} V", ce_w <= VIL_BQ))
    calc.append(("CE current while the firmware disables charging (3.37 V / R9)", f"{V3 / r('R9') * 1000:.2f} mA", V3 / r("R9") <= 2e-3))
    calc.append(("GPIO21 (U0TXD) high against Q4 on: current through R24", f"{V3 / r('R24') * 1000:.2f} mA", V3 / r("R24") <= 0.5e-3))
    sw_com = 4.3 * (r("R21") + r("R22")) / (r("R20") + r("R21") + r("R22"))   # ON, light load; BAV70 branch draws only EN + 1M
    vg = sw_com * r("R22") / (r("R21") + r("R22"))
    calc.append(("Q4 gate with the switch ON (VSYS 4.3 V; AO3400A Vth <= 1.45 V)", f"{vg:.2f} V", vg >= 2.5))
    en = sw_com - 0.75
    calc.append(("LDO EN via BAV70 from the switch (Richtek RT9080: on >= 0.9 V, abs. max 6.5 V; clone sheets: VIH 2 V)", f"{en:.2f} V", 2.0 <= en <= 6.5))
    en_usb = 4.3 - 0.75
    calc.append(("LDO EN via BAV70 from USB_ON (VSYS 4.3 V)", f"{en_usb:.2f} V", 2.0 <= en_usb <= 6.5))
    calc.append(("Switch OFF: SW_COM = GND, LDO_EN pulled down by R19", f"{r('R19') / 1e6:.0f} MOhm", True))
    led = (3.3 - 2.0) / r("R14")
    calc.append(("Charge LED current (3.3 V - 2.0 V) / R14", f"{led * 1000:.1f} mA", 0.5e-3 <= led <= 5e-3))
    # NTC: TS bias 75 uA, VHOT 0.3 V, VCOLD 2.1 V (SLUS810); NCP15XH103F03RC B25/50 = 3380 K (fits the 0-50 degC window)
    B, R0, T0 = 3380.0, 10e3, 298.15
    t_of = lambda rr: 1 / (1 / T0 + math.log(rr / R0) / B) - 273.15  # noqa: E731
    th, tc = t_of(0.3 / 75e-6), t_of(2.1 / 75e-6)
    calc.append(("NTC window from TS 75 uA bias, VHOT 0.3 V / VCOLD 2.1 V", f"{tc:.1f} ... {th:.1f} degC", -3 <= tc <= 3 and 47 <= th <= 53))
    rise = 0.8473 * r("R28") * 60e-12
    calc.append(("I2C rise time 4.7k x 60 pF (<= 300 ns, 400 kHz fast mode)", f"{rise * 1e9:.0f} ns", rise <= 300e-9))
    avdd = 1.25 * (r("R30") + r("R31")) / r("R31")
    calc.append(("HX711 AVDD = VBG*(R30+R31)/R31, needs <= VSUP - 0.1 V", f"{avdd:.3f} V", 2.6 <= avdd <= 3.2))
    calc.append(("XB5353A VDD filter 100 R / 0.1 uF (DS fig. 1)", f"{r('R18'):.0f} Ohm", r("R18") == 100))
    calc.append(("EN RC R25 x C17 (Espressif 10k / 1 uF)", f"{r('R25') * 1e-6 * 1000:.0f} ms", r("R25") == 10e3))
    calc.append(("USB D+/D- series resistors (22-33 R)", f"{r('R3'):.0f} / {r('R4'):.0f} Ohm", 22 <= r("R3") == r("R4") <= 33))
    calc.append(("Q2 gate pull-up drain via Q3, always (4.2 V / R16)", f"{4.2 / r('R16') * 1e6:.1f} uA", 4.2 / r("R16") < 10e-6))
    for name, val, ok in calc:
        if not ok:
            fails.append(f"computed value out of range: {name} = {val}")

    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w") as f:
        f.write("# Stage 2 netlist check (variant C)\n\n")
        f.write("Generated by `pcb/design_c/check_netlist.py` from the netlist that KiCad exports "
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
