# Boards

**Current: board C.** Built, tested, used in the flat enclosure. A and B are finished designs that were not continued; comparison in
[docs/VERSIONS.md](../docs/VERSIONS.md#boards).

![Board C](design_c/img/stage3_render_iso.png)

| | C (current) | B | A |
|---|---|---|---|
| KiCad project | `kicad_c/` | `kicad_b/` | `kicad/` |
| Generators, checks, reports | `design_c/` | `design_b/` | `design/` |
| Fabrication files for JLCPCB | [`fab_c/`](fab_c) | `fab_b/` | `fab/` |
| First concept | [docs/VARIANT_C_CONCEPT.md](../docs/VARIANT_C_CONCEPT.md) | | `concept_a/` |

## Order

[Build guide, "Order board C"](../docs/BUILD_GUIDE.md#order-board-c).

## How the boards are made

The schematic lives in `design*/circuit.py`, the only source. Scripts generate the KiCad files from it, route, check and export:

| Script | Does |
|---|---|
| `build_stage2.sh` | Schematic, ERC, netlist check |
| `finish_stage3.sh` | Layout checks (DRC, power paths, silkscreen, heights) |
| `build_stage4.sh` | Gerber, drill, BOM, placement file, all compared with `circuit.py` |

You do not need them to change something small: open the KiCad project directly.

`lib/` holds the symbols and footprints. The 3D models of the parts (45 MB, EasyEDA) are not in the repository; KiCad shows the board without them.
To fetch one: `easyeda2kicad --full --lcsc_id=<LCSC number> --output pcb/lib/grindzero` (`pip install easyeda2kicad`).

The reports were written while the boards were designed. Words like "approved by the user" in them refer to the author of the project.
