// Replays a real recording (serial command "raw 45", one raw value per line) with known loads
// added on top: how calm is the shown weight, how quickly does it react?
// Usage: replay_test <recording> [sps]
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include "ShownWeight.h"

int main(int argc, char **argv) {
    std::vector<double> v;
    FILE *fp = argc > 1 ? fopen(argv[1], "r") : nullptr;
    if (!fp) return 1;
    for (double d; fscanf(fp, "%lf", &d) == 1;) v.push_back(d);
    const float sps = argc > 2 ? atof(argv[2]) : 90.9f, F = 4195.713f;
    const char *names[] = {"steady, 0 g", "steady, 18 g", "+0.10 g at 10 s", "+0.30 g at 10 s", "+18 g at 10 s", "shot 1.8 g/s"};
    for (int k = 0; k < 6; ++k) {
        double chg = 0, sec = 0, se = 0, settle = 0, worst = 0, ble = 0; long cnt = 0, unstable = 0; int runs = 0;
        for (size_t off = 0; off + (size_t)(24 * sps) < v.size(); off += (size_t)(3 * sps), ++runs) {
            WeightFilter f; f.setFactor(F); f.setOffset(v[off]); f.configure(sps);
            ShownWeight sw; long last = 0; double bias = 0, bn = 0, lastBad = 10;
            // reference: the mean of the recording around the load
            for (size_t i = off; i < off + (size_t)(24 * sps); ++i) { bias += v[i]; ++bn; }
            bias /= bn;
            float base = 0; bool tared = false;
            for (int i = 0; i < (int)(24 * sps); ++i) {
                const float t = i / sps; const uint32_t ms = (uint32_t)lroundf(t * 1000);
                float w = 0;
                if (k == 1) w = t < 3 ? 0 : 18; else if (k == 2) w = t < 10 ? 0 : .1f; else if (k == 3) w = t < 10 ? 0 : .3f;
                else if (k == 4) w = t < 10 ? 0 : 18; else if (k == 5) w = t < 5 ? 0 : 1.8f * (t - 5);
                if (t >= 2 && !tared) { f.requestTare(); tared = true; }
                f.feed((int32_t)lround(v[off + i] + w * F), ms);
                if (i & 1) continue;
                const float s = sw.update(f.out(), true, ms); const long d = lroundf(s * 100);
                if (t < 6.5f && t > 6) base = 0;
                const double err = s - w - base;
                if (t > 7 && !(k >= 2 && k <= 4 && t > 10 && t < 13)) {
                    chg += d != last; sec += 2 / sps; se += err * err; ++cnt; worst = fmax(worst, fabs(err));
                    unstable += !f.out().stable; const double e2 = f.out().grams - w; ble += e2 * e2;
                }
                if (k >= 2 && k <= 4 && t >= 10 && t < 13 && fabs(err) > 0.06) lastBad = t;
                last = d;
            }
            settle += lastBad - 10;
        }
        printf("%-17s %5.2f changes/s  rms error %.3f  worst %.3f g  filter rms %.3f  unstable %4.1f %%", names[k], chg / sec, sqrt(se / cnt), worst, sqrt(ble / cnt), 100.0 * unstable / cnt);
        if (k >= 2 && k <= 4) printf("  within 0.06 g after %.2f s", settle / runs);
        printf("\n");
    }
}
