# flat1: first flat design

![flat1](../../docs/img/version_flat1.webp)

**Replaced by [flat2](../flat2/README.md). Kept for reference.** The first try to put board C and the cell under the weighing plate, with the display in a
strip in front of it: 100.9 × 119.8 × 15.9 mm, 19 % less area than the pod version v27.

| | |
|---|---|
| `flat1_flat.3mf` | The scale. Front strip level with the body |
| `flat1_angled.3mf` | Variant with a display strip tilted towards the user, 13 % less area than v27; not continued |
| `ASSEMBLY_GUIDE.pdf` | Step by step |
| `sleeve/` | Protective sleeve for this shape |

What was learned from it, and what flat2 does instead:

- The printed TPU seal between body and bottom cover did not close well → a full bottom plate on a ledge, 16 screws.
- Solder pads and screws of the board were hard to reach → the board is turned over.
- The switch and USB-C were on the right, far from the keys' wires → both on the left.

Drawings in `img/`, checks in `tools/check_poc.md` and `tools/check_modules.md`. Export: `sh tools/export.sh <dir>`.
