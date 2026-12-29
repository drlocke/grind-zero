"""Move vias away from SMD pads of their own net and from under the silkscreen (layout review C3-R4: Freerouting drops fan-out vias right next to the
pads, so solder can wick into the via hole and starve the joint or tombstone 0402 parts).

Every unlocked via whose copper comes closer than GAP to an SMD pad of its own net is pushed straight away from that pad
until the gap is GAP; the tracks ending at the via follow. Then the zones are refilled and the KiCad DRC runs; a via named
in a violation goes back to its old place, and the loop repeats until the DRC has no finding on a moved via.
Locked vias (thermal vias, fixed USB routing) are not touched. Run with KiCad's Python after route_board.py / fix_route.py.
"""
import json
import math
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "kicad_c", "grindzero_c.kicad_pcb")
KC = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
GAP = 0.20        # via copper to own-net SMD pad copper, mm
SILK_GAP = 0.15   # via drill hole to silkscreen (JLC clips silk over holes), mm
MM = pcbnew.FromMM


def pad_gap(pad, pos, r):
    poly = pad.GetEffectivePolygon(pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
    d = 0.0 if poly.Contains(pos) else math.sqrt(poly.SquaredDistance(pos)) / 1e6
    return d - r


def drc_uuids():
    out = os.path.join(HERE, "route_work", "nudge_drc.json")
    subprocess.run([KC, "pcb", "drc", "--severity-all", "--format", "json", "-o", out, PCB], check=True, capture_output=True)
    rep = json.load(open(out))
    ids = set()
    for v in rep.get("violations", []) + rep.get("unconnected_items", []):
        for it in v.get("items", []):
            ids.add(it.get("uuid"))
    return ids, len(rep.get("violations", [])), len(rep.get("unconnected_items", []))


def move_via(board, via, new):
    """Move a via and the ends of its own-net tracks; returns the uuids of the tracks that moved with it."""
    old, ids = via.GetPosition(), []
    for t in board.GetTracks():
        if t.GetClass() != "PCB_TRACK" or t.GetNetCode() != via.GetNetCode():
            continue
        if t.GetStart() == old:
            t.SetStart(new)
            ids.append(t.m_Uuid.AsString())
        if t.GetEnd() == old:
            t.SetEnd(new)
            ids.append(t.m_Uuid.AsString())
    via.SetPosition(new)
    return ids


def silk_polys(board):
    """Silkscreen of both sides as polygons (texts as stroked glyphs), for the via-under-silk test."""
    out = []
    items = [i for fp in board.GetFootprints() for i in fp.GraphicalItems()] + list(board.GetDrawings())
    for it in items:
        if it.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            continue
        sp = pcbnew.SHAPE_POLY_SET()
        if it.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
            if not it.IsVisible():
                continue
            it.TransformTextToPolySet(sp, 0, MM(0.005), pcbnew.ERROR_INSIDE)
        else:
            it.TransformShapeToPolygon(sp, it.GetLayer(), 0, MM(0.005), pcbnew.ERROR_INSIDE)
        out.append(sp)
    return out


def under_silk(via, pos, silk):
    r = pcbnew.ToMM(via.GetDrillValue()) / 2 + SILK_GAP
    return any(sp.Collide(pos, MM(r)) for sp in silk)


def candidates(via, own, silk, reach=0.6):
    """Positions where the via clears all own-net pads by GAP and the silkscreen by SILK_GAP: straight away from the
    nearest pad first (if any), then the eight compass directions, each with the smallest step; sorted by move length
    (max reach mm)."""
    r = pcbnew.ToMM(via.GetWidth(pcbnew.F_Cu)) / 2
    pos = via.GetPosition()
    dirs = []
    if own:
        c = min(own, key=lambda p: pad_gap(p, pos, r)).GetPosition()
        dirs.append((pcbnew.ToMM(pos.x - c.x), pcbnew.ToMM(pos.y - c.y)))
    dirs += [(math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)) for a in range(8)]
    out = []
    for dx, dy in dirs:
        n = math.hypot(dx, dy) or 1.0
        for k in range(1, int(reach * 100) + 1):
            cand = pcbnew.VECTOR2I(pos.x + MM(dx / n * 0.01 * k), pos.y + MM(dy / n * 0.01 * k))
            if all(pad_gap(p, cand, r) >= GAP for p in own) and not under_silk(via, cand, silk):
                out.append((k, cand))
                break
    return [c for _, c in sorted(out, key=lambda kc: kc[0])]


def close_vias(b, smd, silk):
    """Vias closer than GAP to an own-net SMD pad, or with their hole closer than SILK_GAP to the silkscreen."""
    res = []
    for v in [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]:
        r = pcbnew.ToMM(v.GetWidth(pcbnew.F_Cu)) / 2
        own = [p for p in smd if p.GetNetCode() == v.GetNetCode()]
        if (own and min(pad_gap(p, v.GetPosition(), r) for p in own) < GAP - 1e-3) or \
                under_silk(v, v.GetPosition(), silk):
            res.append((v, own))
    return res


def main():
    b = pcbnew.LoadBoard(PCB)
    smd = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD]
    silk = silk_polys(b)
    state = {}                                   # via uuid -> [via, original position, candidate list, index, track uuids]
    for v, own in close_vias(b, smd, silk):
        if v.IsLocked():
            continue
        cands = candidates(v, own, silk, 1.2 if under_silk(v, v.GetPosition(), silk) else 0.6)
        if cands:
            u = v.m_Uuid.AsString()
            state[u] = [v, v.GetPosition(), cands, 0, move_via(b, v, cands[0])]
    print(f"nudge: {len(state)} vias closer than {GAP} mm to an own-net pad or under the silkscreen")
    for it in range(12):
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(PCB)
        ids, nv, nu = drc_uuids()
        hit = [u for u, st in state.items() if u in ids or any(t in ids for t in st[4])]
        if not hit:
            print(f"nudge: pass {it + 1}: {nv} violations, {nu} unconnected, none on a moved via or its tracks")
            break
        for u in hit:
            st = state[u]
            move_via(b, st[0], st[1])            # back to the original place, then the next candidate (if any)
            st[3] += 1
            if st[3] < len(st[2]):
                st[4] = move_via(b, st[0], st[2][st[3]])
            else:
                state.pop(u)
        print(f"nudge: pass {it + 1}: {len(hit)} moved vias in DRC findings, next candidate / put back")
    else:
        sys.exit("nudge: no convergence")
    left = [(round(pcbnew.ToMM(v.GetPosition().x), 2), round(100 - pcbnew.ToMM(v.GetPosition().y), 2),
             v.GetNetname().split("/")[-1], "locked" if v.IsLocked() else "",
             "under silk" if under_silk(v, v.GetPosition(), silk) else "") for v, _ in close_vias(b, smd, silk)]
    print(f"nudge: {len(state)} vias moved; {len(left)} still too close to a pad or under silk:", left)


if __name__ == "__main__":
    main()
