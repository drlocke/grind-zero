# flat2: the current enclosure

![flat2](../../docs/img/title.webp)

All variants with pictures: [docs/MODELS.md](../../docs/MODELS.md).

![Overview](img/flat2_overview.png)

**The current version: built and tested.** It replaces [flat1](../flat1/README.md). How to build the whole scale: [build guide](../../docs/BUILD_GUIDE.md).

| Point | Solution |
|---|---|
| No TPU seal | One 1.4 mm plate inside a 2.0 mm rim, resting on a 1.0 mm ledge. The rim stands 0.2 mm lower and works as a drip edge |
| Plate fixing | 16 countersunk M2 (14 x M2 x 6, the two under the touch keys M2 x 4), five of them in the middle; five tabs in the front wall |
| Feet | 10, in 0.6 mm recesses of the plate. Total height 16.2 mm (first design 15.85) |
| Board C turned over | All solder pads, J4 and the screws H1-H3 can be reached with the plate off. USB-C and switch are now on the **left** |
| Board fixing | Three M2 x 3 (DIN 912) through H1-H3 into 6 mm posts of the roof. The USB-C socket is also held by a roof pad right over it, a cradle on the bottom plate below it and a stop behind it, so the solder joints do not take the plug forces alone |
| Display | Tray filled with hot glue, lid with a hook and 2 x M2 x 4. Window 22.8 x 6.0 mm (picture 22.38 x 5.58), picture centred |
| Switch | 0.6 mm shutter pushed onto the lever; it moves behind the wall and covers the slot in both positions |
| Load cell | Closed wet trough with a drain spout through the plate; its screws can be reached from outside |
| Print | Shell upside down: nothing inside needs supports; supports only outside (under the weighing plate, bezel recess, trough) |

![Inside](img/flat2_inside.png)
![Display](img/flat2_display.png)
![Details](img/flat2_details.png)
![Board fixing](img/flat2_board_fixing.png)

## Assembly

**Step by step with pictures: [ASSEMBLY_GUIDE.pdf](ASSEMBLY_GUIDE.pdf)** (12 pages A4, 19 steps; single pages in `img/guide/`). Drawn from the 3D model.

Short form:

Display, glue, lid - touch keys - load cell - board with the shutter on its lever (up, then 6 mm to the left), three M2 x 3 - solder the wires - battery - super-glue the
USB cradle into the two grooves of the plate - plate. If the socket still gives when a plug goes in, put a strip of tape on the cradle.

## Printing

![Print files](img/flat2_print.png)

Everything for one complete scale, in this order (single parts as STL in `print/stl/`):

| File in `print/` | What | Material | Slicer estimate |
|---|---|---|---|
| `flat2_test.3mf` | Test piece: front left corner (display tray, USB-C hole, switch, two of the three board screws) | PLA + PETG | 42 min, 19 g |
| `flat2_tpu_set.3mf` | USB-C stopper and switch slider, three sizes each | TPU | 9 min, 1 g |
| `flat2_full.3mf` | The scale: shell with supports, bottom plate, bezel, small parts | PLA + PETG | 2 h 10 min, 75 g |
| `flat2_full_multicolor.3mf` | **Instead of `flat2_full`:** the same scale with the bezel printed into the shell. Not printed yet | PLA in up to three colours + PETG | 2 h 06 min, 73 g |
| `flat2_test_multicolor.3mf` | Test piece for it. Not printed yet | same | 41 min, 19 g |
| `flat2_sleeve_fit_test.3mf` | Mouth of the sleeve, for fit and catch | PETG | 1 h 10 min, 37 g |
| `flat2_sleeve.3mf` | Protective sleeve | PETG | 3 h 10 min, 110 g |

- **Textured PEI plate:** the PETG profile of Bambu Studio refuses the other plate type that was tried (the default one).
- 0.4 mm nozzle, 0.2 mm layers, **slicer supports off**: they are parts of the object `shell`.
- Set the filament per part: PETG for `sup_petg` and `block`, PLA for the rest; the bezel and its inlay in two other colours.
- The shell stands on its top face. PLA does not stick to the PETG interface, so small PLA anchors (11, test piece 3) hold the edge
  of the roof down. Snap them off; the marks are hidden under the weighing plate.
- The top edge of the USB-C hole prints as a 9 mm bridge (1.4 mm deep). Clean it with a knife if it sags.
- The estimates come from Bambu Studio with the X2D profile (0.20 mm Standard); all files slice without a warning. The scales, the test
  pieces and the TPU set were sliced as PLA only: the changes to PETG and to the bezel colours come on top, and TPU prints slower.

### Bezel printed in (multicolour)

![Bezel in the body](../../docs/img/models/flat2_bezel_multicolor.webp)

For printers that change the filament by themselves. `bezel` and `bezel_inlay` are parts of the object `shell`, so each can have its own colour, and the
gluing in step 16 of the assembly guide falls away.

- The bezel fills its recess completely (`part = "bezel_mc"`: 1.2 mm instead of 1.0 mm plus tape, no gap). The three bodies touch without overlapping
  and join to one; no layer has a spot below 0.42 mm.
- Colours change only in the first six layers (1.2 mm), the lettering in the first two (0.4 mm).
- The strip now stands on the bed: 1522 instead of 242 mm² of the shell, and no supports in the recess.
- The window has the same opening as with the separate bezel and runs into the display window without a step.
- Plastic over the touch keys: 1.8 mm solid (before: 0.6 mm, tape, 1.0 mm bezel). Try both keys on the bench before closing the scale.
- The bezel cannot be exchanged later. If you want to change its colour some day, print it separately.

## TPU parts

![TPU parts](img/flat2_tpu.png)

Print `print/flat2_tpu_set.3mf` (TPU, 100 % infill, 3 mm brim, no supports): three sizes of each part, no marks; the size is in the
object name. On the plate from left to right: stopper plug 2.4 / 2.5 / 2.6 mm (right = tightest), slider hole 1.7 / 1.8 / 1.9 mm (left = tightest). Take the size that holds and still goes on easily. Checks: `check_tpu.md`.

- **USB-C stopper:** needed as splash protection. It is the one of [`../port_cover`](../port_cover/README.md) without the dots, **turned by
  half a turn**.
- **Switch slider** (`switch_slider.scad`), optional: a 0.8 mm plate with a tight hole, pushed over the lever up to the wall. It moves
  with the lever and covers the slot in both positions, as a second barrier outside; the PLA shutter does the same inside.
  It stands 0.9 mm out of the wall (the cap of `../port_cover` 3.6 mm); the lever stays free.

## Protective sleeve

![Sleeve](img/flat2_sleeve.png)
![Sleeve sections](img/flat2_sleeve_sections.png)

`sleeve_flat2.scad`, one part, 108.7 x 128.2 x 23.8 mm. Checks: `check_sleeve_flat2.md`.

- Slide the scale in **rear end first, display up**. Four rails carry it; the ten feet hang free (0.7 mm).
- Fins reach between body and weighing plate. Upside down the scale hangs on its body, the plate stays free (0.3 mm or more).
- Catch: a tongue in the floor with two bumps clicks up in front of the scale; the middle feet pass between the bumps. To take the
  scale out, hold it at both side cut-outs and pull. About 3.4 N to press the tongue down (estimate).
- USB-C stopper and switch slider can stay on; their lane is on the left. The mouth is open, the sleeve is not waterproof.
- Print: PETG, 4 walls, 5 mm outer brim, no supports, standing on the closed end as in the file.
- Too tight or too loose: `gap_side`. Catch too strong or too weak: `bump_h`, `tg_l`.

## Notes and limits

- **RF:** the antenna is now 2.9 mm from the display and 2.6 mm from key T (flat1: 5.0 and 4.3). Test the connection to the machine on the bench before you close the scale.
- The shutter and the plate joint stop splashes; they are not waterproof. The USB-C socket needs its TPU stopper.
- About 50 mm of the left plate edge (beside USB-C and the switch) have no screw; the plate rests on the ledge there.
- The parts zone on the back of the display (8-28 mm from the pin end, 1.2 high) is an assumption.
- Trim the leads on the back of the board to 1.0 mm (J1 legs 0.6 mm).
- The test pads on the back of the board (BOOT, EN, ...) face the roof and are not reachable once it is mounted.
- `../flat1/sleeve` belongs to the first design; flat2 has its own sleeve.
- **Wiring of the keys:** crossed on purpose, key T to J7 (pad PWR), key P to J6 (pad TARE): short wires, away from the antenna. Needs the firmware with
  `GZ_KEYS_SWAPPED` 1 (default since 2026-12-23, *Touch keys: Standard* in the web flasher); both keys confirmed on a board C. `SWAP` in `tools/make_guide_flat2.py` has to match.
- Wire lengths and wire routes in the assembly guide are assumptions.

## Checks

    sh tools/run_checks.sh <dir>                  # export + all checks, writes check_flat2.md
    python tools/make_print_flat2.py <dir>        # writes print/
    python tools/check_print.py                   # checks the finished 3MF files
    python tools/check_tpu.py <dir>               # stopper and old switch cap of ../port_cover on flat2
    python tools/make_tpu_flat2.py <dir>          # checks the switch slider, writes the TPU set
    python tools/check_sleeve_flat2.py <dir>      # checks the sleeve, writes its print files
    python tools/images_flat2.py <dir>            # writes img/
    python tools/make_guide_flat2.py <dir>        # writes ASSEMBLY_GUIDE.pdf and img/guide/ (run it after the checks)
