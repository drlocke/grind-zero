"""GRIND ZERO - stage 1 concept: block diagram of the PCB."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

CHARGER = "BQ24073RGTR"
OUT = Path(__file__).parent / "block_diagram.png"

fig, ax = plt.subplots(figsize=(15, 9.2))
ax.set_xlim(0, 150)
ax.set_ylim(0, 92)
ax.axis("off")

ON_BOARD = "#e8f5e9"
OFF_BOARD = "#fff3e0"


def box(x, y, w, h, title, body="", fc=ON_BOARD, ec="#2e7d32"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=9.5, weight="bold")
    if body:
        ax.text(x + w / 2, y + h - 4.6, body, ha="center", va="top", fontsize=7.4, linespacing=1.35)
    return (x, y, w, h)


def wire(p, q, label="", color="k", lw=1.4, style="-", lx=None, ly=None, ha="center"):
    ax.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=style, shrinkA=0, shrinkB=0))
    if label:
        ax.text(lx if lx is not None else (p[0] + q[0]) / 2, ly if ly is not None else (p[1] + q[1]) / 2 + 0.9,
                label, fontsize=7, color=color, ha=ha)


ax.text(1, 90, "GRIND ZERO PCB - block diagram (stage 1 concept, rev. C10)", fontsize=14, weight="bold", va="top")
ax.text(1, 86.3, "green = on the PCB (JLCPCB assembly, top side only)   orange = off-board parts, hand-soldered wires / plug",
        fontsize=8.5, va="top")

# power chain (top row)
box(1, 62, 17, 17, "USB-C 16P", "VBUS, CC1/CC2 5.1 k to GND\nD+ / D-\nshield to GND")
box(23, 62, 15, 17, "ESD", "USBLC6-2SC6 D+/D-\nrail pin -> 3V3\n(no D+ -> VBUS path)\nVBUS: SMF12A TVS")
box(44, 58, 24, 25, CHARGER, "linear charger, power path\nOUT 4.4 V with USB, = VBAT without\nUSB500 (EN1 = USB_ON, EN2 = 0)\nI_CHG 247 / 494 mA (GPIO, jumper)\nCE: GPIO + 100 k, TMR 70 k\nTS 10 k jumper or NTC pads\nCHG -> LED (3V3) + GPIO14\nPGOOD -> P-FET auto-on")
box(76, 64, 20, 15, "3.3 V LDO", "TLV75733P, 1 A\nEN = OR(switch, USB_ON)\nBAV70, 1 M + 10 nF\nUSB_ON = VSYS via P-FET\nwhen PGOOD (EN<=VSYS, steady)")
box(104, 58, 26, 25, "ESP32-S3-MINI-1", "MINI-1-N8 (MINI-1U fits)\nnative USB (GPIO19/20)\nSW_SENSE, USB, CHG, ALRT in\nBLE to GaggiMate\nPCB antenna at board edge\nEN RC + RESET button\nGPIO0 BOOT button")
box(76, 40, 20, 14, "Battery protection", "DW01A + FS8205A (low side)\n4.30 / 2.50 V, ~2-4.7 A [EST]\nAO3401A in B+ (gate from cell\nvia AO3400A) + 100 k bypass")
box(76, 20, 20, 13, "BAT+ / BAT- pads", "large solder pads\n(optional JST-PH pigtail)\npolarity on silkscreen", fc=OFF_BOARD, ec="#e65100")
box(104, 24, 26, 22, "HX711 (SOP-16)", "AVDD ~2.9 V via S8550 PNP\nRATE 80/10 Hz from GPIO\nPD_SCK + RATE 100 k pull-ups\nchannel A, gain 128\nDT GPIO5, SCK GPIO6")
box(136, 26, 13, 18, "Load cell", "KT470AE 500 g\nE+ E- A- A+\n(pads)", fc=OFF_BOARD, ec="#e65100")
box(136, 64, 13, 15, "OLED", "SSD1306 128x32\nSDA 8 / SCL 9\n(pads)", fc=OFF_BOARD, ec="#e65100")
box(136, 48, 13, 13, "Touch x2", "TTP223\nT GPIO4\nP GPIO3", fc=OFF_BOARD, ec="#e65100")
box(44, 20, 24, 24, "Gauge + status", "MAX17048 (I2C 0x36), VDD = B+\nafter rev. FET, GND = system\nVBAT divider (GPIO15) -> GPIO7\nUSB_PRESENT, CHG, CE, ISET_HI,\nRATE, SW_SENSE, ALRT: GPIOs\nUART + 3 spare GPIO pads")
box(1, 22, 30, 30, "Switch interface / service", "on-board: pads for the off-board\nSS12D00G2 (lever through floor)\nswitches LDO EN only (10 k series):\n-> charging works when OFF\n-> OFF current ~ 12.5 uA (typ)\nUSB plugged in -> auto-on (PGOOD)\nSW_SENSE via N-FET inverter\nRESET + BOOT buttons\ntest pads, 3V3 current jumper")
box(1, 2, 148, 13, "Off-board cells (either)", "", fc=OFF_BOARD, ec="#e65100")
ax.text(75, 8.5, "today: upcycled e-cig pouch 17 x 45 x 7, NO protection, capacity unknown (350-500 mAh?)  ->  charge 247 mA, protected by DW01A (2.5 V / 4.3 V) on the PCB; optional NTC on the cell\n"
        "upgrade: LiPo 803040, ~1000 mAh, with or without own protection  ->  494 mA set (~330-494 effective) by firmware or jumper; pack protection must re-arm via the 100 k bypass (bench test); firmware may limit to 20-80 %",
        ha="center", va="center", fontsize=8)

# wires
wire((18, 70.5), (23, 70.5), "VBUS")
wire((38, 70.5), (44, 70.5), "VBUS")
wire((68, 71.5), (76, 71.5), "VSYS")
wire((96, 71.5), (104, 71.5), "3V3")
wire((9.5, 62), (9.5, 56), "", color="#1565c0")
ax.plot([9.5, 100, 100], [56, 56, 62], color="#1565c0", lw=1.4)
ax.annotate("", (104, 62), (100, 62), arrowprops=dict(arrowstyle="-|>", color="#1565c0", lw=1.4))
ax.text(55, 56.8, "USB D+ / D- (short pair over GND, via ESD)", fontsize=7, color="#1565c0", ha="center")
wire((86, 54), (66, 60), "BAT", lx=79, ly=56.5)
wire((86, 40), (86, 33), "BAT+ / BAT-", lx=89, ly=36.2, ha="left")
wire((96, 71.5), (96, 71.5))
wire((117, 58), (117, 46), "GPIO5/6", color="#6a1b9a")
wire((130, 35), (136, 35), "E/A", color="#6a1b9a")
wire((130, 71.5), (136, 71.5), "I2C", color="#6a1b9a")
wire((136, 54.5), (130, 60), "IO", color="#6a1b9a", lx=134.5, ly=58.8)
ax.plot([68, 72, 72, 101], [27, 27, 17, 17], color="#6a1b9a", lw=1.4); ax.plot([101, 101], [17, 56], color="#6a1b9a", lw=1.4)
wire((101, 56), (104, 59), "")
ax.text(72.5, 18, "GPIO7 / I2C / USB / CHG / CE / ISET", fontsize=7, color="#6a1b9a")
ax.plot([31, 40, 40, 72, 72], [47, 47, 54.5, 54.5, 60], color="#c62828", lw=1.4)
wire((72, 60), (78, 63.6), "")
ax.text(41, 51, "EN (switch)", fontsize=7, color="#c62828")
ax.text(118, 19.5, "3V3 also feeds HX711 (VSUP/DVDD), OLED and touch modules\n-> all off when the switch is OFF (and no USB)", fontsize=7.5, ha="center", color="#555")

fig.savefig(OUT, dpi=120, bbox_inches="tight")
print("written", OUT)
