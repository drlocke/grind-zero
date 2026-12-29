"""GRIND ZERO PCB - single source of truth for the schematic (stage 2).

Every component, value, LCSC number, footprint and pin-to-net assignment lives here.
gen_schematic.py turns this into KiCad schematic sheets; check_netlist.py verifies the
exported KiCad netlist against this file and against the datasheet expectations.

Concept reference: pcb/concept_a/REPORT.md rev. C10 (approved 2026-12-02).
Pin numbers are footprint pad numbers (verified against the datasheets listed in PARTS).
"""

# --------------------------------------------------------------------------------------
# Part types: pins = [(number, name, electrical type, side)], side "L" or "R"
# Note: when a part has several pins with the same name (BQ24073 OUT 10/11, BAT 2/3), gen_schematic.py keeps the
# driving type only on the first one and makes the others passive, so ERC sees one driver per net.
# Electrical types use KiCad names: power_in, power_out, input, output, bidirectional,
# passive, open_collector.
# --------------------------------------------------------------------------------------
P, PI, PO, I, O, B, OC = "passive", "power_in", "power_out", "input", "output", "bidirectional", "open_collector"

FP_R0402 = "Resistor_SMD:R_0402_1005Metric"
FP_C0402 = "Capacitor_SMD:C_0402_1005Metric"
FP_C0603 = "Capacitor_SMD:C_0603_1608Metric"
FP_SJ2_OPEN = "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm"
FP_SJ2_BRIDGED = "Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm"
FP_SJ3_BRIDGED12 = "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm"
FP_TP = "TestPoint:TestPoint_Pad_D1.5mm"

PARTS = {
    # ---- semiconductors / connectors (custom symbols, footprints imported via easyeda2kicad) ----
    "ESP32-S3-MINI-1-N8": dict(
        lcsc="C2913206", fp="grindzero:BULETM-SMD_ESP32-S3-MINI-1-N8", ds="Espressif ESP32-S3-MINI-1 datasheet v1.7, Table 3-1",
        pins=[("3", "3V3", PI, "L"), ("45", "EN", I, "L"), ("4", "IO0", B, "L"), ("5", "IO1", B, "L"), ("6", "IO2", B, "L"),
              ("7", "IO3", B, "L"), ("8", "IO4", B, "L"), ("9", "IO5", B, "L"), ("10", "IO6", B, "L"), ("11", "IO7", B, "L"),
              ("12", "IO8", B, "L"), ("13", "IO9", B, "L"), ("14", "IO10", B, "L"), ("15", "IO11", B, "L"), ("16", "IO12", B, "L"),
              ("17", "IO13", B, "L"), ("18", "IO14", B, "L"), ("19", "IO15", B, "L"), ("20", "IO16", B, "L"), ("21", "IO17", B, "L"),
              ("22", "IO18", B, "R"), ("23", "IO19", B, "R"), ("24", "IO20", B, "R"), ("25", "IO21", B, "R"), ("26", "IO26", B, "R"),
              ("27", "IO47", B, "R"), ("28", "IO33", B, "R"), ("29", "IO34", B, "R"), ("30", "IO48", B, "R"), ("31", "IO35", B, "R"),
              ("32", "IO36", B, "R"), ("33", "IO37", B, "R"), ("34", "IO38", B, "R"), ("35", "IO39", B, "R"), ("36", "IO40", B, "R"),
              ("37", "IO41", B, "R"), ("38", "IO42", B, "R"), ("39", "TXD0", B, "R"), ("40", "RXD0", B, "R"), ("41", "IO45", B, "R"),
              ("44", "IO46", B, "R")]
             + [(str(n), "GND", PI, "R") for n in (1, 2, 42, 43) + tuple(range(46, 61))] + [("GND", "GND", PI, "R")]),
    "BQ24073RGTR": dict(
        lcsc="C15220", fp="grindzero:QFN-16_L3.0-W3.0-P0.50-TL-EP1.7", ds="TI SLUS810N, pin functions table",
        pins=[("13", "IN", PI, "L"), ("4", "~{CE}", I, "L"), ("6", "EN1", I, "L"), ("5", "EN2", I, "L"), ("1", "TS", I, "L"),
              ("15", "TD", I, "L"), ("14", "TMR", P, "L"), ("12", "ILIM", P, "L"), ("16", "ISET", P, "L"),
              ("10", "OUT", PO, "R"), ("11", "OUT", PO, "R"), ("2", "BAT", PO, "R"), ("3", "BAT", PO, "R"),
              ("7", "~{PGOOD}", OC, "R"), ("9", "~{CHG}", OC, "R"), ("8", "VSS", PI, "R"), ("17", "EP", PI, "R")]),
    "TLV75733PDBVR": dict(
        lcsc="C485517", fp="grindzero:SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL", ds="TI SBVS322C, DBV pinout",
        pins=[("1", "IN", PI, "L"), ("3", "EN", I, "L"), ("2", "GND", PI, "L"), ("5", "OUT", PO, "R"), ("4", "NC", P, "R")]),
    "MAX17048G+T10": dict(
        lcsc="C2682616", fp="grindzero:TDFN-8_L2.0-W2.0-P0.50-BL-EP1.2", ds="Maxim 19-6171 Rev 7, pin description",
        pins=[("3", "VDD", PI, "L"), ("2", "CELL", I, "L"), ("1", "CTG", I, "L"), ("6", "QSTRT", I, "L"), ("4", "GND", PI, "L"),
              ("9", "EP", P, "L"), ("8", "SDA", B, "R"), ("7", "SCL", I, "R"), ("5", "~{ALRT}", OC, "R")]),
    "DW01A": dict(
        lcsc="C351410", fp="grindzero:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL", ds="PUOLOP DW01A (LCSC C351410), pin configuration",
        pins=[("5", "VCC", PI, "L"), ("6", "GND", PI, "L"), ("2", "VM", I, "L"), ("4", "TD", P, "L"),
              ("1", "OD", O, "R"), ("3", "OC", O, "R")]),
    "FS8205A": dict(
        lcsc="C908265", fp="grindzero:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR", ds="FUXINSEMI FS8205A Ver2.1 p.1 (G1 6, D 2/5, G2 4, S1 1, S2 3)",
        pins=[("6", "G1", P, "L"), ("1", "S1", P, "L"), ("4", "G2", P, "R"), ("3", "S2", P, "R"), ("2", "D", P, "R"), ("5", "D", P, "R")]),
    "AO3401A": dict(
        lcsc="C15127", fp="grindzero:SOT-23_L2.9-W1.3-P1.90-LS2.4-BR", ds="AOS AO3401A (1 G, 2 S, 3 D)",
        pins=[("1", "G", P, "L"), ("2", "S", P, "R"), ("3", "D", P, "R")]),
    "AO3400A": dict(
        lcsc="C20917", fp="grindzero:SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR", ds="AOS AO3400A (1 G, 2 S, 3 D)",
        pins=[("1", "G", P, "L"), ("2", "S", P, "R"), ("3", "D", P, "R")]),
    "BAV70": dict(
        lcsc="C68978", fp="grindzero:SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR", ds="JSCJ BAV70 Rev 2.1 (1, 2 anodes, 3 common cathode)",
        pins=[("1", "A1", P, "L"), ("2", "A2", P, "L"), ("3", "K", P, "R")]),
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
    "SMF12A": dict(
        lcsc="C178259", fp="grindzero:SOD-123F_L2.8-W1.8-LS3.7-RD", ds="Jingdao SMF12A (1 K, 2 A)",
        pins=[("1", "K", P, "L"), ("2", "A", P, "R")]),
    "USB-C-16P": dict(
        lcsc="C2765186", fp="grindzero:USB-C-SMD_TYPE-C-16PIN-2MD-073", ds="SHOU HAN TYPE-C 16PIN 2MD(073) spec",
        pins=[("A4B9", "VBUS", P, "L"), ("B4A9", "VBUS", P, "L"), ("A5", "CC1", P, "L"), ("B5", "CC2", P, "L"),
              ("A6", "DP1", P, "L"), ("B6", "DP2", P, "L"), ("A7", "DN1", P, "L"), ("B7", "DN2", P, "L"),
              ("A8", "SBU1", P, "R"), ("B8", "SBU2", P, "R"), ("A1B12", "GND", P, "R"), ("B1A12", "GND", P, "R"),
              ("13", "SHIELD", P, "R"), ("14", "SHIELD", P, "R")]),
    "TS-1187A": dict(
        lcsc="C318884", fp="grindzero:SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5", ds="XKB TS-1187A drawing (A-B and C-D connected)",
        pins=[("1", "A", P, "L"), ("2", "B", P, "L"), ("3", "C", P, "R"), ("4", "D", P, "R")]),
    "LTST-S270KRKT": dict(
        lcsc="C125114", fp="grindzero:LED-SMD_L1.7-W0.6-RD", ds="Lite-On LTST-S270KRKT (1 K, 2 A)",
        pins=[("2", "A", P, "L"), ("1", "K", P, "R")]),
    # ---- generic two-terminal parts ----
    "R": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True),
    "C": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True),
    "SJ2": dict(pins=[("1", "~", P, "L"), ("2", "~", P, "R")], generic=True, bom=False),
    "SJ3": dict(pins=[("1", "A", P, "L"), ("2", "C", P, "L"), ("3", "B", P, "R")], generic=True, bom=False),
    "TP": dict(pins=[("1", "TP", P, "L")], generic=True, bom=False, fp=FP_TP),
    "PADS2": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L")], generic=True, bom=False),
    "PADS3": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L"), ("3", "3", P, "L")], generic=True, bom=False),
    "PADS4": dict(pins=[("1", "1", P, "L"), ("2", "2", P, "L"), ("3", "3", P, "L"), ("4", "4", P, "L")], generic=True, bom=False),
    "PADS5": dict(pins=[(str(i), str(i), P, "L") for i in range(1, 6)], generic=True, bom=False),
    "PWR_FLAG": dict(pins=[("1", "pwr", PO, "L")], generic=True, bom=False, flag=True),
}

# Basic/extended passives (LCSC, Basic) used below
R = {"5k1": ("5.1k", "C25905"), "10k": ("10k", "C25744"), "100k": ("100k", "C25741"), "1M": ("1M", "C26083"),
     "3k6": ("3.6k", "C25891"), "1k5": ("1.5k", "C25867"), "20k": ("20k", "C25765"), "15k": ("15k", "C25756"),
     "2k2": ("2.2k", "C25879"), "100": ("100", "C25076"), "1k": ("1k", "C11702"),
     "68k": ("68k", "C36871")}   # 68k: Preferred Extended (UNI-ROYAL 0402WGF6802TCE)
C = {"10n": ("10nF", "C15195", FP_C0402), "100n": ("100nF", "C1525", FP_C0402), "1u": ("1uF 25V", "C52923", FP_C0402),
     "10u": ("10uF 10V", "C19702", FP_C0603)}

COMPONENTS = []   # (ref, part, value, lcsc, footprint, sheet, {pin: net or None}, note)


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
# Sheet 1: USB input and charger (BQ24073)
# ======================================================================================
S = "usb_charger"
add("J1", "USB-C-16P", S, {"A4B9": "VBUS", "B4A9": "VBUS", "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP",
                          "A7": "USB_DN", "B7": "USB_DN", "A8": None, "B8": None, "A1B12": "GND", "B1A12": "GND",
                          "13": "GND", "14": "GND"}, value="USB-C 16P")
res("R1", "5k1", S, "CC1", "GND", "CC1 Rd, USB-C sink (Type-C spec R2.0)")
res("R2", "5k1", S, "CC2", "GND", "CC2 Rd")
add("U1", "USBLC6-2SC6", S, {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "5": "3V3", "2": "GND"},
    value="USBLC6-2SC6", note="rail pin 5 to 3V3: no D+ -> VBUS latch path (REPORT 1.1)")
cap("C23", "100n", S, "3V3", "GND", "USBLC6 rail-pin bypass next to U1 pin 5 (ST application); review S2-A M3")
add("D1", "SMF12A", S, {"1": "VBUS", "2": "GND"}, value="SMF12A", note="VBUS TVS, VBR 13.3-14.7 V")
cap("C1", "1u", S, "VBUS", "GND", "BQ IN 2x 1 uF 25 V: >= 1 uF effective at 5 V bias (DS p.8: 1-10 uF); review S2-A M2")
cap("C22", "1u", S, "VBUS", "GND")
add("U2", "BQ24073RGTR", S, {"13": "VBUS", "4": "CE", "6": "EN1", "5": "GND", "1": "TS", "15": "GND", "14": "TMR",
                             "12": "ILIM", "16": "ISET", "10": "VSYS", "11": "VSYS", "2": "BPLUS", "3": "BPLUS",
                             "7": "PGOOD_N", "9": "CHG_N", "8": "GND", "17": "GND"}, value="BQ24073RGTR")
res("R3", "1k5", S, "ILIM", "GND", "ILIM 1.5k (mandatory; unused in USB500)")
res("R4", "3k6", S, "ISET", "GND", "ISET fixed 3.6k -> 247 mA")
res("R5", "3k6", S, "ISET", "ISET_SW", "ISET switched 3.6k -> 494 mA total")
add("Q1", "AO3400A", S, {"1": "ISET_HI", "2": "GND", "3": "ISET_SW"}, value="AO3400A", note="ISET_HI switch")
res("R6", "100k", S, "ISET_HI", "GND", "ISET_HI gate pull-down (default 247 mA)")
add("JP1", "SJ2", S, {"1": "ISET_SW", "2": "GND"}, value="1000mAh", fp=FP_SJ2_OPEN, note="solder jumper, default OPEN")
res("R7", "68k", S, "TMR", "GND", "TMR 68k (18-72k): t_MAXCHG 9.1 h, t_PRECHG 54 min; replaces 3x20k+10k (stage 3, user approved 2026-12-03)")
add("JP2", "SJ3", S, {"1": "TS_10K", "2": "TS", "3": "NTC"}, value="TS: 10k/NTC", fp=FP_SJ3_BRIDGED12,
    note="3-pad jumper, default bridged 1-2 (10 k)")
res("R11", "10k", S, "TS_10K", "GND", "TS fixed 10 k (no NTC)")
add("J2", "PADS2", S, {"1": "NTC", "2": "GND"}, value="NTC pads", fp="grindzero:Pads_NTC", note="10k 103AT NTC on the cell")
res("R12", "100k", S, "CE", "GND", "CE external pull-down (DS: do not leave CE unconnected)")
cap("C2", "10u", S, "VSYS", "GND", "OUT 2x10 uF")
cap("C3", "10u", S, "VSYS", "GND")
cap("C4", "1u", S, "VSYS", "GND")
cap("C5", "10u", S, "BPLUS", "GND", "BAT 2x10 uF")
cap("C6", "10u", S, "BPLUS", "GND")
# auto-on from PGOOD
res("R13", "100k", S, "VSYS", "PGOOD_N", "PGOOD pull-up to VSYS (P-FET gate)")
add("Q2", "AO3401A", S, {"1": "PGOOD_N", "2": "VSYS", "3": "USB_ON"}, value="AO3401A", note="auto-on: USB_ON = VSYS while PGOOD")
res("R14", "10k", S, "USB_ON", "GND", "USB_ON pull-down (defined 0 V without USB)")
res("R15", "100k", S, "USB_ON", "EN1", "EN1 from USB_ON -> USB500")
res("R16", "1M", S, "USB_ON", "USB_PRESENT", "USB_PRESENT divider top")
res("R17", "1M", S, "USB_PRESENT", "UP_MID", "divider bottom 2x1M")
res("R18", "1M", S, "UP_MID", "GND")
# charge LED + CHG sense
res("R19", "1k", S, "3V3", "LED_A", "charge LED series")
add("D2", "LTST-S270KRKT", S, {"2": "LED_A", "1": "CHG_N"}, value="red side-view", fp="grindzero:LED_SideView_LTST-S270_LiteOn")
res("R20", "100k", S, "3V3", "CHG_N", "CHG pull-up to 3V3 (GPIO14)")
add("TP1", "TP", S, {"1": "VBUS"}, value="VBUS")
add("TP2", "TP", S, {"1": "VSYS"}, value="VSYS")
add("TP3", "TP", S, {"1": "BPLUS"}, value="VBAT")
flag("#FLG01", S, "VBUS")
flag("#FLG02", S, "GND")

# ======================================================================================
# Sheet 2: battery, protection, reverse polarity, fuel gauge, VBAT divider
# ======================================================================================
S = "battery"
add("J3", "PADS2", S, {"1": "BAT_P", "2": "BAT_N"}, value="BAT+ / BAT-", fp="grindzero:Pads_Battery",
    note="large solder pads, polarity on silkscreen")
add("Q3", "AO3401A", S, {"1": "RP_GATE", "2": "BPLUS", "3": "BAT_P"}, value="AO3401A", note="reverse-polarity P-FET")
res("R21", "100k", S, "BAT_P", "BPLUS", "bypass 100k across the P-FET (deep-cell / pack re-arm)")
res("R22", "1M", S, "BPLUS", "RP_A", "P-gate pull-up 2x1M")
res("R23", "1M", S, "RP_A", "RP_GATE")
add("Q4", "AO3400A", S, {"1": "RP_NG", "2": "BAT_N", "3": "RP_GATE"}, value="AO3400A", note="gate driver from the cell")
res("R24", "100k", S, "BAT_P", "RP_NG", "N-gate series 100k (ESD)")
res("R25", "10k", S, "BPLUS", "DW_VCC", "DW01A R1: 10k x (C7 + C24) hold-up (tau ~98 ms worst / 132 ms typ) keeps VCC alive while a BPLUS short collapses B+ (review S2-B F1); +30 mV typ / +60 mV max on the overcharge trip")
cap("C7", "10u", S, "DW_VCC", "BAT_N", "DW01A C1 = hold-up capacitor 2x 10 uF (10 V X5R 0603): margin at the 3.0 V / worst-C corner")
cap("C24", "10u", S, "DW_VCC", "BAT_N")
add("D4", "BAV70", S, {"1": "BPLUS", "2": "BPLUS", "3": "DW_VCC"}, value="BAV70",
    note="fast-charge path for C7 parallel to R25 (review S2-D): DW01A VCC follows a rising B+ in < 1 ms, reverse-biased while a short collapses B+")
add("U3", "DW01A", S, {"5": "DW_VCC", "6": "BAT_N", "2": "DW_VM", "4": None, "1": "DW_OD", "3": "DW_OC"}, value="DW01A")
res("R26", "1k", S, "DW_VM", "GND", "DW01A VM R2 1k (to P-)")
add("Q5", "FS8205A", S, {"6": "DW_OD", "1": "BAT_N", "4": "DW_OC", "3": "GND", "2": "FS_D", "5": "FS_D"}, value="FS8205A",
    note="S1 = cell-, S2 = system GND (P-)")
add("U4", "MAX17048G+T10", S, {"3": "BPLUS", "2": "BPLUS", "1": "GND", "6": "GND", "4": "GND", "9": "GND",
                               "8": "SDA", "7": "SCL", "5": "ALRT_N"}, value="MAX17048G+T10")
cap("C8", "100n", S, "BPLUS", "GND", "MAX17048 VDD bypass")
add("Q6", "AO3401A", S, {"1": "VBD_G", "2": "BPLUS", "3": "VBAT_TOP"}, value="AO3401A", note="VBAT divider high-side switch")
res("R27", "100k", S, "BPLUS", "VBD_G", "P-gate pull-up")
add("Q7", "AO3400A", S, {"1": "VBAT_EN", "2": "GND", "3": "VBD_G"}, value="AO3400A")
res("R28", "100k", S, "VBAT_EN", "GND", "VBAT_EN pull-down")
res("R29", "100k", S, "VBAT_TOP", "VBAT_ADC", "divider 100k/100k, factor 2.0")
res("R30", "100k", S, "VBAT_ADC", "GND")
cap("C9", "100n", S, "VBAT_ADC", "GND")
res("R31", "10k", S, "3V3", "VBE_J", "stock-firmware jumper series 10k")
add("JP3", "SJ2", S, {"1": "VBE_J", "2": "VBAT_EN"}, value="VBAT_EN=3V3", fp=FP_SJ2_OPEN, note="default OPEN (stock firmware only)")
flag("#FLG03", S, "DW_VCC")
flag("#FLG04", S, "BAT_N")

# ======================================================================================
# Sheet 3: 3.3 V LDO, auto-on OR, switch interface
# ======================================================================================
S = "ldo_switch"
add("U5", "TLV75733PDBVR", S, {"1": "VSYS", "3": "LDO_EN", "2": "GND", "5": "V3V3_LDO", "4": None}, value="TLV75733P")
cap("C10", "10u", S, "VSYS", "GND", "LDO input 10 uF (1 uF 0402 keeps only ~0.5 uF at bias; review S2-A M1)")
cap("C11", "10u", S, "V3V3_LDO", "GND", "LDO output 10 uF: >= 0.47 uF effective even with JP4 open (TLV757P DS 7.1.1)")
add("JP4", "SJ2", S, {"1": "V3V3_LDO", "2": "3V3"}, value="3V3 meas", fp=FP_SJ2_BRIDGED, note="current-measurement jumper, default CLOSED")
add("D3", "BAV70", S, {"1": "AUTO_A", "2": "SW_COM", "3": "LDO_EN"}, value="BAV70", note="EN = OR(USB_ON, switch)")
add("JP5", "SJ2", S, {"1": "USB_ON", "2": "AUTO_A"}, value="AUTO-ON", fp=FP_SJ2_BRIDGED, note="default CLOSED")
res("R32", "1M", S, "LDO_EN", "GND", "EN pull-down")
cap("C12", "10n", S, "LDO_EN", "GND", "EN filter")
res("R33", "10k", S, "VSYS", "SW_ON", "switch wire current limit")
add("J4", "PADS3", S, {"1": "SW_ON", "2": "SW_COM", "3": "GND"}, value="SS12D00G2", fp="grindzero:Pads_Switch",
    note="1 = ON throw, 2 = common, 3 = OFF throw (GND)")
res("R34", "100k", S, "SW_COM", "SWS_G", "SW_SENSE gate series")
res("R35", "1M", S, "SWS_G", "GND", "SW_SENSE gate pull-down")
add("Q8", "AO3400A", S, {"1": "SWS_G", "2": "GND", "3": "SW_SENSE"}, value="AO3400A", note="SW_SENSE inverter")
res("R36", "1M", S, "3V3", "SW_SENSE", "SW_SENSE pull-up")
add("TP4", "TP", S, {"1": "3V3"}, value="3V3")
add("TP5", "TP", S, {"1": "GND"}, value="GND")
flag("#FLG05", S, "3V3")

# ======================================================================================
# Sheet 4: ESP32-S3 module, I2C, pads (OLED, touch, UART, spare)
# ======================================================================================
S = "mcu"
esp = {"3": "3V3", "45": "ESP_EN", "4": "BOOT", "5": "ALRT_N", "6": "USB_PRESENT", "7": "TOUCH_PWR", "8": "TOUCH_TARE",
       "9": "HX_DOUT", "10": "HX_SCK", "11": "VBAT_ADC", "12": "SDA", "13": "SCL", "14": "CE", "15": "ISET_HI",
       "16": "HX_RATE", "17": "SW_SENSE", "18": "CHG_N", "19": "VBAT_EN", "20": "GPIO16", "21": "GPIO17",
       "22": None, "23": "USB_DN", "24": "USB_DP", "25": "GPIO21", "26": None, "27": None, "28": None, "29": None,
       "30": None, "31": None, "32": None, "33": None, "34": None, "35": None, "36": None, "37": None, "38": None,
       "39": "UART_TX", "40": "UART_RX", "41": None, "44": None}
for n in (1, 2, 42, 43) + tuple(range(46, 61)):
    esp[str(n)] = "GND"
esp["GND"] = "GND"
add("U6", "ESP32-S3-MINI-1-N8", S, esp, value="ESP32-S3-MINI-1-N8")
cap("C13", "10u", S, "3V3", "GND", "module 3V3: 2x10 uF + 100 nF (Espressif 22 uF + 0.1 uF)")
cap("C14", "10u", S, "3V3", "GND")
cap("C15", "100n", S, "3V3", "GND")
res("R37", "10k", S, "3V3", "ESP_EN", "EN RC 10k / 1 uF")
cap("C16", "1u", S, "ESP_EN", "GND")
add("SW1", "TS-1187A", S, {"1": "ESP_EN", "2": "ESP_EN", "3": "GND", "4": "GND"}, value="RESET")
add("SW2", "TS-1187A", S, {"1": "BOOT", "2": "BOOT", "3": "GND", "4": "GND"}, value="BOOT")
res("R38", "2k2", S, "3V3", "SDA", "I2C pull-up 2.2k")
res("R39", "2k2", S, "3V3", "SCL", "I2C pull-up 2.2k")
res("R40", "100k", S, "3V3", "ALRT_N", "ALRT pull-up")
add("J5", "PADS4", S, {"1": "3V3", "2": "GND", "3": "SDA", "4": "SCL"}, value="OLED", fp="grindzero:Pads_OLED")
add("J6", "PADS3", S, {"1": "3V3", "2": "GND", "3": "TOUCH_TARE"}, value="TOUCH T", fp="grindzero:Pads_TouchT")
add("J7", "PADS3", S, {"1": "3V3", "2": "GND", "3": "TOUCH_PWR"}, value="TOUCH P", fp="grindzero:Pads_TouchP")
add("J8", "PADS3", S, {"1": "UART_TX", "2": "UART_RX", "3": "GND"}, value="UART", fp="grindzero:Pads_UART")
add("J9", "PADS5", S, {"1": "GPIO16", "2": "GPIO17", "3": "GPIO21", "4": "3V3", "5": "GND"}, value="SPARE GPIO",
    fp="grindzero:Pads_Spare")

# ======================================================================================
# Sheet 5: HX711 load-cell ADC
# ======================================================================================
S = "hx711"
add("U7", "HX711", S, {"1": "3V3", "16": "3V3", "3": "AVDD", "4": "VFB", "6": "VBG", "5": "GND", "14": "GND", "13": None,
                       "2": "HX_BASE", "8": "INA_P", "7": "INA_N", "10": None, "9": None, "11": "HX_SCK", "12": "HX_DOUT",
                       "15": "HX_RATE"}, value="HX711",
    note="channel B unused, left open [ASSUMED: datasheet gives no rule]; XI = GND (internal oscillator), XO open")
add("Q9", "S8550", S, {"1": "HX_BASE", "2": "3V3", "3": "AVDD"}, value="S8550", note="AVDD pass transistor (E to 3V3)")
res("R41", "20k", S, "AVDD", "VFB", "AVDD = 1.25 V x (20k+15k)/15k = 2.92 V")
res("R42", "15k", S, "VFB", "GND")
cap("C17", "10u", S, "AVDD", "GND", "AVDD 10 uF + 100 nF")
cap("C18", "100n", S, "AVDD", "GND")
cap("C19", "100n", S, "VBG", "GND", "VBG 0.1 uF")
cap("C20", "100n", S, "3V3", "GND", "DVDD/VSUP 100 nF")
cap("C21", "100n", S, "3V3", "GND", "VSUP 100 nF")
res("R43", "100k", S, "3V3", "HX_SCK", "PD_SCK pull-up: HX711 powered down while the pin floats")
res("R44", "100k", S, "3V3", "HX_RATE", "RATE pull-up = 80 Hz default")
add("J10", "PADS4", S, {"1": "AVDD", "2": "GND", "3": "INA_N", "4": "INA_P"}, value="LOAD CELL",
    fp="grindzero:Pads_LoadCell", note="E+ red, E- black, A- white, A+ blue")
flag("#FLG06", S, "AVDD")

SHEETS = [("usb_charger", "USB input and charger"), ("battery", "Battery, protection and fuel gauge"),
          ("ldo_switch", "3.3 V LDO, auto-on and switch"), ("mcu", "ESP32-S3 module and pads"), ("hx711", "HX711 load-cell ADC")]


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
