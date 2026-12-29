"""Widen the trunk of every power path that misses its drop limit in check_power_paths.py (stage 3 rev. C-S3-2: the
fresh Freerouting session routes 3V3, BPLUS and VBUS on long detours, so widening the neck-downs alone is not enough).

The tracks of the widest path of each failing path are set to TRUNK_W (0.8 mm), the zones refilled and the KiCad DRC
run; a segment named in a violation steps down (0.1 mm, below 0.5 mm 0.05 mm) to its original width, and the loop repeats until the
DRC has no finding on a widened segment. Then each segment still below 0.5 mm is retried on its own (regrow). Run with KiCad's Python after widen_power.py / nudge_vias.py; bridge_gnd.py
afterwards reconnects pour islands the wider tracks may cut off.
"""
import os
import sys

import pcbnew

import check_power_paths as cpp
from widen_power import PCB, drc_uuids, fill_and_save

STEPS = (0.8, 0.7, 0.6, 0.5, 0.45, 0.4, 0.35, 0.3)   # below 0.4: pin neck-downs (0.25) that block a path
REGROW_BELOW, REGROW_MAX = 0.5, 0.6                 # regrow segments narrower than 0.5 mm, to at most 0.6 mm


def main():
    b = pcbnew.LoadBoard(PCB)
    paths = {}
    cpp.main(collect=paths, board=b)
    want = {u for p in paths.values() if not p.get("ok", True) for u in p["uuids"]}
    print("widen_trunk: failing paths:", [f"{k[0]} {k[1]}→{k[2]}" for k, p in paths.items() if not p.get("ok", True)])
    byid = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
    orig, level = {}, {}
    for u in want:
        t = byid[u]
        if t.IsLocked() or pcbnew.ToMM(t.GetWidth()) >= STEPS[0] - 1e-6:
            continue
        orig[u], level[u] = t.GetWidth(), 0
        t.SetWidth(pcbnew.FromMM(STEPS[0]))
    print(f"widen_trunk: {len(orig)} trunk segments")
    for it in range(2 * len(STEPS) + 4):   # a segment named late still needs one pass per step
        fill_and_save(b)
        ids, nv, nu = drc_uuids()
        hit = [u for u in ids if u in level]
        if not hit:
            print(f"widen_trunk: pass {it + 1}: {nv} violations, {nu} unconnected, none on a widened segment")
            break
        for u in hit:
            level[u] += 1
            w = pcbnew.FromMM(STEPS[level[u]]) if level[u] < len(STEPS) else 0
            byid[u].SetWidth(w if w > orig[u] else orig[u])
            if w <= orig[u]:
                level.pop(u)
        print(f"widen_trunk: pass {it + 1}: {len(hit)} widened segments in DRC findings, stepping down")
    else:
        sys.exit("widen_trunk: no convergence")
    # regrow: the passes above widen all segments at once, so two neighbours that clash at 0.8 mm both step down,
    # often to their original width, although each alone could be wider. Retry the narrow ones one at a time.
    fill_and_save(b)
    base_ids, base_nv, base_nu = drc_uuids()
    grown = 0
    for u in sorted(orig, key=lambda k: byid[k].GetWidth()):
        t = byid[u]
        if pcbnew.ToMM(t.GetWidth()) >= REGROW_BELOW - 1e-6:
            continue
        keep = t.GetWidth()
        for w in [s for s in STEPS if pcbnew.FromMM(s) > keep and s <= REGROW_MAX]:
            t.SetWidth(pcbnew.FromMM(w))
            fill_and_save(b)
            ids, nv, nu = drc_uuids()
            if u not in ids and nv <= base_nv and nu <= base_nu:
                keep = t.GetWidth()
                grown += 1
                break
        t.SetWidth(keep)
    fill_and_save(b)
    print(f"widen_trunk: regrow: {grown} narrow segments widened one at a time")
    hist = {}
    for u in orig:
        k = round(pcbnew.ToMM(byid[u].GetWidth()), 2)
        hist[k] = hist.get(k, 0) + 1
    print("widen_trunk: final widths:", dict(sorted(hist.items())))


if __name__ == "__main__":
    main()
