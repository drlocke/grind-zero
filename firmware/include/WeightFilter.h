// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Adaptive weight filter. Pure C++ so it can be unit-tested on a PC (tools/host).
//
// Mains hum: at 80-90 SPS the HX711 does not reject 50 Hz; it appears close to half the
// sample rate and is removed first with a 1-2-1 average (costs one sample = 11 ms).
//
// Idea: keep a window of recent samples and fit a straight line through it.
//  - A new sample that does not fit the line (step: cup placed, finger on the
//    plate) restarts the window -> fast response.
//  - A sample that fits extends the window up to `maxWindow` -> low noise when
//    the load is steady. This is what makes the 0.01 g digit usable.
//  - A small step hides in the noise of single samples, so the smoothed deviation from the
//    line is checked as well; the window then keeps only its newest samples.
//  - A load that stays steady is averaged further (a few seconds).
//  - While the weight ramps (espresso flowing) the line end point is reported,
//    so a long window does not add lag.
#pragma once

#include <stdint.h>

class WeightFilter {
public:
    struct Out {
        float grams = 0;      // filtered weight
        float flow = 0;       // g/s (least squares over ~1 s)
        float sigma = 0;      // learned noise (1 sigma, g)
        float error = 0;      // remaining noise of `grams` (1 sigma, g)
        bool stable = false;  // steady load
        bool settled = false; // enough samples since the last step for a calm number
        uint16_t window = 0;  // samples in the current window
    };

    void configure(float samplesPerSecond);
    void setFactor(float countsPerGram) { factor_ = countsPerGram; reset(); }
    float factor() const { return factor_; }
    void setOffset(double counts) { offset_ = counts; reset(); }
    double offset() const { return offset_; }
    void setAutoZero(bool on) { autoZero_ = on; }

    // Feed one raw HX711 reading. Returns true when `out()` changed.
    bool feed(int32_t raw, uint32_t ms);
    const Out &out() const { return out_; }

    // Zero the scale. With `waitStable` it waits (max 1 s) for a steady load.
    void requestTare() { tarePending_ = tareNew_ = true; }
    bool tarePending() const { return tarePending_; }

    // Set the factor so that the current (steady) load reads `grams`.
    bool calibrate(float grams);
    // Mean raw counts of the current window (for diagnostics / calibration).
    double meanRaw() const;

    void reset();

private:
    static const int MAXW = 96;    // adaptive window, samples
    static const int FLOWN = 128;  // flow history, samples

    float g_[MAXW];
    float t_[MAXW];  // seconds since t0_
    int n_ = 0;      // samples in window (newest last)
    int head_ = 0;   // ring index of the next write

    float fg_[FLOWN];
    uint32_t fms_[FLOWN];
    int fn_ = 0, fhead_ = 0;

    double offset_ = 0;
    float factor_ = 1000.0f;
    float rate_ = 10.0f;
    int maxWindow_ = 8;
    int stableWindow_ = 3;
    int spikeReject_ = 1;
    int blockN_ = 0;      // samples kept after a small step (0 = check off)
    int settledN_ = 1;
    int32_t r1_ = 0, r2_ = 0;  // last raw samples, for the mains filter
    int rn_ = 0;
    float devNoise_ = 0;  // usual size of devAvg_ (vibration makes it larger than white noise would)
    int outlierSign_ = 0;
    float devAvg_ = 0;    // smoothed deviation from the fitted line
    float slow_ = 0;      // long average of a steady load
    bool slowOn_ = false;
    int outliers_ = 0;
    float sigma_ = 0.03f;
    bool autoZero_ = true;
    bool tarePending_ = false;
    bool tareNew_ = false;  // the wait starts with the next sample
    uint32_t tareSince_ = 0;
    uint32_t t0ms_ = 0;
    uint32_t stableSinceMs_ = 0;
    Out out_;

    double humFree(int32_t raw);
    float at(int i) const;  // i = 0 oldest .. n_-1 newest
    float tat(int i) const;
    void push(float g, float t);
    void restart(float g, float t);
    void fit(float &mean, float &slope, float &tmean, float &sxx) const;
    void shift(float dg);
    void learnNoise();
    float flow() const;
};
