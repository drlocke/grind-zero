// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "Buttons.h"

#include <Arduino.h>

#include <driver/gpio.h>
#include <soc/soc_caps.h>
#if SOC_PM_SUPPORT_EXT_WAKEUP
#include <driver/rtc_io.h>
#endif

#include "Config.h"

namespace {
const uint32_t DEBOUNCE_MS = 25;
}

void Buttons::begin() {
    // After deep sleep the keys are still set up for the wake-up.
#if SOC_PM_SUPPORT_EXT_WAKEUP
    rtc_gpio_deinit((gpio_num_t)PIN_BTN_TARE);
    rtc_gpio_deinit((gpio_num_t)PIN_BTN_POWER);
#else  // ESP32-C3: GPIO wake-up, the pads may still be held
    gpio_hold_dis((gpio_num_t)PIN_BTN_TARE);
    gpio_hold_dis((gpio_num_t)PIN_BTN_POWER);
#endif
    pinMode(PIN_BTN_TARE, INPUT_PULLDOWN);
    pinMode(PIN_BTN_POWER, INPUT_PULLDOWN);
    // Start from the real key state: a key held since the wake-up touch is "down" right
    // away (no debounce edge) and stays locked until it is released.
    const uint32_t now = millis();
    tare_.raw = tare_.down = digitalRead(PIN_BTN_TARE);
    power_.raw = power_.down = digitalRead(PIN_BTN_POWER);
    tare_.changedMs = power_.changedMs = now;
    tare_.consumed = power_.consumed = true;
    lockedUntilRelease_ = tare_.down || power_.down;
    lastTare_ = lastPower_ = now;
}

bool Buttons::update(Key &k, bool level, uint32_t now) {
    if (level != k.raw) {
        k.raw = level;
        k.changedMs = now;
    }
    if (k.down != k.raw && now - k.changedMs >= DEBOUNCE_MS) {
        k.down = k.raw;
        if (k.down) {
            k.downMs = now;
            k.consumed = false;
        }
        return true;
    }
    return false;
}

Buttons::Event Buttons::poll(uint32_t now) {
    const bool tChanged = update(tare_, digitalRead(PIN_BTN_TARE), now);
    const bool pChanged = update(power_, digitalRead(PIN_BTN_POWER), now);

    if (tChanged) lastTare_ = now;
    if (pChanged) lastPower_ = now;

    if (lockedUntilRelease_) {  // ignore the touch that woke us up
        if (!tare_.down && !power_.down && !tare_.raw && !power_.raw) lockedUntilRelease_ = false;
        return NONE;
    }

    // combo: both keys down at the same time -> no single actions any more
    if (tare_.down && power_.down) {
        tare_.consumed = power_.consumed = true;
        const uint32_t since = tare_.downMs > power_.downMs ? tare_.downMs : power_.downMs;
        if (!comboFired_ && now - since >= BOTH_HOLD_MS) {
            comboFired_ = true;
            return BOTH_HOLD;
        }
        return NONE;
    }
    if (!tare_.down && !power_.down) comboFired_ = false;

    if (tChanged && !tare_.down && !tare_.consumed) return TARE_TAP;
    if (pChanged && !power_.down && !power_.consumed) return POWER_TAP;

    if (tare_.down && !tare_.consumed && now - tare_.downMs >= TARE_HOLD_MS) {
        tare_.consumed = true;
        return TARE_HOLD;
    }
    if (power_.down && !power_.consumed && now - power_.downMs >= POWER_HOLD_MS) {
        power_.consumed = true;
        return POWER_HOLD;
    }
    return NONE;
}

float Buttons::powerHoldProgress(uint32_t now) const {
    if (!power_.down || power_.consumed || tare_.down) return 0;
    const uint32_t held = now - power_.downMs;
    if (held < 250) return 0;  // a normal tap shows nothing
    const float p = (held - 250) / (float)(POWER_HOLD_MS - 250);
    return p > 1 ? 1 : p;
}
