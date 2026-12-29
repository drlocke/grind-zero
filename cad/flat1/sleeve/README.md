# Protective sleeve (flat variant)

![Overview](../img/sleeve_overview.png)
![Sections](../img/sleeve_sections.png)

One printed part, 109.6 x 128.2 x 23.4 mm, 95 cm³ (about 120 g PETG if solid). **Not printed yet.**

- **Slide in rear end first, display up.** Four rails carry the flat underside; the seven rubber feet hang free in the
  lanes beside them (0.7 mm to the floor), so they neither brake nor drop onto an edge.
- **Side fins** reach between base rim and weighing plate. Upside down the scale hangs on its base; the plate
  (500 g load cell, no overload stop) stays free by at least 0.3 mm.
- **Catch:** a tongue in the floor clicks up in front of the scale. To take the scale out, hold it at both side cut-outs
  and pull. Clearance: 0.4 mm per side, 0.6 mm lengthways.
- A lane in the right wall leaves room for the TPU [port covers](../../port_cover/README.md) (0.6 mm); it also fits without them.
- The mouth is open; the scale sits 5 mm inside it. The sleeve is not waterproof.

## Print

`print/sleeve_fit_test.3mf` first (mouth end only, 38.6 mm high: width, catch, port cover lane), then `print/sleeve.3mf`.
Both are already in print position (closed end down). PETG, 0.4 nozzle, 0.2 layers, 4 walls, 5 mm brim, no supports.

Too tight or too loose: `gap_side`. Catch too strong or too weak: `bump_h`, `tg_l` in `sleeve.scad`.

## Rebuild and check

    VARIANTS=flat sh tools/export.sh <dir>
    python sleeve/check_sleeve.py <dir>      # writes print/, report: check_sleeve.md

Estimated only, not simulated: about 3.5 N to press the tongue down (0.4 % strain across the layers); about 0.7 mm lid
deflection at 50 N in the middle (1.5 mm free above the plate).
