# Build guide

For the current version: enclosure **flat2** with **board C**. Every mechanical step has a picture in the
**[assembly guide (PDF, 12 pages)](../cad/flat2/ASSEMBLY_GUIDE.pdf)**; this page is the way around it: what to order, print, solder and set up.

![What you need](../cad/flat2/img/guide/page_02.png)

You need some practice in soldering (thin wires, pads of 2 mm) and a 3D printer that can print PLA and PETG in one job.

## 1. Get the parts

The full list with sizes is in [PARTS.md](PARTS.md). The three things that take time:

1. **Board C** from JLCPCB, assembled (below).
2. **A donor scale:** a flat pocket scale 500 g / 0.01 g with a 100 × 100 mm metal plate. Plate and load cell are used together, as one unit.
   Measure before you print: other scales have other plates, and the enclosure fits the sizes in the parts list.
3. **A LiPo cell 803040** (8 × 30 × 40 mm, about 1000 mAh) with JST-PH 2.0 plug and protection circuit.

### Order board C

| | |
|---|---|
| Files | [`pcb/fab_c`](../pcb/fab_c): `grindzero_c_gerber.zip`, `grindzero_c_bom_jlc.csv`, `grindzero_c_cpl_jlc.csv` |
| Board | FR-4, 2 layers, 38.95 × 47.55 mm, **1.0 mm** thick |
| Surface finish | **HASL lead-free**. With OSP, JLCPCB switched to the expensive Standard assembly |
| Assembly | **Economic PCBA**, top side, no edge rails |
| Not assembled | Slide switch SW1 (SK12D07VG5, LCSC C5149834) and battery socket J4 (JST S2B-PH-K-S, LCSC C173752): solder them yourself |
| Price | 88.25 USD for 5 assembled boards without shipping (December 2026) |

Check the preview of the parts placement against the table in [the report, section 4](../pcb/design_c/STAGE4_REPORT.md). Stock and prices change.

## 2. Print

Files in [`cad/flat2/print`](../cad/flat2/print), in this order. Details and slicer settings: [cad/flat2](../cad/flat2/README.md#printing).

1. `flat2_test.3mf` – the front left corner. Check here that display, USB-C socket and switch fit your parts.
2. `flat2_full.3mf` – the whole scale. PLA, with PETG for the block under the load cell and for the interface of the supports.
   **Printer with automatic filament change?** `flat2_full_multicolor.3mf` has the bezel printed into the body, in its own colour: nothing to glue
   in step 16. Checked in software, not printed yet; try `flat2_test_multicolor.3mf` first. [Both variants in pictures](MODELS.md#two-ways-to-get-the-bezel).
3. `flat2_tpu_set.3mf` – USB-C stopper and switch slider in three sizes.
4. `flat2_sleeve_fit_test.3mf`, then `flat2_sleeve.3mf` – protective sleeve, optional.

Textured PEI plate, 0.4 mm nozzle, 0.2 mm layers, **slicer supports off** (they are part of the file).

## 3. Solder and test on the bench

**Test everything on the table before you glue or screw anything.**

1. Solder SW1 flat on the board, J4 and the **four shell legs of the USB-C socket** (JLCPCB leaves them open; without them only the tiny
   signal pads hold the socket). Cut the leads on the back: at most 1.0 mm, USB-C legs 0.6 mm.
2. For the 1000 mAh cell close the solder jumper `800mAh+` (JP1): 459 mA instead of 247 mA charge current. Leave it open for cells below 800 mAh.
3. Solder the wires:

| Pads | Goes to | Pins as printed on the board |
|---|---|---|
| J5 | Display | VCC, G, SDA, SCL |
| J8 | Load cell | E+ red, E− black, A− white, **A+ blue** |
| J7 (printed PWR) | **Touch key T** | VCC, G, PWR = I/O |
| J6 (printed TARE) | **Touch key P** (under the bean) | VCC, G, TARE = I/O |
| J4 | Battery | **+ is the pin nearer to the front edge** (antenna side) |

- The keys are crossed on purpose: short wires, away from the antenna. The standard firmware knows this. For keys wired as printed, choose
  *Touch keys: Swapped* in the web flasher.
- The colours of the load cell are those of the tested donor scale. If the weight counts down when you load the plate, swap A+ and A−.

4. Connect USB, **no battery yet**, and flash the firmware (next section).
5. Check display and both keys. Put something on the load cell: the number must follow.
6. Unplug USB, switch OFF. **Check the polarity of the battery plug with a multimeter**; cells are sold with both polarities. Then connect it.

> **Battery:** a wrong polarity or a short circuit can start a fire. Board C has a protection against reversed cells, do not rely on it.

## 4. Flash the firmware

**In the browser:** open the **[Grind Zero flasher](https://drlocke.github.io/grind-zero/)** in Chrome or Edge on a computer, connect the scale by
USB-C, choose *Board C* and press *Connect and install*. A new board starts without a battery as soon as USB is plugged in.

- *Touch keys*: **Standard** for keys wired as in the table above, **Swapped** for keys wired as printed on the board.
- *Erase device*: tick it only if the board had other firmware before. Unticked, calibration and settings stay.
- Updating later works the same way, the scale stays closed. Make the same choice for the keys.

**From source:** see [firmware/README.md](../firmware/README.md#build-and-flash).

## 5. Assemble

Follow the [assembly guide](../cad/flat2/ASSEMBLY_GUIDE.pdf). The steps that go wrong most easily:

- **Step 6:** push cards (1.9 mm) under the weighing plate *before* you turn the scale over. Otherwise you press on the 500 g load cell and can damage it.
- **Step 8:** lower the board 6 mm beside its place, then slide it to the wall. Use no force.
- **Step 14:** the two front corners get the short M2 × 4 screws. A 6 mm screw cracks the post.
- **Step 16:** with the multicolour print the bezel is already in place. Only clean the glass and pull out the cards.

## 6. Calibrate

1. Hold **T** and **bean** together for 1.2 s: the menu opens. T goes on, the bean changes.
2. Go to `CALIBRATE`. Empty plate, press the bean.
3. Put a known weight on the plate, choose it with T (50, 100, 200, 250 or 500 g), press the bean.

The calibration survives firmware updates.

## 7. Connect

| | |
|---|---|
| **GaggiMate** | Switch the machine on (it does not search in standby), open the scale settings, choose `WeighMyBru GRIND ZERO` |
| **Gaggiuino** | Gen3 build from 2025-10-03 or later, enable Bluetooth scales in the settings |
| **Beanconqueror** | Add a scale; it can stay connected next to the machine |

The scale announces itself as `WeighMyBru GRIND ZERO` because these programs know the scales by the start of their name.

## Something does not work

| | |
|---|---|
| Browser finds no board | Use a USB cable with data wires. If the scale sleeps, wake it with the bean key |
| T starts the timer and the bean tares | The keys are wired the other way round: flash again with *Touch keys: Swapped* (or back to *Standard*) |
| Display stays dark | Swap SDA and SCL? Check VCC and G |
| Weight jumps or drifts | Load cell wires twisted together and away from the battery wires? Nothing touches the plate all round? |
| Weight is wrong | Calibrate, with the scale standing on its own feet |
| Machine does not find the scale | Is Bluetooth on in the menu? Is a phone connected and the menu set to 1 device? Then set 2 devices |
| Machine does not find a SuperMini build | [Known problem](../firmware/README.md#known-issue-gaggimate-does-not-find-the-scale-on-the-supermini-hw-747) |
