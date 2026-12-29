// GRIND ZERO v27 – print option A: cell in the pod behind board C (803040 / 903040 / vape pouch on its tray).
// Simple print: slicer supports off, the few supports (foot recesses, load-cell head recess) are parts of their own
// (sup_pla, sup_petg). Geometry and all parts: grindzero_v27.scad.
include <grindzero_v27.scad>

/* [Output] */
part = "assembly"; // [assembly, base, base_pla, base_petg, sup_pla, sup_petg, base_sign, lid, inlays, led_pipe, touch_frame, oled_clamp, usb_cover, switch_cap, seal_lip, gate_grommet, pouch_tray, exploded]
cell_type = "803040";  // [803040, 903040, pouch]   903040: lid ribs 1 mm higher (export the lid with this setting)
batt_opt = "pod";
