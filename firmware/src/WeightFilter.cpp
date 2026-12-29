// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "WeightFilter.h"

#include <math.h>

namespace {
const float JUMP_MIN_G = 0.06f;      // smallest step that restarts the window
const float JUMP_SIGMAS = 6.0f;      // ... or this many noise sigmas
const float SMALL_STEP_SIGMAS = 7.0f;  // same for the smoothed deviation (small steps)
const float CLIP_SIGMAS = 2.5f;      // single samples count at most this far from the line
const float RAMP_SIGMAS = 8.0f;      // slope significance
const float SLOW_S = 1.5f;           // time constant of the long average on a steady load
const float BIG_STEP_G = 2.0f;       // steps above this also clear the flow history
const float FLOW_WINDOW_S = 1.0f;    // flow = slope over this time
const float FLOW_DEADBAND = 0.08f;   // g/s shown as zero
const float AZT_MAX_G = 0.05f;       // auto zero tracking range (donor scale spec: 0.05 g)
const float AZT_S = 4.0f;            // its time constant: slow, or it eats small additions
const uint32_t AZT_AFTER_MS = 1000;  // ... only after this long steady
const uint32_t TARE_WAIT_MS = 1000;  // max wait for a steady load before taring
}  // namespace

void WeightFilter::configure(float sps) {
    rate_ = sps > 1 ? sps : 10;
    // Up to 1.2 s of averaging on a steady load (a step restarts the window at once,
    // so this does not slow down the response, only the last digit settles longer).
    int w = (int)lroundf(rate_ * 1.2f);
    maxWindow_ = w < 4 ? 4 : (w > MAXW ? MAXW : w);
    int s = (int)lroundf(rate_ * 0.25f);
    stableWindow_ = s < 3 ? 3 : s;
    // At 80 Hz one sample costs 12.5 ms, so short knocks can be ignored.
    spikeReject_ = rate_ >= 40 ? 3 : 1;
    blockN_ = rate_ >= 40 ? (int)lroundf(rate_ * 0.09f) : 0;
    settledN_ = (int)lroundf(rate_ * 0.12f);
    reset();
}

void WeightFilter::reset() {
    n_ = 0;
    head_ = 0;
    fn_ = 0;
    fhead_ = 0;
    outliers_ = 0;
    devAvg_ = 0;
    slowOn_ = false;
    rn_ = 0;
    out_.window = 0;
    out_.flow = 0;
}

float WeightFilter::at(int i) const { return g_[(head_ - n_ + i + MAXW) % MAXW]; }
float WeightFilter::tat(int i) const { return t_[(head_ - n_ + i + MAXW) % MAXW]; }

void WeightFilter::push(float g, float t) {
    g_[head_] = g;
    t_[head_] = t;
    head_ = (head_ + 1) % MAXW;
    if (n_ < maxWindow_) ++n_;
}

void WeightFilter::restart(float g, float t) {
    n_ = 0;
    devAvg_ = 0;
    push(g, t);
}

void WeightFilter::shift(float dg) {
    for (int i = 0; i < MAXW; ++i) g_[i] += dg;
    for (int i = 0; i < FLOWN; ++i) fg_[i] += dg;
    slow_ += dg;
}

// Noise of a single sample from the second difference: independent of the load, of a steady
// flow and of the window. Tracks the median, so steps and bumps hardly count. At 80 SPS it
// looks 4 samples apart, because neighbours are correlated by the mains filter.
void WeightFilter::learnNoise() {
    const int lag = rate_ >= 40 ? 4 : 1;
    if (fn_ <= 2 * lag) return;
    const float g0 = fg_[(fhead_ - 1 + FLOWN) % FLOWN], g1 = fg_[(fhead_ - 1 - lag + FLOWN) % FLOWN],
                g2 = fg_[(fhead_ - 1 - 2 * lag + FLOWN) % FLOWN];
    const float d = fabsf(g0 - 2 * g1 + g2) / 1.652f;  // median |d| of Gaussian noise = 1.652 sigma
    sigma_ *= d > sigma_ ? 1.02f : 1 / 1.02f;
    if (sigma_ < 0.002f) sigma_ = 0.002f;
    if (sigma_ > 0.5f) sigma_ = 0.5f;
}

void WeightFilter::fit(float &mean, float &slope, float &tmean, float &sxx) const {
    float sg = 0, st = 0;
    for (int i = 0; i < n_; ++i) {
        sg += at(i);
        st += tat(i);
    }
    mean = sg / n_;
    tmean = st / n_;
    float sxy = 0;
    sxx = 0;
    for (int i = 0; i < n_; ++i) {
        const float dt = tat(i) - tmean;
        sxx += dt * dt;
        sxy += dt * (at(i) - mean);
    }
    slope = sxx > 1e-9f ? sxy / sxx : 0;
}

float WeightFilter::flow() const {
    if (fn_ < 4) return 0;
    const uint32_t newest = fms_[(fhead_ - 1 + FLOWN) % FLOWN];
    float st = 0, sg = 0;
    int m = 0;
    for (int i = 0; i < fn_; ++i) {
        const int k = (fhead_ - 1 - i + FLOWN) % FLOWN;
        if ((newest - fms_[k]) > FLOW_WINDOW_S * 1000) break;
        st += (int32_t)(fms_[k] - newest) / 1000.0f;
        sg += fg_[k];
        ++m;
    }
    if (m < 4) return 0;
    const float tm = st / m, gm = sg / m;
    float sxx = 0, sxy = 0;
    for (int i = 0; i < m; ++i) {
        const int k = (fhead_ - 1 - i + FLOWN) % FLOWN;
        const float dt = (int32_t)(fms_[k] - newest) / 1000.0f - tm;
        sxx += dt * dt;
        sxy += dt * (fg_[k] - gm);
    }
    // Need at least ~0.4 s of history for a meaningful slope.
    if (sxx < 1e-6f || (newest - fms_[(fhead_ - m + FLOWN) % FLOWN]) < 400) return 0;
    return sxy / sxx;
}

double WeightFilter::meanRaw() const {
    if (n_ == 0) return offset_;
    float s = 0;
    for (int i = 0; i < n_; ++i) s += at(i);
    return offset_ + (double)(s / n_) * factor_;
}

bool WeightFilter::calibrate(float grams) {
    if (n_ < stableWindow_ || grams <= 0) return false;
    float s = 0;
    for (int i = 0; i < n_; ++i) s += at(i);
    const float mean = s / n_;
    if (fabsf(mean) < 1e-3f) return false;
    factor_ = factor_ * mean / grams;
    reset();
    return true;
}

double WeightFilter::humFree(int32_t raw) {
    if (rate_ < 40) return raw;  // at 10 SPS the HX711 rejects 50/60 Hz itself
    if (rn_ < 2) {
        if (rn_ == 0) r1_ = raw;
        r2_ = r1_;
        ++rn_;
    }
    const double y = 0.25 * raw + 0.5 * r1_ + 0.25 * r2_;
    r2_ = r1_;
    r1_ = raw;
    return y;
}

bool WeightFilter::feed(int32_t raw, uint32_t ms) {
    if (n_ == 0 && fn_ == 0) t0ms_ = ms;
    // Keep window times small so float precision never limits the line fit.
    if (ms - t0ms_ > 600000) {
        for (int i = 0; i < MAXW; ++i) t_[i] -= 600.0f;
        t0ms_ += 600000;
    }
    const float t = (ms - t0ms_) / 1000.0f;
    const float g = (float)((humFree(raw) - offset_) / factor_);

    // flow history (unfiltered samples, least squares does the smoothing)
    fg_[fhead_] = g;
    fms_[fhead_] = ms;
    fhead_ = (fhead_ + 1) % FLOWN;
    if (fn_ < FLOWN) ++fn_;
    learnNoise();

    if (n_ == 0) {
        push(g, t);
    } else {
        float mean, slope, tmean, sxx;
        fit(mean, slope, tmean, sxx);
        // Predict from the fitted line (a ramp keeps the window growing); a line through
        // only two or three samples is noisier, so allow more deviation there.
        const float pred = n_ >= 2 ? mean + slope * (t - tmean) : mean;
        const float dev = g - pred;
        const float thr = fmaxf(JUMP_MIN_G, JUMP_SIGMAS * sigma_) * (n_ < 4 ? 1.6f : 1.0f);
        if (fabsf(dev) > thr) {
            // A real step stays on one side; a knock swings to both. Big steps need no third look.
            const int sign = dev > 0 ? 1 : -1;
            if (sign != outlierSign_) outliers_ = 0;
            outlierSign_ = sign;
            const int need = fabsf(dev) > BIG_STEP_G && spikeReject_ > 2 ? 2 : spikeReject_;
            if (++outliers_ >= need) {
                if (fabsf(dev) > BIG_STEP_G) {  // cup placed / removed: flow restarts too
                    fn_ = 0;
                    fhead_ = 0;
                    fg_[0] = g;
                    fms_[0] = ms;
                    fhead_ = 1;
                    fn_ = 1;
                }
                restart(g, t);
                outliers_ = 0;
                stableSinceMs_ = 0;
            }
        } else {
            outliers_ = 0;
            const float lim = blockN_ && n_ >= settledN_ ? CLIP_SIGMAS * sigma_ : thr;
            push(pred + fmaxf(-lim, fminf(lim, dev)), t);
            if (blockN_) {
                const float a = 1.0f / blockN_;
                devAvg_ += a * (dev - devAvg_);
                // sigma of the smoothed deviation, and of the line at its newest end
                const float s = fmaxf(sigma_ * sqrtf(a / (2 - a) + 4.0f / n_), devNoise_);
                if (n_ > 2 * blockN_) {
                    const float d = fabsf(devAvg_) / 0.6745f;  // median -> sigma
                    if (devNoise_ < 1e-4f) devNoise_ = s;
                    devNoise_ *= d > devNoise_ ? 1.01f : 1 / 1.01f;
                }
                if (n_ > 2 * blockN_ && fabsf(devAvg_) > SMALL_STEP_SIGMAS * s) {
                    n_ = blockN_;
                    devAvg_ = 0;
                    stableSinceMs_ = 0;
                }
            }
        }
    }

    float mean, slope, tmean, sxx;
    fit(mean, slope, tmean, sxx);

    // Is the slope real or just noise? sigma of a fitted slope = sigma / sqrt(Sxx).
    const bool ramp = n_ >= 4 && sxx > 0 && fabsf(slope) > RAMP_SIGMAS * sigma_ / sqrtf(sxx) &&
                      fabsf(slope) > 0.1f;
    float value = ramp ? mean + slope * (tat(n_ - 1) - tmean) : mean;

    const bool steady = n_ >= stableWindow_ && !ramp;
    if (steady) {
        if (stableSinceMs_ == 0) stableSinceMs_ = ms ? ms : 1;
    } else {
        stableSinceMs_ = 0;
    }

    // A load that stays steady is averaged on, over SLOW_S.
    float error = sigma_ * (ramp ? 2.0f : 1.0f) / sqrtf((float)n_);
    if (steady && n_ == maxWindow_) {
        if (!slowOn_) {
            slowOn_ = true;
            slow_ = value;
        }
        // Follow faster when the window has clearly moved away.
        const float k = fabsf(value - slow_) > 3.0f * error ? 0.1f : 1.0f / (rate_ * SLOW_S);
        slow_ += k * (value - slow_);
        value = slow_;
        error *= 0.6f;
    } else {
        slowOn_ = false;
    }

    // Tare: use the whole steady window (best estimate); give up waiting after 1 s.
    if (tarePending_) {
        if (tareNew_) tareSince_ = ms;
        tareNew_ = false;
        const bool waited = (ms - tareSince_) >= TARE_WAIT_MS;
        if (steady || waited) {
            shift(-value);
            offset_ += (double)value * factor_;
            value = 0;
            tarePending_ = false;
            fn_ = 0;
            fhead_ = 0;
        }
    } else if (autoZero_ && steady && stableSinceMs_ && (ms - stableSinceMs_) > AZT_AFTER_MS &&
               fabsf(value) < AZT_MAX_G) {
        // Auto zero tracking: pull small drift around zero back to 0.00 slowly.
        const float d = value / (rate_ * AZT_S);
        shift(-d);
        offset_ += (double)d * factor_;
        value -= d;
    }

    float f = flow();
    if (fabsf(f) < FLOW_DEADBAND) f = 0;

    out_.grams = value;
    out_.flow = f;
    out_.sigma = sigma_;
    out_.error = error;
    out_.stable = steady;
    out_.settled = n_ >= settledN_;
    out_.window = (uint16_t)n_;
    return true;
}
