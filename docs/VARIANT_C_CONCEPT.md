# PCB variant C: concept and cost estimate (2026-12-04)

Status: **concept rev. C8 – decisions complete (user, 2026-12-04)**; rev. C2 added the
independent QA review (§7), rev. C3 records the user's answers to §7.2, rev. C4–C8 resolve the
second to sixth independent QA rounds (§8–§12) (stage-1 level; schematic and layout follow in stages 2–3 with their own
approval). Prices: live JLCPCB parts library, 2026-12-04, price at 5 pcs.

**Decisions (user, 2026-12-04):**
- Variant C replaces variant B (SuperMini) as the next board; variants A and B stay as reference.
- MCU: ESP32-C3-WROOM-02-N4 module, JLC Economic PCBA. No dev-board test before ordering; the first
  assembled board is tested against the GaggiMate display (incl. crystal offset) before it goes into
  the scale.
- Charger of the BQ2407x family with power path (charges when the scale is off); switch → LDO enable
  OR USB (variant A circuit), not SYSOFF. **BQ24073** (rev. C3; the BQ24072 of rev. C1 has a
  brown-out case with an empty cell on USB, §7 #7).
- No dev board: the firmware port to the ESP32-C3 is done on the first assembled board.
- Fuel gauge MAX17048 (not CW2015).
- USB ESD USBLC6-2SC6, one red charge LED, no buttons (BOOT/EN test pads).
- JST-PH 2.0 and solder pads behind the on-board XB5353A protection.
- Slide switch **SK12D07VG5** (right-angle through-hole SPDT, body 8.7 × 4.4 × 4.7 mm, lever 2 × 2 mm, L = 5 ± 0.2 mm per the HX drawing of 2020-08-23; LCSC
  C5149834, HX vendor; the footprint follows that vendor's drawing – C22435622 is a different body),
  **bought and hand-soldered by the user** (no JLC fee), at the right board edge outside the display
  pin area y 31.5–48.5; lever reaches through a slot in the right wall and protrudes ≈ 2.7–4 mm without
  an extension. The enclosure model gets the slot and floor pockets for the THT leads (stage 5).
Fees: from the real variant B quote (Economic PCBA). Shipping and VAT not included.
Block diagram: `docs/img/variant_c_blocks.png` (`docs/img/variant_c_blocks.py`).

## 1. Goal

Variant B's cheap form (2 layers, one small board, Economic PCBA), but with variant A's charging,
an ESP32-C3 module instead of the hand-soldered SuperMini, and everything that is useful and cheap:

| Requirement (user, 2026-12-04) | Variant C |
|---|---|
| Clean charging, also when the scale is off | BQ24073 (rev. C2 recommendation, §7.2) with power path (same circuit as the reviewed variant A): the system runs from USB, the cell is charged separately and terminates cleanly; charging continues with the switch OFF |
| Battery percentage if cheap | MAX17048 fuel gauge (as in variant A), 1.91 USD per board + loading fee |
| ESD protection | USBLC6-2SC6 on D+/D− (the C3's USB goes straight to the chip). No extra VBUS TVS: the BQ24073 has 6.6 V input OVP and 28 V abs. max |
| Charge display | on the OLED while on; **one red 0603 LED (basic part, no fee) driven by CHG**, supplied from 3V3 (with auto-on the system is always on while USB is present, so the LED works whenever charging is possible); visible through a small light hole even when the OLED has timed out |
| Buttons | none: BOOT (GPIO9) and EN as test pads; flashing works over USB Serial/JTAG |
| Physical switch kept, out of the battery area | right-angle slide switch SK12D07VG5 on the board edge (through-hole, hand-soldered; §6) driving the LDO enable (see below); its 5 mm lever (HX drawing; JLC's '6 mm' text not confirmed by the drawing) reaches through the side wall and protrudes ≈ 2.7–4 mm (the current lever protrudes too little) |
| JST-PH 2.0 and solder pads, own protection | both in parallel behind XB5353A (2.8 µA, works with or without a cell PCM) and the reverse-polarity FETs from variant B; PH socket side entry S2B-PH-K-S, through-hole, hand-soldered (§6); silkscreen "connect ONE cell only" (two cells in parallel would equalise with unlimited current) |
| Cell temperature (QA round 2) | 10 k NTC on the TS pin (BQ24073 window 0–50 °C): 0402 NTC C77131 (B25/50 3380 K → TS window ≈ 0.2–51 °C) on the board next to the cell, plus pads for a wired 103AT NTC glued to the cell, selected by a 3-pad solder jumper; the scale stands on a hot espresso machine |
| Low power | ESP32-C3 + 32.768 kHz crystal (BLE light sleep), RT9080 LDO (2 µA), no always-on LED, HX711 RATE on a GPIO (80 SPS) |

**"Auto-on via USB"** (circuit of the reviewed variant A): the 3.3 V LDO is enabled when the switch
is ON **or** USB is present (P-FET driven by the charger's PGOOD, BAV70 as OR). Switch OFF = LDO
off, the whole 3.3 V system is off, while the charger keeps charging the cell. Plugging in USB with
the switch OFF turns the system on, so the display shows the charge state; unplugging turns it off
again. Correction 2026-12-04: the BQ24072/73 have **no SYSOFF pin** (only BQ24075/76/78/79 do, TI
datasheet SLUS810 §6), and SYSOFF would also stop charging – so the switch must not use it.
Quiescent current OFF ≈ 15–25 µA (protection 2.8 + gauge hibernate 3–4 + charger sleep 4.3–6.5 +
reverse-polarity gate path and leakage; §7.1) → a full 1000 mAh cell would last years in storage.

## 2. Pin plan and interface circuits (rev. C7)

Signals from the charger side never go to a GPIO directly (VSYS/VBAT reach 4.5 V, the C3 tolerates
3.6 V): the variant A interface circuits are reused, with the changes of QA round 2 (§8).

| GPIO | Use | Note |
|---|---|---|
| 0, 1 | 32.768 kHz crystal C32346 (CL 12.5 pF, ESR ≤ 70 kΩ) | 2 × 20 pF C0G (basic C1554: 10 pF series + ≈ 2.5 pF stray ≈ CL); circuit and layout per the Espressif ESP32-C3 hardware design guidelines (series-resistor footprint if they ask for one); the firmware verifies that the RTC slow clock really runs from the crystal (ESP-IDF silently falls back to the RC oscillator) |
| 2 | HX711 RATE | strapping pin, **100 k** pull-up (RATE high = 80 SPS) |
| 3, 4 | touch TARE / POWER | deep-sleep wake (only GPIO0–5 can wake), active high (TTP223 push-pull) |
| 5 | USB_PRESENT | divider **10 k / 33 k** from USB_ON (4.3–4.5 V → 3.3–3.45 V); stays ≥ 2.82 V at VSYS min 4.3 V (> VIH 2.48 V) even when ESP-IDF adds its ≈ 45 k internal pull-down to a high-level wake pin; 100 µA only while USB is present; the divider also replaces variant A's 10 k USB_ON pull-down. Deep-sleep wake on high, armed only while USB is absent; the firmware disables the automatic wake-pin resistors (`ESP_SLEEP_GPIO_ENABLE_INTERNAL_RESISTORS` off) |
| 6, 7 | HX711 DOUT / SCK | 100 k pull-up on SCK kept (HX711 powered down while the pin floats) |
| 8, 9 | I2C SDA / SCL (OLED 0x3C + MAX17048 0x36) | strapping pins, high through the 4.7 k I2C pull-ups (basic); bus ≤ 400 kHz (MAX17048 limit). GPIO9 = BOOT also on a test pad |
| 10 | CHG | open drain, pulled up to 3V3 by 100 k (variant A R20) and pulled down through the LED when charging; blinks at 2 Hz on a charger fault |
| 18, 19 | USB D− / D+ | 22 Ω series resistors (basic C25092) next to the module; USBLC6 at the connector, its VBUS pin on 3V3 as in variant A (no D+ → VBUS latch path) |
| 20 (U0RXD) | charger CE | **2.2 k pull-down** (basic C25879) = charging enabled when the ESP is off, in reset or not driving: U0RXD has its weak pull-up on after reset (C3 datasheet Table 2-1 "IE, WPU", 45 k typ, no min given); 2.2 k gives 0.15 V typ and 0.31 V even with a 22 k pull-up, < VIL 0.4 V of the BQ (10 k: 0.60 V, §9 M1; 3.3 k: 0.42 V at 22 k, §10); costs ≈ 1.5 mA only while the firmware disables charging. The firmware releases GPIO20 from UART0 with its pull-up off and drives it (deep-discharge lock, optional 20–80 % limit). **Rule (§10 M1): CE may only stay high in deep sleep while USB is present and GPIO5 is armed to wake on LOW (unplug)**; otherwise 1.5 mA would drain the cell. RXD is an input for the ROM, so no boot-time toggling (QA round 2 #2) |
| 21 (U0TXD) | SW_SENSE | variant A inverter Q8 (AO3400A + 100 k / 1 M / 1 M) through a **10 k series resistor**: the ROM and bootloader drive TXD high and print on it at boot; with Q8 on that costs ≤ 0.33 mA instead of a short |

Other interface details:
- MAX17048 ALRT is not connected (the firmware polls). No battery divider (the fuel gauge measures the cell).
  The firmware never sets the EnSleep bit.
- Charge current: ISET **3.3 k basic (C25890) → 270 mA** (241–295 mA with K_ISET 797–975). A solder
  jumper adds 4.7 k basic (C25900) in parallel → 1.94 k → ≈ 459 mA programmed, in practice ≈ 430 mA minus the system load
  because USB500 limits the input to 450–500 mA; only for cells ≥ 800 mAh (≈ 0.8 W on a 2-layer board). TMR 68 k (variant A value, C36871 preferred extended) → t_MAXCHG 9.1 h typ,
  ≈ 6.8 h worst case; a 1200 mAh 903040 needs ≈ 4.2 h CC at 241 mA plus ≈ 1 h CV → enough margin.
  Whether a preferred-extended part costs a loading fee under Economic PCBA is checked in the stage-4
  quote (fallback: a basic value ≥ 56 k if offered, or accept the fee).
- TS: 3-pad solder jumper, default = on-board 0402 NTC 10 k (C77131, extended) next to the cell; other
  position = pads for a wired 10 k 103AT NTC glued to the cell. A fixed 10 k is no longer fitted.
- 3.3 V LDO RT9080-33 (EN from the BAV70 OR of USB_ON and the switch, 1 M pull-down + 10 nF; the EN
  levels and the maximum EN voltage ≥ VSYS are checked in the RT9080 datasheet in stage 2). Output
  through a bridged solder jumper (3V3 current measurement, as in variant A). No AUTO-ON jumper: auto-on
  is a requirement, and with it open GPIO5 would see 3.4 V on an unpowered chip.
- CHIP_EN: 10 k to 3V3 / 1 µF to GND (Espressif checklist) plus a discharge diode 1N4148W (basic C81598)
  from EN to 3V3, so EN falls with 3V3 when the slide switch toggles the LDO quickly (an RC alone may
  not reset cleanly on fast power cycles; §9 m4).
- Charger faults: CHG blinks at 2 Hz only on a **timer** fault. During a **TS fault** (cell too hot/cold,
  or the jumper on the wired-NTC position without an NTC) CHG stays low and the LED keeps showing
  "charging" (SLUS810 §9.3.6). The firmware confirms real charging from the MAX17048 CRATE and shows
  "charging paused (temperature)" on the OLED.
- Console: on USB Serial/JTAG; bootloader UART logging off (GPIO21 drives the SW_SENSE node through
  10 k, and GPIO20 held low would read as a UART break).
- No VBUS TVS: the BQ24073 IN pin (28 V abs. max, 6.6 V OVP) covers hot-plug ringing; direct ESD onto
  VBUS is an accepted risk (USB-C shell grounded, VBUS pins recessed).
- BQ24073 fixed pins (variant A): ILIM 1.5 k to GND (unconnected ILIM disables charging), TD to GND
  (termination on; with TD high an open TS would not fault), EN2 to GND (with EN1 = USB_ON → USB500).
- Firmware rules from QA round 4 (§10): GPIO20/21 pulls off in sleep (each pull-up alone would cost
  60–75 µA), GPIO21 configured as input (as UART TX it would drive 0.33 mA into Q4 while the switch is
  ON); USB_PRESENT is debounced (≥ 1 s) and cross-checked with the sign of the MAX17048 CRATE
  before "unplugged" is assumed (a weak USB source in VIN-DPM can pull VSYS towards VBAT, USB_PRESENT then
  reads ≈ 2.3 V).
- Unplugging USB with the switch OFF: 3V3 shuts down ≈ 10–22 ms after USB_PRESENT falls (EN 1 M × 10 nF
  down to the 0.4–0.9 V threshold); the firmware does no flash/NVS writes while SW_SENSE reads OFF.
- The fuel gauge measures behind Q2 and the XB5353A FET: ≈ 25–40 mV offset at the charge current, so
  the percentage jumps a few points at USB plug/unplug – the firmware filters the displayed value.
  MAX17048: the datasheet's sleep-mode section requires EnSleep = 1 in addition to a low bus (note 6
  reads otherwise); the firmware never sets EnSleep, so the gauge keeps running with the switch OFF.
- Test pads: VBUS, VSYS, BAT+, 3V3, GND, EN, BOOT (GPIO9). Test instruction: with the 3V3 measurement
  jumper open and USB present, GPIO5 back-feeds ≈ 0.4 mA into the unpowered module – measure with the
  ammeter across the jumper, never with it simply open.

## 3. Cost estimate (rev. C6)

Parts per board (JLC price at 5 pcs): module 3.04, BQ24073 2.22, MAX17048 1.91, HX711 0.51,
32.768 kHz crystal Q13FC13500004 C32346 0.15 (**basic**), LDO RT9080 0.11, XB5353A 0.08, USB-C C2765186 0.08,
USBLC6 0.05, NTC C77131 ≈ 0.01, basic R/C/FET/LED ≈ 0.45 → **≈ 8.6 per board**. JST-PH socket and slide switch are
through-hole parts soldered by hand (see §6), not assembled by JLC.

| Item | 5 assembled | 3 assembled |
|---|---|---|
| PCB 2 layers (5 pcs), ≤ 100 × 100 mm, lead-free HASL | 5.10 | 5.10 |
| Economic setup + stencil | 9.79 | 9.79 |
| Components (+ attrition) | ≈ 44 | ≈ 26 |
| Loading fees, 9 extended parts × 3.09 (module, BQ24073, MAX17048, XB5353A, RT9080, USB-C, USBLC6, HX711, NTC) | ≈ 27.8 | ≈ 27.8 |
| TMR 68 k (preferred extended): fee unknown under Economic | 0–3.1 | 0–3.1 |
| SMT joints | ≈ 1.9 | ≈ 1.2 |
| **Total before shipping/VAT** | **≈ 89–92 (≈ 18 per board)** | **≈ 70–73 (≈ 24 per board)** |
| *Risk: JLC forces Standard PCBA for the module (§10 M2)* | *≈ +50 (setup/stencil 34.02 instead of 9.79, panel/rails ≈ 33 instead of 5.10)* | *≈ +50* |

**Stage-4 gate 1:** upload the BOM/CPL and confirm that JLC accepts the ESP32-C3-WROOM-02-N4 (C2934560)
under Economic PCBA before anything else; "no X-ray flag → Economic" is an inference (docs/MCU_POWER_AND_COST.md §2), and
in variant A's stage 4 JLC deselected the S3 module under Economic. If it is refused, the user decides
(Standard PCBA ≈ +50 USD, or hand-solder the module: castellated side pads, EPAD optional per the
WROOM-02 datasheet §9).

The USB-C receptacle C2765186 has 4 through-hole shell legs that JLC leaves unsoldered (variant A
stage 4 §5): solder them by hand (assembly sheet).

Shipping: the variant B quote showed DHL Express 23.21 USD; JLC's slower options are usually much
cheaper – choose at checkout [not checked]. For comparison: variant A with C3 ≈ 108, variant B with
C3 ≈ 58 (+ ≈ 7 for PH and protection) without power path, fuel gauge and ESD.

Rejected savings: CW2015 instead of MAX17048 (−5.7): its 64-byte battery profile is secret and can
only be obtained by mailing two cells to Cellwise (Linux kernel binding); without it the accuracy is
unknown. The MAX17048 works with its preloaded ROM model ("performs well for some batteries",
custom model optional). Leaving out the 32 kHz crystal: it is now a basic part (no fee, 0.15 USD),
so it stays.

## 4. Layout constraints (stage 3)

- Board: variant B outline (x 56.1–95.0, y 8.85–46.5) plus a tongue behind the display clamp
  (y > 48.5) for the JST-PH socket and the cell pads. **Entry check of stage 3 (fixes the outline):**
  the PH socket is the side-entry S2B-PH-K-S; the free strip between the clamp (y 48.5) and the cell
  is only ≈ 8.8 mm, and a mated plug pointing along y needs ≈ 10 mm or more, while the cell cannot move
  rearward (dome at x 55.625 / y 96). So the entry points along x on the tongue; this is verified
  in CAD (socket + mated plug + cable bend against domes, cell and clamp) before the outline is fixed.
  Fallback: pads only.
- Through-hole leads (switch, PH socket): the board underside is at z 2.7, the base floor at z 1.6
  (1.1 mm). Leads are cut to ≤ 0.6 mm after soldering, and the base gets pockets under both parts
  (stage 5).
- Slide switch (HX drawing): body 8.7 × 4.4 mm, 4.7 mm high → top at z ≈ 8.4; lever 2 × 2 mm, centreline
  2.7 mm above the board (z 5.4–7.4), 2 mm travel → wall slot ≥ 4 mm long; leads 2.6 mm below the body, only 0.3 mm under the display clamp
  (z ≥ 8.7) → placed outside y 31.5–48.5 (clamp and display pin wires) and away from the touch pockets.
- C3 module antenna: compare a front-edge and a rear-edge placement in stage 3 (the rear / left-rear
  corner of QA #12 sits under the display board, next to the cell and closest to the aluminium plate
  and the load cell). Copper keep-out under the antenna, clearances per the Espressif WROOM-02
  guidelines (not yet verified), and away from the TTP223 electrodes (RF can cause false touches).
- On-board NTC on the tongue, as close to the cell as possible and as far as possible from the
  BQ24073 (≈ 0.55 W at 270 mA, ≈ 0.8 W with the jumper), separated by a routed slot or at least a
  copper-free thermal gap; otherwise it reads the charger, not the cell, and pauses charging early.
  If the first board shows that (stage 7 test at 459 mA), the wired 103AT NTC on the cell becomes the
  default via the jumper.
- Board thickness 1.0 mm as in variant B (`pcb/design_b/gen_board.py`); all z values in this
  document assume it.
- USB-C and the switch on the right side (accessible); top-view 0603 charge LED under a small light
  hole / light guide in the lid (§7 #10; position fixed with the enclosure in stage 5).
- No dev-board test before ordering (decision 2026-12-04): the module carries Espressif's own RF
  crystal. The first assembled board is tested against the GaggiMate display (and its crystal
  offset measured with the `clk` stream, expected within ±10 ppm) before it goes into the scale.

## 5. Battery-life review (2026-12-04, estimates – no measurements yet)

Per block, what can still be gained without losing a feature:

| Block | Today (SuperMini) | Variant C + firmware | How |
|---|---|---|---|
| MCU + BLE, display on, not connected | 22–30 mA | ≈ 2 mA | ESP32-C3, ESP-IDF power management (light sleep, tickless idle, BLE modem sleep on the 32 kHz crystal), slow advertising (done) |
| MCU + BLE during a shot (GaggiMate connected) | 22–30 mA | ≈ 6–10 mA | as above; GaggiMate sets 30–50 ms itself; the 50 ms weight notifications and the protocol stay unchanged (§7 #3; GaggiMate marks the scale unhealthy after 1.5 s without a weight, `BLUETOOTH_GRACE_PERIOD_MS`) |
| HX711 + load cell | 4.5 mA | 4.5 mA on, ≈ 1 mA idle | 80 SPS; DOUT as GPIO interrupt instead of polling; when the display is off, sample 0.2 s per second and wake on a weight change |
| OLED | 5–12 mA | 0–5 mA | dim after 20 s, off after 60 s (done); ~2 mA even when black, µA only when switched off (measured values: TTN forum, DFRobot DFR0648) |
| Regulator | LDO | LDO RT9080 (2 µA) | a buck converter would add ≈ 5–8 % runtime for ≈ 1.5 USD/board + fees – not worth it |
| Off / deep sleep | ≈ 3 mA (power LED) | switch OFF ≈ 15–25 µA; deep sleep with the switch ON ≈ 40–50 µA (§7.1) | no LED, HX711 power-down, fuel gauge hibernate (3 µA), charger sleep (4.3–6.5 µA), protection (2.8 µA), TTP223 low-power mode |

Example day (2 sessions, each 3 min shot + 7 min display on + 15 min idle with the display off before
auto sleep; rest in deep sleep):

| | per day | 1000 mAh lasts |
|---|---|---|
| SuperMini today | ≈ 104 mAh | ≈ 10 days |
| Variant C + firmware (rev. C1 estimate, superseded by §7.1 and §8) | ≈ 6.4 mAh | ~~≈ 5 months~~ |
| Variant C + firmware (§7.1, connected to GaggiMate while on) | ≈ 9 mAh | **≈ 2–3.5 months** (usable capacity, §8 #9) |
| Variant C with a memory LCD instead of the OLED (rev. C1) | ≈ 4.7 mAh | ≈ 7 months |

Continuous use with variant C: display on ≈ 12 mA → ≈ 85 h per 1000 mAh; during shots ≈ 18 mA.

**Display decision: keep the OLED.** Memory LCDs would save ≈ 2 months per charge, but the fitting
wide part Sharp LS012B7DD01 (1.2", 184 × 38) is obsolete (DigiKey), JLC/LCSC have none in stock,
they cannot be read in the dark without a backlight, and the enclosure window would change. E-paper
is too slow for a live weight; segment LCDs need custom glass.

## 6. Price review (2026-12-04)

| Block | Finding | Decision |
|---|---|---|
| MCU | C3-WROOM-02 is the only in-stock Espressif module without X-ray | keep |
| Charger | BQ24072 = BQ24073 except OUT tracking (TI SLUS810) | rev. C1: BQ24072 (−5.8 USD/order); **rev. C3: BQ24073** (brown-out case, §7 #7) |
| Fuel gauge | CW2015 cheaper but profile secret | keep MAX17048 |
| LDO | basic LDOs: XC6206 200 mA, HT7533 100 mA, AMS1117 1.1 V dropout – none fits the C3's 345 mA peaks | keep RT9080 (extended) |
| 32 kHz crystal | basic part Q13FC13500004 C32346 exists | use it, −3.1 USD fee |
| JST-PH 2.0 | no basic SMD part; EREMIT cells ship with a mating plug | through-hole side-entry S2B-PH-K-S (the top-entry B2B does not fit under the z 12.1 ceiling with a plug), hand-soldered: −3.4 USD |
| Slide switch | no basic part; the SS12D00G2 is vertical (lever up, QA #5) | right-angle THT SK12D07VG5, hand-soldered: no fee; lever protrudes ≈ 2.7–4 mm (rev. C5) |
| USB-C, ESD, HX711, protection | no basic alternatives | keep |
| Quantity | components scale, fees do not | 3 assembled boards for 2–3 scales: ≈ 70–73 USD; 5: ≈ 89–92 USD (rev. C4) |
| ISET | 3.6 k is extended, 3.9 k preferred extended | 3.3 k basic → 270 mA (rev. C4) |
| Cell temperature | no basic NTC at JLC | NTC C77131 extended, +3.1 USD/order, for charging safety on a hot machine (rev. C4) |
| Shipping | DHL Express 23.21 USD in the B quote | pick a slower option at checkout |

## 7. Independent QA review (2026-12-04) and rev. C2

An automated reviewer checked rev. C1 against the datasheets, the variant A/B sources, the firmware and the
GaggiMate source without being given the expected answers. Findings and how rev. C2 resolves them:

| # | Severity | Finding | Rev. C2 |
|---|---|---|---|
| 1 | BLOCKER | PGOOD straight to GPIO5: pulled up to VSYS (4.2–4.5 V) in variant A, above the C3's 3.6 V; also back-feeds the off 3V3 rail (≈ 35 µA) | use variant A's USB_PRESENT divider (§2) |
| 2 | MAJOR | switch sense to GPIO20 unspecified (switch common is at VSYS) | variant A inverter Q8 (§2) |
| 3 | MAJOR | GaggiMate's NimBLE client accepts a connection-update request but always sets its own 30–50 ms; a tight scale link may cost the machine link | take 30–50 ms as given, keep the 50 ms weight notifications unchanged (protocol unchanged); battery estimate corrected (§7.1) |
| 4 | MAJOR | firmware port larger than stated: light sleep / 32 kHz / BLE low-power clock need an ESP-IDF build (not the precompiled Arduino core); HX711 task pinned to core 1, `ext1` wake, 60 µs interrupt lock and 800 kHz I2C must change for the single-core C3 | firmware plan: ESP-IDF (or Arduino as IDF component / custom sdkconfig) build; dev board decision §7.2 |
| 5 | MAJOR | SS12D00G2 is a vertical switch: lever points up (z ≈ 11.8), collides with touch pocket / display clamp | right-angle switch (§7.2) |
| 6 | MAJOR | JST-PH tongue: top entry exceeds the ceiling; side entry + plug needs ≈ 8–10 mm, only ≈ 8.8 mm free | side-entry only, verified in CAD in stage 3; fallback: socket at the side of the cell or pads only |
| 7 | MINOR | BQ24072 with USB and a cell < 3.2 V: OUT 3.3–3.5 V, minus DPPM and LDO dropout → 3V3 ≈ 2.9–3.1 V during radio peaks (C3 min. 3.0 V) – exactly the auto-on case | BQ24073 (fixed 4.4 V), +1.16 USD/board, no extra fee (§7.2); firmware cut-off raised to ≈ 3.45–3.5 V under load for the LDO chain |
| 8 | MINOR | MAX17048 ALRT on GPIO21 (U0TXD) | ALRT unconnected, firmware polls (§2) |
| 9 | MINOR | quiescent currents understated | OFF ≈ 15–18 µA typ. (≈ 25 µA worst), deep sleep with switch ON ≈ 40–50 µA (§7.1) |
| 10 | MINOR | 3.6 k ISET is extended (+3.09); top-view LED hardly visible through the USB opening; JST sockets not budgeted | basic ISET value; top-view 0603 LED under a small light hole/lightguide in the lid (enclosure stage); sockets ≈ 0.10 €/pc hand-soldered |
| 11 | MINOR | no free pin for CE / ISET_HI (features of variant A lost) | CE on a freed UART pin (rev. C4: GPIO20, §8 #2); ISET_HI dropped (solder jumper instead) |
| 12 | MINOR | 494 mA ≈ 0.9 W next to the load cell; antenna clearance "≥ 5 mm" too optimistic, right edge crowded (USB, switch, touch) | 247 mA default (rev. C4: 270 mA, ISET 3.3 k basic), NTC (rev. C4: on-board + pads); antenna placement per Espressif WROOM-02 guidelines in stage 3, preferably the rear/left-rear corner away from USB and switch |
| 13 | MINOR | table still named BQ24073 while C1 decided BQ24072 | resolved by §7.2; remaining BQ24072 mentions in §3/§6 fixed in rev. C4 (§8 #4) |
| – | NOTE | CHG blinks at 2 Hz on a timer fault; RATE pull-up 100 k; D+/D− series resistors; BOOT/EN pads reachable for recovery | adopted (§2, stage 2) |

Confirmed by the review: BQ24072/73 pin compatibility and absence of SYSOFF; ESP32-C3 wake pins,
strapping levels, crystal and USB pins; I2C addresses; XB5353A in series with a cell PCM; GaggiMate
grace period 1.5 s; the cost sums.

### 7.1 Corrected battery-life estimate

The scale is connected to GaggiMate whenever both are on, so "on, not connected" hardly occurs:
on ≈ 4–6 mA (connected at 30–50 ms; optimistic, see §8 #9) + HX711 + OLED; example day ≈ 9 mAh →
**≈ 3.5 months per 1000 mAh if the whole capacity is used**, ≈ 2–2.5 months with the optional
20–80 % charge limit and the 3.45–3.5 V cut-off (≈ 55–65 % usable, §8 #9); rev. C1 said 5. Deep sleep with the switch ON ≈ 40–50 µA (≈ 1.2 mAh/day, included);
switch OFF ≈ 15–25 µA → years in storage.

### 7.2 Open decisions (user)

| Decision | Recommendation | Cost |
|---|---|---|
| Charger BQ24073 instead of BQ24072 | yes: removes the brown-out case on USB plug-in with an empty cell; it is the reviewed variant A part | +1.16 USD/board, same fee |
| ESP32-C3-DevKitC-02 (same WROOM-02 module) for the firmware port before the boards arrive | yes: the ESP-IDF power-management port, BLE light sleep and the real currents can be developed and measured in parallel to the PCB stages | ≈ 10 € |
| Slide switch | SMD side-actuated (e.g. MSK12C02G20, 2 mm lever) assembled by JLC + printed lever extension; alternative: right-angle THT switch hand-soldered (no fee, needs sourcing) | SMD: +3.2 USD/order |

**User's answers (rev. C3):** BQ24073 – yes; dev board – no; switch – hand-soldered THT
(SK12D07VG5). Cost estimate rev. C3: **≈ 85 USD for 5 assembled boards, ≈ 68 USD for 3**
(before shipping/VAT); rev. C4 (NTC, BQ24073 price): ≈ 89–92 / ≈ 70–73 USD (§3). The real number
comes from the JLC quote in stage 4.

## 8. Independent QA review, round 2 (2026-12-04) and rev. C4

A new automated reviewer checked rev. C3 (datasheets, ESP-IDF docs, live JLC API, variant A/B sources,
enclosure coordinates) without being given the expected answers. No BLOCKER.

| # | Severity | Finding | Rev. C4 |
|---|---|---|---|
| 1 | MAJOR | USB_PRESENT 1 M / 2 M cannot wake the C3: ESP-IDF enables a ≈ 45 k internal pull-down on a high-level deep-sleep wake pin by default → ≈ 0.19 V | 10 k / 33 k divider (≥ 2.82 V at VSYS 4.3 V even with the pull-down, current only on USB), firmware disables the automatic resistors (§2) |
| 2 | MAJOR | CE on GPIO21 = U0TXD toggles with every ROM/bootloader/console output → restarts the charge cycle and the safety timers | CE → GPIO20 (U0RXD, input for the ROM) with 10 k pull-down (rev. C5: 3.3 k, §9 M1); SW_SENSE → GPIO21 through 10 k (§2) |
| 3 | MAJOR | no cell-temperature protection (TS fixed 10 k) on a hot espresso machine | on-board NTC C77131 at TS + pads for a wired NTC by solder jumper, +3.1 USD/order (§1, §2) |
| 4 | MAJOR | §7 claimed fixes not done in the text: BQ24072 still in §3/§6, "OFF ≈ 12 µA" in §1, "5 months" in §5; 3.9 k is preferred extended, not basic | §1, §3, §5, §6 corrected; ISET 3.3 k basic C25890 → 270 mA, jumper + 4.7 k basic → 459 mA (§2) |
| 5 | MINOR | THT leads (switch, PH) against the base floor: only 1.1 mm below the board | leads cut ≤ 0.6 mm + pockets in the base (§4, stage 5) |
| 6 | MINOR | switch top at z ≈ 8.4, 0.3 mm under the display clamp; the two LCSC numbers are different vendors/bodies; protrusion stated inconsistently | one vendor (HX C5149834), footprint from its drawing, outside y 31.5–48.5; ≈ 2.7 mm protrusion everywhere (§0, §1, §4) |
| 7 | MINOR | PH socket: B2B (top entry) cannot fit; strip behind the clamp ≈ 8.8 mm < mated plug along y | S2B side entry only, entry along x, CAD check as the stage-3 entry gate (§4, §6) |
| 8 | MINOR | PH and pads in parallel: two cells would equalise with unlimited current | silkscreen "connect ONE cell only" + assembly note (§1) |
| 9 | MINOR | battery life overstated: 20–80 % limit + 3.45–3.5 V cut-off leave ≈ 55–65 % usable; 4–6 mA connected is optimistic | range ≈ 2–3.5 months (§5, §7.1) |
| 10 | MINOR | 32 kHz crystal C32346 has CL 12.5 pF; 12 pF caps give ≈ 9 pF | 2 × 20 pF basic C1554; Espressif guideline circuit; firmware checks the clock source (§2) |
| 11 | MINOR | QA #12's rear corner puts the antenna under the display board, near the cell, plate and load cell | front vs. rear edge compared in stage 3, away from the touch electrodes (§4) |
| 12 | NOTE | firmware: hold CE and HX711 SCK levels in light sleep (GPIO isolation); HX711 settling after power-up limits duty-cycled sampling; never set MAX17048 EnSleep | firmware port checklist (stage 6) |
| 13 | NOTE | carry over from A/B: residual ≈ 2.4 µA gate path after an XB5353A trip (accepted risk R10); "plug in USB once after connecting a cell" (XB5353A first connection); TMR not specified; USBLC6 VBUS pin; test pads and 3V3 measurement jumper | TMR 68 k with margin check, USBLC6 VBUS → 3V3, test pads + jumper (§2); the two notes go into the assembly sheet |

Confirmed by round 2: BQ24073 OUT 4.4 V fixed, no SYSOFF, OVP 6.6 V, 28 V abs. max, 2 Hz fault
blink, 4.3/6.5 µA sleep current, K_ISET 890, EN1 = USB500; WROOM-02 pins (32 k on GPIO0/1, USB on
18/19, strapping levels, 15 usable GPIOs all assigned, 3.0–3.6 V); no back-feeding into an off 3V3;
MAX17048 400 kHz and no unwanted sleep; brown-out margin of the chain with a 3.45–3.5 V cut-off;
OFF current 15–25 µA; part prices and the C3 cost sums; GaggiMate grace period 1.5 s.

Still open (checked in stage 2 against the datasheets): RT9080 EN levels / abs. max, internal reset
pull state of GPIO20, HX711 RATE internal pull, SK12D07VG5 lever height and lead length, the
loading fee of preferred-extended parts under Economic PCBA (stage-4 quote), GaggiMate's
connection-interval handling in its scale library.

## 9. Independent QA review, round 3 (2026-12-04) and rev. C5

A third automated reviewer checked rev. C4 from scratch (ESP32-C3 datasheet v2.5, TI SLUS810N, live JLC API).
No BLOCKER, one MAJOR.

| # | Severity | Finding | Rev. C5 |
|---|---|---|---|
| M1 | MAJOR | CE 10 k pull-down against the U0RXD weak pull-up (45 k, on after reset): 0.60 V, BQ VIL is 0.4 V → CE undefined after every reset | 3.3 k basic → 0.22 V; firmware releases GPIO20 from UART0 and holds it in deep sleep (§2) |
| m1 | MINOR | TS fault is not visible: CHG stays low ("charging") while charging is paused | documented; firmware checks MAX17048 CRATE and shows it (§2) |
| m2 | MINOR | on-board NTC sees the BQ24073's 0.55–0.8 W rather than the cell | NTC far from the BQ, slot / thermal gap; wired NTC as fallback default after the first test (§4) |
| m3 | MINOR | SK12D07VG5 dimensions unconfirmed: JLC lists "lever length 6 mm", LCSC "8.7 × 4.7 mm, 4.7 mm, 9.4 mm"; with the 2.0 mm wall a 6 mm lever protrudes ≈ 3.7–4 mm, and which body side stands vertical decides z-top | dimensions from the HX vendor drawing before the footprint is drawn (stage 2) and checked in CAD (stage 3); protrusion ≈ 2.7–4 mm, all ≥ the user's "more than today" |
| m4 | MINOR | CHIP_EN circuit unspecified; RC alone may not reset on fast power cycles of the LDO | 10 k / 1 µF + discharge diode 1N4148W basic C81598 to 3V3 (§2) |
| m5 | MINOR | inconsistencies: MAX17048 "≈ 2.5 USD" (§1), deep sleep "≈ 25 µA" (§5), "≤ 15 ms" BLE plan (§5), LED "no extra hole" (§4), "247 mA" (§7 #12) | all corrected |
| N | NOTE | USB_PRESENT ≥ 2.82 V at VSYS 4.3 V; console to USB Serial/JTAG; precharge timer (41 min min) may fault on a cell at the 2.4 V cut-off – re-plug clears it; 459 mA option is ≈ 430 mA in practice (USB500); no VBUS TVS = accepted risk; JST-PH plug polarity varies by vendor; board 1.0 mm; HX711 0.51 USD | §2, §3, §4 updated; precharge and PH polarity go into the assembly sheet |

Assembly-sheet notes collected so far (stage 4): connect ONE cell only (PH or pads); after connecting
a cell plug in USB once (XB5353A first connection); check the PH plug polarity of the cell against the
silkscreen (a reversed plug does no harm, the scale just stays dead); check which lever position of
the SK12D07VG5 connects pin 2 to pin 1 (ON) on a real part before the enclosure label is made; check the
polarised SMD parts (D1 LED, D2 BAV70, D3 1N4148W) in JLC's placement preview (stage 4); after a
short or an overcurrent trip of the XB5353A the scale stays dead (charger + gauge keep VM high) until
USB is plugged in once; a deeply discharged cell may hit
the precharge timer – unplug and re-plug USB; cut THT leads to ≤ 1.0 mm (enclosure v25 has 1.5 mm floor pockets); solder the 4 USB-C shell legs (§3).

Confirmed by round 3 from sources: BQ24073 OUT, K_ISET, K_TMR (6.8 h worst / 9.1 h typ with 68 k),
timer slow-down in DPPM, sleep current, CHG blink, TS thresholds (0–50 °C window with C77131);
C3 GPIO2 strapping, VIH, 45 k pulls; basic/extended class and price of every named LCSC part; the cost
sums (8.54 per board; 88.6–91.7 / 69.9–73.0 USD; rev. C6 recount with live prices ≈ 8.6).

## 10. Independent QA review, round 4 (2026-12-04) and rev. C6

A fourth automated reviewer checked rev. C5 from scratch (TI SLUS810N, ESP32-C3 datasheet v2.5, Richtek
DS9080-09, live JLC API). No BLOCKER; the two MAJOR findings are a firmware rule and a cost risk.

| # | Severity | Finding | Rev. C6 |
|---|---|---|---|
| M1 | MAJOR | CE held high in deep sleep with USB present, then USB unplugged: nothing wakes the chip, CE stays high into the pull-down → ≈ 1 mA from the cell (≈ 6 weeks per 1000 mAh) | firmware rule in §2: CE high in deep sleep only with GPIO5 armed to wake on LOW |
| M2 | MAJOR | Economic PCBA for the module is an inference; cost stated as fixed | risk line (+≈ 50 USD) and stage-4 gate 1 in §3 |
| m1 | MINOR | GPIO20/21 internal pull-ups (on after reset) cost 60–75 µA each in deep sleep; GPIO21 as UART TX drives 0.33 mA into Q4 while the switch is ON | firmware rules in §2 |
| m2 | MINOR | USB-C shell legs (4 THT) left unsoldered by JLC, not budgeted | named C2765186, assembly-sheet note (§3, §9) |
| m3 | MINOR | text inconsistencies (2.88 vs 2.82 V, "rev. C4" headings, a doubled phrase, lever length, per-board sum, LED "visible while off" and its supply) | corrected (§0, §1, §2, §3, §8) |
| m4 | MINOR | USB_PRESENT can read ≈ 2.3 V while USB is present (weak source, VSYS sags towards VBAT) | firmware debounces and cross-checks (§2) |
| N | NOTE | RT9080 data now verified (DS9080-09: EN on ≥ 0.9 V, off ≤ 0.4 V, abs. max 6.5 V, IQ 2/4 µA, dropout 0.31/0.53 V at 600 mA, 80 Ω output discharge → 3V3 collapses in a few ms (τ ≈ 3 ms with ≈ 35 µF; D3 tracks 3V3 either way)); ILIM/TD/EN2 not stated; switch network ≈ 10 µA in deep sleep (within the 40–50 µA estimate); CE margin relied on the typical 45 k; back-feed via GPIO5 with the 3V3 jumper open | §2: fixed pins stated, CE pull-down 2.2 k (0.31 V even at 22 k), test instruction for the jumper |

Verified by round 4: BQ24073 thresholds and 285 k internal pull-downs, charge currents, timers, TS
window, sleep current, CHG behaviour in a TS fault, OUT range; ESP32-C3 VIH, pulls, reset states;
MAX17048 sleep needs EnSleep; no back-feed into an off 3V3 with the jumper bridged; CHIP_EN diode
reverse-biased in operation; JLC classes and prices of every named part; fee totals.

## 11. Independent QA review, round 5 (2026-12-04) and rev. C7

A fifth automated reviewer checked rev. C6 **and the first schematic** (`pcb/design_c/circuit.py`, KiCad
netlist) with its own netlist parser and the primary datasheets. **No BLOCKER, no MAJOR.**

Verified: netlist = circuit.py (93 parts, every footprint and pin); WROOM-02 footprint pad layout and
EPAD against datasheet v1.7; RT9080 (Richtek DS9080-09) pinout and footprint; BQ24073, MAX17048 pins
and rules; ESP32-C3 reset states of GPIO8/20/21; polarity of D1/D2/D3, FETs, S8550, USBLC6; JLC class
and price of all 38 LCSC numbers; currents per operating state (switch OFF ≈ 16 µA typ / 20 µA worst;
deep sleep switch ON consistent with 40–50 µA; USB: 102 µA divider, EN1 3.26 V, LDO EN ≈ 3.5 V); no
back-feed into an off 3V3 with JP3 bridged.

| # | Severity | Finding | Rev. C7 |
|---|---|---|---|
| 1 | MINOR | RT9080 EN data in circuit.py taken from a clone sheet (VIH 2 V, abs. max 6 V) while §10 uses Richtek values | circuit.py and the check use Richtek DS9080-09 (on ≥ 0.9 V, off ≤ 0.4 V, abs. max 6.5 V) |
| 2 | MINOR | fuel gauge measures behind Q2 + XB5353A (≈ 25–40 mV at charge current) | accepted, firmware filters (§2); a Kelvin line from BAT_P would need a reverse-cell re-check |
| N | NOTE | 3V3 shutdown 10–22 ms after unplug with switch OFF; MAX17048 note 6 (shutdown after 2.5 s bus low); NTC B25/50 3380 K vs 3434 K; GPIO2 harmless; check polarised parts in JLC preview; "≈ 2 ms" optimistic | §1, §2, §9, §10 updated; NTC check uses 3380 K (0.2–51 °C) |

Still assumed (checked at the latest when the parts are in hand / in stage 3): XB5353A pinout (taken
from variant B, which was reviewed), SK12D07VG5 dimensions (HX drawing read by the author: 8.7 × 4.4 ×
4.7 mm, lever 2 × 2 × 5 mm, pins 2.0 mm, tabs 8.3 mm) and its ON direction, the C3 pull-up minimum.

## 12. Independent QA review, round 6 (2026-12-04) and rev. C8 – loop closed

A sixth automated reviewer checked rev. C7 and the schematic. **No BLOCKER, no MAJOR** (as in round 5). Now
verified from primary sources: XB5353A pinout and fig. 1 values (XySemi REV0.4); SK12D07VG5 drawing
(body 8.7 × 4.4 × 4.7 mm, lever 2 × 2 × 5 mm, 2 mm travel, pins 2.0 mm, tabs 8.3 mm) against the
footprint; netlist = circuit.py (own parser); JLC classes; GPIO5 has no reset pull-up.

| # | Severity | Finding | Rev. C8 |
|---|---|---|---|
| 1 | MINOR | XB5353A overcurrent/short trip does not clear by itself (charger + gauge 10–30 µA keep VM above the release level); only USB clears it | assembly sheet / user note (§9) |
| 2 | MINOR | §4 switch body "8.7 × 4.7 mm" | corrected to 8.7 × 4.4 mm, 4.7 mm high, lever data added (§4) |
| N | NOTE | switch pin numbers are our convention (drawing shows only "middle = common"), ON direction on a real part; MAX17048 note-6 remark had no basis; GPIO5 wake-on-LOW needs the internal resistors off – else USB_PRESENT ≈ 1.3 V and LDO_EN ≈ 0.85 V (undefined band) → explicit firmware test; overcharge margin BQ 4.23 V max vs XB 4.25 V min (only ends a charge early); HX711 RATE internal pull-down unverified – measure, R33 may stay unfitted | §2/§4/§9 updated; firmware checklist below |

**QA loop result:** rounds 5 and 6 found nothing above MINOR; all MINOR items are resolved in the text
or as assembly / firmware rules. The concept is closed at rev. C8; further checks continue on the
schematic (stage 2) and the layout (stage 3).

Firmware port checklist collected from §7–§12 (stage 6): ESP-IDF build with power management and the
32 kHz crystal (verify the RTC clock source); console on USB Serial/JTAG, bootloader UART log off;
GPIO20 released from UART0, pulls off, held in deep sleep; GPIO21 as input, pulls off; GPIO5 wake on
HIGH while USB is absent, on LOW while CE is held high with USB present, `ESP_SLEEP_GPIO_ENABLE_INTERNAL_RESISTORS`
off – test both wake cases on the first board; no flash writes while SW_SENSE reads OFF; never set
MAX17048 EnSleep; filter the displayed percentage; detect TS pauses via CRATE; hold CE and HX711 SCK
levels in light sleep; HX711 settling after power-up; I2C ≤ 400 kHz.
