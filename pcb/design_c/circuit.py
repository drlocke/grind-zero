"""GRIND ZERO PCB variant C (ESP32-C3-WROOM-02, JLC Economic PCBA) - single source of truth for the schematic.

Every component, value, LCSC number, footprint and pin-to-net assignment lives here.
gen_schematic.py turns this into KiCad schematic sheets; check_netlist.py verifies the exported KiCad
netlist against this file and against the datasheet expectations.

Concept: docs/VARIANT_C_CONCEPT.md (decisions by the user 2026-12-04, QA rounds in §7-§9).
Topology sources: variant A (pcb/design/circuit.py: BQ24073 charger, auto-on, switch sense, fuel gauge, LED)
and variant B (pcb/design_b/circuit.py: XB5353A protection, reverse-polarity FETs, HX711 front end).
Pin numbers are footprint pad numbers (verified against the datasheets listed in PARTS).
Through-hole parts SW1 (slide switch) and J4 (JST-PH) are hand-soldered by the user: bom=False.
"""

P, PI, PO, I, O, B, OC = "passive", "power_in", "power_out", "input", "output", "bidirectional", "open_collector"

FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_SJ2_OPEN = "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm"
FP_SJ2_BRIDGED = "Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm"
FP_SJ3_BRIDGED12 = "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"

PARTS = {
    # ---- semiconductors / connectors ----
    "ESP32-C3-WROOM-02-N4": dict(
        lcsc="C2934560", fp="grindzero:BULETM-SMD_ESPRESSIF_ESP32-C3-WROOM-02-N4-4MB",
        ds="Espressif ESP32-C3-WROOM-02 datasheet v1.7, Table 3-1 (EPAD = pin 19, GND)",
        pins=[("1", "3V3", PI, "L"), ("2", "EN", I, "L"), ("18", "IO0", B, "L"), ("17", "IO1", B, "L"), ("16", "IO2", B, "L"),
              ("15", "IO3", B, "L"), ("3", "IO4", B, "L"), ("4", "IO5", B, "L"), ("5", "IO6", B, "L"), ("6", "IO7", B, "L"),
              ("7", "IO8", B, "R"), ("8", "IO9", B, "R"), ("10", "IO10", B, "R"), ("13", "IO18", B, "R"), ("14", "IO19", B, "R"),
              ("11", "RXD", B, "R"), ("12", "TXD", B, "R"), ("9", "GND", PI, "R"), ("19", "GND", PI, "R")]),
    "BQ24073RGTR": dict(
        lcsc="C15220", fp="grindzero:QFN-16_L3.0-W3.0-P0.50-TL-EP1.7C", ds="TI SLUS810N, pin functions table",
        pins=[("13", "IN", PI, "L"), ("4", "~{CE}", I, "L"), ("6", "EN1", I, "L"), ("5", "EN2", I, "L"), ("1", "TS", I, "L"),
              ("15", "TD", I, "L"), ("14", "TMR", P, "L"), ("12", "ILIM", P, "L"), ("16", "ISET", P, "L"),
              ("10", "OUT", PO, "R"), ("11", "OUT", PO, "R"), ("2", "BAT", PO, "R"), ("3", "BAT", PO, "R"),
              ("7", "~{PGOOD}", OC, "R"), ("9", "~{CHG}", OC, "R"), ("8", "VSS", PI, "R"), ("17", "EP", PI, "R")]),
    "RT9080-33GJ5": dict(
        lcsc="C841192", fp="grindzero:TSOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL",
        ds="Richtek DS9080-09 (GJ5: 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT; EN on >= 0.9 V, off <= 0.4 V, EN abs. max 6.5 V; 80 R output discharge)",
        pins=[("1", "VIN", PI, "L"), ("3", "EN", I, "L"), ("2", "GND", PI, "L"), ("5", "VOUT", PO, "R"), ("4", "NC", P, "R")]),
    "MAX17048G+T10": dict(
        lcsc="C2682616", fp="grindzero:TDFN-8_L2.0-W2.0-P0.50-BL-EP1.2", ds="Maxim 19-6171 Rev 7, pin description",
        pins=[("3", "VDD", PI, "L"), ("2", "CELL", I, "L"), ("1", "CTG", I, "L"), ("6", "QSTRT", I, "L"), ("4", "GND", PI, "L"),
              ("9", "EP", P, "L"), ("8", "SDA", B, "R"), ("7", "SCL", I, "R"), ("5", "~{ALRT}", OC, "R")]),
    "XB5353A": dict(
        lcsc="C80628", fp="grindzero:SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR",
        ds="XySemi XB5353A REV0.4: 1 VT (test, open), 2 GND (cell-), 3 VDD (100R/0.1uF), 4/5 VM (pack-)",
        pins=[("3", "VDD", PI, "L"), ("2", "GND", PI, "L"), ("1", "VT", P, "L"), ("4", "VM", P, "R"), ("5", "VM", P, "R")]),
    "AO3401A": dict(
        lcsc="C15127", fp="grindzero:SOT-23_L2.9-W1.3-P1.90-LS2.4-BR", ds="AOS AO3401A (1 G, 2 S, 3 D)",
        pins=[("1", "G", P, "L"), ("2", "S", P, "R"), ("3", "D", P, "R")]),
    "AO3400A": dict(
        lcsc="C20917", fp="grindzero:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR", ds="AOS AO3400A (1 G, 2 S, 3 D)",
        pins=[("1", "G", P, "L"), ("2", "S", P, "R"), ("3", "D", P, "R")]),
    "BAV70": dict(
        lcsc="C68978", fp="grindzero:SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR", ds="JSCJ BAV70 Rev 2.1 (1, 2 anodes, 3 common cathode)",
        pins=[("1", "A1", P, "L"), ("2", "A2", P, "L"), ("3", "K", P, "R")]),
    "1N4148W": dict(
        lcsc="C81598", fp="grindzero:SOD-123_L2.7-W1.6-LS3.7-RD-1",
        ds="1N4148W SOD-123 (pad 1 = cathode per EasyEDA RD footprint, as B5819W in variant B)",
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
    "USBLC6-2SC6": dict(
        lcsc="C2827654", fp="grindzero:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL", ds="ST DS4260 / TECH PUBLIC clone (1,6 I/O1; 3,4 I/O2; 5 VBUS; 2 GND)",
        pins=[("1", "IO1", P, "L"), ("6", "IO1", P, "L"), ("3", "IO2", P, "L"), ("4", "IO2", P, "L"), ("5", "VBUS", P, "R"), ("2", "GND", P, "R")]),
    "USB-C-16P": dict(
        lcsc="C2765186", fp="grindzero:USB-C-SMD_TYPE-C-16PIN-2MD-073", ds="SHOU HAN TYPE-C 16PIN 2MD(073) spec",
        pins=[("A4B9", "VBUS", P, "L"), ("B4A9", "VBUS", P, "L"), ("A5", "CC1", P, "L"), ("B5", "CC2", P, "L"),
              ("A6", "DP1", P, "L"), ("B6", "DP2", P, "L"), ("A7", "DN1", P, "L"), ("B7", "DN2", P, "L"),
              ("A8", "SBU1", P, "R"), ("B8", "SBU2", P, "R"), ("A1B12", "GND", P, "R"), ("B1A12", "GND", P, "R"),
              ("13", "SHIELD", P, "R"), ("14", "SHIELD", P, "R")]),
    "XTAL32K": dict(
        lcsc="C32346", fp="grindzero:FC-135R_L3.2-W1.5", ds="Seiko Epson Q13FC13500004 FC-135, 32.768 kHz, CL 12.5 pF, ESR 70 kOhm",
        pins=[("1", "1", P, "L"), ("2", "2", P, "R")]),
    "LED0603": dict(
        lcsc="C2286", fp="LED_SMD:LED_0603_1608Metric", ds="Hubei KENTO KT-0603R red, KiCad LED footprint pad 1 = cathode",
        pins=[("2", "A", P, "L"), ("1", "K", P, "R")]),
    "NTC": dict(
        lcsc="C77131", fp=FP_R0402, ds="Murata NCP15XH103F03RC 10 k, B25/50 3380 K (B25/85 3434 K), 0402",
        pins=[("1", "~", P, "L"), ("2", "~", P, "R")]),
    "SK12D07VG5": dict(
        lcsc="C5149834", bom=False, fp="grindzero:SW-TH_SHOU_SK12D07VG5",
        ds="Hanxia HX SK12D07VG5 drawing 2020-08-23: right-angle SPDT, 3 pins at 2.0 mm (middle = common), tabs at 8.3 mm; "
           "pin numbers 1/3 are our convention, ON direction to be checked on a real part; hand-soldered by the user",
        pins=[("1", "A", P, "L"), ("2", "COM", P, "L"), ("3", "B", P, "R"), ("4", "TAB", P, "R"), ("5", "TAB", P, "R")]),
    "JST-PH-2": dict(
        lcsc="", bom=False, fp="Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal",
        ds="JST PH S2B-PH-K-S side entry, through-hole; hand-soldered by the user",
        pins=[("1", "1", P, "L"), ("2", "2", P, "L")]),
    # ---- generic two-terminal parts ----
    "R": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True),
    "C": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True),
    "SJ2": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True, bom=False),
    "SJ3": dict(pins=[("1", "A", P, "L"), ("2", "C", P, "L"), ("3", "B", P, "R")], generic=True, bom=False),
    "TP": dict(pins=[("1", "TP", P, "L")], generic=True, bom=False, fp=FP_TP),
    "PADS2": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L")], generic=True, bom=False),
    "PADS3": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L"), ("3", "3", P, "L")], generic=True, bom=False),
    "PADS4": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L"), ("3", "3", P, "L"), ("4", "4", P, "L")], generic=True, bom=False),
    "PWR_FLAG": dict(pins=[("1", "pwr", PO, "L")], generic=True, bom=False, flag=True),
}

# JLC Basic passives (no loading fee) unless noted
R = {"0": ("0", "C17168"), "22": ("22", "C25092"), "100": ("100", "C25076"), "1k": ("1k", "C11702"),
     "1k5": ("1.5k", "C25867"), "3k3": ("3.3k", "C25890"), "4k7": ("4.7k", "C25900"), "5k1": ("5.1k", "C25905"),
     "10k": ("10k", "C25744"), "15k": ("15k", "C25756"), "20k": ("20k", "C25765"), "33k": ("33k", "C25779"),
     "100k": ("100k", "C25741"), "1M": ("1M", "C26083"), "2k2": ("2.2k", "C25879"),
     "68k": ("68k", "C36871")}   # 68k: preferred extended (variant A TMR value)
C = {"20p": ("20pF C0G", "C1554", FP_C0402), "10n": ("10nF", "C15195", FP_C0402), "100n": ("100nF", "C1525", FP_C0402),
     "1u": ("1uF 25V", "C52923", FP_C0402), "10u": ("10uF 10V", "C19702", FP_C0603)}

COMPONENTS = []   # dict(ref, part, value, lcsc, fp, sheet, pins {pin: net or None}, note)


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
# Sheet 1: USB input, ESD, charger (BQ24073), auto-on, charge LED
# ======================================================================================
S = "usb_charger"
add("J1", "USB-C-16P", S, {"A4B9": "VBUS", "B4A9": "VBUS", "A5": "CC1", "B5": "CC2", "A6": "USBC_DP", "B6": "USBC_DP",
                          "A7": "USBC_DN", "B7": "USBC_DN", "A8": None, "B8": None, "A1B12": "GND", "B1A12": "GND",
                          "13": "GND", "14": "GND"}, value="USB-C 16P")
res("R1", "5k1", S, "CC1", "GND", "CC1 Rd, USB-C sink")
res("R2", "5k1", S, "CC2", "GND", "CC2 Rd")
add("U1", "USBLC6-2SC6", S, {"1": "USBC_DP", "6": "USBC_DP", "3": "USBC_DN", "4": "USBC_DN", "5": "3V3", "2": "GND"},
    value="USBLC6-2SC6", note="at the connector; rail pin 5 on 3V3 (variant A): no D+ -> VBUS latch path")
cap("C1", "100n", S, "3V3", "GND", "USBLC6 rail-pin bypass next to U1 pin 5")
res("R3", "22", S, "USBC_DP", "USB_DP", "D+ series 22 R next to the module (concept §2)")
res("R4", "22", S, "USBC_DN", "USB_DN", "D- series 22 R next to the module")
cap("C2", "1u", S, "VBUS", "GND", "BQ IN 2x 1 uF 25 V (DS: 1-10 uF)")
cap("C3", "1u", S, "VBUS", "GND")
add("U2", "BQ24073RGTR", S, {"13": "VBUS", "4": "CE", "6": "EN1", "5": "GND", "1": "TS", "15": "GND", "14": "TMR",
                             "12": "ILIM", "16": "ISET", "10": "VSYS", "11": "VSYS", "2": "BPLUS", "3": "BPLUS",
                             "7": "PGOOD_N", "9": "CHG_N", "8": "GND", "17": "GND"}, value="BQ24073RGTR",
    note="EN2 = 0, EN1 = USB_ON -> USB500 while USB is present; TD = 0: termination enabled")
res("R5", "1k5", S, "ILIM", "GND", "ILIM 1.5k (mandatory; unused in USB500)")
res("R6", "3k3", S, "ISET", "GND", "ISET 3.3k basic -> 890 / 3.3k = 270 mA (241-295 mA)")
res("R7", "4k7", S, "ISET", "ISET_HI", "parallel 4.7k via JP1 -> 1.94k -> 459 mA programmed (~430 mA, USB500 input limit)")
add("JP1", "SJ2", S, {"1": "ISET_HI", "2": "GND"}, value=">=800mAh", fp=FP_SJ2_OPEN, note="solder jumper, default OPEN")
res("R8", "68k", S, "TMR", "GND", "TMR 68k: t_MAXCHG 9.1 h typ / 6.8 h worst, t_PRECHG 54 min typ (concept §2)")
add("JP2", "SJ3", S, {"1": "TS_NTC", "2": "TS", "3": "TS_EXT"}, value="TS: board/wired NTC", fp=FP_SJ3_BRIDGED12,
    note="3-pad jumper, default bridged 1-2 = on-board NTC RT1; 2-3 = wired 103AT NTC on J2")
add("RT1", "NTC", S, {"1": "TS_NTC", "2": "GND"}, value="NTC 10k B3380",
    note="on the battery tongue, next to the cell, far from U2 (concept §4)")
add("J2", "PADS2", S, {"1": "TS_EXT", "2": "GND"}, value="NTC pads", fp="grindzero:Pads_NTC", note="wired 10k 103AT NTC on the cell")
res("R9", "2k2", S, "CE", "GND", "CE pull-down 2.2k: 0.15 V typ / 0.31 V with a 22k U0RXD reset pull-up (concept §10)")
cap("C4", "10u", S, "VSYS", "GND", "OUT 2x10 uF + 1 uF")
cap("C5", "10u", S, "VSYS", "GND")
cap("C6", "1u", S, "VSYS", "GND")
cap("C7", "10u", S, "BPLUS", "GND", "BAT 2x10 uF")
cap("C8", "10u", S, "BPLUS", "GND")
# auto-on from PGOOD (variant A)
res("R10", "100k", S, "VSYS", "PGOOD_N", "PGOOD pull-up to VSYS (P-FET gate)")
add("Q1", "AO3401A", S, {"1": "PGOOD_N", "2": "VSYS", "3": "USB_ON"}, value="AO3401A", note="auto-on: USB_ON = VSYS while PGOOD")
res("R11", "100k", S, "USB_ON", "EN1", "EN1 from USB_ON -> USB500")
res("R12", "10k", S, "USB_ON", "USB_PRESENT", "USB_PRESENT divider 10k / 33k: 3.30-3.45 V; >= 2.82 V with a 45k internal pull-down")
res("R13", "33k", S, "USB_PRESENT", "GND", "divider bottom; also the USB_ON pull-down (43k)")
# charge LED + CHG sense (variant A)
res("R14", "1k", S, "3V3", "LED_A", "charge LED series ~1.3 mA")
add("D1", "LED0603", S, {"2": "LED_A", "1": "CHG_N"}, value="red 0603", note="top-view LED under a light hole in the lid")
res("R15", "100k", S, "3V3", "CHG_N", "CHG pull-up to 3V3 (GPIO10)")
add("TP1", "TP", S, {"1": "VBUS"}, value="VBUS")
add("TP2", "TP", S, {"1": "VSYS"}, value="VSYS")
flag("#FLG01", S, "VBUS")
flag("#FLG02", S, "GND")

# ======================================================================================
# Sheet 2: battery connection, reverse polarity, protection, fuel gauge
# ======================================================================================
S = "battery"
add("J3", "PADS2", S, {"1": "BAT_P", "2": "BAT_N"}, value="BAT+ / BAT-", fp="grindzero:Pads_Battery",
    note="cell wire pads, polarity on silkscreen; silkscreen 'connect ONE cell only'")
add("J4", "JST-PH-2", S, {"1": "BAT_P", "2": "BAT_N"}, value="JST-PH 2.0",
    note="side entry S2B-PH-K-S, hand-soldered; pin 1 = + (check the cell's plug polarity, concept §9)")
add("Q2", "AO3401A", S, {"1": "RP_G", "2": "BPLUS", "3": "BAT_P"}, value="AO3401A",
    note="reverse-polarity P-FET: drain at the cell; gate driven by Q3 from the cell polarity (variant B)")
res("R16", "1M", S, "BPLUS", "RP_G", "Q2 gate pull-up = OFF unless Q3 sees a correct cell")
add("Q3", "AO3400A", S, {"1": "RP_NG", "2": "BAT_N", "3": "RP_G"}, value="AO3400A",
    note="gate driver from the cell: on only if BAT+ > BAT- by Vth; a reversed cell keeps Q2 off even when the charger lifts BPLUS")
res("R17", "100k", S, "BAT_P", "RP_NG", "Q3 gate series 100k (ESD)")
add("U3", "XB5353A", S, {"3": "XB_VDD", "2": "BAT_N", "1": None, "4": "GND", "5": "GND"}, value="XB5353A",
    note="protection 4.30 V / 2.40 V, 3 A overcurrent; FET in the - path (GND = cell-, VM = system GND)")
res("R18", "100", S, "BPLUS", "XB_VDD", "XB5353A R1 100R (DS fig. 1)")
cap("C9", "100n", S, "XB_VDD", "BAT_N", "XB5353A C1 0.1 uF (DS fig. 1)")
add("U4", "MAX17048G+T10", S, {"3": "BPLUS", "2": "BPLUS", "1": "GND", "6": "GND", "4": "GND", "9": "GND",
                               "8": "SDA", "7": "SCL", "5": None}, value="MAX17048G+T10",
    note="ALRT not connected (firmware polls); never set EnSleep; measures behind Q2 + XB5353A (a few % jump at USB plug/unplug, accepted)")
cap("C10", "100n", S, "BPLUS", "GND", "MAX17048 VDD bypass")
add("TP3", "TP", S, {"1": "BPLUS"}, value="BAT")
flag("#FLG03", S, "BAT_N")
flag("#FLG04", S, "XB_VDD")

# ======================================================================================
# Sheet 3: 3.3 V LDO, auto-on OR, slide switch and its sense
# ======================================================================================
S = "ldo_switch"
add("U5", "RT9080-33GJ5", S, {"1": "VSYS", "3": "LDO_EN", "2": "GND", "5": "V3V3_LDO", "4": None}, value="RT9080-33GJ5")
cap("C11", "10u", S, "VSYS", "GND", "LDO input")
cap("C12", "10u", S, "V3V3_LDO", "GND", "LDO output (1-10 uF ceramic, DS)")
add("JP3", "SJ2", S, {"1": "V3V3_LDO", "2": "3V3"}, value="3V3 meas", fp=FP_SJ2_BRIDGED, note="current-measurement jumper, default CLOSED")
add("D2", "BAV70", S, {"1": "USB_ON", "2": "SW_COM", "3": "LDO_EN"}, value="BAV70", note="EN = OR(USB_ON, switch)")
res("R19", "1M", S, "LDO_EN", "GND", "EN pull-down")
cap("C13", "10n", S, "LDO_EN", "GND", "EN filter")
res("R20", "10k", S, "VSYS", "SW_ON", "switch ON-throw feed (current limit)")
add("SW1", "SK12D07VG5", S, {"1": "SW_ON", "2": "SW_COM", "3": "GND", "4": "GND", "5": "GND"}, value="SK12D07VG5",
    note="right-angle slide switch at the right board edge, hand-soldered; 1 = ON throw, 2 = common, 3 = OFF throw (GND); tabs GND")
res("R21", "100k", S, "SW_COM", "SWS_G", "SW_SENSE gate series")
res("R22", "1M", S, "SWS_G", "GND", "SW_SENSE gate pull-down")
add("Q4", "AO3400A", S, {"1": "SWS_G", "2": "GND", "3": "SWS_D"}, value="AO3400A", note="SW_SENSE inverter: low = switch ON")
res("R23", "1M", S, "3V3", "SWS_D", "SW_SENSE pull-up")
res("R24", "10k", S, "SWS_D", "SW_SENSE", "series to GPIO21 (U0TXD): ROM/bootloader drive TXD high -> <= 0.33 mA into Q4 (concept §2)")
add("TP4", "TP", S, {"1": "3V3"}, value="3V3")
add("TP5", "TP", S, {"1": "GND"}, value="GND")
flag("#FLG05", S, "3V3")

# ======================================================================================
# Sheet 4: ESP32-C3 module, 32 kHz crystal, EN, I2C, pads (OLED, touch)
# ======================================================================================
S = "mcu"
add("U6", "ESP32-C3-WROOM-02-N4", S,
    {"1": "3V3", "2": "ESP_EN", "18": "XTAL_P", "17": "XTAL_N", "16": "HX_RATE", "15": "TOUCH_TARE", "3": "TOUCH_PWR",
     "4": "USB_PRESENT", "5": "HX_DOUT", "6": "HX_SCK", "7": "SDA", "8": "SCL", "10": "CHG_N", "13": "USB_DN",
     "14": "USB_DP", "11": "CE", "12": "SW_SENSE", "9": "GND", "19": "GND"}, value="ESP32-C3-WROOM-02-N4",
    note="pin plan concept §2: GPIO0/1 32k, 2 RATE, 3/4 touch, 5 USB_PRESENT, 6/7 HX711, 8/9 I2C, 10 CHG, 18/19 USB, 20 CE, 21 SW_SENSE")
cap("C14", "10u", S, "3V3", "GND", "module 3V3: 2x10 uF + 100 nF (Espressif 10 uF + 0.1 uF, radio peaks)")
cap("C15", "10u", S, "3V3", "GND")
cap("C16", "100n", S, "3V3", "GND")
res("R25", "10k", S, "3V3", "ESP_EN", "EN RC 10k / 1 uF (WROOM-02 DS §9)")
cap("C17", "1u", S, "ESP_EN", "GND")
add("D3", "1N4148W", S, {"2": "ESP_EN", "1": "3V3"}, value="1N4148W",
    note="discharges the EN capacitor when 3V3 falls (fast switch cycles, concept §9 m4)")
add("Y1", "XTAL32K", S, {"1": "XTAL_P_X", "2": "XTAL_N_X"}, value="32.768kHz")
res("R26", "0", S, "XTAL_P", "XTAL_P_X", "32k series 0 R (Espressif reference R3, option)")
res("R27", "0", S, "XTAL_N", "XTAL_N_X", "32k series 0 R (Espressif reference R5, option)")
cap("C18", "20p", S, "XTAL_P_X", "GND", "load 20 pF: CL 12.5 pF = 10 pF + ~2.5 pF stray")
cap("C19", "20p", S, "XTAL_N_X", "GND")
res("R28", "4k7", S, "3V3", "SDA", "I2C pull-up 4.7k (<= 400 kHz)")
res("R29", "4k7", S, "3V3", "SCL", "I2C pull-up 4.7k; SCL = GPIO9 = BOOT strap (high = SPI boot)")
add("J5", "PADS4", S, {"1": "3V3", "2": "GND", "3": "SDA", "4": "SCL"}, value="OLED", fp="grindzero:Pads_OLED")
add("J6", "PADS3", S, {"1": "3V3", "2": "GND", "3": "TOUCH_TARE"}, value="TOUCH T", fp="grindzero:Pads_TouchT")
add("J7", "PADS3", S, {"1": "3V3", "2": "GND", "3": "TOUCH_PWR"}, value="TOUCH P", fp="grindzero:Pads_TouchP")
add("TP6", "TP", S, {"1": "ESP_EN"}, value="EN")
add("TP7", "TP", S, {"1": "SCL"}, value="BOOT")

# ======================================================================================
# Sheet 5: HX711 load-cell ADC (unchanged from variants A/B)
# ======================================================================================
S = "hx711"
add("U7", "HX711", S, {"1": "3V3", "16": "3V3", "3": "AVDD", "4": "VFB", "6": "VBG", "5": "GND", "14": "GND", "13": None,
                       "2": "HX_BASE", "8": "INA_P", "7": "INA_N", "10": None, "9": None, "11": "HX_SCK", "12": "HX_DOUT",
                       "15": "HX_RATE"}, value="HX711",
    note="channel B unused, left open [ASSUMED: datasheet gives no rule]; XI = GND (internal oscillator), XO open")
add("Q5", "S8550", S, {"1": "HX_BASE", "2": "3V3", "3": "AVDD"}, value="S8550", note="AVDD pass transistor (E to 3V3)")
res("R30", "20k", S, "AVDD", "VFB", "AVDD = 1.25 V x (20k+15k)/15k = 2.92 V")
res("R31", "15k", S, "VFB", "GND")
cap("C20", "10u", S, "AVDD", "GND", "AVDD 10 uF + 100 nF")
cap("C21", "100n", S, "AVDD", "GND")
cap("C22", "100n", S, "VBG", "GND", "VBG 0.1 uF")
cap("C23", "100n", S, "3V3", "GND", "DVDD 100 nF")
cap("C24", "100n", S, "3V3", "GND", "VSUP 100 nF")
res("R32", "100k", S, "3V3", "HX_SCK", "PD_SCK pull-up: HX711 powered down while the pin floats")
res("R33", "100k", S, "3V3", "HX_RATE", "RATE pull-up = 80 Hz; GPIO2 strap pull-up")
add("J8", "PADS4", S, {"1": "AVDD", "2": "GND", "3": "INA_N", "4": "INA_P"}, value="LOAD CELL",
    fp="grindzero:Pads_LoadCell", note="E+ red, E- black, A- white, A+ blue")
flag("#FLG06", S, "AVDD")

SHEETS = [("usb_charger", "USB input, charger and auto-on"), ("battery", "Battery, protection and fuel gauge"),
          ("ldo_switch", "3.3 V LDO and slide switch"), ("mcu", "ESP32-C3 module and pads"), ("hx711", "HX711 load-cell ADC")]


def nets():
    """net -> list of (ref, pin)"""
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
