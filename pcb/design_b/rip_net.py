"""Remove all tracks and vias of one net from the board (variant B, stage 3 helper; KiCad's Python).
Usage: rip_net.py NET"""
import os
import sys

import pcbnew

BOARD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kicad_b", "grindzero_b.kicad_pcb")
b = pcbnew.LoadBoard(BOARD_FILE)
net = b.FindNet(sys.argv[1])
if net is None:              # short name without the sheet path
    cands = [n for n in b.GetNetsByName().keys() if str(n).split("/")[-1] == sys.argv[1]]
    net = b.FindNet(str(cands[0]))
code = net.GetNetCode()
drop = [t for t in b.GetTracks() if t.GetNetCode() == code]
for t in drop:
    b.Remove(t)
pcbnew.SaveBoard(BOARD_FILE, b)
print(f"{sys.argv[1]}: removed {len(drop)} tracks/vias")
