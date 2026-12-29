"""Remove all tracks and vias of one net from the board (stage 3 helper; KiCad's Python).
Usage: rip_net.py NET"""
import os
import sys

import pcbnew

BOARD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kicad", "grindzero.kicad_pcb")
b = pcbnew.LoadBoard(BOARD_FILE)
code = b.FindNet(sys.argv[1]).GetNetCode()
drop = [t for t in b.GetTracks() if t.GetNetCode() == code]
for t in drop:
    b.Remove(t)
pcbnew.SaveBoard(BOARD_FILE, b)
print(f"{sys.argv[1]}: removed {len(drop)} tracks/vias")
