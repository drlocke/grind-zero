// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Recognises an espresso shot from the weight alone, and the coffee dose weighed before it.
// Pure C++ without any waiting, a handful of comparisons per call: host/shot_test.cpp.
//
// Shot: armed by a tare. It starts when the load begins to grow at espresso speed and ends when
// nothing flows any more or the cup is taken away; both times are dated back to when it happened.
// Steps (cup, spoon) are no flow. A pause (bloom) does not end the shot for good: it goes on when
// coffee flows again.
#pragma once

#include <math.h>
#include <stdint.h>

class ShotTracker {
public:
    enum Event : uint8_t { NONE, STARTED, STOPPED, RESUMED };

    static constexpr float FLOW_MIN = 0.25f;     // g/s, slower is no flow
    static constexpr float FLOW_MAX = 12.0f;     // g/s, faster is a step
    static constexpr float DRIP = 0.45f;         // of the mean flow, slower counts as dripping
    static constexpr float START_G = 0.5f;       // growth that confirms the start
    static constexpr float REMOVED_G = 3.0f;     // drop below the maximum: cup taken away
    static const uint32_t ARMED_MS = 180000;     // a shot has to begin this soon after the tare
    static const uint32_t STOP_MS = 2500;        // no flow for this long: finished
    static const uint32_t RESUME_MS = 45000;     // flow again within this time: same shot
    static const uint32_t MAX_MS = 300000;

    void arm(uint32_t now) {
        state_ = ARMED;
        armedMs_ = baseMs_ = now;
        base_ = 0;
        grams_ = 0;
    }
    void cancel() { state_ = IDLE; }
    bool armed() const { return state_ == ARMED; }
    bool running() const { return state_ == RUNNING; }

    uint32_t startMs() const { return startMs_; }
    uint32_t durationMs() const { return endMs_ - startMs_; }
    float grams() const { return grams_; }  // in the cup, without what was there before

    Event update(float grams, float flow, bool stable, uint32_t now) {
        switch (state_) {
            case IDLE:
                return NONE;
            case ARMED:
                if (now - armedMs_ > ARMED_MS) { state_ = IDLE; return NONE; }
                if (!growing(grams, flow, stable, now)) return NONE;
                startMs_ = baseMs_;
                zero_ = base_;
                state_ = RUNNING;
                flowMs_ = now;
                max_ = grams;
                return STARTED;
            case RUNNING: {
                if (grams > max_) max_ = grams;
                const bool removed = grams < max_ - REMOVED_G;
                if (!removed) {
                    grams_ = max_ - zero_;
                    // After the pump has stopped the cup still gets drops: they do not count as time.
                    const float mean = 1000.0f * grams_ / (float)(now - startMs_ + 1);
                    if (flow >= fmaxf(FLOW_MIN, DRIP * mean)) flowMs_ = now;
                }
                if (!removed && now - flowMs_ < STOP_MS && now - startMs_ < MAX_MS) return NONE;
                endMs_ = flowMs_;
                state_ = removed ? IDLE : PAUSED;
                base_ = grams;
                baseMs_ = now;
                return STOPPED;
            }
            case PAUSED:
                if (grams < max_ - REMOVED_G || now - endMs_ > RESUME_MS) { state_ = IDLE; return NONE; }
                if (!growing(grams, flow, stable, now)) {
                    if (stable && grams - max_ < 1.5f && grams > max_) {  // the last drops
                        max_ = grams;
                        grams_ = max_ - zero_;
                    }
                    return NONE;
                }
                state_ = RUNNING;
                flowMs_ = now;
                return RESUMED;
        }
        return NONE;
    }

private:
    enum State : uint8_t { IDLE, ARMED, RUNNING, PAUSED };

    // True once the load has grown by START_G at espresso speed since it was last at rest.
    bool growing(float grams, float flow, bool stable, uint32_t now) {
        if (grams < base_ || (stable && flow < FLOW_MIN)) base_ = grams;  // at rest: the new base
        const float gain = grams - base_;
        if (gain < 0.1f) {
            baseMs_ = now;
            return false;
        }
        if (gain < START_G || flow < FLOW_MIN || flow > FLOW_MAX) return false;
        return gain < FLOW_MAX * 0.001f * (now - baseMs_);  // faster: a cup was put down
    }

    State state_ = IDLE;
    uint32_t armedMs_ = 0, baseMs_ = 0, startMs_ = 0, flowMs_ = 0, endMs_ = 0;
    float base_ = 0, zero_ = 0, max_ = 0, grams_ = 0;
};

// The dose is the last steady weight of 5 to 30 g before its container is lifted off (or before a
// tap on TARE). An empty scale never shows such a weight and an espresso cup is heavier.
class DoseTracker {
public:
    static constexpr float MIN_G = 5.0f, MAX_G = 30.0f;
    static constexpr float LIFTED_G = -3.0f;     // below zero: the tared container is gone
    static const uint32_t STEADY_MS = 600;
    static const uint32_t LIFT_MS = 2500;        // from the steady dose to the empty scale

    float dose() const { return dose_; }         // 0 = none yet
    void clear() { dose_ = seen_ = 0; }
    void tared() { seen_ = 0; steadySince_ = 0; }

    // Call before the tare is executed. True when a dose was taken.
    bool tareKey(float grams, bool stable) {
        if (stable && grams >= MIN_G && grams <= MAX_G) { dose_ = grams; tared(); return true; }
        return false;
    }

    // `blocked`: what is on the scale is a shot. True when a dose was taken.
    bool update(float grams, bool stable, bool blocked, uint32_t now) {
        if (blocked) { tared(); return false; }
        if (stable && grams >= MIN_G && grams <= MAX_G) {
            if (!steadySince_) steadySince_ = now ? now : 1;
            if (now - steadySince_ >= STEADY_MS) { seen_ = grams; seenMs_ = now; }
            return false;
        }
        steadySince_ = 0;
        if (seen_ == 0) return false;
        if (now - seenMs_ > LIFT_MS) { seen_ = 0; return false; }
        if (grams > LIFTED_G) return false;
        dose_ = seen_;
        seen_ = 0;
        return true;
    }

private:
    float dose_ = 0, seen_ = 0;
    uint32_t steadySince_ = 0, seenMs_ = 0;
};
