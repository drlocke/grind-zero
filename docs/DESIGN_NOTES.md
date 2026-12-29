# Design notes

Why things are the way they are, and how they were checked. The full reports are next to the files they belong to.

## Goals

- Flat enough for a Rancilio Silvia V6 with cups under the portafilter.
- Works with GaggiMate as a hardware scale, and without any machine.
- Can be built at home: 3D printing, screws, glue, a soldering iron and one assembled board.

## Decisions

| Question | Decision | Why |
|---|---|---|
| Firmware from scratch? | Based on WeighMyBru² | GaggiMate knows its protocol; good base |
| WiFi | Removed | Costs start-up time and power, nothing needs it |
| Processor board | Own board C instead of a SuperMini | Two SuperMini HW-747 boards and the GaggiMate display could not hear each other |
| Charging | BQ24073 with power path | Charges also when switched off, runs from USB without discharging the cell |
| On/off | Slide switch plus deep sleep | Switch cuts the 3.3 V supply; the key wakes the scale in daily use |
| HX711 rate | 80 SPS with an own filter | Fast tare and a flow value without lag; the noise of the mains is averaged out |
| Enclosure | Everything under and in front of the plate | 19 % less area than the pod |
| Material | PLA with a PETG block under the load cell | Stiff and easy to print; PETG where the screws clamp, because PLA creeps |
| Seal | Ledge and drip edge instead of TPU | The printed TPU seal of flat1 did not close well |

## Rules for the printed parts

FDM, 0.4 mm nozzle. Overhangs up to 45°, supports only from the bed and only outside; walls that carry load at least 1.4 mm; nothing thinner than
one line (0.42 mm); screw posts are tied to a wall.

## How it was checked

| | |
|---|---|
| Enclosure | Python scripts next to the models: collisions with all parts, water-tight meshes, wall thickness per layer, overhangs, way of assembly. Reports `check_*.md` |
| Boards | KiCad ERC and DRC, netlist against the schematic source, every circuit against its data sheet, height and collision against the enclosure, fabrication data in a second viewer. Reports `STAGE2`–`STAGE4_REPORT.md` |
| Firmware | PC tests of filter, shot timer and the whole program with a simulated scale; the original Bluetooth drivers of GaggiMate and Gaggiuino against the real code. See [firmware/README.md](../firmware/README.md#tests-on-a-pc) |

Some reports were written before the parts existed and say "not printed" or "not tested" for that reason. The current state is always in
[VERSIONS.md](VERSIONS.md) and in the [README](../README.md#status).

## Further reading

- [VARIANT_C_CONCEPT.md](VARIANT_C_CONCEPT.md) – concept, cost and reviews of board C
- [MCU_POWER_AND_COST.md](MCU_POWER_AND_COST.md) – comparison of processors, power and cost
- [PCB_REQUIREMENTS.md](PCB_REQUIREMENTS.md) – what the boards had to do
