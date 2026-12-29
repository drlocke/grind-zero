"""Widen the neck-downs Freerouting leaves on the Cell/Power nets (review B3-R2: 0.5 mm, neck-down only at pins) and on
the 3.3 V supply (0.4 mm, class Supply3V3).

Freerouting uses its neck-down width (0.25 mm) on whole segments, not only at the pins. This step sets every Cell/Power
segment narrower than 0.5 mm (3.3 V: 0.4 mm) to that width, refills the zones and runs the KiCad DRC; a segment named in a
violation steps down in 0.05 mm steps to 0.3 mm, then to its original width, and the loop repeats until the DRC has no finding on a
widened segment.
Run with KiCad's Python after route_board.py / fix_route.py; check_power_paths.py checks the result.
"""
import json
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "kicad_c", "grindzero_c.kicad_pcb")
KC = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
NETS = {n: (0.5, 0.45, 0.4, 0.35, 0.3) for n in ("BAT_P", "BAT_N", "BPLUS", "VSYS", "VBUS")}
NETS.update({n: (0.4, 0.35, 0.3) for n in ("3V3", "V3V3_LDO")})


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
    orig, level, steps = {}, {}, {}
    for t in b.GetTracks():
        st = NETS.get(short(t.GetNetname()))
        if t.GetClass() == "PCB_TRACK" and st and pcbnew.ToMM(t.GetWidth()) < st[0] - 1e-6:
            u = t.m_Uuid.AsString()
            orig[u], level[u], steps[u] = t.GetWidth(), 0, st
            t.SetWidth(pcbnew.FromMM(st[0]))
    print(f"widen: {len(orig)} Cell/Power/3V3 segments below their class width")
    byid = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
    for it in range(14):
        fill_and_save(b)
        ids, nv, nu = drc_uuids()
        hit = [u for u in ids if u in level]
        if not hit:
            print(f"widen: pass {it + 1}: {nv} violations, {nu} unconnected, none on a widened segment")
            break
        for u in hit:
            level[u] += 1
            t = byid[u]
            st = steps[u]
            t.SetWidth(pcbnew.FromMM(st[level[u]]) if level[u] < len(st) and
                       pcbnew.FromMM(st[level[u]]) > orig[u] else orig[u])
            if level[u] >= len(st):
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
