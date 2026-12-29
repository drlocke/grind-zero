# Board requirements

One board carries all electronics except display, touch keys, load cell and battery. The builder only solders wires and plugs in the cell.

| Block | Requirement | Board C |
|---|---|---|
| Processor | Bluetooth LE, native USB, antenna at the board edge with the keep-out of the data sheet | ESP32-C3-WROOM-02-N4 |
| USB-C | USB 2.0 socket, 5.1 kΩ on CC1 and CC2, ESD protection | yes, USBLC6-2SC6 |
| Charging | Power path, charges when switched off, current for small and large cells | BQ24073, 247 or 459 mA (JP1) |
| Battery protection | Works with bare cells and with cells that have their own protection | XB5353A, plus reverse polarity |
| 3.3 V | Low dropout, low quiescent current | RT9080 |
| Battery level | Without a constant drain | MAX17048 fuel gauge |
| Load cell | HX711 with clean analogue supply, 80 SPS | yes, rate by GPIO |
| Connections | Battery JST-PH 2.0 and pads; load cell 4, display 4, touch keys 2 × 3 pads, large enough for soldering by hand | J2–J8 |
| Switch | Off means about 0 current from the electronics; charging still works | SW1 on the enable of the regulator |
| Temperature | No charging outside 0–50 °C | NTC on the board, pads for one at the cell |
| Production | JLCPCB, parts on one side, basic parts where possible | Economic PCBA, 2 layers |

## Pins of board C

Source: `pcb/design_c/circuit.py` and `firmware/include/BoardConfig.h`.

The SuperMini build keeps the pins of WeighMyBru² (HX711 5 and 6, touch 4 and 3, battery 7, I²C 8 and 9).

## Variants

Boards A and B were designed for the same task; the comparison is in [VERSIONS.md](VERSIONS.md#boards).
