// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Board pins and product constants. The SuperMini/XIAO pins match the WeighMyBru² wiring
// of the provisional build (firmware/README.md), the board C pins come from
// pcb/design_c/circuit.py (docs/VARIANT_C_CONCEPT.md, section 2).
#pragma once

#define GZ_FW_VERSION "1.2.1"
#define GZ_BASE_VERSION "WeighMyBru2 2.2.1"

#ifdef GZ_BOARD_C
// --- pins of board C (ESP32-C3-WROOM-02) -----------------------------------
// GPIO0/1 carry the 32 kHz crystal, GPIO2 is a strapping pin with a pull-up: only drive it after boot.
#define PIN_HX711_RATE 2  // HIGH = 80 SPS, LOW = 10 SPS
#define PIN_HX711_DOUT 6
#define PIN_HX711_SCK 7
// Touch keys, active HIGH; both pins can wake the chip. In the flat2 enclosure the board lies component side down, so each
// key sits next to the other key's pads: "T" goes to J7 (printed PWR), "P" to J6 (printed TARE). 0 = as printed on the board.
#ifndef GZ_KEYS_SWAPPED
#define GZ_KEYS_SWAPPED 1
#endif
#if GZ_KEYS_SWAPPED
#define PIN_BTN_TARE 4    // J7
#define PIN_BTN_POWER 3   // J6 (timer / sleep / wake)
#else
#define PIN_BTN_TARE 3    // J6
#define PIN_BTN_POWER 4   // J7
#endif
#define PIN_USB_PRESENT 5 // divider from USB_ON, HIGH = USB power
#define PIN_I2C_SDA 8     // OLED + MAX17048
#define PIN_I2C_SCL 9
#define PIN_CHG 10        // BQ24073 CHG, LOW = charging
#define PIN_CHARGER_CE 20 // external 2.2k pull-down = charging enabled; never driven here
#define PIN_SW_SENSE 21   // LOW = slide switch ON
#define PIN_RGB_LED -1
#define MAX17048_ADDR 0x36
#define I2C_HZ 400000     // MAX17048 limit
// Charge time estimate until the fuel gauge has measured a rate. JP1 ("800mAh+") bridged:
// 459 mA programmed, about 400 mA into the cell next to the running scale; JP1 open: 270.
#ifndef GZ_CELL_MAH
#define GZ_CELL_MAH 1000
#endif
#ifndef GZ_CHARGE_MA
#define GZ_CHARGE_MA 400
#endif
#ifndef GZ_DISPLAY_FLIP
#define GZ_DISPLAY_FLIP 0 // flat enclosure: display pins on the left
#endif
#else
// --- pins (SuperMini HW-747 and XIAO ESP32S3 use the same GPIO numbers) ----
#define PIN_HX711_DOUT 5
#define PIN_HX711_SCK 6
// Touch keys TTP223, active HIGH. 1 = the two keys exchanged.
#ifndef GZ_KEYS_SWAPPED
#define GZ_KEYS_SWAPPED 0
#endif
#if GZ_KEYS_SWAPPED
#define PIN_BTN_TARE 3
#define PIN_BTN_POWER 4
#else
#define PIN_BTN_TARE 4
#define PIN_BTN_POWER 3   // timer / sleep / wake
#endif
#define PIN_BATTERY 7     // 100k/100k divider from the switched battery
#define PIN_I2C_SDA 8
#define PIN_I2C_SCL 9
#ifndef PIN_RGB_LED
#define PIN_RGB_LED 48    // SuperMini WS2812 (switched off at boot)
#endif
#define I2C_HZ 800000  // SSD1306 is rated 400 kHz but these modules run fine faster
#endif

// Shown by "info"; tools/package_release.py looks for it in the finished file.
#define GZ_STR_(x) #x
#define GZ_STR(x) GZ_STR_(x)
#define GZ_KEYS_INFO "keys: T=GPIO" GZ_STR(PIN_BTN_TARE) " P=GPIO" GZ_STR(PIN_BTN_POWER)

// --- display -------------------------------------------------------------
#ifndef GZ_DISPLAY_FLIP
#define GZ_DISPLAY_FLIP 1  // 1 = display mounted upside down (rotate 180 deg)
#endif
#define OLED_ADDR 0x3C

// --- Bluetooth -----------------------------------------------------------
// GaggiMate and Gaggiuino (esp-arduino-ble-scales, driver "weighmybru") only accept devices
// whose advertised name STARTS WITH "WeighMyBru". Keep that prefix.
#ifndef BLE_NAME
#define BLE_NAME "WeighMyBru GRIND ZERO"
#endif

// --- battery -------------------------------------------------------------
#define BATT_DIVIDER 2.0f
#define BATT_LOW_PCT 15
#define BATT_CRIT_PCT 5
#define BATT_CUTOFF_V 3.30f      // protective shutdown (cell has no protection IC)
#define BATT_BOOT_MIN_V 3.35f    // refuse to start below this
#define BATT_DEFAULT_PCT_PER_H 10.0f  // first guess until the drain rate is learned

// --- calibration default (used only if NVS holds none) ----------------------
#define DEFAULT_CAL_FACTOR 4195.712891f
