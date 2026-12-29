// =====================================================================
//  GRIND ZERO – PoC "front panel": board C and battery under the weighing plate, display and touch key in a front
//  panel in front of the plate. Feasibility study only – not a print release. The originals (cad/pod/grindzero_v27*.scad)
//  are untouched; this file only reads cad/tools/board_c_parts.stl.
//
//  Idea: the pod beside the plate goes away. Everything wet-sensitive sits in ONE sealed bay inside the base:
//  under the plate (board front right, battery back right, joined by a channel right of the load-cell clamp) and in
//  the front strip (display, touch key, the board's antenna). The bay is open only to the BOTTOM and closed by one
//  flat cover with a printed TPU gasket (no foam; as the v26/v27 option-B battery cover): no seam on the top or the sides; the gasket
//  on the underside is the only seal (see README for water creeping in from below). The base prints bottom-down; the
//  bay ceiling needs supports (from the bed; designed-in supports are a next step).
//
//  Board assembly (slide-in): J1 and the switch lever reach into the right wall, so the board cannot go straight up.
//  It is screwed at H1 and H3 onto a flat PETG sled first (M2 x 3 from the top). Board + sled go up into the bay
//  slide = 6.1 left and 1.5 forward of their place, then 1.5 back (the rear tongue over the gasket ledge in front of the
//  clamp block), then 6.1 right (J1 into its hole, the lever through its slot), all 0.2 lower than their place. An
//  M2 x 5 from below through H2 into the ceiling post pulls them up into place; two ribs on the cover back up the sled.
//
//  Variants (variant = ...):
//    angled – 45° front panel (display + key face up and forward; the 45° face needs no support, only the 6.7 mm
//             top skin behind it bridges)
//    flat   – horizontal front strip flush with the plate (display + key face up; the 16.9 mm top skin bridges)
//  A vertical front face does not fit (see README.md: 12 mm display board + 1.4 mm skins + bottom seal > 14.05 mm).
//
//  Fixed by board C (ordered): USB-C J1 and slide switch SW1 sit on the board's right edge, the WROOM-02 PCB antenna
//  overhangs its front edge by 6.1 mm. So the board sits at the right wall (J1 1.0 mm behind the outer face) with its
//  antenna in the front strip – not under the alu plate, which would shield and detune it. Its rear tongue must stay
//  in front of the PETG clamp block of the load cell (v27 position), which sets how deep the strip has to be.
//
//  Coordinates as v27: x = 0 plate centre (plate left, right side), y = 0 plate front edge, z = 0 underside.
// =====================================================================

/* [Output] */
variant = "angled";    // [angled, flat]
include <../grindzero_pixels.scad>

part = "assembly";     // [assembly, interior, section, exploded, insert, slid, open, shell, cover, sled, seal, seal_pressed, bay, d_board, d_batt, d_oled, d_touch, d_cell, d_block, d_hill, plate, d_feet, d_antenna]

sec_x = -20;           // part = section: y-z cut at this x (0.6 thick slab)

/* [Plate and load cell (as v27, world positions incl. the seat offset)] */
P = 100.25;  PR = 4.0;  PT = 1.7;
ZT = 14.05;  z_pu = ZT - PT;                    // plate top = panel top 14.05, plate underside 12.35
cell_x = [-23.78, 23.22];  cell_y = [44.41, 54.41];  cell_z = [4.8, 10.8];
hill_x = [-29.88, -9.88];  hill_y = [34.16, 64.66];  hill_z = [10.8, z_pu];
blk_x = [14.22, 24.77];  blk_y = [41.9, 56.9];  blk_z = [1.4, 4.8];   // v27 PETG clamp block (flanges incl.)
pock_x = [-31.5, 25.6];  pock_y = [43.6, 55.2];  pock_z = 3.2;       // open load-cell trough (wet zone), seat at the fixed end
// v27 seat frame (cad/pod/grindzero_v27.scad): the clamped end is shifted, turned and tilted (plate measured 0.6 higher on the
// left: the seat is tilted to compensate, so the real plate sits level). Seat, head recess and PETG block are drawn in it.
c_off = 1.2;  hole_dx = 3.5;  hole_dy = 3.0;  seat_dx = -1.48;  seat_dy = -0.72;  seat_rot = -0.14;  tilt_dz = 0.6;
cap_ceil = 3.4;  base_t = 4.8;    // head recess ceiling, seat face (seat frame): clamp layer 1.4 of PETG
cy27 = P/2;  cx0_27 = c_off - 47.0/2;  cx1_27 = c_off + 47.0/2;  hole_x27 = cx1_27 - hole_dx;  fix_x0 = cx1_27 - 7.0;
tilt = -asin(tilt_dz/P);
module seat() { translate([P/2, 0, ZT - PT]) rotate([0, tilt, 0]) translate([-P/2, 0, -(ZT - PT)])
    translate([seat_dx, seat_dy, 0]) translate([hole_x27, cy27, 0]) rotate(seat_rot) translate([-hole_x27, -cy27, 0]) children(); }
cell_hx = cell_x[1] - 3.5;  cell_cy = (cell_y[0] + cell_y[1])/2;   // M3 holes at the fixed end (v27: hole_dx 3.5, hole_dy 3.0)

/* [Body] */
xo = P/2 + 0.3;          // body half width 50.425 (v27 left edge)
yb1 = P;                 // back face flush with the plate
r_body = 4.5;
w = 1.6;                 // panel walls (normal to the face)
w_side = 2.0;            // side and back walls
gap_f = 1.2;             // plate front edge -> panel (as v27 plate -> pod)
z_deck = 4.6;  z_rim = 10.35;  rim_w = 3.0;    // tray outside the bay (as v27: rim 2.0 under the plate)
z_ceil = 9.8;  z_hump = 11.2;  z_hill_clr = 10.3;   // bay ceiling under the plate, 1.4 skin; 0.5 under the plate hill
cov_t = 1.4;  z_land = cov_t;    // cover flush with the underside
fl = 1.5;                        // recess outline: 1.5 beyond the bay where the deck is behind it
z_g = 3.4;  z_ledge = z_g;       // TPU lip groove round the cover edge up to here (the old gasket ledge zone), 45° roof above
// cover seal: a printed TPU frame glued on the cover edge (super glue; it butts against a 0.45 ridge on the cover); its lip
// presses sideways against the recess wall (0.4 interference), so the edge needs no clamping force
seal_b = [1.0, 0.6];             // frame base width x height (on the cover top)
lip_t = 0.5;  lip_top = 3.3;  lip_int = 0.4;  lip_lean = 0.8;   // lip thickness, top, interference, height of its outward lean
// cover holders. Front: tabs (8 wide) in slots of the front wall (the cover pivots in). Screws: countersunk M2
// (DIN 965, head d 3.8, 0.2 inside the underside: nothing stands proud but the feet), no washers. All M2 x 6
// (length incl. head: tip at z 6.2), pilots to z 6.7.
//   ears: into blind bosses beside the bay (towers on the deck), recess outline bulges round them (r 3.5);
//   inner: into bosses on the panel back wall inside the strip; sled: into a tall boss on the PETG sled in the bay
//   corner behind the H2 screw, beside the board tongue (holding only: the lip needs no force). Under the board no
//   screw fits: the shortest one at hand (M2 x 4) would reach z 4.2, the board underside is at 3.7
cs_ear = [[0, 10], [0, 24], [0, 37], [-9.8, 62], [-9.8, 85], [5, 91.65], [25, 91.65], [40.95, 85], [40.95, 62]];   // bosses >= 0.45 from the battery
cs_inner = [[-44.6, -5.0], [-30, -5.0], [-21, -5.0], [-3, -5.0]];   // x -21: clear of the display clamp screw at x -14.2   // left one 0.45 clear of the TPU frame base
cs_sled = [[44.6, 37.6]];  sboss_r = 2.2;  sboss_top = 7.0;   // 0.3 from the board tongue, 0.45 from the TPU frame
ear_r = 3.5;  boss_r = 2.2;  pilot_top = 6.7;  tower_top = 7.6;
tab_w = 8.0;  slot_d = 0.95;   // tab width, slot depth
// front recess face behind the front face (1.4 skin in front of the slots). Angled: 1.6 further back, so that the 45°
// face wall keeps 1.4 behind the bezel recess above the TPU lip's groove (its roof runs parallel to the face)
rec_f = variant == "angled" ? 3.95 : 2.35;
// tab and slot profile (y relative to the recess face, z): the tab reaches 0.8 beyond the recess face, its underside
// rises at 45° (prints without support on the flat cover); the slot floor runs parallel 0.08 below it
tab_yz = [[-0.8, 0.8], [-0.8, cov_t], [0.35, cov_t], [0.35, 0], [0, 0]];
slot_yz = [[-slot_d, 0.83], [-slot_d, cov_t + 0.1], [0.01, cov_t + 0.1], [0.01, -0.13]];

/* [Board C (KiCad export frame -> PoC)] */
b_dx = -46.9;  b_dy = -16.3;  b_dz = 1.0;        // J1 mouth (frame x 96.33) 1.0 behind the right face; tongue 0.3 in front of
                                                 // the bay wall 1.4 in front of the PETG block; board underside z 3.7 in place
slide_dz = 0.2;                                  // board + sled slide 0.2 lower than their place (underside 3.5: tongue 0.1 over
                                                 // the gasket ledge, board top 0.2 under the H2 post); the H2 screw pulls them up
b_outline = [[89.0, 51.0], [95.0, 51.0], [95.0, 9.0], [56.1, 9.0], [56.1, 21.0], [59.25, 21.0], [59.25, 28.0],
             [56.1, 28.0], [56.1, 46.5], [59.5, 46.5], [59.5, 56.5], [89.0, 56.5]];
b_holes = [[58.3, 31.0], [91.5, 48.5], [58.6, 16.0]];
ant = [[66.0, 2.9], [84.0, 9.55]];  ant_z = [3.69, 4.49];   // WROOM-02 antenna part (frame)
b_z0 = 2.7 + b_dz;  b_t = 1.0;
j1 = [96.33 + b_dx, 19.5 + b_dy, b_z0 + b_t + 0.15 + 3.16/2];   // J1 mouth x, centre y, centre z
sw_y = 30.0 + b_dy;  sw_z = [4.4 - 0.1 + b_dz, 7.7 - 0.1 + b_dz];   // SW1 lever slot (v27: z 4.4-7.7 with the board at 2.8)

slide = [6.1, 1.5];               // insertion offset of board + sled: 6.1 left (lever tip x 53.1 -> 0.3 inside the gasket
                                  // ledge along the right wall, x 47.33, while it goes up), 1.5 forward
                                  // (tongue 40.2 over the ledge in front of the clamp block at 39.0, +0.3)
sled_z0 = cov_t + 0.1;  sled_t = b_z0 - sled_z0;   // PETG sled under the board: z 1.5-3.7 (2.2), 0.1 above the cover
// cover ribs left of the sled: [x0, y0, y1]. Backstops only: the H2 screw holds the board, and turning about H2 is
// stopped by the tongue at the rear bay wall (0.3; ~0.54°, up to ~0.67° with the H2 hole play). Worst case, all at once:
// cover in its recess 0.15, board turn (0.135 at the rear rib's end, 0.30 at the front rib), sled turned on the board
// by the H1/H3 hole play (~0.75°) -> up to ~0.56 at the rear rib. Gaps: rear 0.8 beside the straight edge, front 0.9
// from the H3 boss (r 2.25), so the ribs never land on the sled; the 0.5 lead-in is extra
sled_ribs = [[56.1 + b_dx + 0.5 - 0.8 - 2.0, 18.0, 30.0], [58.6 + b_dx - 2.25 - 0.9 - 2.0, -6.3, 3.7]];   // x 6.9 / 6.55
// no sled under the THT pads of board C (grindzero_c.kicad_pcb, world, pad + 0.8 for leads and solder): J4, SW1 and
// the four J1 shell legs + two pegs (the J1 model in board_c_parts.stl has no legs); H2 corner: screw head room.
// Bottom-side test pads left open for probing with the cover off: TP7 BOOT, TP2 VSYS, TP5 GND, TP6 EN, TP1 VBUS
// (TP3 BAT and TP4 3V3 stay covered: a window each would leave 1.1 webs)
sled_cut = [[[12.8, 33.05], [21.4, 40.0]],      // J4 pads (14.7, 35.5 / 37.5)
            [[43.1, 7.65], [50.0, 19.75]],      // SW1 pads 1-3 x 45.9, y 11.7-15.7; tabs 4/5 long in x: x 44.8-47.0,
                                                // y 8.95-10.15 / 17.25-18.45
            [[40.7, -7.5], [50.0, 9.4]],        // J1 legs (42.63 / 46.84, -1.12 / 7.52), pegs (43.16, 0.31 / 6.09), TP6
            [[40.7, 9.0], [43.2, 11.6]],        // TP1 (42.0, 10.3)
            [[29.05, 23.25], [31.55, 29.35]],   // TP7 (30.3, 24.5), TP2 (30.3, 28.1)
            [[39.8, 26.8], [50.0, 41.0]]];      // H2: M2 head (d 3.5) under the board, >= 3.0 head room (widened for TP5 (41.1, 28.1))

/* [Battery under the plate, back right] */
batt = [40.0, 30.0, 8.0];         // LiPo 803040 lying, wires at the right 30 mm end
batt_c = [-6.85, 58.7];           // corner: y 1.5 gasket land behind the PETG block (y 56.9) + 0.3 fit; x: hump 0.2 right
                                  // of the plate hill (x <= -9.38 incl. 0.5), slot end 38.0 keeps the back-right foot free
batt_slot = 4.85;                 // wire + JST-PH slot at the right end (as v27 option B)

/* [Front panel] */
oled_pcb = [38.0, 12.0, 1.0];  oled_glass = [30.0, 11.5, 1.4];  oled_np = 0;
oled_win = [25.0, 9.1];  oled_lip = 0.8;   // window and frame lip in front of the glass (v27: 25 x 9.1, centred on the 27 mm
                                         // picture; 3 mm unlit glass at the flush end)
touch = [15.0, 11.0, 2.6];
key_skin = 0.6;                   // shell skin in front of the keys, behind the bezel (0.6 = 1.5 lines; on the 45° face 0.85 per layer)
// bezel (user, 2026-12-20): a flat 1.0 plate in another colour, glued with thin double-sided tape into a 1.1 recess
// inside a 1.6 rim that frames it (alignment, no loose joint); the face wall behind the recess stays 1.6, so the
// shell is closed and sealed without the bezel and the keys can be fitted before or after it
bz = 1.0;  bz_tape = 0.1;  rd = bz + bz_tape;  rim_b = 1.6;  bz_rc = 4.0;  bz_fit = 0.1;
wf = w + rd;                      // face wall: outer (rim) face -> inner face
// layout D (user, 2026-12-20): T centred in the space left of the display, display picture centred at x 0, lettering
// over the antenna, the bean as key P at the right. Display turned 180° (pins left, picture flipped in firmware), so
// that its board ends 2.6 left of the antenna
oled_flip = true;
oled_x0 = -21.5;                  // display board left (pin) end; picture x -13.5..13.5 (old layout: -46.3, pins right)
glass_x0 = oled_flip ? oled_x0 + oled_pcb[0] - oled_glass[0] - oled_np : oled_x0 + oled_np;   // glass flush at the pin-less end
pic_x0 = oled_flip ? glass_x0 : glass_x0 + 3.0;   // 27 mm picture, 3 mm unlit glass at the flush end
// touch keys (TTP223 15 x 11, board C pads J6 "TOUCH T" = GPIO3 and J7 "TOUCH P" = GPIO4). Flat: both turned 90°
// (11 wide, 15 along the face = the full inner face length 15.19). Angled: both lying (15 wide, 11 along the face);
// P lies over the antenna's right end, so the angled front moves ang_fwd forward (user: 8 mm is fine)
two_keys = true;
key_wd = variant == "flat" ? [touch[1], touch[0]] : [touch[0], touch[1]];   // key size on the face (x, s)
keys_x0 = variant == "flat" ? [-31.0 - 5.5, 35.7] : [-31.0 - 7.5, 31.5];   // T centre -31; P: flat x 35.7..46.7, angled 31.5..46.5
                                  // (P pocket keeps 1.4 to the rounded front-right body corner)
ang_fwd = 8.0;
tch_x0 = keys_x0[0];
face_opt = "text";                // [text, big_text, none] lettering on the panel face right of the keys
ant_clr = 0.5;                    // antenna part -> panel inside
z_v = 3.0;                        // angled: vertical front face up to here, then 45° (low enough that the display board clears
                                  // the gasket ledge along the front wall)

// display clamps (angled only): two PLA pads on the free zones of the display board back (doc 04: 3.4-8.0 and
// 28.0-37.8 mm from the pin end), each with a horizontal flange screwed from below (M2 x 4 DIN 912, as v27) into a
// boss hanging from the panel top inside; the flange stops 0.3 under the boss, so tightening presses the pad on the board
cl_x = oled_flip ? [[oled_x0 + 3.6, oled_x0 + 7.9, oled_x0 + 5.75], [oled_x0 + 28.2, oled_x0 + 37.6, oled_x0 + 32.9]]
                 : [[-46.0, -36.6, -40.0], [-16.0, -11.9, -14.2]];   // pad x from, to, screw x (free zones from the pin end)
// display clamp (flat): shelf on the front wall (x, z, back edge y), bar (x, y, underside z), left post end y, screws
sh_x = [-12.0, 2.5];  sh_z = [4.8, 7.4];  sh_y1 = -9.9;
cb_x = [oled_x0 + 3.6, oled_x0 + 32.5];  cb_y = [-15.2, -9.2];  cb_z = 1.8;  cb_y2 = -7.5;  cb_sx = [-8.5, -1.0];  cb_sy = -12.2;
cl_t = 1.6;  cl_br = 2.3;  cl_pilot = 13.2;   // cl_y, cl_fl, cl_bb: derived below from the display board's upper back corner
// load-cell cable: 4 wires, they leave the cell at its front long side (towards the board) close to the clamped
// right end, under a glue bead; the glue over the gauges and the wires stands up to about 2 mm off that side (user,
// 2026-12-20). So a channel 2.5 in front of the cell runs along the whole front side up to past the right end
// (open to the trough and to the top), and the wires go through one hole (x 23, z 7) in the 1.4 bay wall into the
// board bay, sealed with hot glue from the trough side.
// Floor z 4.9 (>= 1.4 above the cover groove roof under it, y <= 42); over the PETG block (x >= 14.22, top z 4.8)
// the block top is the floor (no PLA sliver over the PETG)
cw_x = 23.0;  cw_z = 7.0;  cw_d = 3.4;   // x 21.3-24.7: behind the board the parts there stay below z 4.8 (J4 at x 13-21 is 9.5 tall)
ch_y0 = blk_y[0];  ch_x1 = cell_x[1] + 1.8;  ch_z0 = 4.9;   // channel front face = block front (bay end + 1.4 wall), right end, floor

/* [Feet] */
foot_d = 8.4;  foot_rec = 1.2;  foot_h = 3.0;   // domed rubber feet d 8 x 3: 1.8 proud (v27: same feet in 0.6 recesses, 2.4 proud)
foot_wall = 1.4;
foot_pos = [[-44.0, 6.0], [-44.0, 50.0], [-44.0, 94.0], [44.8, 94.65], [44.8, 0], [44.8, 47.0], [-44.0, 28.0]];
                                  // [5], [6]: mid right (first place behind the board) and mid left, so the scale still stands
                                  // when the two front feet are off a small tray. Front right: y set below. Front left: flat -> front corner as well; angled -> stays at y 6,
                                  // because the display board and the key reach down to z 2.9-3.2 there (no room for a foot island)

$fn = 40;  eps = 0.01;

// ---------------------------------------------------------------------
// derived
function bx(p) = [p[0] + b_dx, p[1] + b_dy];
ant_y0 = ant[0][1] + b_dy;  ant_y1 = ant[1][1] + b_dy;  ant_ztop = ant_z[1] + b_dz;
ant_xs = [ant[0][0] + b_dx, ant[1][0] + b_dx];
s45 = sqrt(2);
// angled: the inner face (w normal behind the 45° face) must clear the antenna by ant_clr at its front end (also during the slide)
y_front_ang = (ant_y0 - slide[1] - 0.3) - (ant_ztop + ant_clr - z_v + w*s45) - ang_fwd;   // old: inner face w behind just clear of
                                  // the antenna (1.5 further forward while sliding); now ang_fwd further forward, inner face wf behind
// flat: the display board (12 deep) between the front wall and the panel back wall (y -2.8), 0.3 each side
y_front_flat = -gap_f - w - oled_pcb[1] - 0.6 - w;
// slide-in: the front-right foot island must clear the board front edge (y -7.3) while it goes
// up 1.5 forward of its place (0.3 play)
// (nearest board point while it goes up: its front-right corner, x 48.1 - 6.1 = 42.0, y -7.3 - 1.5 = -8.8)
y_front_isl = (9.0 + b_dy) - slide[1]
              - sqrt(pow(foot_d/2 + foot_wall + 0.3, 2) - pow(foot_pos[4][0] - (95.0 + b_dx - slide[0]), 2))
              - foot_d/2 - foot_wall;
y_front = min(variant == "angled" ? y_front_ang : y_front_flat, ant_y0 - slide[1] - 0.3 - w, y_front_isl);
y_fi = y_front + w;               // front wall inside
y_top = y_front + (ZT - z_v);     // angled: top edge of the 45° face
y_pb = -gap_f - w;                // panel back wall inside (-2.8)
z_ti = variant == "flat" ? ZT - wf : ZT - w;   // panel inside under its top skin (flat: the face, 11.35; angled: 12.45)
fr_foot = [44.8, y_front + (variant == "angled" ? 13.0 : foot_d/2 + foot_wall)];   // angled: behind the low back edge of key P
feet = [for (i = [0:len(foot_pos) - 1]) i == 4 ? fr_foot : (i == 0 && variant == "flat") ? [-fr_foot[0], fr_foot[1]] : foot_pos[i]];
tabs_x = variant == "angled" ? [-41.5, -28, -14.5, -1, 12.5, 26, 34.5] : [-34.5, -20.7, -6.9, 6.9, 20.7, 34.5];   // on the straight front face, clear of the foot islands

echo(str("PoC ", variant, ": front face y ", y_front, " | footprint ", 2*xo, " x ", yb1 - y_front, " = ", round(2*xo*(yb1 - y_front)),
         " mm² (v27: 147.75 x 100.95 = 14915) | height with feet ", ZT + foot_h - foot_rec));

// ---------------------------------------------------------------------
// even wall top (user 2026-12-20): all walls end at z_rim (2.0 under the plate). Within 1.0 of the plate outline the
// hump over the bay stays at z_rim too (2.0 air under the plate edge, as v27) and rises 45° inside it to z_hump; the bay
// ceiling stays 1.4 normal under it: z_rim - 1.4 outside 1.58 of the plate outline (at the right wall and at the plate's
// front edge, board parts there <= 8.0), rising 45° to z_ceil. Both follow the plate's rounded corners.
pl_e = 1.0;  pl_c = pl_e + 1.4*(sqrt(2) - 1);   // 1.58: 1.4 normal between the two 45° slopes
module frustum(z0, o0, z1) { hull() { translate([0, 0, -1]) linear_extrude(z0 + 1) offset(-o0) plate2d();
    translate([0, 0, z1 - 0.01]) linear_extrude(0.01) offset(-(o0 + z1 - z0)) plate2d(); } }
module bay_ch() { union() { translate([-200, -200, -10]) cube([400, 400, 10 + z_rim - 1.4]); frustum(z_rim - 1.4, pl_c, z_ceil + 0.5); } }
module hump_env() { union() { translate([-200, -200, -10]) cube([400, 400, 10 + z_rim]); frustum(z_rim, pl_e, z_hump + 0.5); } }
module rrect(a0, b0, a1, b1, r) { translate([a0 + r, b0 + r]) offset(r) square([a1 - a0 - 2*r, b1 - b0 - 2*r]); }
module body2d(o = 0) { offset(o) rrect(-xo, y_front, xo, yb1, r_body); }
module under2d() { intersection() { body2d(); translate([-100, -gap_f - 0.5]) square([200, 200]); } }   // 0.5 into the panel (no coincident faces)
module plate2d() { rrect(-P/2, 0, P/2, P, PR); }
module board2d() { translate([b_dx, b_dy]) polygon(b_outline); }
module batt2d(o = 0) { translate(batt_c - [o, o]) square([batt[0] + batt_slot + 2*o, batt[1] + 2*o]); }
// sealed bay footprint under the plate: board zone front right, channel right of the clamp, battery back right
y_tongue = blk_y[0] - 1.4;      // bay end 40.5: 1.4 wall in front of the PETG block flange, board tongue (40.2) 0.3 in front of it
bay_x0 = 56.1 + b_dx - slide[0] - 0.6;   // 2.5: board left edge (9.2) while it goes up 6.1 left of its place, 0.6 play
module bay_under2d() { union() {
    translate([bay_x0, y_pb - 0.5]) square([xo - w_side - bay_x0, y_tongue - y_pb + 0.5]);   // 0.5 into the panel inside (no coincident faces)
    translate([27.7, 40.0]) square([batt_c[0] + batt[0] + batt_slot + 0.3 - 27.7, batt_c[1] - 40.0 + 1]);
    translate(batt_c - [0.3, 0.3]) square([batt[0] + batt_slot + 0.6, batt[1] + 0.6]);
} }
module strip_in2d() { translate([-xo + w_side, y_fi]) square([2*(xo - w_side), y_pb - y_fi]); }
module inner2d() { union() { bay_under2d(); strip_in2d(); } }
module foot_islands2d(o = 0) { for (f = feet) translate(f) circle(d = foot_d + 2*foot_wall + 2*o); }
module ledge_in2d() { intersection() { offset(-fl) Rc2d(); inner2d(); } }   // old ledge opening: kept as the sled's envelope
// cover recess outline: bay + 1.5 where the deck is behind it, the side walls' inner faces (2.0), 2.35 behind the front
// face (slots for the tabs), bulges round the ear screws; not round the foot islands and 1.4 in front of / beside the
// PETG clamp block. Rounded (r 1 / 0.8), so the TPU lip follows a smooth line
module R0() { difference() {
    union() { intersection() { offset(fl) inner2d(); body2d(-w_side); translate([-100, y_front + rec_f]) square([200, 200]); }
              for (c = cs_ear) translate(c) circle(r = ear_r); }
    foot_islands2d();
    translate([blk_x[0] - 1.4, blk_y[0] - 1.4]) square([blk_x[1] - blk_x[0] + 2.8, blk_y[1] - blk_y[0] + 1.4]);
} }
module Rc2d() { offset(r = -0.8) offset(delta = 0.8) offset(r = 1.0) offset(delta = -1.0) R0(); }
module bosses2d() { for (c = concat(cs_ear, cs_inner)) translate(c) circle(r = boss_r); }

// panel profile in (y, z), extruded along x
module panel_outer_yz() {
    if (variant == "angled") polygon([[y_front, 0], [y_front, z_v], [y_top, ZT], [-gap_f, ZT], [-gap_f, 0]]);
    else polygon([[y_front, 0], [y_front, ZT], [-gap_f, ZT], [-gap_f, 0]]);
}
module panel_inner_yz() {
    if (variant == "angled") {
        zi0 = z_v - wf*s45 + w;         // inner 45° line (wf behind the face) at the front wall inside
        polygon([[y_fi, -1], [y_fi, zi0], [y_fi + (z_ti - zi0), z_ti], [y_pb, z_ti], [y_pb, -1]]);
    } else polygon([[y_fi, -1], [y_fi, z_ti], [y_pb, z_ti], [y_pb, -1]]);
}
module along_x(x0, x1) { translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children(); }

// position on the panel face: s along the face from its lower edge, t normal (inwards positive), x as is;
// local z points outwards, so children are built inwards with in_cube()
module in_cube(v) { translate([0, 0, -v[2]]) cube(v); }
module on_face(s, t) {
    if (variant == "angled") translate([0, y_front + s/s45 + t/s45, z_v + s/s45 - t/s45]) rotate([45, 0, 0]) children();
    else translate([0, y_fi + s, ZT - t]) children();   // flat: s along y from the front wall inside, t from the top face
}
face_len = variant == "angled" ? (ZT - z_v)*s45 : y_pb - y_fi;
// display: glass against the inner face, its upper edge at the inner corner (angled) / centred (flat)
s_in1 = variant == "angled" ? (z_ti - z_v)*s45 + wf : face_len;   // upper end of the inner face (at depth wf)
// bezel recess on the face (s): angled from the lower to the upper bend, flat from the front edge to the back edge, rim_b each
s_r0 = variant == "angled" ? rim_b : rim_b - w;
s_r1 = variant == "angled" ? face_len - rim_b : face_len + w - rim_b;
// window 0.5 under the recess top (angled; keeps the display board as high as possible) / centred (flat)
oled_gs = variant == "angled" ? s_r1 - 0.5 - oled_win[1] - (oled_glass[1] - oled_win[1])/2
                                : (face_len - oled_glass[1])/2;   // glass lower edge (s)
glass_fit = 0.15;                 // glass pocket behind the lip = glass + 0.15 all round
win_x0 = pic_x0 + (27.0 - oled_win[0])/2;
win_s0 = oled_gs + (oled_glass[1] - oled_win[1])/2;   // window lower edge on the face (s)
tch_s = variant == "angled" ? s_in1 - 0.3 - key_wd[1] : (face_len - key_wd[1])/2;
key_fs = variant == "flat" ? (face_len - key_wd[1])/2 + 0.02 : 0.2;   // pocket fit along s (flat, turned: the pocket spans the whole inner face)

// ---------------------------------------------------------------------
// ---------------------------------------------------------------------
// rounded outer edges (user 2026-12-20): r_e on every outside edge of the front panel and on the top edges of the side
// and back walls, a 45° chamfer c_bot round the underside (prints without overhang, no elephant foot). The bezel recess
// keeps sharp edges; at the 90° edges beside it 0.6 of the 1.6 rim stays flat, at the 45° bends 1.2
r_e = 1.0;  c_bot = 0.5;
module round_top(h, r) { hull() { translate([0, 0, -1]) linear_extrude(1) body2d();
    for (a = [0:15:90]) translate([0, 0, h - r + r*sin(a) - 0.01]) linear_extrude(0.01) body2d(-r + r*cos(a)); } }
module outer_env() { intersection() {
    hull() { translate([0, 0, -1]) linear_extrude(1 + eps) body2d(-c_bot); translate([0, 0, c_bot]) linear_extrude(40) body2d(); }   // bottom chamfer
    union() {
        minkowski() {   // front panel: both pieces convex, so this is a cheap hull
            intersection() { along_x(-xo, xo) offset(-r_e) union() { translate([0, -5]) panel_outer_yz(); panel_outer_yz(); }
                             translate([0, 0, -10]) linear_extrude(40) body2d(-r_e); }
            sphere(r = r_e, $fn = 24);
        }
        round_top(z_rim, r_e);                                                                   // side and back walls
        intersection() { round_top(z_hump, r_e); linear_extrude(40) intersection() { offset(w_side + 1.5) bay_under2d(); body2d(-1.3); } }   // hump (set back from the wall)
        linear_extrude(40) intersection() { body2d(-1.6); translate([-100, -gap_f + 0.5]) square([200, 200]); }   // interior: untouched
    }
} }
module shell() { intersection() { shell_raw(); outer_env(); } }
module shell_raw() { union() {
    difference() {
        union() {
            linear_extrude(z_deck) under2d();                                                       // tray deck
            linear_extrude(z_rim) difference() { under2d(); offset(-rim_w) under2d(); }              // rim (2.0 under the plate)
            difference() {                                                                          // hump over the bay: 1.4 skin
                intersection() { linear_extrude(z_hump) intersection() { offset(w_side + 1) bay_under2d(); under2d(); }
                                 hump_env(); }                                                      // 45° down to the even wall top
                translate([0, 0, z_hill_clr]) linear_extrude(10) translate([hill_x[0] - 0.5, hill_y[0] - 0.5]) square([hill_x[1] - hill_x[0] + 1, hill_y[1] - hill_y[0] + 1]);
            }
            intersection() { along_x(-xo, xo) panel_outer_yz(); linear_extrude(ZT) body2d(); }      // front panel
            seat() translate([fix_x0 - 4.5, cy27 - 8.5, 1.0]) cube([cx1_27 + 3.0 - fix_x0 + 4.5, 17.0, base_t - 1.0]);   // seat (v27 frame): 3.0 PLA in front of the flange ends
            for (c = cs_ear) translate(c) cylinder(r = boss_r + 0.2, h = tower_top);                // towers for the ear screws
        }
        // sealed bay, open to the bottom only
        translate([0, 0, -1]) linear_extrude(1 + z_land) Rc2d();
        // lip groove round the cover edge (the bosses stay), 45° roof above it
        translate([0, 0, z_land - eps]) linear_extrude(z_g - z_land + 2*eps) difference() { Rc2d(); bosses2d(); }
        for (k = [1:8]) translate([0, 0, z_g + (k - 1)*0.2 - eps]) linear_extrude(0.2 + 2*eps) difference() { offset(delta = -0.2*k) Rc2d(); bosses2d(); }
        // front tab slots (0.55 shell under each, 1.4 skin in front)
        for (x = tabs_x) translate([x - tab_w/2 - 0.15, y_front + rec_f, 0]) rotate([90, 0, 90]) linear_extrude(tab_w + 0.3) polygon(slot_yz);
        // cover screw pilots (blind)
        for (c = concat(cs_ear, cs_inner)) translate([c[0], c[1], z_land - eps]) cylinder(d = 1.6, h = pilot_top - z_land);
        intersection() { translate([0, 0, z_ledge]) linear_extrude(z_ceil - z_ledge) bay_under2d(); bay_ch(); }   // ceiling falls 45° to z_rim - 1.4 at the right wall
        intersection() { along_x(-xo + w_side, xo - w_side) panel_inner_yz(); translate([0, 0, z_ledge]) linear_extrude(30) body2d(-w); }   // inner corners follow the outer radius (corner wall 1.6)
        // load-cell trough (wet zone, open to the top) and seat
        difference() {
            translate([pock_x[0], pock_y[0], pock_z]) cube([pock_x[1] - pock_x[0], pock_y[1] - pock_y[0], 30]);
            seat() translate([fix_x0 - 2.0, cy27 - 9, 0]) cube([cx1_27 + 3.0 - fix_x0 + 2.0, 18, base_t]);
        }
        seat() translate([fix_x0 - 2.0 - eps, cy27 - 5.0 - 0.8, base_t - 0.4]) cube([2.0 + 2*eps, 10.0 + 1.6, 30]);   // 0.4 step at the clamp edge (v27)
        // load-cell screws as v27: 2 x M3 x 6 DIN 912 from below, heads in a recess (ceiling 3.4 in the seat frame, 1.4 PETG
        // clamp layer under the cell); outside the cover, reachable without opening the bay. Holes end in the wet trough
        cell_screw_holes();
        translate([pock_x[0] + 4, (pock_y[0] + pock_y[1])/2, -1]) cylinder(d = 3.0, h = 10);        // trough drain
        for (p = [[-30, 20], [-15, 20], [-30, 75], [-15, 75], [-5.5, 20]]) translate([p[0], p[1], -1]) cylinder(d = 3.0, h = 10);   // tray drains
        // USB-C: 13 x 6.9 plug pocket only in the outer 0.6 mm (keeps 1.4 to the bay; J1 mouth 0.4 behind the pocket floor,
        // assumed fine for common plugs – check with the cables), the J1 shell hole through the wall (keeps the gasket ledge whole)
        translate([xo - 0.6, j1[1] - 6.5, j1[2] - 3.4]) cube([5, 13, 6.9]);   // 13 x 6.9; bottom edge 1.4 from the cover recess corner
        translate([j1[0] - 3, j1[1] - 9.0/2 - 0.3, j1[2] - 3.16/2 - 0.3 - slide_dz]) cube([6, 9.0 + 0.6, 3.16 + 0.6 + slide_dz]);   // +0.2 below for the slide
        translate([xo - w_side - 1, sw_y - 2.3, sw_z[0]]) cube([w_side + 2, 4.6, sw_z[1] - sw_z[0]]);   // SW1 lever slot
        // display window and touch-key pocket in the panel
        // display: window through the 0.8 lip, glass pocket behind it (glass front bears on the lip, sealed there with a
        // printed TPU frame or a hot-glue / super-glue bead – assumption). The lip runs all round, so the seal ring
        // is closed; below the window it leaves a 0.8 step where a little water can stand (README)
        on_face(win_s0 - 0.3, -1) translate([win_x0 - 0.3, 0, 0]) in_cube([oled_win[0] + 0.6, oled_win[1] + 0.6, rd + oled_lip + 1.01]);   // 0.3 wider than the bezel window
        on_face(oled_gs - glass_fit, rd + oled_lip) translate([glass_x0 - glass_fit, 0, 0]) in_cube([oled_glass[0] + 2*glass_fit, oled_glass[1] + 2*glass_fit, w - oled_lip + 0.2]);
        for (kx = keys_x0) on_face(tch_s - key_fs, rd + key_skin) translate([kx - 0.2, 0, 0]) in_cube([key_wd[0] + 0.4, key_wd[1] + 2*key_fs, touch[2] + 0.4]);   // key pocket, 0.6 skin behind the bezel
        // feet recesses
        for (f = feet) translate([f[0], f[1], -1]) cylinder(d = foot_d, h = 1 + foot_rec);
        // load-cell wire grommet: trough -> channel (TPU grommet as v27)
        translate([pock_x[0], ch_y0, ch_z0]) cube([ch_x1 - pock_x[0], pock_y[0] - ch_y0 + 1, 30]);                         // load-cell cable channel
        seat() translate([blk_x[0] - seat_dx, ch_y0 - seat_dy, base_t]) cube([ch_x1 - blk_x[0], pock_y[0] - ch_y0 + 1, 30]);   // over the block: floor = block top (seat face)
        translate([cw_x, y_tongue - 1, cw_z]) rotate([-90, 0, 0]) cylinder(d = cw_d, h = ch_y0 - y_tongue + 1 + eps);      // load-cell cable: channel -> bay
        if (variant == "angled") for (c = cl_x) translate([c[2], cl_y, cl_bb - eps]) cylinder(d = 1.6, h = cl_pilot - cl_bb);  // display clamp pilots
        bz_recess();
        pwr_engrave();
    }
    // display clamp bosses hanging from the panel top inside, joined to the panel back wall (printed on supports)
    if (variant == "angled") for (c = cl_x) difference() {
        union() { translate([c[2], cl_y, cl_bb]) cylinder(r = cl_br, h = z_ti - cl_bb + eps);
                  translate([c[2] - cl_br, cl_y, cl_bb]) cube([2*cl_br, y_pb - cl_y + 0.5, z_ti - cl_bb + eps]); }
        translate([c[2], cl_y, cl_bb - eps]) cylinder(d = 1.6, h = cl_pilot - cl_bb); }
    // flat: shelf for the display clamp on the front wall (printed on supports from the bed), M2 pilots right through
    if (variant == "flat") difference() {
        translate([sh_x[0], y_fi - 0.5, sh_z[0]]) cube([sh_x[1] - sh_x[0], sh_y1 - y_fi + 0.5, sh_z[1] - sh_z[0]]);
        for (x = cb_sx) translate([x, cb_sy, 0]) cylinder(d = 1.6, h = 10); }
    // cover screw bosses inside the strip, on the panel back wall (printed on supports from the bed)
    for (c = cs_inner) difference() {
        union() { translate([c[0], c[1], z_land + 0.5]) cylinder(r = boss_r, h = tower_top - z_land - 0.5);   // below z 1.9: left standing by the groove cut
                  translate([c[0] - boss_r, c[1], z_land + 0.8]) cube([2*boss_r, y_pb - c[1] + 0.5, tower_top - z_land - 0.8]); }   // web above the TPU frame base
        translate([c[0], c[1], z_land - eps]) cylinder(d = 1.6, h = pilot_top - z_land); }
    // one board post from the bay ceiling at H2 (the only hole whose path is free while the board slides right; H1 and
    // H3 are screwed to the sled): M2 x 5 ISO 7380 from below through the board (head under the board, 1.0 above the
    // cover; the sled is cut away there), 4.0 into the post; joined to the right wall by a 2.0 web. Battery-wire guide omitted
    let(h = bx(b_holes[1]), xw = xo - w_side + 0.5) translate([0, 0, b_z0 + b_t]) difference() {
        union() { translate([h[0], h[1], 0]) cylinder(d1 = 4.4, d2 = 5.0, h = 0.6);   // lead-in 0.3 in x 0.6 high for the board edge
                  translate([h[0], h[1], 0.6]) cylinder(d = 5.0, h = z_ceil - b_z0 - b_t + 0.1 - 0.6);
                  translate([h[0] + 1.5, h[1] - 1.0, 0]) cube([xw - h[0] - 1.5, 2.0, z_ceil - b_z0 - b_t + 0.1]); }   // web from inside the post
        translate([h[0], h[1], -eps]) cylinder(d = 1.6, h = 4.8); }   // M2 pilot 1.6: 1.4 wall also at the lead-in
} }

// cover: flush plate in its recess, front tabs, countersunk holes, a 0.45 ridge to align the TPU frame, and two stop
// ribs: a backstop for the sled if a USB-C plug ever pushes the board past the clamp of the H2 screw (-x); 0.5 x 45°
// lead-in on their upper edge towards the sled.
module cover2d() { offset(-0.15) Rc2d(); }
module cover() { difference() {
    union() {
        linear_extrude(cov_t) cover2d();
        for (x = tabs_x) translate([x - tab_w/2, y_front + rec_f, 0]) rotate([90, 0, 90]) linear_extrude(tab_w) polygon(tab_yz);
        translate([0, 0, cov_t - eps]) linear_extrude(0.4 + eps) difference() {   // ridge just inside the TPU frame: it butts against it
            offset(-seal_b[0] - 0.05) cover2d(); offset(-seal_b[0] - 0.5) cover2d(); for (c = concat(cs_ear, cs_inner)) translate(c) circle(r = boss_r + 0.3); offset(0.4) sled2d(); for (c = cs_sled) translate(c) circle(r = sboss_r + 0.4); }
        rh = b_z0 - 0.3 - cov_t;
        for (rb = sled_ribs) translate([rb[0], rb[2], cov_t - eps]) rotate([90, 0, 0]) linear_extrude(rb[2] - rb[1])
            polygon([[0, 0], [2.0, 0], [2.0, rh + eps - 0.5], [1.5, rh + eps], [0, rh + eps]]);
    }
    for (c = concat(cs_ear, cs_inner, cs_sled)) translate([c[0], c[1], 0]) {
        translate([0, 0, -eps]) cylinder(d = 2.2, h = cov_t + 1); translate([0, 0, -eps]) cylinder(d1 = 4.2, d2 = 2.2, h = 1.0); }
} }

// TPU frame (prints flat, base down): base on the cover edge with a slot over the ridge, lip at the outer edge leaning
// out to lip_int beyond the recess wall (free); pressed = in place (lip against the wall), for the checks
module seal(pressed = false) { translate([0, 0, cov_t]) {
    linear_extrude(seal_b[1]) difference() { cover2d(); offset(-seal_b[0]) cover2d(); }
    o_max = pressed ? 0.15 : 0.15 + lip_int;  n = 8;
    for (i = [0:n - 1]) translate([0, 0, seal_b[1] + i*lip_lean/n - eps]) linear_extrude(lip_lean/n + 2*eps)
        let(o = o_max*(i + 1)/n) difference() { offset(o) cover2d(); offset(o - lip_t) cover2d(); }
    translate([0, 0, seal_b[1] + lip_lean]) linear_extrude(lip_top - cov_t - seal_b[1] - lip_lean)
        difference() { offset(o_max) cover2d(); offset(o_max - lip_t) cover2d(); }
} }
module seal_print() { translate([0, 0, -cov_t]) seal(); }

// PETG sled under the board (prints flat). Its outline stays inside the ledge opening along the whole slide path
// (0.3 play) and 0.5 inside the board outline, plus round bosses r 2.25 at H1/H3 (1.4 round the holes).
// H1, H3: 1.7 pilot holes for M2 x 3 from the top (board 1.0 + 2.0 into the 2.2 sled). No sled under the THT pads
// and round the H2 screw head.
module sled2d() { union() { difference() {
    intersection() {
        union() { offset(-0.5) board2d(); for (i = [0, 2]) translate(bx(b_holes[i])) circle(r = 2.25); }
        offset(-0.3) ledge_in2d();
        translate([slide[0], 0]) offset(-0.3) ledge_in2d();
        translate(slide) offset(-0.3) ledge_in2d();
    }
    for (c = sled_cut) translate(c[0]) square(c[1] - c[0]);
    }
    for (c = cs_sled) translate([39.3, c[1] - 1.0]) square([c[0] - 39.3, 2.0]);   // web from the tongue to the boss
} }
module sled() { translate([0, 0, sled_z0]) difference() {
    union() { linear_extrude(sled_t) sled2d();
              for (c = cs_sled) translate([c[0], c[1], 0]) cylinder(r = sboss_r, h = sboss_top - sled_z0); }
    for (i = [0, 2]) let(h = bx(b_holes[i])) translate([h[0], h[1], -1]) cylinder(d = 1.7, h = sled_t + 2);
    for (c = cs_sled) translate([c[0], c[1], -1]) cylinder(d = 1.6, h = 1 + pilot_top - sled_z0);   // cover screw M2 x 6, tip z 6.2
} }


// display clamp (angled): pad on the board back (t 3.2 .. 4.8) joined by a hull to the flange
pcb_s = [oled_gs - (oled_pcb[1] - oled_glass[1])/2, oled_gs - (oled_pcb[1] - oled_glass[1])/2 + oled_pcb[1]];   // board on the face (s)
pcb_tb = rd + oled_lip + oled_glass[2] + oled_pcb[2];                                                        // board back (t)
// clamp boss 2.6 behind the board's upper back corner, flange and boss bottom as validated (old corner y -7.50, z 11.42)
pcb_c = [y_front + (pcb_s[1] + pcb_tb)/s45, z_v + (pcb_s[1] - pcb_tb)/s45];
cl_y = pcb_c[0] + 2.6;  cl_dz = pcb_c[1] - 11.42;  cl_fl = [8.6 + cl_dz, 10.6 + cl_dz];  cl_bb = 10.9 + cl_dz;
module oled_clamp(i) { c = cl_x[i];  fx0 = max(c[0], c[2] - 2.8);  fx1 = min(c[1], c[2] + 2.8);
    yb = cl_y - cl_br - 0.6;   // the joint stays in front of the boss
    difference() {
        union() {
            // pad 0.02 off the board (nominal contact), ends 0.8 below the board's upper edge (clear of the boss)
            on_face(pcb_s[0] + 2.0, pcb_tb + 0.02) translate([c[0], 0, 0]) in_cube([c[1] - c[0], pcb_s[1] - pcb_s[0] - 2.8, cl_t]);   // starts 2.0 up: clear of the cover
            hull() {
                on_face(pcb_s[1] - 2.8, pcb_tb + 0.03) translate([fx0, 0, 0]) in_cube([fx1 - fx0, 1.99, cl_t - 0.02]);
                translate([fx0, yb - 0.3, cl_fl[0]]) cube([fx1 - fx0, 0.3, cl_fl[1] - cl_fl[0]]);   // t >= 3.3: behind the board back
            }
            translate([fx0, yb - 0.1, cl_fl[0]]) cube([fx1 - fx0, y_pb - 0.25 - yb + 0.1, cl_fl[1] - cl_fl[0]]);   // flange, 0.25 to the back wall
        }
        translate([c[2], cl_y, 0]) cylinder(d = 2.4, h = 20);
    } }
// display clamp (flat): one bar under the display board with a post at each free zone of its back, 2 x M2 x 6 countersunk
// (the cover screws) from below into a shelf on the front wall. Beside the board there are only 1.6 mm, so the shelf sits
// under it, 0.3 under the way the display board slides in. The bar stops 0.3 under the shelf, so tightening presses the
// posts on the board. Prints as it stands, without supports
module oled_bar() difference() {
    z1 = ZT - pcb_tb - 0.02;                                                                                     // posts 0.02 off the board
    union() { translate([cb_x[0], cb_y[0], cb_z]) cube([cb_x[1] - cb_x[0], cb_y[1] - cb_y[0], sh_z[0] - 0.3 - cb_z]);
              translate([cb_x[0], cb_y[0], cb_z]) cube([4.3, cb_y2 - cb_y[0], z1 - cb_z]);                        // left post: free zone 3.6-7.9
              translate([cb_x[1] - 4.3, cb_y[0], cb_z]) cube([4.3, cb_y[1] - cb_y[0], z1 - cb_z]); }              // right post: from 28.2; ends in front of the board's way
    for (x = cb_sx) translate([x, cb_sy, cb_z - eps]) { cylinder(d = 2.4, h = 20); cylinder(d1 = 4.0, d2 = 2.4, h = 0.8); }
}
module oled_clamps() { if (variant == "angled") for (i = [0, 1]) oled_clamp(i); else oled_bar(); }
module oled_clamp_print(i) { rotate([180, 0, 0]) rotate([-45, 0, 0]) translate([0, -y_front, -z_v]) oled_clamp(i); }

// bezel inlays (second colour, 0.4 deep): ring + T over key T, the bean over key P, GRIND / ZERO over the antenna.
// Pixel art from cad/grindzero_pixels.scad (v27): lettering 60 % = 0.6 mm pixels, bean 55 % = 0.66 mm pixels. The
// bezel prints face down, so the inlays are its first two layers (0.4 nozzle: lines >= 0.42). Power icon beside the
// switch lever: engraved 0.4 into the shell (no second colour on the shell)
inl_d = 0.4;
s_lab = (s_r0 + s_r1)/2;
key_c = [keys_x0[0] + key_wd[0]/2, s_lab];   // label centres on the face (x, s)
pwr_c = [keys_x0[1] + key_wd[0]/2, s_lab];
ring_r = [5.5, 4.6];
bean_s = 0.55;  lab_s = face_opt == "big_text" ? 0.75 : 0.6;
txt_x = (win_x0 + oled_win[0] + pwr_c[0] - bean_s*px_bean_size()[0]/2)/2;   // centred between window and bean
module at2(c, sz) { translate([c[0] - sz[0]/2, c[1] - sz[1]/2]) children(); }
module face2d() {
    translate(key_c) { difference() { circle(ring_r[0], $fn = 96); circle(ring_r[1], $fn = 96); }
                       scale(0.75) { translate([-3.4, 1.9]) square([6.8, 1.3]); translate([-0.65, -3.8]) square([1.3, 5.7]); } }
    translate(pwr_c) scale(bean_s) at2([0, 0], px_bean_size()) px_bean();   // P: the bean is the power key
    if (face_opt != "none") {
        dl = (px_grind_size()[1]*lab_s + 0.8)/2;   // two lines, 0.8 apart
        translate([txt_x, s_lab + dl]) scale(lab_s) at2([0, 0], px_grind_size()) px_grind();
        translate([txt_x, s_lab - dl]) scale(lab_s) at2([0, 0], px_zero_size()) px_zero(); }
}
module pwr2d0() { difference() { circle(3.9, $fn = 96); circle(2.6, $fn = 96); polygon([[0, 0], [-4.5*tan(42), 4.5], [4.5*tan(42), 4.5]]); }
                  translate([-0.65, -0.2]) square([1.3, 4.4]); }
module pwr2d() { scale(0.65) pwr2d0(); }
module bz2d(o = 0) { translate([-(xo - rim_b) + o, s_r0 + o]) offset(bz_rc - o) offset(-(bz_rc - o))
                         square([2*(xo - rim_b - o), s_r1 - s_r0 - 2*o]); }   // recess / bezel outline on the face (x, s)
module inlay(o = 0) { on_face(0, 0) translate([0, 0, -inl_d]) linear_extrude(inl_d + o) face2d(); }   // o: beyond the face
module bz_recess() { on_face(0, -1) translate([0, 0, -(rd + 1)]) linear_extrude(rd + 1) bz2d(0); }
module pwr_engrave() { translate([xo, sw_y + 6.5, (sw_z[0] + sw_z[1])/2]) rotate([90, 0, 90]) translate([0, 0, -inl_d]) linear_extrude(inl_d + 0.5) pwr2d(); }
module bezel() { difference() {
    on_face(0, 0) translate([0, 0, -bz]) linear_extrude(bz) difference() { bz2d(bz_fit); translate([win_x0, win_s0]) square(oled_win); }
    inlay(0.5);
} }
module face_down() {   // print orientation of bezel and inlay: outer face on the bed
    if (variant == "angled") rotate([180, 0, 0]) rotate([-45, 0, 0]) translate([0, -y_front, -z_v]) children();
    else rotate([180, 0, 0]) translate([0, 0, -ZT]) children(); }


// ---------------------------------------------------------------------
// dummies
module d_board() {   // THT leads trimmed to 1.0 under the board (as v27)
    intersection() { translate([b_dx, b_dy, b_dz]) import("../tools/board_c_parts.stl"); translate([-100, -100, b_z0 - 1.0]) cube([200, 200, 30]); }
    translate([0, 0, b_z0]) linear_extrude(b_t) board2d(); }
module d_antenna() { translate([ant_xs[0], ant_y0, ant_z[0] + b_dz]) cube([ant_xs[1] - ant_xs[0], ant_y1 - ant_y0, ant_z[1] - ant_z[0]]); }
module d_batt() { translate([batt_c[0], batt_c[1], cov_t]) cube(batt); }
module d_oled() {
    on_face(oled_gs, rd + oled_lip) translate([glass_x0, 0, 0]) in_cube(oled_glass);                          // glass against the lip
    on_face(oled_gs - (oled_pcb[1] - oled_glass[1])/2, rd + oled_lip + oled_glass[2]) translate([oled_x0, 0, 0]) in_cube(oled_pcb);   // board
    on_face(oled_gs + 1.0, rd + oled_lip + oled_glass[2] + oled_pcb[2]) translate([oled_flip ? oled_x0 + 8.0 : oled_x0 + oled_pcb[0] - 28.0, 0, 0]) in_cube([20.0, oled_pcb[1] - 2.0, 1.2]);   // parts zone on the back
}
module d_touch() { for (kx = keys_x0) on_face(tch_s, rd + key_skin) translate([kx, 0, 0]) in_cube([key_wd[0], key_wd[1], touch[2]]); }
module d_cell() { translate([cell_x[0], cell_y[0], cell_z[0]]) cube([cell_x[1] - cell_x[0], cell_y[1] - cell_y[0], cell_z[1] - cell_z[0]]); }
module cell_screw_holes() { seat() { hull() for (s = [-1, 1]) translate([hole_x27, cy27 + s*hole_dy, -1]) cylinder(d = 5.9, h = 1 + cap_ceil);
    for (s = [-1, 1]) translate([hole_x27, cy27 + s*hole_dy, -1]) cylinder(d = 3.3, h = 30); } }
// PETG block (v27, batt_opt "pod", ported unchanged in the seat frame): carries the whole screw preload (head recess
// ceiling + 1.4 clamp layer); stands on the 1.4 PLA floor; its side flanges end at z 3.0 beside the step under the PLA seat
// and lock it in z and x; beside the clamped part it reaches the seat face. Prints with the PLA shell in one job (second
// nozzle; PLA and PETG do not bond, the shape holds it)
lcb_x = [fix_x0 - 2.0, cx1_27 + 0.3];  lcb_hw = hole_dy + 3.3/2 + 1.4;  lcb_fl = 1.45;  lcb_ft = 3.0;  lcb_z0 = 1.4;
lcb_fx1 = lcb_x[1] + 1.25;
module lc_block_vol() { intersection() {
    seat() {
        translate([lcb_x[0], cy27 - lcb_hw, -5]) cube([fix_x0 - lcb_x[0], 2*lcb_hw, lcb_ft + 5]);
        hull() {
            translate([lcb_x[0] - 0.5, cy27 - 5.0 - 0.6, base_t - 1.8 - 0.1]) cube([fix_x0 - lcb_x[0] + 0.5 + eps, 10.0 + 1.2, 0.1 + 1.4]);
            translate([lcb_x[0] - 0.5, cy27 - 5.0 - 0.3, base_t - 1.8 - 0.1]) cube([fix_x0 - lcb_x[0], 10.0 + 0.6, 0.1 + 1.9]);
        }
        translate([fix_x0, cy27 - lcb_hw, -5]) cube([lcb_x[1] - fix_x0, 2*lcb_hw, base_t + 5]);
        for (sy = [-1, 1]) translate([fix_x0 - 1.5, sy > 0 ? cy27 + lcb_hw : cy27 - lcb_hw - lcb_fl, -5]) cube([lcb_fx1 - fix_x0 + 1.5, lcb_fl, lcb_ft + 5]);
        translate([fix_x0, cy27 - lcb_hw - lcb_fl, -5]) cube([lcb_fx1 - fix_x0, 2*(lcb_hw + lcb_fl), base_t + 5]);
    }
    translate([-100, -100, lcb_z0]) cube([300, 300, 50]);
} }
module d_block() { intersection() { shell(); lc_block_vol(); } }   // = part "block"
module d_hill() { translate([hill_x[0], hill_y[0], hill_z[0]]) cube([hill_x[1] - hill_x[0], hill_y[1] - hill_y[0], hill_z[1] - hill_z[0]]); }
module d_plate() { translate([0, 0, z_pu]) linear_extrude(PT) plate2d(); }
// spherical cap d 8 x 3 (sphere radius 4.17), flat face in the recess bottom
module d_feet() { rs = (16 + 9)/6;  for (f = feet) translate([f[0], f[1], foot_rec]) intersection() {
    translate([0, 0, -foot_h + rs]) sphere(r = rs, $fn = 48); translate([-5, -5, -foot_h]) cube([10, 10, foot_h]); } }
module bay() { intersection() { translate([0, 0, z_ledge]) linear_extrude(z_ceil - z_ledge) bay_under2d(); bay_ch(); } intersection() { along_x(-xo + w_side, xo - w_side) panel_inner_yz(); translate([-100, -100, z_ledge]) cube([200, 200, 30]); } }

// lip-seal test piece: front-left corner (front tabs at x -41.5 / -28, inner bosses at x -44.6 / -30, lip along the
// front and the left wall), cut at z 7.0 (above the screw pilots) and 2.0 behind the bosses (angled)
module test_box() { translate([-xo - 1, y_front - 1, -1]) cube([xo - 22 + 1, y_pb + 2.0 - y_front + 1, 8.0]); }
module K(c, cut, a = 1) { color(c, a) if (cut == "sec") intersection() { children(); translate([sec_x - 0.3, -100, -10]) cube([0.6, 300, 40]); } else children(); }
module assembly(cut = "none", dz = 0, ins = [0, 0, 0], cov = true) {
    K("#3a3e44", cut) translate([0, 0, dz]) difference() { shell(); if (cut == "top") translate([-100, -100, z_ceil - 0.5]) cube([200, 200, 30]); }
    if (cov) K("#9aa3ad", cut) translate([0, 0, -dz]) cover();
    if (cov) K("#e07b39", cut) translate([0, 0, -dz*0.85]) seal(pressed = true);
    translate(ins) {
        K("#1f6f3a", cut) translate([0, 0, -dz*0.3]) d_board();     // exploded: board and sled between shell and cover
        K("#e04040", cut) translate([0, 0, -dz*0.3]) d_antenna();
        K("#c8742a", cut) translate([0, 0, -dz*0.65]) sled();
    }
    K("#d0b040", cut) d_batt();
    K("#202020", cut) translate([0, 0, dz]) d_oled();
    K("#7a5cc4", cut) translate([0, 0, dz*0.5]) oled_clamps();
    K("#2e5a7a", cut) translate([0, 0, dz]) bezel();
    K("#f0f0f0", cut) translate([0, 0, dz]) inlay();
    K("#2f7fd0", cut) translate([0, 0, dz]) d_touch();
    K("#b8bcc2", cut) translate([0, 0, dz*1.5]) d_cell();
    K("#e08a2c", cut) translate([0, 0, dz]) d_block();
    K("#8a8f96", cut) translate([0, 0, dz]) d_feet();
    if (cut != "top") K("#c8ccd2", cut, cut == "sec" ? 1 : 0.55) translate([0, 0, dz*2]) { d_plate(); d_hill(); }
}

if (part == "assembly") assembly();
else if (part == "interior") assembly(cut = "top");
else if (part == "section") assembly(cut = "sec");
else if (part == "exploded") assembly(dz = 14);
else if (part == "insert") assembly(ins = [-slide[0], -slide[1], -4.0], cov = false);   // board + sled on their way up
else if (part == "slid") assembly(ins = [-slide[0], 0, -slide_dz], cov = false);        // up and back, before sliding right
else if (part == "open") assembly(cov = false);                                          // in place, cover off
else if (part == "sled") sled();
else if (part == "shell") shell();
else if (part == "shell_pla") difference() { shell(); lc_block_vol(); }
else if (part == "block") intersection() { shell(); lc_block_vol(); }
else if (part == "cover") cover();
else if (part == "bay") bay();
else if (part == "d_board") d_board();
else if (part == "d_batt") d_batt();
else if (part == "d_oled") d_oled();
else if (part == "d_touch") d_touch();
else if (part == "d_cell") d_cell();
else if (part == "d_block") d_block();
else if (part == "d_hill") d_hill();
else if (part == "plate") d_plate();
else if (part == "d_feet") d_feet();
else if (part == "d_antenna") d_antenna();
else if (part == "test_shell") intersection() { shell(); test_box(); }       // lip-seal test piece: front-left corner
else if (part == "test_cover") intersection() { cover(); test_box(); }
else if (part == "test_seal") intersection() { seal_print(); translate([0, 0, -cov_t]) test_box(); }
else if (part == "seal") seal_print();
else if (part == "clamps") oled_clamps();
else if (part == "clamp_print" && variant == "flat") translate([0, 0, -cb_z]) oled_bar();
else if (part == "clamp_print") { oled_clamp_print(0); translate([0, 20, 0]) oled_clamp_print(1); }
else if (part == "inlay") inlay();
else if (part == "bezel") bezel();
else if (part == "bezel_off") { color("#3a3e44") shell(); n = variant == "angled" ? [0, -1, 1]/s45 : [0, 0, 1];
    translate(9*n) { color("#2e5a7a") bezel(); color("#f0f0f0") inlay(); } }   // bezel lifted off its recess
else if (part == "recess") intersection() { bz_recess(); linear_extrude(ZT) body2d(); }   // for the checks
else if (part == "bezel_print") face_down() bezel();
else if (part == "inlay_print") face_down() inlay();
else if (part == "seal_pressed") seal(pressed = true);
