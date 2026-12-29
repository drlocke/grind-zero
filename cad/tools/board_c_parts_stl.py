"""Convert the KiCad 3D export of board C (all component models, no board body) into an STL in the enclosure frame.

Input:  pcb/design_c/route_work/board_parts.glb (written by pcb/design_c/check_heights.py)
Output: cad/tools/board_c_parts.stl  (x = KiCad x, y = 100 - KiCad y, z = 2.7 + height above the PCB underside)
Run with the project venv (trimesh).
"""
import os

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, "..", "..", "pcb", "design_c", "route_work", "board_parts.glb")
PCB_BOTTOM = 2.7

m = trimesh.load(GLB).to_geometry()
v = m.vertices * 1000.0
m.vertices = np.column_stack([v[:, 0], 100.0 - v[:, 2], PCB_BOTTOM + v[:, 1]])
m.export(os.path.join(HERE, "board_c_parts.stl"))
print(m.bounds, len(m.faces), m.is_watertight)
