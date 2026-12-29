// GRIND ZERO v25 – print option A: cell in the pod behind board C (803040 / 903040 / vape pouch on its tray).
// Simple print: no supports. Geometry and all parts: grindzero_v25.scad.
include <grindzero_v25.scad>

/* [Output] */
part = "assembly"; // [assembly, base, base_sign, lid, inlays, led_pipe, touch_frame, oled_clamp, usb_cover, plate_skirt, gate_grommet, pouch_tray, exploded]
cell_type = "803040";  // [803040, 903040, pouch]   903040: lid ribs 1 mm higher (export the lid with this setting)
batt_opt = "pod";
