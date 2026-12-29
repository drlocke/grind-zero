// Host test for WeightFilter with synthetic HX711 data.  Build: see host/Makefile
#include <cstdio>
#include <cmath>
#include <random>
#include "WeightFilter.h"

static void run(float sps, float noiseG) {
    const float factor = 4195.7f;
    WeightFilter f; f.configure(sps); f.setFactor(factor); f.setOffset(123456);
    std::mt19937 rng(1); std::normal_distribution<float> n(0, noiseG);
    auto truth = [](float t) -> float {
        if (t < 3) return 0;                    // empty
        if (t < 6) return 150.0f;               // cup placed at t=3
        if (t < 8) return 150.0f;               // tare at t=6 -> 0
        if (t < 33) return 150.0f + 1.8f * (t - 8); // shot 25 s @1.8 g/s
        return 150.0f + 45.0f;                  // done
    };
    const int dt = (int)lroundf(1000.0f / sps);
    double sq0 = 0; int c0 = 0; float maxLag = 0; double sqSteady = 0; int cS = 0;
    float settle150 = -1, tareDone = -1; bool tared = false; float off = 0;
    for (int ms = 0; ms < 38000; ms += dt) {
        float t = ms / 1000.f; float g = truth(t);
        int32_t raw = (int32_t)lroundf(123456 + (g + n(rng)) * factor);
        if (!tared && t >= 6.0f) { f.requestTare(); tared = true; off = 150; }
        f.feed(raw, ms);
        const auto &o = f.out();
        float shown = o.grams, want = g - (t >= 6 && tared && !f.tarePending() ? off : 0);
        if (t > 1 && t < 3) { sq0 += shown * shown; c0++; }
        if (t >= 3 && settle150 < 0 && fabsf(shown - 150) < 0.05f) settle150 = t - 3;
        if (tared && tareDone < 0 && !f.tarePending()) tareDone = t - 6;
        if (t > 12 && t < 32) { maxLag = fmaxf(maxLag, fabsf(shown - want)); }
        if (t > 35) { sqSteady += (shown - 45) * (shown - 45); cS++; }
        if (fmod(t, 4.0f) < dt / 1000.f && t > 8 && t < 34)
            printf("   t=%5.1fs truth=%7.2f shown=%7.2f flow=%5.2f win=%d\n", t, want, shown, o.flow, o.window);
    }
    printf("sps=%4.0f noise=%.3fg | rms@zero=%.4fg settle(150g,±0.05)=%.2fs tare=%.2fs maxErr(shot)=%.3fg rms@45g=%.4fg sigma=%.4f\n\n",
           sps, noiseG, sqrt(sq0 / c0), settle150, tareDone, maxLag, sqrt(sqSteady / cS), f.out().sigma);
}
int main() { for (float sps : {10.f, 80.f}) for (float nz : {0.01f, 0.03f}) run(sps, nz); }
