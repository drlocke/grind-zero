# TPU covers for USB-C and slide switch (flat variant)

![Port covers](port_cover.png)

Two separate parts, 0.21 g and 0.06 g, no glue. First design; flat2 uses the stopper without the dots and its own switch slider.

- **USB-C stopper:** sits in the plug pocket, 1 mm proud of the wall, held by a hollow plug in the socket (3 mm deep,
  slot for the centre tongue). Pull it off at the lip. It is a loose part.
- **Switch cap:** pushed onto the lever and stays there. The switch is used through it; the flange slides along the wall
  and covers the slot in both positions.
  - In the front position it ends right beside a 12 mm wide USB plug; a wider one pushes the soft flange aside.
  - In the rear position the flange covers 0.5 mm of the power icon.
- Splash protection, **not waterproof**.

## Print and fit

`print/port_cover_set.3mf`: three of each, marked with dots. TPU, 0.4 nozzle, 0.2 layers, 100 % infill, 3 mm brim, no
supports, already in position.

| Dots | USB plug height (socket 2.56) | Switch pocket (lever 2.0) |
|---|---|---|
| 1 | 2.4 | 1.8 (tightest) |
| 2 | 2.5 | 1.9 |
| 3 | 2.6 (tightest) | 2.0 |

Take the ones that hold but still go on easily. Do not force the switch cap: the lever is small.

## Check

    python cad/port_cover/check_port_cover.py <dir>      # export dir as for the sleeve; report: check_port_cover.md
