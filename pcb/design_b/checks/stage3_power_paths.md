# Stage 3 variant B – current-carrying power paths

Widest path between the pads; class width 0.5 mm, allowed neck-down ≤ 1.5 mm per path (SOT-23/SOD-123 pins); otherwise accepted if the drop at the maximum current is ≤ 10 mV and the narrowest segment warms ≤ 2 K (IPC-2221, 1 oz). Signal branches (dividers, gates, bypass caps, test pads) are not listed.

| Net | Path | Function | Current | Bottleneck | Length < 0.5 mm | R / drop at I max | ΔT narrowest | Result |
|---|---|---|---|---|---|---|---|---|
| BAT_P | J1.1 → Q1.3 | cell + to reverse-polarity FET | ≤ 0.5 A (normal) | 0.50 mm | 0.0 mm | 4 mΩ / 2 mV | 0.9 K | OK |
| BAT_N | J1.2 → U1.2 | cell − to protection FET | ≤ 0.5 A (normal) | 0.50 mm | 0.0 mm | 5 mΩ / 2 mV | 0.9 K | OK |
| BPLUS | Q1.2 → Q2.2 | battery to load switch | ≈ 0.1–0.5 A | 0.50 mm | 0.0 mm | 2 mΩ / 1 mV | 0.9 K | OK |
| BPLUS | Q1.2 → U2.5 | charger BAT output to the cell | ≤ 0.38 A | 0.30 mm | 3.6 mm | 17 mΩ / 6 mV | 1.1 K | accepted (computed) |
| SYS | Q2.3 → U3.BP | load switch to SuperMini B+ | ≈ 0.1–0.5 A | 0.50 mm | 0.0 mm | 29 mΩ / 14 mV | 0.9 K | OK |
| SYS | Q2.3 → D1.2 | load switch to D1 (B+ → VBUS) | ≈ 0.1–0.5 A | 0.50 mm | 0.0 mm | 29 mΩ / 15 mV | 0.9 K | OK |
| VBUS | U3.5V → U2.4 | USB 5 V to charger VCC | ≤ 0.4 A | 0.40 mm | 2.5 mm | 19 mΩ / 8 mV | 0.8 K | accepted (computed) |
| VBUS | U3.5V → U2.8 | USB 5 V to charger CE | ≤ 0.4 A | 0.50 mm | 0.0 mm | 22 mΩ / 9 mV | 0.5 K | OK |
| VBUS | D1.1 → U3.5V | D1 to SuperMini 5 V (LDO input on battery) | ≈ 0.1–0.5 A | 0.50 mm | 0.0 mm | 8 mΩ / 4 mV | 0.9 K | OK |

Fault case on the cell nets (XB5353A DS: overcurrent 2.1 / 3 / 3.9 A min/typ/max, trip after 10 ms; short 20 A after 75 us): up to 2.1 A can flow without a trip; a 0.5 mm track then warms ≈ 23 K (IPC-2221) – acceptable for a fault. Higher currents trip within 10 ms.

PASS
