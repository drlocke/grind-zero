// Shot and dose recognition through the real weight filter, with noise and vibration like on the machine.
#include <cstdio>
#include <functional>
#include <random>

#include "ShotTracker.h"
#include "WeightFilter.h"

static int failed = 0;
static void check(bool ok, const char *name, const char *what) {
    if (!ok) { printf("FAIL  %s: %s\n", name, what); ++failed; }
}

struct Result {
    int starts = 0, stops = 0, resumes = 0;
    float startS = -1, seconds = 0, grams = 0, dose = 0, knownAfterS = -1;
};

// `load` gives the true load in g at t (s); tares are given in s, `keyTare` = by the TARE key.
static Result run(const std::function<float(float)> &load, std::vector<float> tares, bool keyTare, float end, float sps, float noise,
                  float vib, int seed) {
    const float F = 4195.7f;
    WeightFilter f; f.setFactor(F); f.setOffset(100000); f.configure(sps);
    std::mt19937 rng(seed); std::normal_distribution<float> n(0, noise);
    ShotTracker shot; DoseTracker dose; Result r;
    size_t next = 0; float zeroAt = 0; bool shotSinceTare = false;
    uint32_t lastLoop = 0;
    for (int i = 0; i < (int)(end * sps); ++i) {
        const float t = i / sps; const uint32_t ms = 1000 + (uint32_t)lroundf(t * 1000);
        const float shake = vib * sinf(2 * (float)M_PI * 47.0f * t);
        f.feed((int32_t)lroundf(100000 + (load(t) + n(rng) + shake) * F), ms);
        if (ms - lastLoop < 22) continue;
        lastLoop = ms;
        const auto &o = f.out();
        if (next < tares.size() && t >= tares[next]) {
            ++next;
            if (keyTare) { if (dose.tareKey(o.grams, o.stable)) r.dose = dose.dose(); }
            dose.tared();
            f.requestTare(); shot.arm(ms); shotSinceTare = false; zeroAt = t;
            continue;
        }
        if (f.tarePending()) continue;
        const auto e = shot.update(o.grams, o.flow, o.stable, ms);
        if (e == ShotTracker::STARTED) { ++r.starts; r.startS = (shot.startMs() - 1000) / 1000.0f; r.knownAfterS = t - r.startS; shotSinceTare = true; }
        if (e == ShotTracker::STOPPED) { ++r.stops; r.seconds = shot.durationMs() / 1000.0f; }
        if (e == ShotTracker::RESUMED) ++r.resumes;
        r.grams = shot.grams();
        if (dose.update(o.grams, o.stable, shotSinceTare && dose.dose() > 0, ms)) r.dose = dose.dose();
    }
    (void)zeroAt;
    return r;
}

// A shot: first drops at t0, flow q, `drip` s of dying flow after the pump stops at t1.
static float pour(float t, float t0, float t1, float q, float drip = 4) {
    if (t < t0) return 0;
    const float tt = fminf(t, t1);
    float g = q * (tt - t0);
    const float ramp = 2.0f;  // flow builds up over 2 s
    g -= tt - t0 < ramp ? q * ((tt - t0) - (tt - t0) * (tt - t0) / (2 * ramp)) : q * ramp / 2;
    if (t > t1) { const float d = fminf(t - t1, drip); g += q * 0.35f * (d - d * d / (2 * drip)); }
    return g;
}

int main() {
    int runs = 0;
    float worstStart = 0, worstTime = 0, worstG = 0, slowest = 0;
    for (float sps : {10.0f, 90.0f})
        for (float vib : {0.0f, 0.15f})
            for (int seed = 1; seed <= 12; ++seed) {
                auto go = [&](std::function<float(float)> l, std::vector<float> ta, bool key, float end) {
                    ++runs;
                    return run(l, ta, key, end, sps, sps > 40 ? 0.06f : 0.02f, vib, seed);
                };
                // Normal shots: cup of 180 g on the plate, double tare at the start, drops after 6 s.
                for (float q : {0.7f, 1.5f, 2.5f, 4.0f}) {
                    const float t1 = 10 + 38 / q;
                    const Result r = go([&](float t) { return 180 + pour(t, 10, t1, q); }, {4.0f, 4.05f}, false, t1 + 15);
                    char nm[60]; snprintf(nm, sizeof nm, "shot %.1f g/s, %.0f sps, vib %.2f", q, sps, vib);
                    check(r.starts == 1 && r.stops - r.resumes == 1, nm, "one start, one end");
                    worstStart = fmaxf(worstStart, fabsf(r.startS - 10));
                    worstTime = fmaxf(worstTime, fabsf(r.seconds - (t1 - 10)));
                    worstG = fmaxf(worstG, fabsf(r.grams - (pour(t1 + 9, 10, t1, q))));
                    slowest = fmaxf(slowest, r.knownAfterS);
                }
                // Cup taken away right after the end.
                Result r = go([](float t) { return t > 36 ? 0 : 180 + pour(t, 10, 35, 1.5f); }, {4}, false, 50);
                check(r.starts == 1 && r.stops == 1 && r.seconds > 22 && r.seconds < 28 && r.grams > 34 && r.grams < 38, "cup lifted at once", "time and weight kept");
                // Bloom: 4 g, 15 s pause, then the shot.
                r = go([](float t) { return 180 + pour(t, 8, 11, 2, 1) + pour(t, 27, 45, 2); }, {4}, false, 60);
                check(r.resumes >= 1 && r.seconds > 35 && r.seconds < 43, "bloom", "one shot including the pause");
                // No shot: cup put down after the tare, then nothing.
                r = go([](float t) { return t < 8 ? 0 : 180; }, {4}, false, 40);
                check(r.starts == 0, "cup put down", "no start");
                // Cup put down after the tare, then a shot.
                r = go([](float t) { return (t < 7 ? 0 : 180) + pour(t, 12, 34, 1.7f); }, {4}, false, 50);
                check(r.starts == 1 && fabsf(r.startS - 12) < 1.5f && fabsf(r.grams - pour(45, 12, 34, 1.7f)) < 0.5f, "cup after the tare", "shot without the cup weight");
                // Spoon, knocks, cup moved: no shot.
                r = go([](float t) { return 180 + (t > 8 && t < 9 ? 25 : 0) + (t > 12 ? 11 : 0) + (t > 15 && t < 15.3f ? -60 : 0); }, {4}, false, 40);
                check(r.starts == 0, "spoon and knocks", "no start");
                // Drift of the load cell.
                r = go([](float t) { return 180 + 0.01f * t; }, {4}, false, 120);
                check(r.starts == 0, "slow drift", "no start");
                // Dose: container 80 g, tare, beans in portions, lifted off; then cup, tare, shot.
                r = go([](float t) {
                    if (t < 2) return 0.0f; if (t < 6) return 80.0f; if (t < 7) return 80 + 9.0f; if (t < 9) return 80 + 16.5f;
                    if (t < 13) return 80 + 18.2f; if (t < 20) return 0.0f; return 180 + pour(t, 28, 52, 1.6f); }, {4, 22}, true, 70);
                check(fabsf(r.dose - 18.2f) < 0.1f, "dose in a container", "18.2 g");
                // Dose confirmed with the TARE key.
                r = go([](float t) { return t < 3 ? 0.0f : 17.5f; }, {1, 8}, true, 12);
                check(fabsf(r.dose - 17.5f) < 0.1f, "dose by TARE", "17.5 g");
                // No dose: a light cup without a tare, a heavy cup, a shot of 25 g after a dose.
                r = go([](float t) { return t < 5 ? 0.0f : t < 10 ? 25.0f : 0.0f; }, {1}, true, 16);
                check(r.dose == 0, "light cup put down and taken away", "no dose");
                r = go([](float t) { return t < 5 ? 0.0f : t < 14 ? 180.0f : 0.0f; }, {1, 9}, true, 20);
                check(r.dose == 0, "cup tared and taken away", "no dose");
                r = go([](float t) {
                    if (t < 2) return 0.0f; if (t < 6) return 80.0f; if (t < 13) return 98.0f; if (t < 20) return 0.0f;
                    return t < 60 ? 180 + pour(t, 28, 46, 1.4f) : 0; }, {4, 22}, true, 70);
                check(fabsf(r.dose - 18.0f) < 0.1f, "ristretto after a dose", "dose stays 18 g");
            }
    printf("%d runs, worst error: start %.2f s, duration %.2f s, weight %.2f g; start recognised after %.2f s at most\n%s\n", runs,
           worstStart, worstTime, worstG, slowest, failed ? "FAILED" : "ALL PASS");
    return failed != 0;
}
