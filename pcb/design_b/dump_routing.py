"""Dump tracks and vias of pcb/kicad_b/grindzero_b.kicad_pcb to checks/stage3_routing.json (enclosure frame) for
plot_board.py. Run with KiCad's Python."""
import json
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(HERE, "..", "kicad_b", "grindzero_b.kicad_pcb"))
out = {"tracks": [], "vias": []}
names = {pcbnew.F_Cu: "F", pcbnew.In1_Cu: "In1", pcbnew.In2_Cu: "In2", pcbnew.B_Cu: "B"}
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        out["vias"].append([pcbnew.ToMM(p.x), 100 - pcbnew.ToMM(p.y), t.GetNetname()])
    else:
        s, e = t.GetStart(), t.GetEnd()
        out["tracks"].append([pcbnew.ToMM(s.x), 100 - pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), 100 - pcbnew.ToMM(e.y),
                              pcbnew.ToMM(t.GetWidth()), names.get(t.GetLayer(), "?"), t.GetNetname()])
json.dump(out, open(os.path.join(HERE, "checks", "stage3_routing.json"), "w"))
print(len(out["tracks"]), "tracks,", len(out["vias"]), "vias")
