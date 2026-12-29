"""Widen the neck-downs Freerouting leaves on the Cell/Power nets (review B3-R2: 0.5 mm, neck-down only at pins).

Freerouting uses its neck-down width (0.25 mm) on whole segments, not only at the pins. This step sets every Cell/Power
segment narrower than 0.5 mm to 0.5 mm, refills the zones and runs the KiCad DRC; a segment named in a violation steps
down 0.5 -> 0.4 -> 0.3 -> its original width, and the loop repeats until the DRC has no finding on a widened segment.
Run with KiCad's Python after route_board.py / fix_route.py; check_power_paths.py checks the result.
"""
import json
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "kicad_b", "grindzero_b.kicad_pcb")
KC = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
NETS = ("BAT_P", "BAT_N", "BPLUS", "SYS", "VBUS")
STEPS = (0.5, 0.4, 0.3)


def short(name):
    return name.split("/")[-1]


def fill_and_save(b):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(PCB)


def drc_uuids():
    out = os.path.join(HERE, "route_work", "widen_drc.json")
    subprocess.run([KC, "pcb", "drc", "--severity-all", "--format", "json", "-o", out, PCB],
                   check=True, capture_output=True)
    rep = json.load(open(out))
    ids = set()
    for v in rep.get("violations", []) + rep.get("unconnected_items", []):
        for it in v.get("items", []):
            ids.add(it.get("uuid"))
    return ids, len(rep.get("violations", [])), len(rep.get("unconnected_items", []))


def main():
    b = pcbnew.LoadBoard(PCB)
    orig, level = {}, {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK" and short(t.GetNetname()) in NETS and pcbnew.ToMM(t.GetWidth()) < STEPS[0] - 1e-6:
            orig[t.m_Uuid.AsString()] = t.GetWidth()
            level[t.m_Uuid.AsString()] = 0
            t.SetWidth(pcbnew.FromMM(STEPS[0]))
    print(f"widen: {len(orig)} Cell/Power segments below {STEPS[0]} mm")
    byid = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
    for it in range(8):
        fill_and_save(b)
        ids, nv, nu = drc_uuids()
        hit = [u for u in ids if u in level]
        if not hit:
            print(f"widen: pass {it + 1}: {nv} violations, {nu} unconnected, none on a widened segment")
            break
        for u in hit:
            level[u] += 1
            t = byid[u]
            t.SetWidth(pcbnew.FromMM(STEPS[level[u]]) if level[u] < len(STEPS) and
                       pcbnew.FromMM(STEPS[level[u]]) > orig[u] else orig[u])
            if level[u] >= len(STEPS):
                level.pop(u)
        print(f"widen: pass {it + 1}: {len(hit)} widened segments in DRC findings, stepping down")
    else:
        sys.exit("widen: no convergence")
    hist = {}
    for u, w in orig.items():
        k = round(pcbnew.ToMM(byid[u].GetWidth()), 2)
        hist[k] = hist.get(k, 0) + 1
    print("widen: final widths of the former neck-downs:", dict(sorted(hist.items())))


if __name__ == "__main__":
    main()
