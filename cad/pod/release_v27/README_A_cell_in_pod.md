# GRIND ZERO v27 · by DrLocke – print files, option A – cell in the pod

Flat espresso scale for the Rancilio Silvia V6 with GaggiMate, enclosure for board variant C
(ESP32-C3-WROOM-02, BQ24073, MAX17048, HX711). Status: files generated and checked in software
(see "Checks"), **not printed yet** – this is the test print.

Materials: base and lid PLA with a PETG block under the load-cell clamp (two-nozzle print), TPU 95A for the lip ring, grommet, switch cap and USB-C cover.

Option A keeps the cell in the pod behind the board: 803040 (8 mm, ~1000 mAh), 903040 (9 mm) or the vape
pouch on its tray. Simple print; the few supports are built into the base file. The cell is changed by opening the pod lid.

## What is new in v27 (compared with v26)
- **PLA instead of PETG** for base, lid and the rigid small parts (stiffer, harder surface). The one place where PLA
  creep would matter is now **PETG**: a block under the fixed end of the load cell, printed in the same job with the
  second nozzle. It carries the whole preload of the two M3 load-cell screws (the ceiling of the head recess and the
  1.4 mm clamp layer under the cell are PETG), so the clamp does not loosen as PLA creeps. PLA and PETG do not bond;
  the block is held by its shape ("Load-cell clamp").
- **TPU lip ring instead of the silicone O-ring cord.** It is printed flat (one height on the bed) and laid into the
  same 1.3 x 0.8 mm groove: a fin leaning 25° inwards that the lid presses down by 0.2 mm. The sill on the inside of
  the groove is 0.4 mm higher and the lid steps back over it, so the bent fin cannot get caught ("Pod seam gasket"). A
  TPU block on the ring fills the switch-lever opening below the lever (v26: a block on the base with the cord in a
  channel under it).
- **No drip skirt.** The plate edge stays 2.0 mm above the base rim along the front, back and left; the roll stops are
  visible now ("Plate edge").
- **Supports built in.** The faces over the bed that need support (foot recesses, the head recess of the load-cell
  screws) have their own support parts in the base file: a PLA body from the bed
  and, under PLA ceilings, 2 layers of PETG on top. Each part takes its own filament, so the slicer's support
  function (one interface filament per object) stays off ("Built-in supports").
- **Domed feet d 8 mm** (sold as 3 mm high, measured 2.5, about 2 when pressed) in 0.6 mm recesses: they stand
  1.9 mm proud (about 1.4 pressed; v26: 8 x 2 in 0.2, 1.8 proud), so the scale is about the same height as v26
  (15.95 mm with the feet); the floor above the recesses in the pod is 1.0 mm. Every screw head lies inside the underside.
- The raised seat under the load cell is 1.5 mm longer towards the free end (3 mm of PLA in front of the ends of the PETG block's side flanges, which lock the block lengthwise).

Carried over from v26 (compared with v25):
- Every wall that carries load or has to keep its shape is at least 1.4 mm thick (lid walls, bosses, ribs, sill,
  floor under the board pockets and the cell, touch frames, display clamp ears, pouch tray). Thinner features are
  only skins and lips that carry nothing (see "Checks").
- Junction plate area <-> pod: the sill under the plate-side lid wall rises to 4.6 mm (45° ramps at both ends), the
  base is now 4.6 mm thick across the junction (v25: 2.35). The two plate-side lid screws sit on raised pads.
- **Screw heads inside the underside again** (v26 and the first v27 had them 1.1–1.3 mm proud; they scratch the
  counter): pod screws 7 x M2 x 10 + 1 x M2 x 8 **countersunk** 90° (ISO 7046 / DIN 965, or ISO 14581 Torx; head
  d 3.8) in 90° countersinks d 4.0, heads about 0.1 mm inside the underside. The countersinks narrow at 45° towards the
  bed side up, so the screw holes need no supports. Countersunk lengths include the head: the tips end at z 10.1 / 8.1,
  the lid pilots at 11.0 / 8.4. The M2 x 8 goes into the front plate-side boss next to the T touch pad, where a deeper
  pilot would leave less than 1.4 mm under the touch pocket (do not force a longer screw there; an M2 x 6 would grip
  only 1.1 mm of the lid). The load-cell
  heads sit 0.2 mm inside (head recess 0.4 mm deeper, clamp layer 1.4 mm instead of 1.8).
- Two roll stops (M3 set screws) under the front and back edge of the plate, against tilting the plate when
  something heavy is put down off-centre.
- The lever opening in the right lid wall is open to the bottom (v25 had a closed slot: the wall under the lever
  made it impossible to put the lid on over the soldered switch). In v27 the TPU block of the lip ring fills it under
  the lever; a TPU cap on the lever covers the opening from outside in both positions.
- Base 4.8 mm thick (v25 4.45); bottom chamfer 0.6 mm; feet moved clear of the board pockets.

## Files
| File | Material / print | Note |
|---|---|---|
| `grindzero_v27_A_base.3mf` (object Base: Base_PLA + Load_cell_block_PETG + Signature; object Supports: Support_PLA + Support_interface_PETG) | PLA + PETG (two nozzles, see below), underside on the bed, **slicer supports off**: the supports are built into the file (Support_PLA + Support_interface_PETG, see below); signature = second PLA colour, first 2 layers | foot recesses 0.6 mm deep; take the supports out after printing |
| `grindzero_v27_A_lid_803040.3mf` (Lid + Logo_buttons + Light_pipe) | PLA, top on the bed (as exported), no supports; logo/buttons second PLA colour; light pipe translucent PLA | for 803040 and the vape pouch |
| `grindzero_v27_A_lid_903040.3mf` | as above | only for a 903040 cell (ribs 1 mm higher) |
| `grindzero_v27_A_gate_grommet_tpu.stl` | TPU 95A, flange down (as exported), 100 %, slow | 1 hole: load-cell cable |
| `grindzero_v27_switch_cap_tpu.stl` | TPU 95A, flange down (as exported), 100 %, slow | pushed onto the switch lever |
| `grindzero_v27_A_pouch_tray.stl` | PLA, flat, 100 % | only for the vape pouch |
| `grindzero_v27_seal_lip_tpu.stl` | TPU 95A, flat as exported (foot on the bed), 0.2 mm layers, 100 %, 15–25 mm/s, no brim | pod seam lip ring with the TPU block for the switch lever; the fin is 0.6 mm wide in each layer (one or two lines): check in the preview that it is closed all round |
| `grindzero_v27_display_clamp.stl` | PLA, flat, 100 % | |
| `grindzero_v27_touch_frame.stl` (2x) | PLA, 100 % | |
| `grindzero_v27_usb_cover_tpu_normal.stl` (+ `_tight`, `_loose`) | TPU 95A, outer face on the bed, 100 %, slow (20–30 mm/s) | press fit in the opening (0.1 mm on the sides and the top); stands on the floor under the USB-C opening and presses the lip fin there like the lid (the tight one also presses 0.05 mm into the floor beside the groove, where the TPU has to give – irrelevant for the seal); its inner pocket grips the USB-C socket shell (interference on the sides normal 0.10, tight 0.15, loose 0.05 mm, 0.05 less top and bottom); start with normal; 0.3 mm lead-in at the bottom inner edge; fitted after the lid |

Base and lid are 3MF files with objects made of parts; the parts keep their positions, give each part its
filament. The base file holds two objects, both standing on the bed: `Base` (parts `Base_PLA`, `Load_cell_block_PETG`,
`Signature`) and `Supports` (parts `Support_PLA`, `Support_interface_PETG`). Keep them two objects – do not merge
them – so the faces of the base above the supports slice as bottom faces (solid); move them only together (select
both), or the supports no longer sit in their recesses. Over the supports the slicer sees air, so it prints those faces
as bridges: switch **"Thick bridges" off** for the `Base` object (round 0.4 mm strands at 0.2 mm layers have no room on
the interface) and set **brim: none** for both objects (a brim around the support islands would land in the 0.3 mm gap
or weld them to the base). If the slicer asks on import whether to load the file as one object with several parts,
answer **No** (that would merge `Supports` into `Base`). The lid file holds one object `Lid` (parts `Lid`,
`Logo_buttons`, `Light_pipe`). If your slicer shows the parts without their names, they are in this order. They are 3MF and not STL on purpose: at the
corners where the plate side meets the pod, two solids touch along an edge, which an STL turns into
non-manifold edges (same as v23).

Print settings: 0.2 mm layers with a 0.2 mm first layer for base and lid (the seam heights and the bottom of the PETG block
lie on that layer grid; other layer heights move them off it), 0.4 mm nozzle. v23 printed well with base 2
walls, 4 top / 3 bottom layers, 8 % gyroid and lid 4 walls, 20 % gyroid; for v27 use at least 3 walls on the base, so
the 1.4 mm walls print solid (3 lines) instead of 2 lines plus gap fill.

**Base with the PETG block (Bambu Lab X2D, two nozzles; not printed yet):**
- Filaments: `Base_PLA` PLA, `Load_cell_block_PETG` PETG (the other nozzle), `Signature` PLA in a second colour (the
  same nozzle as the base, via the AMS) – or simply the base PLA. The signature, the logo/buttons and the light pipe
  must be PLA: they are held only by bonding to the PLA around them, and PETG does not bond to PLA.
- The block starts at z 1.4 on the PLA floor and ends at z 4.6 (about 16 layers); it never touches the bed, so bed
  and first layer are set for PLA (textured PEI, 55–60 °C). PETG at the temperature of its own profile.
- Set the `Load_cell_block_PETG` part to **100 % infill** (per-part setting, sparse infill density; the block is less than 0.4 cm³).
- Prime tower on (two nozzles). Slicer supports **off**, no "support interface" settings: the supports are parts of the file (below).
- **Built-in supports** (the `Supports` object starts on the bed; its first layer is PLA, like the base):
  - `Support_PLA` → the base PLA. Bodies from the bed up, 0.3 mm from the walls; the first layer 0.4 mm
    (squish and the wider first line must not close the gap) – nothing to fuse into the wall.
    Under the PETG ceiling of the screw-head recess it reaches the ceiling itself (PLA does not bond to PETG); its top
    0.4 mm there is 0.2 mm from the PETG walls.
    Settings: 2 walls, 15 % infill (any pattern), top/bottom layers as the profile.
  - `Support_interface_PETG` → PETG (the block's nozzle). 2 layers (0.4 mm) on the PLA bodies, right against
    the PLA ceilings (PETG does not bond to PLA), 0.2 mm from PLA walls. Leave it at the profile's settings (it is
    only 2 layers, so it prints solid).
  - Zones: the 14 foot recesses (0.6 deep: 1 layer PLA + 2 layers PETG), the head recess of the two
    load-cell screws (PLA only). The flat ceilings lie on the 0.2 mm layer grid (the head-recess ceiling is tilted,
    z 3.20–3.24, its support follows it), so every support top touches its ceiling; open are only the 0.2–0.3 mm
    edges along the walls.
  - The PETG interface layers of the foot supports add nozzle changes in layers 2–3 (z 0.2–0.6).
  - The `Supports` object: part Support_PLA → base PLA, 2 walls, 15 % infill; part Support_interface_PETG → PETG.
    In the preview check that the layers right above the supports print solid
    (foot-recess ceilings z 0.6, the head-recess ceiling); if you merged the supports into the base object, switch on "Interface shells".
    Brim: none; "Thick bridges" off for the `Base` object (see the top of this section). Keep the
    profile's elephant-foot compensation on (it widens the first-layer gap) and look at layer 1 in the preview.
  - After printing, pull every support out downwards (none is caught: each one's outline lies inside the opening
    below it); tweezers for the foot discs. Check that the foot recesses and the head recess are clean.
- PETG: about 0.35 cm³ (0.44 g) in the block and 0.31 cm³ (0.39 g) in the support interface, 0.8 g in all.
- After printing, check from below (through the head recess) and from above (seat face) that the block is there and
  sits tight – it cannot fall out once printed (PLA above its flanges), but a missing or loose block shows there.

PLA softens from about 55–60 °C, and the scale stands on the drip tray of the machine. Not verified: how warm the
drip tray and the air under the group head get in use – measure it (or watch the base for warping in the first weeks);
take the scale off the tray while steaming, flushing or descaling. If the PLA base warps, print the v27 base entirely
in PETG (give the Base_PLA part and the Signature PETG as well – a PLA signature would not bond to a PETG base; then
block and base are one material) – the v27 lid and the lip ring
stay as they are.

The lid is PLA too: PLA is more brittle than PETG, so turn the M2 x 10 pod screws into their pilots slowly the first
time (they cut their own thread) and stop as soon as the lid sits on the base – do not force them.

## Bought parts
The plate, load cell, display, touch modules and board C are the same as in v24 (docs/PARTS.md in the project repository, not in this package); the
plate stays on the load cell with the donor scale's own screws. This list covers what the enclosure adds.

| Part | Qty |
|---|---|
| Filament: PLA (base, lid, small parts; a second PLA colour for signature and logo, translucent PLA for the light pipe), PETG (load-cell block, about 0.8 g (block 0.44 g, support interface 0.39 g)), TPU 95A (lip ring, grommet, switch cap, USB-C cover) | |
| M2 x 10 countersunk 90° (ISO 7046 / DIN 965, or ISO 14581 Torx; head d 3.8), pod lid from below | 7 |
| M2 x 8 countersunk 90° (ISO 7046 / DIN 965, or ISO 14581 Torx), pod lid from below, second hole from the front on the plate side, y 24.5 (next to the T touch pad) | 1 |
| Hand-soldered board parts: slide switch SK12D07VG5 (LCSC C5149834), JST S2B-PH-K-S socket (J4) | 1 each |
| M2 x 3 DIN 912, board posts | 3 |
| M2 x 4 DIN 912, display clamp | 2 |
| M3 x 6 DIN 912, load cell | 2 |
| M3 x 3 set screw, flat point (DIN 913), overload stop under the load cell, thread cut by hand into the 2.5 mm pilot (the hole is 3.4 mm long) | 1 |
| M3 x 10 set screw, flat point (DIN 913), roll stops, thread cut by hand into the two 2.5 mm through holes at the left (x -30), front and back | 2 |
| Domed rubber feet d 8 mm, 2.5 mm high (sold as 3 mm, self-adhesive, "hemispherical") | 14 |
| Tools: M3 tap (overload and roll stops), a driver for the countersunk M2 (PH0, or T6 for ISO 14581), hex keys 1.5 mm (M2 DIN 912, M3 set screws) and 2.5 mm (M3 DIN 912), tap wrench, flush cutter (THT leads), soldering iron and solder, multimeter, sharp blade (grommet slit) | |
| Neutral-cure silicone (grommet slits, sill notch at the switch lever, optional: lid screw heads, lip foot at the ramps, display glass edge) | |
| Flexible glue, optional (only if the switch cap sits loose on the real lever) | |
| Cell: 803040 (~1000 mAh, JST-PH 2.0) or 903040, with protection board; or the vape pouch (17 x 45 x 7 mm, without protection board of its own) | 1 |
| Vape pouch only: JST-PH 2.0 housing PHR-2 + 2 crimp contacts, Kapton tape (over J3/J2), JST-PH crimp tool | |
| Soft foam pad approx. 0.5 mm on top of the 803040/903040 cell (squeezed into the 0.4 mm air under the lid ribs – only 0.1–0.2 mm with a cell that measures 8.2–8.3 mm; holds the cell), or double-sided tape for the vape pouch on the pouch tray | |

## Assembly order
1. Board C: solder SW1, J4 and the USB-C shell legs, trim the leads and set the jumpers ("Board"); flash it, connect the cell ("Board"), plug in
   USB once and bench-test with display, touch modules, load cell and cell.
2. Base: stick the 14 feet into their recesses; cut the M3 threads in the overload-stop hole and in the two
   roll-stop holes; turn in the M3 x 3 set screw (overload stop) from below, still well clear of the load cell, and
   the two M3 x 10 set screws (roll stops) from below until their tips are level with the top of their bosses.
3. Load cell (with the plate on it) into the base, 2 x M3 x 6 from below, about 0.3 N m ("Load-cell clamp"; re-tighten after 24 h); lay its cable into the clip and from above
   into the open cable channel through the bridge.
4. Board onto the three posts in the pod, 3 x M2 x 3 from above; cell (or pouch tray and pouch) behind it, as under
   "Board"; plug in / solder the cell and the load cell, then plug in USB once (new cell connection).
5. Lid: display into its window (glass edge with silicone: recommended, see "Pod seam gasket"), clamp with 2 x M2 x 4; touch modules into
   their pockets with the touch frames; connect them to the board.
6. Lip ring, closing the pod and the USB-C cover: steps 1–4 under "Pod seam gasket".
7. Push the TPU cap onto the switch lever ("Switch cap").
8. After re-tightening the load-cell screws (about 24 h later, "Load-cell clamp"): calibrate, then set the overload stop and the roll stops ("Stops").

## Board
JLC does not fit two through-hole parts and does not solder the USB-C shell: solder by hand the slide switch SW1
(SK12D07VG5, LCSC C5149834), the battery socket J4 (JST S2B-PH-K-S, side entry) and the four USB-C shell legs.

Check on the real switch which lever position is ON (pin 2 to pin 1).

Trim the through-hole leads on the underside of board C to <= 1.0 mm (switch SW1, battery connector J4, the four
USB-C shell legs) before fitting it: the floor pockets under them leave 1.4 mm for lead plus solder fillet
(1.4 mm of floor stays under each pocket).

For the 803040 or 903040 cell (>= 800 mAh) bridge JP1 "800mAh+" (459 mA instead of 270 mA); for the vape pouch only
if it is rated >= 800 mAh. JP2 "NTC INT WIRE" stays on the board NTC (as delivered).

Cell connection: a cell with a JST-PH 2.0 plug goes to J4 – check its polarity, "+" is pin 1 (the plug polarity of
bought cells is not standard; a reversed cell is blocked by the board and simply does not work). The vape pouch
(no plug, no protection board of its own) also goes to J4: crimp a JST-PH 2.0 housing (PHR-2) onto its wires, "+" to
pin 1. Cover the J3/J2 pads with Kapton tape (the pouch lies close above them). One cell only (J3 and J4 are in
parallel).

After connecting a cell, plug in USB once: the cell protection (XB5353A) needs it to switch on after a new cell; until
then the board looks dead.

Charger notes: the board also stays dead after a short or an overcurrent trip of the cell protection until USB is
plugged in once; a deeply discharged cell can run into the charger's precharge timer (charging stops) – unplug and
re-plug USB.

Cell: the 803040/903040 lies flat on the 0.8 mm deck behind the board, between the guides; plug it into J4 and put
the foam pad on top (the ribs of the lid press on it). For the vape pouch, the pouch tray goes between the same
guides; the pouch sits on its deck against the tray's locating rib (double-sided tape), with its rear end flush with the
tray's rear edge (then its front end stays at least 0.3 mm clear of the display clamp), its wires run in the low
channel on the left of the tray to J4.

## Pod seam gasket
A groove 1.3 x 0.8 mm runs under all four lid walls. The TPU lip ring lies in it: a foot 1.2 x 0.2 mm on the groove
bottom (0.05 mm clear of both groove walls) and a fin (0.6 mm wide in each layer, 0.54 mm at right angles to its faces)
that leans 25° inwards, towards the pod, and ends 1.0 mm above the groove bottom – 0.2 mm higher than the underside of
the lid wall. Screwed down, the lid presses the fin top down by 0.2 mm (the v26 cord was squeezed by the same 0.2 mm;
as printed, before the screws pull it down, the lid stands about 0.05 mm higher) and the fin bends further inwards.
That contact between fin and lid is the seal: water that gets in between the lid wall and the outer rib of the groove
meets the fin. The grommet at the cable gate and the USB-C cover in the dip press the fin the same way.
The sill on the inside of the groove stands 0.4 mm higher than the outer rib, and the lid wall steps back over it
(0.2 mm in front of it, 0.2 mm above it). So the lid stands only on the 0.55 mm outer rib and on the screw pads, which
are 0.4 mm higher as well: on the inner side there is no joint where the bent fin could get caught, and the raised edge
stops the fin tip. Under the board edge the raised sill ends at the board underside.
In option A there is no raised sill along the back wall between the two rear domes (the cell end is only
0.45 mm from the groove there, no room for it); the lid leaves 0.6 mm above the sill there, more than the fin is
thick, so it cannot be caught there either.
Along the plate side the sill rises 45° to 4.6 mm between the two corner screws; under the USB-C opening it dips 45°
to the floor; groove, ring and raised sill follow both.
The ring is printed flat, so following the ramps and the dip it has to stretch by about 2.5 mm (0.9 % of its
0.29 m) – TPU 95A takes that easily.
1. Lay the ring into the groove foot down, as printed: the fin must lean inwards (towards the pod) all round. Start
   at the switch lever: put a thin film of neutral-cure silicone on the two side faces of the sill notch under the
   lever opening and press the TPU block into it (0.05 mm press fit on both sides – less than the print tolerance, so
   the silicone makes that joint tight), then work round both ways, down into the USB-C dip and up and down the 45°
   ramps at the front and back end of the plate-side rise. Push the foot down to the groove bottom with a blunt tool,
   without pressing on the fin. Check that the foot lies on the groove bottom everywhere and that the fin stands free,
   leaning inwards, especially at the foot of each ramp (the stretched ring tends to lift there and the fin to fold);
   a dab of neutral-cure silicone under the foot holds it down if needed.
2. Push the load-cell cable from above through the slit into the hole of the TPU grommet (if the 0.3 mm slit printed
   shut, open it with a sharp blade); set the
   grommet into the cable gate: the block stands on the outer rib and on the raised inner sill (45° chamfer over the groove) and presses the lip fin like the lid, the flange sits inside the pod; push the grommet
   towards the plate side until its outer face touches the end face of the bridge. Close the slit
   above the cable with a dab of neutral-cure silicone: it stays about 0.2 mm open.
3. Put the lid on (straight down: the lever passes through the opening), tighten the 7 M2 x 10 and the M2 x 8
   (second hole from the front on the plate side, next to the T touch pad) evenly in a cross pattern until the lid sits on the base all
   round (no gap at the seam). If the plate side stays proud, the lid sits on a layer step of the 45° ramps there:
   loosen the screws, nudge the lid front/back and tighten again.
4. Push the USB-C cover in from outside, slowly, lead-in edge first: it is a press fit (0.1 mm on the sides and the
   top of the opening, so the opening is closed all round) and its bottom presses the lip fin in the dip. Pull it out
   by the fingernail notch to charge.

Still open by design: the lever opening above the TPU block (covered by the switch cap), the USB-C opening while
its cover is off, and the display window unless the glass edge is sealed with silicone (the glass only rests on
the 1 mm lip). The 8 lid screw holes are closed only by the screw
heads (0.2 mm air around each shank); a dab of silicone under each head makes them tight.

## Switch cap
Push the TPU cap onto the switch lever from outside until its flange touches the lid (socket 1.9 x 1.9 mm for the
2.0 x 2.0 mm lever, 0.05 mm grip per side; the lever goes 2.7 mm deep). The flange covers the lever slot in both
lever positions (by at least 0.1 mm at the front edge), down to the sill, so it also covers the joint between the lid and
the TPU block under the lever. When you pull or refit the USB-C cover and the flange catches on it, slide the switch to the
other position first (with the lever next to the USB-C socket the flange lies 0.5 mm over the cover's edge). In that position the
flange stays 0.1 mm clear of a USB-C plug body up to 12.0 mm wide; a wider plug touches the soft flange. The lever
size is taken from the KiCad model of the switch: if the cap sits loose on the real lever, fix it with a drop of
flexible glue.

## Plate edge (no drip skirt)
v27 has no drip skirt. The alu plate stands 2.0 mm above the base rim (front, back, left; the rim top is rounded) and
1.2 mm from the pod. Nothing hides the gap any more; the roll stops below the front and back edge are visible.
Not verified: whether drops from the plate edge bridge the 2.0 mm gap and creep under the plate – wipe the edge after
use; the drain slots in the base carry off what gets in.

## Stops
The plate stands 2.0 mm above the rim. Three set screws keep an overload off the load cell:
- **Overload stop** (M3 x 3, under the free end of the load cell, modelled with 1.0 mm air): with the scale running,
  turn it up from below until it just touches the load cell (the reading jumps), then back it off one full turn
  (M3 pitch 0.5 mm): about 0.5 mm air.
- **Roll stops** (2 x M3 x 10 at the left, 4.2 mm in from the front and the back edge of the base rim; the gap is visible: set them like the overload stop, or with a 0.5 mm feeler gauge under the plate): with the scale running and empty, turn each up from below until it
  just touches the plate (the reading jumps), then back it off one full turn (0.5 mm). They stop the
  plate from tilting about the load cell's long axis when a heavy cup is put down near the front or back edge. 8.5 mm
  of thread stays in the boss; the screw stays inside the base (it does not stick out below).
Not verified: how far the real load cell twists before it takes damage – 0.5 mm at 47 mm from its axis is a
starting value; check the reading with a weight on the edge before and after setting the stops.


## Load-cell clamp (PETG block)
The two M3 x 6 DIN 912 screws pull the load cell down from below; their heads sit in the recess in the underside
(they sit about 0.2 mm inside it).
Everything between head and cell is PETG: the ceiling of the head recess and the 1.4 mm clamp layer under the cell
(in compression only: head -> PETG -> cell).
The screws carry the clamp force themselves (head -> PETG -> cell -> screw); weight on the plate only adds a tilting
moment on top. The block is compact, without thin steps: printed layers hold together only over the width where they
lie on each other, so the clamp layer rests on at least 1.4 mm of PETG all round the head recess. The block is not
glued and does not bond to the PLA; it is held by its shape: it stands on a 1.4 mm PLA floor, it is 1.45 mm wider than
its core at the front and back and 1.25 mm towards the pod, and
there the PLA walls beside and behind the cell stand on its top edge and hold it down. The PLA walls beside the cell
still locate the cell sideways.
- Tighten the two screws firmly but not hard: about 0.3 N m (short arm of the 2.5 mm hex key between two fingers).
  **Never more than about 0.35 N m:** at 0.3 N m the screw heads press on the PETG with about 33 MPa (about 500 N per
  screw); the PETG yield stress is assumed at 45 MPa. How much force a torque gives depends on the thread friction, so
  0.35 N m can already mean 40–50 MPa. More crushes the PETG under the heads, and the preload is lost again.
- The ceiling of the head recess, where the heads press, is PETG printed on the built-in PLA support (a 5.9 mm bridge
  without it). After taking the support out, check that the ceiling is flat and the screw-hole edges are clean: a
  sagging ceiling gives the heads less contact area.
- Print the PETG block with **100 % infill** (it is less than 0.4 cm³).
- **Re-tighten them once after about 24 h** (PETG also settles a little at first), then leave them. Best do it
  before calibrating; if the scale was calibrated already, check the zero and a known weight again afterwards.
- Why PETG (estimate, not measured): a 0.3 N m preload is about 500 N per screw. After one year at room temperature
  the estimate leaves about 190 N per screw in PETG and about 175 N in PLA; at 40 °C about 140 N in PETG and about
  60 N in PLA. Keeping the cell from rocking with 500 g anywhere on the plate needs about 80 N per screw. The creep
  factors are assumptions (PETG creeps less than PLA under the same load and loses much less of its stiffness
  towards 40 °C, where PLA approaches its glass transition).

## Junction plate area <-> pod
The v24 struts had to go for the seam gasket. Since v26 the base under the plate-side lid wall is 4.6 mm thick (sill
rise) and the lid wall stands on it; the two plate-side lid screws sit on pads at the same height. Bending stiffness
of the base (sections every 0.1 mm, `cad/tools/junction.py`, report `junction_v26.md`; v27 only adds material there – the raised inner sill and screw pads 0.4 mm higher – so these v26 values are a lower bound, not recomputed for v27): outside the pod, where the
lid gives no help, the smallest second moment of area is 741 mm⁴ (v25: 107 mm⁴, v24: 1064 mm⁴). Inside the pod the
floor alone is weaker (first 9 mm: 114 mm⁴; v25: 33, v24: 77), but there the screwed lid box sits on it. Lifting the
scale by the pod alone loads the junction with about 0.35 N m (0.6 kg plate side, 60 mm lever arm); the weakest
floor section alone reaches 45 MPa (the PETG yield stress assumed in v26; PLA yields at about 50–60 MPa, assumed, but breaks with less warning) at about 1.5 N m, the junction outside the pod
at about 10 N m. Better lift the scale with both hands under the base.

## Sources (src/)
The OpenSCAD sources (`grindzero_v27.scad`, both entry files `grindzero_v27_battery_pod.scad` / `_plate.scad`,
`grindzero_pixels.scad`) and the board model used for the checks (`tools/board_c_parts.stl`).
All files of both packages are rebuilt with `cad/pod/tools/build_release_v27.sh <work dir>` in the project repository,
the images with `cad/tools/images_v27.sh <work dir>`.

## Images (images/)
`v27_lip.png` and `v27_lip_sections.png` (TPU lip ring), `v27_petg_block.png` (PETG load-cell block),
`v27_supports.png` (built-in supports), `v27_countersinks.png` (countersunk pod screws in 45° countersinks, sections), `v27_details.png` (underside with feet, screw heads and stops, roll stop, plate edge, switch cap), `v27_print_parts.png`
(parts in print orientation).

## Checks done (software only)
Reports in the repository: `cad/pod/tools/check_v27.md`, `check_walls_v27.md`, `check_cells_v27.md`, `junction_v26.md` (v26 junction; v27 only adds material there).
- All printed parts watertight (STL and 3MF as shipped); no overlaps between printed parts, board C (KiCad 3D
  export), cells (803040, 903040, vape pouch), display, screws, feet and the roll-stop set screws (the M3 x 3 overload-stop screw is not
  modelled). Overlaps by design are listed in `check_v27.md` (press fits, the lip fin drawn unbent 0.2 mm into the lid, the grommet and the USB-C cover, the TPU block 0.05 mm per side).
- PETG block: base PLA + block PETG = the whole base (no overlap); the ring under each cap head between head and cell
  is 100 % PETG; the layer joint under the clamp layer (PETG both below and above the head-recess ceiling) is at least
  1.41 mm wide all round the recess; the PLA walls stand on the block's top edge on both sides, the material beside
  the block is 100 % PLA (except the -x end face of its core, open to the free-end pocket), and the block stands on PLA everywhere (except over the open head recess); 1.4 mm of PETG
  round each screw hole.
- Walls >= 1.4 mm (morphological opening per section in x, y and z, local thickness), PLA and PETG each on its own:
  no open spot in base, block, lid and small parts. Thinner by design and listed one by one in `check_walls_v27.md`
  with their reasons (`walls_allow_v27.json`): as in v26 (outer seam-groove lip 0.55, inner groove lips and steps
  <= 0.8 high, touch skins 0.76, skins over blind pilot holes, cable-clip hook, friction nubs, two cell lugs next to the board edge (0.9)), plus the inner
  groove lip beside the notch for the TPU block (0.76 x 0.8 high) and the raised inner sill (0.4 high, the stop for the
  lip fin, no load: 0.93 wide under the board edge and in the USB-C dip, two-layer steps at the raised screw pads); the PETG block and the lip ring
  (limit 0.42) have nothing flagged.
- No features < 0.42 mm in either material (feature check in `check_v27.md`; the single-slice tangent cuts of the wall
  check are listed in `check_walls_v27.md`), no overhangs > 45° except over the bed (on the built-in supports: foot recesses and the PETG ceiling of the head
  recess); layer by layer every ceiling over air sits on a built-in support except the 45° bottom chamfer steps and bridges /
  slope steps of at most 5 mm² (the layer steps of the slope at x 38–41, y 43–45); lid unchanged from v26.
- Built-in supports: no overlap with the base, side gaps at every layer >= 0.3 to walls of the same material and
  >= 0.2 to the other material, the first layer >= 0.4 from the base, every
  support can be pulled out downwards, the first layer is PLA only, the interface tops lie on the ceilings, no
  support feature < 0.42 mm, every support top touches its ceiling (open only under screw/pilot holes); the ceilings over the bed are carried to 87–91 % (exact section areas; the rest are the 0.2–0.3 mm edge
  strips along the walls, no open strip is wider). Left without support: the 45° bottom chamfer (layer steps) and the layer steps of the slope at x 38–41, y 43–45.
- Lip ring: printable flat (one height on the bed, one closed ring, no feature < 0.42, every layer within 0.2 mm
  (45°) of the one below). Seam, in 576 sections across the ring along the straight runs (corners left out) with the
  lid, grommet and USB-C cover 0.05 mm high as printed, so that no PLA contact counts: the lip closes the seam in every
  section. Its fin top is pressed down by 0.15 mm as printed and 0.20 mm with the lid screwed down (lid, grommet and
  cover; 432 sections off the ramps). Raised inner sill 0.40 mm above the outer rib everywhere except along the back wall between the rear domes (35 sections); lid 0.20 mm
  above it (0 only on the screw pads and under the grommet, which rests on it). Swung inwards about its root until it
  meets the base, the fin reaches no joint between lid and base anywhere; drawn unbent it stays below the raised sill
  top. Floor under the groove 1.59 mm (0.79 in the USB-C dip, under the 1.3 mm notch there). TPU block 0.4 mm under the
  lever inside (z 4.4, KiCad model), 4.1 at the outer face, fills the opening y 27.65–32.35 (0.05 mm interference per
  side).
- Sliced into 0.2 mm layers, base and lid do not overlap anywhere at the seam; seam faces off the slicing planes.
- Lid: it can be lowered straight down over the screwed board, the grommet and the TPU switch block (and the pouch tray) (ray test from every
  part downwards).
- Pod screws: thread wall >= 1.59 mm measured from the cut thread (d 2.0), tips 0.9 mm below the pilot ends, 0.3 at the
  M2 x 8 (countersunk heads, top z 0.1; thread in the lid 7.3 mm in the domes, 5.1 / 3.1 mm in the two plate-side bosses
  with the M2 x 10 / M2 x 8), every countersink wall carries the head cone, the countersinks print at 45° without supports; every screw head (pod, load cell) lies >= 0.1 mm
  inside the underside (feet 1.99 mm below the lowest head, about 1.5 pressed); every foot sits on full material.
- Plate 2.00 mm above the rim (front, back, left); roll stops: tip 0.5 mm under the plate, 8.5 mm of thread, >= 1.58 mm wall
  round the thread up to the top layer.
- Switch cap: covers the lever opening (lid + TPU block) in both positions, clear of the lid and of a 12.0 mm USB-C
  plug.
- Cells: 1.05 mm free above the vape pouch, 0.40 mm of air above the 803040 and 903040, taken up by the foam pad; see `check_cells_v27.md`.

Not verified: the print itself – above all the two-material base (PLA and PETG in one job on the X2D), whether the
PETG block really sits tight in the PLA, whether the PETG interface layers stay put on the PLA support bodies and
the supports come out cleanly; whether the slicer prints the layers above the supports solid and
how it bridges over them (checked only as geometry, not in Bambu Studio); the creep estimate (assumed creep factors); whether the lip seals: how hard the fin presses on the
lid with 0.15–0.2 mm of interference (print tolerance ±0.1) and whether it keeps pressing over time (TPU compression
set); whether the fin bends inwards evenly when the lid comes down and stays below the lid at the foot of every ramp and
in the corners (neither the section test nor the pinch test covers the ramps and the corners; on the ramps the lid is
drawn 0.1 mm clear, so the interference there is smaller); whether the stretched ring lies down at the foot of every
ramp; the joint at the TPU block (nothing presses it down; it relies on the 0.05 mm press fit plus the silicone film – check with water); the
real seat of the countersunk heads (supplier tolerances: a head may sit up to about 0.1 mm proud or deeper); whether the USB-C cover's press fit seals and still comes out easily (if too tight, sand the sides
lightly); whether lid and base shrink alike (on the plate-side 45° ramps a length difference Δ lifts the wall Δ/2 off
the sill there; the fin presses less there); how tight the grommet seals around the real cable; the fit of the switch
cap on the real lever and the lever height (TPU block 0.4 mm under the KiCad model; if the real lever sits 0.7 mm
higher as in the datasheet drawing, the cap flange ends at z 2.95, below the top of the TPU block – still covered);
whether drops bridge the 2.0 mm gap under the plate edge; how warm the scale gets on the machine (PLA);
how much the junction and the load cell really give.

