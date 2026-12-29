// GRIND ZERO v25 – print option B: cell under the weighing plate (803450, 50 x 34 x 8, ~1500 mAh), plug-in
// connector in the pocket: open the bottom cover to change the cell, the pod stays closed.
// Base: supports "on build plate only" for the pocket ceiling and the cover land (open underside).
// Cover PETG, gasket cut from 1 mm EPDM sponge (template: bp_gasket_2d as SVG), 8 x M2 x 4 ISO 7380.
// Geometry and all parts: grindzero_v25.scad.
include <grindzero_v25.scad>

/* [Output] */
part = "assembly"; // [assembly, base, base_sign, lid, inlays, led_pipe, touch_frame, oled_clamp, usb_cover, plate_skirt, gate_grommet, bp_cover, bp_gasket_2d, exploded]
bp_cell = [50.0, 34.0, 8.0];   // cell body incl. PCM; wires leave at the right 34 mm end
batt_opt = "plate";
