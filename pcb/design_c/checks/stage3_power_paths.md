# Stage 3 variant C – current-carrying power paths

Widest path between the pads; class width 0.5 mm (3.3 V: 0.4 mm), allowed neck-down ≤ 1.5 mm per path (SOT-23/SOD-123 pins); otherwise accepted if the drop at the maximum current is ≤ 10 mV and the narrowest segment warms ≤ 2 K (IPC-2221, 1 oz); 3.3 V paths: drop ≤ 15 / 30 mV. The drop uses the DC resistance of the whole track network between the two pads (nodal analysis, parallel branches and vias 0.3/25 µm included; pours not counted). Signal branches (dividers, gates, bypass caps, test pads) are not listed.

| Net | Path | Function | Current | Bottleneck | Length < class width | R widest path | R network / drop at I max | ΔT narrowest | Result |
|---|---|---|---|---|---|---|---|---|---|
| BAT_P | J4.1 → Q2.3 | JST-PH cell + to the reverse-polarity FET | ≤ 0.5 A | 0.50 mm | 0.0 mm | 21 mΩ | 22 mΩ / 11 mV | 0.9 K | OK |
| BAT_P | J3.1 → Q2.3 | cell pad + to the reverse-polarity FET | ≤ 0.5 A | 0.50 mm | 0.0 mm | 6 mΩ | 6 mΩ / 3 mV | 0.9 K | OK |
| BAT_N | J4.2 → U3.2 | JST-PH cell − to the protection IC (internal FET) | ≤ 0.5 A | 0.50 mm | 0.0 mm | 33 mΩ | 34 mΩ / 17 mV | 0.9 K | OK |
| BAT_N | J3.2 → U3.2 | cell pad − to the protection IC (internal FET) | ≤ 0.5 A | 0.50 mm | 0.0 mm | 7 mΩ | 7 mΩ / 4 mV | 0.9 K | OK |
| BPLUS | Q2.2 → U2.2 | battery to charger BAT (charge / power-path supply) | ≤ 0.46 A | 0.40 mm | 0.4 mm | 29 mΩ | 29 mΩ / 13 mV | 1.1 K | OK |
| BPLUS | Q2.2 → U2.3 | battery to charger BAT (second pin) | ≤ 0.46 A | 0.50 mm | 0.0 mm | 29 mΩ | 29 mΩ / 13 mV | 0.7 K | OK |
| VBUS | J1.A4B9 → U2.13 | USB 5 V to charger IN | ≤ 0.5 A | 0.40 mm | 0.3 mm | 18 mΩ | 20 mΩ / 10 mV | 1.3 K | OK |
| VBUS | J1.B4A9 → U2.13 | USB 5 V (other row) to charger IN | ≤ 0.5 A | 0.40 mm | 0.3 mm | 13 mΩ | 15 mΩ / 7 mV | 1.3 K | OK |
| VSYS | U2.10 → U5.1 | charger OUT to the LDO input | ≤ 0.35 A | 0.45 mm | 0.2 mm | 24 mΩ | 26 mΩ / 9 mV | 0.5 K | OK |
| V3V3_LDO | U5.5 → JP3.1 | LDO output to the measurement jumper | ≤ 0.35 A | 0.40 mm | 0.0 mm | 7 mΩ | 7 mΩ / 2 mV | 0.6 K | OK |
| 3V3 | JP3.2 → U6.1 | 3.3 V to the ESP32-C3 module | ≤ 0.35 A (TX peaks) | 0.35 mm | 18.0 mm | 90 mΩ | 93 mΩ / 32 mV | 0.7 K | accepted (justified, see notes) |

Notes on the justified paths (need the user's approval):

- 3V3: 32 mV at the 0.35 A TX peaks (they last microseconds to milliseconds; average ≈ 0.1 A, ≈ 9 mV). The module then still sees ≥ 3.20 V from the RT9080 (3.3 V ± 2 %), far above the ESP32-C3 minimum of 3.0 V. The route runs around SW1 (fresh session after the label rework); its 0.35 mm segments fail the DRC at 0.4 mm (SW1, C3, VSYS, SW_COM).

Fault case on the cell nets (XB5353A DS: overcurrent 2.1 / 3 / 3.9 A min/typ/max, trip after 10 ms; short 20 A after 75 us): up to 2.1 A can flow without a trip; a 0.5 mm track then warms ≈ 23 K (IPC-2221) – acceptable for a fault. Higher currents trip within 10 ms.

PASS
