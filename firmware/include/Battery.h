// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Battery voltage, state of charge, alarm levels and a runtime forecast.
//
// Forecast: the drain rate (% per hour of awake time) is learned from the
// voltage curve and stored in NVS. Until a rate has been learned a default
// guess is used and the forecast is flagged as "estimated".
#pragma once

#include <Arduino.h>

class Battery {
public:
    enum class Level : uint8_t { OK, LOW_, CRITICAL, EMPTY };

    void begin();
    void loop();                 // samples once per second
    float volts() const { return volts_; }
    int percent() const { return pct_; }
    Level level() const { return level_; }
    bool usb() const { return usb_; }      // USB host attached (readings meaningless then)
    bool present() const { return volts_ > 2.5f; }
    // Charger state: -1 = this board cannot tell, 0 = not charging, 1 = charging.
    int charging() const { return charging_; }
    bool full() const { return full_; }    // on USB, charge finished
    int minutesToFull() const;             // -1 = unknown or not charging
    float chargeRate() const { return gaugeRate_; }  // %/h measured by the fuel gauge
    int minutesLeft() const;               // -1 = unknown
    bool learned() const { return learned_; }
    float ratePctPerHour() const { return rate_; }
    float rawVolts();                      // single fresh reading (boot check)
    void calibrate(float actualVolts);
    void persist();                        // save learning state (before deep sleep)

private:
    static int socFromVolts(float v);
    float readVolts();
    int readPercent(float volts);
    bool readUsb();
    bool writesAllowed() const;            // false: supply may vanish, no flash writes

    float volts_ = 0;
    int pct_ = 0;
    Level level_ = Level::OK;
    bool usb_ = false;
    int charging_ = -1;
    uint32_t usbSeenMs_ = 0;
    bool full_ = false;
    void updateCharge(uint32_t now);
    uint32_t chargeSinceMs_ = 0;           // 0 = not charging
    float gaugeRate_ = 0;
    float ccRate_ = 0;                     // %/h in the constant-current phase
    float rate_ = 0;
    bool learned_ = false;
    int calMv_ = 0;
    uint32_t lastMs_ = 0;
    uint32_t emptySinceMs_ = 0;
    // learning anchor: SoC and accumulated awake seconds at the anchor
    float anchorPct_ = -1;
    uint32_t anchorAwakeS_ = 0;
};
