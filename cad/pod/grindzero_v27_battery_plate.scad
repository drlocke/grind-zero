// GRIND ZERO v27 – print option B: cell under the weighing plate (803450, 50 x 34 x 8, ~1500 mAh), plug-in
// connector in the pocket: open the bottom cover to change the cell, the pod stays closed.
// Base: slicer supports off; built-in supports (sup_pla, sup_petg) in the foot recesses, the load-cell head recess, the
// cover recess and the pocket.
// Cover PLA, gasket cut from 1 mm EPDM sponge (template: bp_gasket_2d as SVG), 7 x M2 x 5 ISO 7380 (heads stand proud).
// Geometry and all parts: grindzero_v27.scad.
include <grindzero_v27.scad>

/* [Output] */
part = "assembly"; // [assembly, base, base_pla, base_petg, sup_pla, sup_petg, base_sign, lid, inlays, led_pipe, touch_frame, oled_clamp, usb_cover, switch_cap, seal_lip, gate_grommet, bp_cover, bp_gasket_2d, exploded]
bp_cell = [50.0, 34.0, 8.0];   // cell body incl. PCM; wires leave at the right 34 mm end
batt_opt = "plate";
