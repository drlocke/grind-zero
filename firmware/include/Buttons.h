// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Two TTP223 touch keys (active HIGH): TARE and POWER.
//   TARE  tap  -> tare            TARE  hold 0.7 s -> info page
//   POWER tap  -> timer           POWER hold 0.75 s -> sleep (progress bar while held)
//   both  hold 1.2 s -> settings menu
#pragma once

#include <stdint.h>

class Buttons {
public:
    enum Event : uint8_t { NONE, TARE_TAP, TARE_HOLD, POWER_TAP, POWER_HOLD, BOTH_HOLD };
    static const uint32_t TARE_HOLD_MS = 700;
    static const uint32_t POWER_HOLD_MS = 750;
    static const uint32_t BOTH_HOLD_MS = 1200;

    void begin();
    Event poll(uint32_t now);  // one event per call
    bool anyDown() const { return tare_.down || power_.down; }
    // 0..1 while POWER is held towards sleep (for the progress bar), else 0.
    float powerHoldProgress(uint32_t now) const;
    // Last key change; with `powerOnly` the TARE key does not count (it must not wake the scale).
    uint32_t lastActivityMs(bool powerOnly) const {
        return powerOnly || (int32_t)(lastPower_ - lastTare_) > 0 ? lastPower_ : lastTare_;
    }
    uint32_t lastTareMs() const { return lastTare_; }
    bool tareDown() const { return tare_.down || tare_.raw; }
    void consume() { tare_.consumed = power_.consumed = true; }  // no action from keys held now

private:
    struct Key {
        bool down = false;
        bool raw = false;
        uint32_t changedMs = 0;
        uint32_t downMs = 0;
        bool consumed = false;  // hold fired or part of a combo: no tap on release
    };
    bool update(Key &k, bool level, uint32_t now);
    Key tare_, power_;
    bool comboFired_ = false;
    bool lockedUntilRelease_ = false;  // key still held from the wake-up touch
    uint32_t lastTare_ = 0, lastPower_ = 0;
};
