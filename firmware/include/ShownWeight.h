// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Turns the filtered weight into the number on the display. While the weight changes the
// number follows a few times per second. Once the load has been steady for LOCK_MS it locks: then
// only a real change moves it, not the noise, the creep of the load cell or a shaken table
// (the donor scale was rated 0.05 g, so smaller moves carry no information). Pure C++, see
// host/replay_test.cpp.
#pragma once

#include <math.h>
#include <stdint.h>

#include "WeightFilter.h"

class ShownWeight {
public:
    static constexpr float STEP_G = 1.0f;         // from here on: show at once
    static constexpr float MIN_BAND_G = 0.015f;   // smallest move with two decimals
    static constexpr float LOCK_BAND_G = 0.05f;   // change that unlocks a steady number
    static constexpr float ZERO_G = 0.025f;       // a steady load below this reads 0.00
    static const uint32_t MOVING_MS = 120;        // update interval while the weight changes
    static const uint32_t LOCK_MS = 1500;         // steady this long: locked
    static const uint32_t UNLOCK_MS = 200;        // the change must last this long

    float update(const WeightFilter::Out &o, bool twoDecimals, uint32_t now) {
        const float diff = fabsf(o.grams - shown_);
        if (diff >= STEP_G || locked_) steadySince_ = now;
        const float fine = twoDecimals ? MIN_BAND_G : 0.065f;
        if (diff >= STEP_G) {
            set(o.grams, now);
        } else if (locked_) {
            const float band = fmaxf(twoDecimals ? LOCK_BAND_G : 0.08f, 4.0f * o.error);
            if (diff < band) awaySince_ = now;
            if (now - awaySince_ >= UNLOCK_MS) set(o.grams, now);
        } else {
            const float band = fmaxf(fine, 4.0f * o.error);
            if (o.settled && diff >= band && (o.stable || now - movedMs_ >= MOVING_MS)) set(o.grams, now);
            // Steady long enough: take over the averaged value once more, then lock.
            if (!o.stable) steadySince_ = now;
            if (now - steadySince_ >= LOCK_MS) {
                shown_ = o.grams;
                locked_ = true;
                awaySince_ = now;
            }
        }
        if (o.stable && fabsf(shown_) < (twoDecimals ? ZERO_G : 0.065f)) shown_ = 0;
        return shown_;
    }
    void zero() {
        shown_ = 0;
        locked_ = false;
    }
    float grams() const { return shown_; }

private:
    void set(float g, uint32_t now) {
        shown_ = g;
        movedMs_ = now;
        locked_ = false;
    }
    float shown_ = 0;
    uint32_t movedMs_ = 0, awaySince_ = 0, steadySince_ = 0;
    bool locked_ = false;
};
