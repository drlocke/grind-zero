// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "Battery.h"

#include <HWCDC.h>
#include <driver/gpio.h>
#include <Preferences.h>
#ifdef GZ_BOARD_C
#include <Wire.h>
#endif

#include "Config.h"

namespace {
// LiPo open circuit voltage -> state of charge (typical curve, light load).
const float OCV_V[] = {3.30f, 3.50f, 3.60f, 3.68f, 3.74f, 3.78f, 3.82f, 3.87f, 3.93f, 4.00f, 4.08f, 4.18f};
const int OCV_P[] = {0, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100};
const int OCV_N = sizeof(OCV_P) / sizeof(OCV_P[0]);
const uint32_t EMPTY_CONFIRM_MS = 15000;
const uint32_t LEARN_MIN_S = 600;  // >= 10 min awake ...
const float LEARN_MIN_DROP = 4;    // ... and >= 4 % used before a rate is computed
}  // namespace

// Awake seconds survive deep sleep in RTC memory (lost when the slide switch is off,
// therefore also stored in NVS by persist()).
RTC_DATA_ATTR static uint32_t rtcAwakeS = 0;
RTC_DATA_ATTR static bool rtcValid = false;

int Battery::socFromVolts(float v) {
    if (v <= OCV_V[0]) return 0;
    if (v >= OCV_V[OCV_N - 1]) return 100;
    for (int i = 1; i < OCV_N; ++i) {
        if (v < OCV_V[i]) {
            const float f = (v - OCV_V[i - 1]) / (OCV_V[i] - OCV_V[i - 1]);
            return (int)lroundf(OCV_P[i - 1] + f * (OCV_P[i] - OCV_P[i - 1]));
        }
    }
    return 100;
}

#ifdef GZ_BOARD_C
// MAX17048 fuel gauge. Registers are 16 bit, MSB first. EnSleep is never set (concept, section 2).
static bool gaugeRead(uint8_t reg, uint16_t &v) {
    Wire.beginTransmission(MAX17048_ADDR);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0) return false;
    if (Wire.requestFrom((uint8_t)MAX17048_ADDR, (uint8_t)2) != 2) return false;
    v = (uint16_t)Wire.read() << 8;
    v |= (uint16_t)Wire.read();
    return true;
}

float Battery::readVolts() {
    uint16_t v;
    return gaugeRead(0x02, v) ? v * 78.125e-6f : 0;  // VCELL
}

int Battery::readPercent(float volts) {
    uint16_t v;
    if (volts < 2.5f || !gaugeRead(0x04, v)) return socFromVolts(volts);  // SOC, 1/256 %
    return constrain((int)lroundf(v / 256.0f), 0, 100);
}

// A weak USB source can pull USB_PRESENT below the threshold for a moment, so it only
// counts as unplugged after more than 1 s; a USB host is certain proof of USB power.
bool Battery::readUsb() {
    const uint32_t now = millis();
    if (digitalRead(PIN_USB_PRESENT) || HWCDC::isPlugged()) {
        usbSeenMs_ = now;
        return true;
    }
    return usb_ && now - usbSeenMs_ < 1500;
}

// Slide switch OFF without USB: 3V3 is about to vanish, so no flash writes any more.
bool Battery::writesAllowed() const {
    return digitalRead(PIN_SW_SENSE) == LOW || digitalRead(PIN_USB_PRESENT) == HIGH;
}

namespace {
const float CV_START_PCT = 80;          // above this the charge current falls (constant voltage)
const float TERM_FRACTION = 0.1f;       // the BQ24073 stops at 10 % of the charge current
const uint32_t RATE_VALID_MS = 180000;  // the gauge needs minutes to settle its rate
const uint32_t PAUSE_CHECK_MS = 600000;
}  // namespace

void Battery::updateCharge(uint32_t now) {
    charging_ = usb_ && digitalRead(PIN_CHG) == LOW;
    full_ = usb_ && !charging_ && volts_ > 4.1f;
    uint16_t v;
    if (gaugeRead(0x16, v)) gaugeRate_ = (int16_t)v * 0.208f;  // CRATE
    if (!charging_) {
        chargeSinceMs_ = 0;
        return;
    }
    if (!chargeSinceMs_) {
        chargeSinceMs_ = now ? now : 1;
        ccRate_ = 100.0f * GZ_CHARGE_MA / GZ_CELL_MAH;
    }
    // Replace the nominal rate by the measured one, slowly (~1 min), within sane limits.
    if (now - chargeSinceMs_ > RATE_VALID_MS && pct_ < CV_START_PCT - 2 && gaugeRate_ > 8 && gaugeRate_ < 80)
        ccRate_ += (gaugeRate_ - ccRate_) / 60.0f;
}

// Constant current up to CV_START_PCT, then an exponentially falling current that ends at
// TERM_FRACTION of it.
int Battery::minutesToFull() const {
    if (charging_ != 1 || !present() || ccRate_ <= 0) return -1;
    // CHG also stays low while charging is paused by the temperature input: no time then.
    if (millis() - chargeSinceMs_ > PAUSE_CHECK_MS && pct_ < 90 && gaugeRate_ < 1) return -1;
    const float tau = (100 - CV_START_PCT) / (ccRate_ * (1 - TERM_FRACTION));  // h
    float h, rate = ccRate_;
    if (pct_ < CV_START_PCT) {
        h = (CV_START_PCT - pct_) / ccRate_;
    } else {
        h = 0;
        rate = ccRate_ - (pct_ - CV_START_PCT) / tau;
    }
    h += tau * logf(fmaxf(rate / (ccRate_ * TERM_FRACTION), 1.0f));
    return (int)lroundf(h * 60);
}
#else
void Battery::updateCharge(uint32_t) {}
int Battery::minutesToFull() const { return -1; }
int Battery::readPercent(float volts) { return socFromVolts(volts); }
bool Battery::readUsb() { return HWCDC::isPlugged(); }
bool Battery::writesAllowed() const { return true; }

float Battery::readVolts() {
    uint32_t mv = 0;
    for (int i = 0; i < 16; ++i) mv += analogReadMilliVolts(PIN_BATTERY);  // eFuse-calibrated
    return ((mv / 16.0f) * BATT_DIVIDER + calMv_) / 1000.0f;
}
#endif

float Battery::rawVolts() { return readVolts(); }

void Battery::begin() {
#ifdef GZ_BOARD_C
    gpio_hold_dis((gpio_num_t)PIN_USB_PRESENT);  // held by the deep-sleep wake-up set-up
    pinMode(PIN_USB_PRESENT, INPUT);
    pinMode(PIN_CHG, INPUT);
    // U0RXD / U0TXD come out of reset with pull-ups. CE stays an input: the external
    // pull-down keeps charging enabled.
    pinMode(PIN_CHARGER_CE, INPUT);
    pinMode(PIN_SW_SENSE, INPUT);
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_HZ);
#else
    analogSetPinAttenuation(PIN_BATTERY, ADC_11db);
#endif
    Preferences p;
    p.begin("gz_batt", true);
    calMv_ = p.getInt("cal_mv", 0);
    rate_ = p.getFloat("rate", 0);
    anchorPct_ = p.getFloat("a_pct", -1);
    anchorAwakeS_ = p.getUInt("a_awake", 0);
    if (!rtcValid) rtcAwakeS = p.getUInt("awake", 0);
    p.end();
    rtcValid = true;
    learned_ = rate_ > 0.1f;
    if (!learned_) rate_ = BATT_DEFAULT_PCT_PER_H;
    usb_ = readUsb();
    volts_ = readVolts();
    pct_ = readPercent(volts_);
    updateCharge(millis());
    lastMs_ = millis();
}

void Battery::loop() {
    const uint32_t now = millis();
    const bool wasUsb = usb_;
    usb_ = readUsb();
    if (now - lastMs_ < 1000 && usb_ == wasUsb) return;  // plugging in / out is handled at once
    lastMs_ = now;
    volts_ = 0.9f * volts_ + 0.1f * readVolts();  // ~10 s time constant
    const int p = readPercent(volts_);
    // Only move the shown percentage by whole steps with a little hysteresis.
    if (abs(p - pct_) >= 2 || p == 0 || p == 100) pct_ = p;
    updateCharge(now);

    if (usb_) {  // charging or bench power: no alarms, no learning
        level_ = Level::OK;
        emptySinceMs_ = 0;
        anchorPct_ = -1;
        return;
    }
    ++rtcAwakeS;

    // alarm level with hysteresis
    switch (level_) {
        case Level::OK:
            if (pct_ <= BATT_LOW_PCT) level_ = Level::LOW_;
            break;
        case Level::LOW_:
            if (pct_ <= BATT_CRIT_PCT) level_ = Level::CRITICAL;
            else if (pct_ >= BATT_LOW_PCT + 3) level_ = Level::OK;
            break;
        case Level::CRITICAL:
            if (pct_ >= BATT_CRIT_PCT + 3) level_ = Level::LOW_;
            break;
        case Level::EMPTY:
            break;
    }
    if (present() && volts_ <= BATT_CUTOFF_V) {
        if (!emptySinceMs_) emptySinceMs_ = now;
        if (now - emptySinceMs_ > EMPTY_CONFIRM_MS) level_ = Level::EMPTY;
    } else {
        emptySinceMs_ = 0;
    }

    // drain-rate learning
    if (anchorPct_ < 0 || pct_ > anchorPct_ + 3) {  // first run or recharged
        anchorPct_ = pct_;
        anchorAwakeS_ = rtcAwakeS;
    } else {
        const uint32_t dt = rtcAwakeS - anchorAwakeS_;
        const float drop = anchorPct_ - pct_;
        if (dt >= LEARN_MIN_S && drop >= LEARN_MIN_DROP) {
            const float r = drop / (dt / 3600.0f);
            rate_ = learned_ ? 0.7f * rate_ + 0.3f * r : r;
            learned_ = true;
            anchorPct_ = pct_;
            anchorAwakeS_ = rtcAwakeS;
            persist();
        }
    }
}

int Battery::minutesLeft() const {
    if (usb_ || !present() || rate_ <= 0.1f) return -1;
    return (int)lroundf(pct_ / rate_ * 60.0f);
}

void Battery::calibrate(float actual) {
    calMv_ = 0;
    const float measured = readVolts();
    calMv_ = (int)lroundf((actual - measured) * 1000.0f);
    volts_ = actual;
    Preferences p;
    p.begin("gz_batt", false);
    p.putInt("cal_mv", calMv_);
    p.end();
}

void Battery::persist() {
    if (!writesAllowed()) return;
    Preferences p;
    p.begin("gz_batt", false);
    if (learned_) p.putFloat("rate", rate_);
    p.putFloat("a_pct", anchorPct_);
    p.putUInt("a_awake", anchorAwakeS_);
    p.putUInt("awake", rtcAwakeS);
    p.end();
}
