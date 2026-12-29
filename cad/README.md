# Enclosures

| Folder | What | Status |
|---|---|---|
| **[`flat2`](flat2/README.md)** | Current enclosure: everything under and in front of the plate, USB-C and switch on the left | **Built and tested. Print this one** |
| [`flat1`](flat1/README.md) | First flat design with TPU seal | Replaced by flat2 |
| [`pod`](pod/README.md) | v23 to v27: electronics in a housing at the right of the plate | Older line |
| [`port_cover`](port_cover/README.md) | TPU covers for USB-C and switch, first design | The stopper is used in the TPU set of flat2 |
| `tools` | Shared scripts: supports, 3MF export, line drawings, model of board C, renderer for pictures and film | |
| `grindzero_pixels.scad` | Pixel font and logo, used by all designs | |

Every model and variant with a picture: [docs/MODELS.md](../docs/MODELS.md). Numbers side by side: [docs/VERSIONS.md](../docs/VERSIONS.md). Sizes of the bought parts: [docs/PARTS.md](../docs/PARTS.md).

## Tools

- [OpenSCAD](https://openscad.org) 2021 or later; the scripts use the fast Manifold backend of the current development builds (tested: 2026.12.25).
- Python 3 with `numpy trimesh manifold3d shapely networkx matplotlib pillow` for checks, print files and pictures.
- A C++ compiler and `ffmpeg` only for `tools/render_models.py` and `tools/film.py` (pictures and film; the renderer is `tools/render.cpp`).
- KiCad only for `tools/dump_board_c.py` (reads the board file; run it with the Python of KiCad).

Export one part:

```
cd cad/flat2
openscad --backend manifold -o shell.stl -D 'part="shell"' flat2.scad
```

The models include `grindzero_pixels.scad` and import `tools/board_c_parts.stl`: keep the folder structure.

## Coordinates

x along the front edge, y from the front to the back, z up from the table side, in millimetres. In the flat designs x = 0 is the middle of the
weighing plate. `tools/board_c.json` and `tools/board_c_parts.stl` hold the board as exported from KiCad.
