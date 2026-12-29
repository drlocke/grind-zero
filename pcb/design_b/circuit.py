"""GRIND ZERO PCB variant B (ESP32-S3 SuperMini, hand-soldered) - single source of truth for the schematic.

Every component, value, LCSC number, footprint and pin-to-net assignment lives here.
gen_schematic.py turns this into KiCad schematic sheets; check_netlist.py verifies the exported KiCad
netlist against this file and against the datasheet expectations.

Concept: user-approved 2026-12-04 (chat): cheapest variant, JLC Economic PCBA, 2 layers, single board without
panel; the ESP32-S3 SuperMini (HW-747) is soldered on by the user via its castellated edge pins, B+/B- through
plated holes. The SuperMini supplies USB-C, the 3.3 V LDO (ME6217) and a 100 mA charger (TP4054); this board adds
battery protection, a faster parallel charger, the power switch, the HX711 front end and the wire pads.

SuperMini power facts (nologo schematic, web.archive.org capture 2025-06-02; esp32.com thread p=149993):
  - 5V pin = VBUS. B+ (TP4054 BAT) feeds VBUS through a BAT60B Schottky -> VBUS is battery-backed (~VBAT-0.3 V).
  - The BAT60B is known to fail when USB is plugged in with a battery attached -> D1 (SS34) in parallel here.
  - USB_IN divider 2 x 100k on VBUS, WS2812 on 3V3 (~1 mA idle, user removes it), red LED on GPIO48.
Pin names of the SuperMini part are the pad names of the footprint (printed labels).
"""

P, PI, PO, I, O, B, OC = "passive", "power_in", "power_out", "input", "output", "bidirectional", "open_collector"

FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_SJ2_OPEN = "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"

SUPERMINI_PINS = (["TX", "RX"] + [f"IO{i}" for i in range(1, 8)],          # left row, USB end first (top view)
                  ["5V", "GND", "3V3"] + [f"IO{i}" for i in range(13, 7, -1)])  # right row, USB end first

PARTS = {
    "ESP32-S3-SuperMini": dict(
        lcsc="", bom=False, fp="grindzero:SuperMini_ESP32-S3_HW747",
        ds="nologo ESP32S3 SuperMini schematic (archive.org 2025-06-02) + HW-747 pin print; hand-soldered by the user",
        pins=[("5V", "5V", PO, "L"), ("3V3", "3V3", PO, "L"), ("GND", "GND", PI, "L"), ("BP", "B+", P, "L"),
              ("BN", "B-", P, "L"), ("TX", "TX", B, "L"), ("RX", "RX", B, "L")]
             + [(f"IO{i}", f"GPIO{i}", B, "R") for i in range(1, 14)]),
    "XB5353A": dict(
        lcsc="C80628", fp="grindzero:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR",
        ds="XySemi XB5353A REV0.4: 1 VT (test, open), 2 GND (cell-), 3 VDD (100R/0.1uF), 4/5 VM (pack-)",
        pins=[("3", "VDD", PI, "L"), ("2", "GND", PI, "L"), ("1", "VT", P, "L"), ("4", "VM", P, "R"), ("5", "VM", P, "R")]),
    "TP4056": dict(
        lcsc="C16581", fp="grindzero:ESOP-8_L4.9-W3.9-P1.27-LS6.0-BL-EP",
        ds="TOPPOWER TP4056 REV_2.4: 1 TEMP, 2 PROG, 3 GND, 4 VCC, 5 BAT, 6 STDBY, 7 CHRG, 8 CE, EP GND",
        pins=[("4", "VCC", PI, "L"), ("8", "CE", I, "L"), ("1", "TEMP", I, "L"), ("2", "PROG", P, "L"),
              ("5", "BAT", P, "R"), ("7", "~{CHRG}", OC, "R"), ("6", "~{STDBY}", OC, "R"), ("3", "GND", PI, "R"),
              ("9", "EP", PI, "R")]),
    "AO3401A": dict(
        lcsc="C15127", fp="grindzero:SOT-23_L2.9-W1.3-P1.90-LS2.4-BR", ds="AOS AO3401A (1 G, 2 S, 3 D)",
        pins=[("1", "G", P, "L"), ("2", "S", P, "R"), ("3", "D", P, "R")]),
    "AO3400A": dict(
        lcsc="C20917", fp="grindzero:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR", ds="AOS AO3400A (1 G, 2 S, 3 D)",
        pins=[("1", "G", P, "L"), ("2", "S", P, "R"), ("3", "D", P, "R")]),
    "B5819W": dict(
        lcsc="C8598", fp="grindzero:SOD-123_L2.7-W1.6-LS3.7-RD-1",
        ds="CJ B5817W-5819W: 40 V, 1 A, IFSM 9 A, VF 0.6 V @ 1 A; marking bar = cathode [pad 1 = cathode per EasyEDA RD footprint]",
        pins=[("1", "K", P, "R"), ("2", "A", P, "L")]),
    "HX711": dict(
        lcsc="C6705483", fp="grindzero:SOP-16_L10.0-W3.9-P1.27-LS6.0-BL", ds="Avia HX711 datasheet, pin description",
        pins=[("1", "VSUP", PI, "L"), ("16", "DVDD", PI, "L"), ("3", "AVDD", P, "L"), ("4", "VFB", I, "L"), ("6", "VBG", P, "L"),
              ("5", "AGND", PI, "L"), ("14", "XI", I, "L"), ("13", "XO", P, "L"),
              ("2", "BASE", O, "R"), ("8", "INPA", I, "R"), ("7", "INNA", I, "R"), ("10", "INPB", I, "R"), ("9", "INNB", I, "R"),
              ("11", "PD_SCK", I, "R"), ("12", "DOUT", O, "R"), ("15", "RATE", I, "R")]),
    "S8550": dict(
        lcsc="C105432", fp="grindzero:SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR", ds="JCET S8550 SOT-23 (1 B, 2 E, 3 C)",
        pins=[("1", "B", P, "L"), ("2", "E", P, "R"), ("3", "C", P, "R")]),
    # ---- generic ----
    "R": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True),
    "C": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True),
    "SJ2": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True, bom=False),
    "TP": dict(pins=[("1", "TP", P, "L")], generic=True, bom=False, fp=FP_TP),
    "PADS2": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L")], generic=True, bom=False),
    "PADS3": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L"), ("3", "3", P, "L")], generic=True, bom=False),
    "PADS4": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L"), ("3", "3", P, "L"), ("4", "4", P, "L")], generic=True, bom=False),
    "PADS5": dict(pins=[(str(i), str(i), P, "L") for i in range(1, 6)], generic=True, bom=False),
    "PWR_FLAG": dict(pins=[("1", "pwr", PO, "L")], generic=True, bom=False, flag=True),
}

# JLC Basic passives only (no extended-part fee)
R = {"100": ("100", "C25076"), "1k": ("1k", "C11702"), "4k7": ("4.7k", "C25900"), "10k": ("10k", "C25744"),
     "15k": ("15k", "C25756"), "20k": ("20k", "C25765"), "100k": ("100k", "C25741"), "1M": ("1M", "C26083")}
C = {"100n": ("100nF", "C1525", FP_C0402), "10u": ("10uF 10V", "C19702", FP_C0603)}

COMPONENTS = []


def add(ref, part, sheet, pins, value=None, lcsc=None, fp=None, note=""):
    p = PARTS[part]
    COMPONENTS.append(dict(ref=ref, part=part, sheet=sheet, pins=pins, note=note,
                           value=value or part, lcsc=lcsc if lcsc is not None else p.get("lcsc", ""),
                           fp=fp or p.get("fp", ""), bom=p.get("bom", True)))


def res(ref, key, sheet, a, b, note=""):
    v, l = R[key]
    add(ref, "R", sheet, {"1": a, "2": b}, value=v, lcsc=l, fp=FP_R0402, note=note)


def cap(ref, key, sheet, a, b, note=""):
    v, l, f = C[key]
    add(ref, "C", sheet, {"1": a, "2": b}, value=v, lcsc=l, fp=f, note=note)


def flag(ref, sheet, net):
    add(ref, "PWR_FLAG", sheet, {"1": net}, value="PWR_FLAG", lcsc="", fp="")


# ======================================================================================
# Sheet 1: battery, protection, charger, power switch
# ======================================================================================
S = "power"
add("J1", "PADS2", S, {"1": "BAT_P", "2": "BAT_N"}, value="BAT+ / BAT-", fp="grindzero:Pads_Battery",
    note="cell wires, polarity on silkscreen")
add("Q1", "AO3401A", S, {"1": "RP_G", "2": "BPLUS", "3": "BAT_P"}, value="AO3401A",
    note="reverse-polarity P-FET: drain at the cell; gate driven by Q4 from the cell polarity (review B2-F1)")
res("R1", "1M", S, "BPLUS", "RP_G", "Q1 gate pull-up = OFF unless Q4 sees a correct cell")
add("Q4", "AO3400A", S, {"1": "RP_NG", "2": "BAT_N", "3": "RP_G"}, value="AO3400A",
    note="gate driver from the cell: on only if BAT+ pad > BAT- pad by Vth; a reversed cell keeps Q1 off even when a "
         "charger lifts BPLUS (review B2-F1; same topology as the approved variant A)")
res("R20", "100k", S, "BAT_P", "RP_NG", "Q4 gate series 100k (ESD)")
add("U1", "XB5353A", S, {"3": "XB_VDD", "2": "BAT_N", "1": None, "4": "GND", "5": "GND"}, value="XB5353A",
    note="protection: 4.30 V / 2.40 V, 3 A overcurrent, 20 A short; FET in the - path (GND = cell-, VM = system GND)")
res("R2", "100", S, "BPLUS", "XB_VDD", "XB5353A R1 100R (DS fig. 1)")
cap("C1", "100n", S, "XB_VDD", "BAT_N", "XB5353A C1 0.1 uF (DS fig. 1)")
add("U2", "TP4056", S, {"4": "VBUS", "8": "VBUS", "1": "GND", "2": "PROG", "5": "BPLUS", "7": "CHG_N", "6": "STDBY_N",
                        "3": "GND", "9": "GND"}, value="TP4056",
    note="second charger in parallel to the SuperMini TP4054; TEMP to GND = NTC off (DS pin 1), CE to VCC = enabled")
res("R3", "10k", S, "PROG", "GND", "R_PROG 10k -> 130 mA (DS R_PROG table; formula 1100 V / R gives 110 mA)")
res("R4", "4k7", S, "PROG", "PROG_HI", "parallel 4.7k via JP1 -> 3.2k -> ~380 mA (DS R_PROG table)")
add("JP1", "SJ2", S, {"1": "PROG_HI", "2": "GND"}, value=">=800mAh", fp=FP_SJ2_OPEN,
    note="solder jumper, default OPEN; bridge only for cells >= 800 mAh (~480 mA total, review B2-F4)")
cap("C2", "10u", S, "VBUS", "GND", "TP4056 VCC bypass")
cap("C3", "10u", S, "BPLUS", "GND", "TP4056 BAT capacitor")
add("Q2", "AO3401A", S, {"1": "SW_G", "2": "BPLUS", "3": "SYS"}, value="AO3401A",
    note="load switch: ON when the slide switch grounds SW_G; body diode SYS->BPLUS only")
res("R5", "1M", S, "BPLUS", "SW_G", "Q2 gate pull-up = OFF")
res("R6", "10k", S, "SW_G", "SW_ON", "series to the switch wire (ESD, slew)")
cap("C12", "100n", S, "SW_G", "BPLUS", "soft start: Q2 turns on in ~1 ms (R6 x C12), limits the inrush into the VBUS caps (review B2-F8)")
add("J2", "PADS3", S, {"1": "SW_ON", "2": "GND", "3": "SW_OFF_N"}, value="SS12D00G2", fp="grindzero:Pads_Switch",
    note="1 = ON throw, 2 = common (GND), 3 = OFF throw (sense)")
res("R7", "100k", S, "3V3", "SW_OFF_N", "switch sense pull-up: low = switch OFF")
add("D1", "B5819W", S, {"2": "SYS", "1": "VBUS"}, value="B5819W",
    note="parallel to the SuperMini BAT60B (B+ -> VBUS): carries the battery current and the switch-on inrush (limited to ~0.1 A by the C12 soft start); reverse-biased while USB is present; SOD-123 instead of SS34/SMA for space (stage 3)")
res("R8", "1M", S, "BPLUS", "VBAT_ADC", "VBAT divider 1M/1M (factor 2.0, 2 uA)")
res("R9", "1M", S, "VBAT_ADC", "GND")
cap("C4", "100n", S, "VBAT_ADC", "GND", "ADC sample reservoir")
res("R10", "1M", S, "VBUS", "USB_SENSE", "USB sense divider 1M/1M on GPIO3, parallel to the SuperMini's own 100k/100k USB_IN divider on GP3 [nologo schematic]")
res("R11", "1M", S, "USB_SENSE", "GND")
cap("C5", "100n", S, "USB_SENSE", "GND")
res("R12", "100k", S, "3V3", "CHG_N", "CHRG pull-up")
res("R13", "100k", S, "3V3", "STDBY_N", "STDBY pull-up")
add("TP1", "TP", S, {"1": "BPLUS"}, value="BAT")
add("TP2", "TP", S, {"1": "SYS"}, value="SYS")
add("TP3", "TP", S, {"1": "VBUS"}, value="5V")
flag("#FLG01", S, "BAT_N")
flag("#FLG02", S, "XB_VDD")
flag("#FLG03", S, "GND")

# ======================================================================================
# Sheet 2: SuperMini and pads
# ======================================================================================
S = "mcu"
# Pin map (stage 3, layout-driven): front row (towards the charger and the touch pads) / rear row (towards the HX711,
# OLED and switch pads), so no signal has to cross under the module; all analog inputs stay on ADC1.
mini = {"5V": "VBUS", "3V3": "3V3", "GND": "GND", "BP": "SYS", "BN": "GND", "TX": "UART_TX", "RX": "UART_RX",
        "IO1": "SDA", "IO2": "SCL", "IO3": "USB_SENSE", "IO4": "SW_OFF_N", "IO5": "HX_DOUT", "IO6": "HX_SCK",
        "IO7": "HX_RATE", "IO8": "TOUCH_TARE", "IO9": "VBAT_ADC", "IO10": "STDBY_N", "IO11": "CHG_N", "IO12": None,
        "IO13": "TOUCH_PWR"}
add("U3", "ESP32-S3-SuperMini", S, mini, value="ESP32-S3 SuperMini",
    note="hand-soldered: castellated edge pins + B+/B- through plated holes")
cap("C6", "10u", S, "3V3", "GND", "3V3 bulk at the board entry")
res("R14", "4k7", S, "3V3", "SDA", "I2C pull-up (OLED modules add their own)")
res("R15", "4k7", S, "3V3", "SCL", "I2C pull-up")
add("J3", "PADS4", S, {"1": "3V3", "2": "GND", "3": "SDA", "4": "SCL"}, value="OLED", fp="grindzero:Pads_OLED")
add("J4", "PADS3", S, {"1": "3V3", "2": "GND", "3": "TOUCH_TARE"}, value="TOUCH T", fp="grindzero:Pads_TouchT")
add("J5", "PADS3", S, {"1": "3V3", "2": "GND", "3": "TOUCH_PWR"}, value="TOUCH P", fp="grindzero:Pads_TouchP")
add("J6", "PADS3", S, {"1": "UART_TX", "2": "UART_RX", "3": "GND"}, value="UART", fp="grindzero:Pads_UART",
    note="spare / debug UART (GPIO43/44); GPIO12 stays free on the SuperMini pin")
add("TP4", "TP", S, {"1": "3V3"}, value="3V3")
add("TP5", "TP", S, {"1": "GND"}, value="GND")

# ======================================================================================
# Sheet 3: HX711 load-cell ADC (unchanged from variant A, approved stage 2)
# ======================================================================================
S = "hx711"
add("U4", "HX711", S, {"1": "3V3", "16": "3V3", "3": "AVDD", "4": "VFB", "6": "VBG", "5": "GND", "14": "GND", "13": None,
                       "2": "HX_BASE", "8": "INA_P", "7": "INA_N", "10": None, "9": None, "11": "HX_SCK", "12": "HX_DOUT",
                       "15": "HX_RATE"}, value="HX711",
    note="channel B unused, left open [ASSUMED: datasheet gives no rule]; XI = GND (internal oscillator), XO open")
add("Q3", "S8550", S, {"1": "HX_BASE", "2": "3V3", "3": "AVDD"}, value="S8550", note="AVDD pass transistor (E to 3V3)")
res("R16", "20k", S, "AVDD", "VFB", "AVDD = 1.25 V x (20k+15k)/15k = 2.92 V")
res("R17", "15k", S, "VFB", "GND")
cap("C7", "10u", S, "AVDD", "GND", "AVDD 10 uF + 100 nF")
cap("C8", "100n", S, "AVDD", "GND")
cap("C9", "100n", S, "VBG", "GND", "VBG 0.1 uF")
cap("C10", "100n", S, "3V3", "GND", "DVDD/VSUP 100 nF")
cap("C11", "100n", S, "3V3", "GND", "VSUP 100 nF")
res("R18", "100k", S, "3V3", "HX_SCK", "PD_SCK pull-up: HX711 powered down while the pin floats")
res("R19", "100k", S, "3V3", "HX_RATE", "RATE pull-up = 80 Hz default")
add("J7", "PADS4", S, {"1": "AVDD", "2": "GND", "3": "INA_N", "4": "INA_P"}, value="LOAD CELL",
    fp="grindzero:Pads_LoadCell", note="E+ red, E- black, A- white, A+ blue")
flag("#FLG04", S, "AVDD")

SHEETS = [("power", "Battery, protection, charger and switch"), ("mcu", "ESP32-S3 SuperMini and pads"),
          ("hx711", "HX711 load-cell ADC")]


def nets():
    out = {}
    for c in COMPONENTS:
        for pin, net in c["pins"].items():
            if net:
                out.setdefault(net, []).append((c["ref"], pin))
    return out


def self_check():
    errs = []
    for c in COMPONENTS:
        defined = {p[0] for p in PARTS[c["part"]]["pins"]}
        used = set(c["pins"])
        if defined != used:
            errs.append(f'{c["ref"]}: pins mismatch, missing {sorted(defined - used)}, extra {sorted(used - defined)}')
    for net, conns in nets().items():
        if len(conns) < 2:
            errs.append(f"net {net} has only {conns}")
    refs = [c["ref"] for c in COMPONENTS]
    dup = {r for r in refs if refs.count(r) > 1}
    if dup:
        errs.append(f"duplicate refs {dup}")
    return errs


if __name__ == "__main__":
    e = self_check()
    print("\n".join(e) if e else f"OK: {len(COMPONENTS)} components, {len(nets())} nets")
