// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "Ui.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

namespace {

// --- logo, identical to the enclosure inlay (cad/grindzero_pixels.scad) ---------
const char *const BEAN[] = {
    "    #####    ", "  #########  ", " #### ###### ", " ###  #######", "####  #######",
    "####   ######", "#####  ######", "#####   #####", "######  #####", "######   ####",
    "#######  ####", "#######  ### ", " ######  ### ", " ####### ##  ", "  ########   ",
    "    #####    ",
};
const char *const GRIND[] = {
    " ### ###  ### #   # ### ", "#    #  #  #  ##  # #  #", "#    #  #  #  # # # #  #",
    "# ## ###   #  # # # #  #", "#  # # #   #  #  ## #  #", "#  # #  #  #  #   # #  #",
    " ### #  # ### #   # ### ",
};
const char *const ZERO[] = {
    "#### #### ###   ## ", "   # #    #  # #  #", "  #  #    #  # # ##", " #   ###  ###  ## #",
    "#    #    # #  #  #", "#    #    #  # #  #", "#### #### #  #  ## ",
};

// --- 5x7 icons -------------------------------------------------------------------
const char *const ICON_BLE[] = {"  #  ", "  ## ", "# # #", " ### ", "# # #", "  ## ", "  #  "};

float clamp01(float v) { return v < 0 ? 0 : (v > 1 ? 1 : v); }
float easeOutCubic(float t) { t = clamp01(t); return 1 - (1 - t) * (1 - t) * (1 - t); }

// "GRIND ZERO" in one line, centred: GRIND (24 px) + gap + ZERO (19 px), scale 2.
const int LOGO_X = 16, LOGO_Y = 9, LOGO_ZERO_X = LOGO_X + 2 * 24 + 10;

void drawWordmark(Canvas &c) {
    c.bitmap(GRIND, 7, LOGO_X, LOGO_Y, 2);
    c.bitmap(ZERO, 7, LOGO_ZERO_X, LOGO_Y, 2);
}

// Bean (scale 2, 26 x 32) rotated by `a` around its centre (cx, cy), as a mask.
void beanMask(Canvas &mask, float cx, float cy, float a) {
    mask.clear();
    const float ca = cosf(a), sa = sinf(a);
    for (int y = (int)cy - 22; y <= (int)cy + 22; ++y)
        for (int x = (int)cx - 22; x <= (int)cx + 22; ++x) {
            // inverse rotation into bean bitmap coordinates (13 x 16 pixels, 2x scale)
            const float dx = x + 0.5f - cx, dy = y + 0.5f - cy;
            const float bx = (ca * dx + sa * dy) / 2 + 6.5f;
            const float by = (-sa * dx + ca * dy) / 2 + 8.0f;
            const int ix = (int)floorf(bx), iy = (int)floorf(by);
            if (ix < 0 || iy < 0 || ix >= 13 || iy >= 16) continue;
            if (BEAN[iy][ix] == '#') mask.pixel(x, y);
        }
}

// Weight with a fixed decimal point: large integer part, smaller fraction and unit.
// The point does not move while the digits change; "88.88 g" is centred on screen.
void bigNumber(Canvas &c, float v, int decimals, bool valid, int Y = 1) {
    const int INT_S = 3, FRAC_S = 2;
    char ip[8], fp[4];
    bool neg = false;
    if (valid) {
        const float p = decimals == 2 ? 100.0f : 10.0f;
        long s = lroundf(fabsf(v) * p);
        neg = v < 0 && s != 0;
        snprintf(ip, sizeof ip, "%ld", s / (long)p);
        snprintf(fp, sizeof fp, decimals == 2 ? "%02ld" : "%01ld", s % (long)p);
        if (s / (long)p > 999) { strcpy(ip, "---"); strcpy(fp, decimals == 2 ? "--" : "-"); neg = false; }
    } else {
        strcpy(ip, "-");
        strcpy(fp, decimals == 2 ? "--" : "-");
    }
    const char *ref = decimals == 2 ? "88" : "888";
    const int refW = Canvas::textWidth(ref, INT_S, true) + 2 + 3 + 2 +
                     Canvas::textWidth(decimals == 2 ? "88" : "8", FRAC_S, true) + 3 +
                     Canvas::textWidth("g", FRAC_S);
    const int dotX = 68 - refW / 2 + Canvas::textWidth(ref, INT_S, true) + 2;  // centre of x 10..127
    const int base = Y + 7 * INT_S;  // baseline (first row below the digits)
    c.fill(dotX, base - 3, 3, 3);
    const int fracX = dotX + 3 + 2;
    const int fracW = c.text(fp, fracX, base - 7 * FRAC_S, FRAC_S, true, true);
    c.text("g", fracX + fracW + 1, base - 7 * FRAC_S, FRAC_S);
    const int intW = Canvas::textWidth(ip, INT_S, true);
    const int intX = dotX - 2 - intW;
    c.text(ip, intX, Y, INT_S, true, true);
    if (neg) c.fill(intX - 3 - 9, Y + 9, 9, 3);  // minus sign, same weight as the digits
}

// Small value with unit in the bottom row ("27.4s", "1.8g/s"), right-aligned at xr.
// Returns its left edge.
int statValue(Canvas &c, float v, int xr, int y, const char *unit) {
    char t[16];
    const float av = fabsf(v);
    if (av >= 99.95f) snprintf(t, sizeof t, "%d%s", (int)lroundf(av), unit);
    else snprintf(t, sizeof t, "%.1f%s", av, unit);
    const int w = Canvas::textWidth(t, 1, true);
    c.text(t, xr - w, y, 1, true, true);
    return xr - w;
}

}  // namespace

namespace Ui {

void formatMinutes(char *out, int minutes) {
    if (minutes < 0) { strcpy(out, "?"); return; }
    if (minutes < 60) { snprintf(out, 12, "%dMIN", minutes); return; }
    snprintf(out, 12, "%dH%02d", minutes / 60, minutes % 60);
}

void formatHours(char *out, int minutes) {
    int tenths = (minutes + 3) / 6;
    if (tenths < 1) tenths = 1;
    snprintf(out, 12, "%d.%dh", tenths / 10, tenths % 10);
}

// Tall battery along the left edge (8 x 32): fills from the bottom, bolt on USB power.
void battColumn(Canvas &c, int pct, bool hollow, bool usb) {
    c.fill(2, 0, 4, 2);    // terminal
    c.rect(0, 2, 8, 30);   // body
    if (usb) {
        static const char *const BOLT[] = {"    ##", "   ## ", "  ##  ", " ##   ", "######",
                                           "######", "   ## ", "  ##  ", " ##   ", "##    "};
        c.bitmap(BOLT, 10, 1, 12, 1);
        return;
    }
    if (hollow) return;
    int h = (pct * 26 + 50) / 100;
    if (pct > 0 && h < 1) h = 1;
    c.fill(2, 30 - h, 4, h);
}

void battIcon(Canvas &c, int x, int y, int pct, bool hollow) {
    c.rect(x, y, 10, 7);
    c.fill(x + 10, y + 2, 2, 3);
    if (hollow) return;
    int w = (pct * 8 + 50) / 100;
    if (pct > 0 && w < 1) w = 1;
    c.fill(x + 1, y + 1, w, 5);
}

void main(Canvas &c, const UiModel &m) {
    c.clear();
    if (m.usb || m.battPresent) {
        // low: slow blink, critical: fast blink
        bool show = true;
        if (m.battLevel == 1) show = (m.now / 700) % 2 == 0;
        if (m.battLevel >= 2) show = (m.now / 250) % 2 == 0;
        battColumn(c, m.battPct, !show, m.usb);
    }
    if (!m.sensorOk) {
        c.textCenter("NO SENSOR", 64, 4, 2);
    } else {
        const bool two = m.decimals == 2 && fabsf(m.grams) < 99.995f;
        bigNumber(c, m.grams, two ? 2 : 1, m.weightValid, m.doseMode ? 0 : 1);
    }
    const float target = m.dose * m.ratio;
    if (m.doseMode && m.dose > 0) {  // way to the target: dots, filled up to the current weight
        const int X = 12, W = 116;
        for (int i = 0; i < W; i += 4) c.pixel(X + i, 23);
        c.fill(X + W - 1, 22, 1, 2);
        const bool reached = m.grams >= target - 0.05f;
        if (!reached || (m.now / 300) % 2 == 0) c.fill(X, 22, (int)(W * clamp01(m.grams / target)), 2);
    }

    if (m.bleConnected) c.bitmap(ICON_BLE, 7, 123, 0, 1);

    // charge time left, next to the top of the battery (board C only)
    if (m.usb && m.charging == 1 && m.minutesToFull >= 0) {
        char h[12];
        formatHours(h, m.minutesToFull);
        c.text(h, 11, 0);
    } else if (m.usb && m.chargeFull) {
        c.text("FULL", 11, 0);
    }

    // bottom row: status left, timer (s) and flow (g/s) right
    const int y = 25;
    if (m.sleepHold > 0) {
        c.text("SLEEP", 12, y);
        c.rect(39, y + 1, 89, 5);
        c.fill(40, y + 2, (int)(87 * m.sleepHold), 3);
        return;
    }
    const int xl = statValue(c, m.timerS, statValue(c, m.flow, 127, y, "g/s") - 6, y, "s") - 5;
    if (m.autoSleepIn >= 0) {
        char t[20];
        snprintf(t, sizeof t, "SLEEP IN %d", m.autoSleepIn);
        if ((m.now / 400) % 2 == 0) c.text(t, 12, y);
        return;
    }
    int x = 12;
    if (m.doseMode) {  // instead of the battery percentage, the gauge on the left still shows the level
        char t[16];
        if (m.dose <= 0) snprintf(t, sizeof t, "DOSE?");
        else if (m.grams < 1) snprintf(t, sizeof t, ">%.1fg", target);
        else snprintf(t, sizeof t, "1:%.1f", m.grams / m.dose);
        c.text(t, x, y);
        return;
    }
    if ((!m.usb || m.charging >= 0) && m.battPresent) {
        char p[8];
        snprintf(p, sizeof p, "%d%%", m.battPct);
        x += c.text(p, x, y) + 4;
    }
    if (m.battLevel >= 1 && !m.usb && m.minutesLeft >= 0) {
        char t[16], r[12];
        formatMinutes(r, m.minutesLeft);
        snprintf(t, sizeof t, "~%s", r);
        if (x + Canvas::textWidth(t)  <= xl) c.text(t, x, y);
    }
}

void boot(Canvas &c, uint32_t t) {
    c.clear();
    // The bean rolls through from left to right and leaves "GRIND ZERO" behind it.
    const float u = clamp01(t / (float)BOOT_PASS_MS);
    const float p = 0.45f * u + 0.55f * u * u;  // speeds up: it "whooshes" out
    const float x0 = -24, x1 = 152;
    const float cx = x0 + (x1 - x0) * p, cy = 16;
    const float angle = (cx - x0) / 14.0f;  // rolling: distance / radius

    Canvas text;
    text.clear();
    drawWordmark(text);
    const int reveal = (int)cx;  // letters appear behind the bean's centre
    for (int x = 0; x < 128 && x < reveal; ++x)
        for (int yy = LOGO_Y; yy < LOGO_Y + 14; ++yy)
            if (text.get(x, yy)) c.pixel(x, yy);
    if (cx > x1 - 0.5f) return;

    Canvas bean;
    beanMask(bean, cx, cy, angle);
    for (int yy = 0; yy < 32; ++yy)  // 1 px dark outline keeps bean and letters apart
        for (int x = 0; x < 128; ++x)
            if (bean.get(x, yy) || bean.get(x - 1, yy) || bean.get(x + 1, yy) || bean.get(x, yy - 1) ||
                bean.get(x, yy + 1))
                c.pixel(x, yy, false);
    for (int yy = 0; yy < 32; ++yy)
        for (int x = 0; x < 128; ++x)
            if (bean.get(x, yy)) c.pixel(x, yy);
}

bool sleep(Canvas &c, const Canvas &from, uint32_t t) {
    c.clear();
    if (t >= SLEEP_ANIM_MS) return false;
    // old CRT switching off: squash vertically to a line, then shrink the line to a dot
    const float SQUASH = 200;
    if (t < SQUASH) {
        const float s = 1 - easeOutCubic(t / SQUASH) * 0.97f;
        for (int y = 0; y < 32; ++y) {
            const int sy = 16 + (int)lroundf((y - 16) / s);
            if (sy < 0 || sy >= 32) continue;
            for (int x = 0; x < 128; ++x)
                if (from.get(x, sy)) c.pixel(x, y);
        }
        c.fill(0, 15, 128, 2);
    } else {
        const float k = 1 - easeOutCubic((t - SQUASH) / (SLEEP_ANIM_MS - SQUASH));
        const int half = (int)(64 * k);
        c.fill(64 - half, 15, half * 2, 2);
        c.fill(63, 14, 2, 4);
    }
    return true;
}

void summary(Canvas &c, float grams, float seconds, float dose, float left) {
    c.clear();
    char t[16], r[16];
    snprintf(r, sizeof r, "GRAM");
    if (dose > 0) snprintf(r, sizeof r, "1:%.1f", grams / dose);
    const float v[] = {grams, seconds, seconds > 0 ? grams / seconds : 0};
    const char *const unit[] = {r, "SEC", "g/s"};
    const int cx[] = {22, 68, 110};
    for (int i = 0; i < 3; ++i) {
        snprintf(t, sizeof t, v[i] < 99.95f ? "%.1f" : "%.0f", v[i]);
        c.textCenter(t, cx[i], 2, 2);
        c.textCenter(unit[i], cx[i], 20, 1);
    }
    c.fill(0, 31, (int)(128 * clamp01(left)), 1);
}

void message(Canvas &c, const char *l1, const char *l2) {
    c.clear();
    const int s1 = Canvas::textWidth(l1, 2) <= 128 ? 2 : 1;
    const int s2 = (l2 && Canvas::textWidth(l2, 2) <= 128) ? 2 : 1;
    if (!l2 || !*l2) {
        c.textCenter(l1, 64, s1 == 2 ? 9 : 12, s1);
        return;
    }
    c.textCenter(l1, 64, s1 == 2 ? 0 : 4, s1);
    c.textCenter(l2, 64, s2 == 2 ? 17 : 20, s2);
}

void battAlarm(Canvas &c, const UiModel &m) {
    c.clear();
    const bool crit = m.battLevel >= 2;
    const char *l1 = m.battLevel >= 3 ? "BATTERY EMPTY" : (crit ? "CHARGE NOW" : "BATTERY LOW");
    if (crit) {
        c.textCenter(l1, 64, 0, 2);
        c.invert(0, 0, 128, 15);
    } else {
        c.textCenter(l1, 64, 0, 2);
    }
    char t[24], r[12];
    if (m.battLevel >= 3) {
        snprintf(t, sizeof t, "SWITCHING OFF");
    } else {
        formatMinutes(r, m.minutesLeft);
        snprintf(t, sizeof t, "%d%% ~%s", m.battPct, r);
    }
    const int w = Canvas::textWidth(t, 2);
    const int x = 64 - (w + 16) / 2;
    battIcon(c, x, 21, m.battPct, false);
    c.text(t, x + 16, 17, 2);
}

void charge(Canvas &c, const UiModel &m) {
    c.clear();
    c.rect(0, 5, 44, 22);
    c.fill(44, 11, 3, 10);
    const int w = (m.battPct * 40 + 50) / 100;
    c.fill(2, 7, w, 18);
    // While charging a bar runs from the current level to the right end.
    if (m.charging == 1 && w < 40) {
        const int x = w + (int)((m.now % 1200) * (40 - w) / 1200);
        c.fill(2 + x, 7, 2, 18);
        c.fill(42, 7, 1, 18, false);
    }
    char t[24], h[12];
    snprintf(t, sizeof t, "%d%%", m.battPct);
    c.textCenter(t, 90, 0, 3);
    if (m.chargeFull) {
        snprintf(t, sizeof t, "FULLY CHARGED");
    } else if (m.charging != 1) {
        snprintf(t, sizeof t, "NOT CHARGING");
    } else if (m.minutesToFull >= 0) {
        formatHours(h, m.minutesToFull);
        snprintf(t, sizeof t, "FULL IN %s", h);
    } else {
        snprintf(t, sizeof t, "CHARGING");
    }
    c.textCenter(t, 90, 25, 1);
}

void info(Canvas &c, const UiModel &m, float sps, float sigma, const char *fw) {
    c.clear();
    char t[40], r[12];
    if (m.usb && m.charging >= 0) snprintf(t, sizeof t, "USB  %.2fV %d%%", m.battV, m.battPct);
    else if (m.usb) snprintf(t, sizeof t, "USB POWER  %.2fV", m.battV);
    else snprintf(t, sizeof t, "BATTERY %.2fV %d%%", m.battV, m.battPct);
    c.text(t, 0, 0);
    if (m.usb) {
        snprintf(t, sizeof t, "%s", m.charging < 0 ? "CHARGING / BENCH" : m.chargeFull ? "FULLY CHARGED" : m.charging ? "CHARGING" : "NOT CHARGING");
    } else {
        formatMinutes(r, m.minutesLeft);
        snprintf(t, sizeof t, "LEFT ~%s %s", r, m.battLearned ? "" : "(EST.)");
    }
    c.text(t, 0, 8);
    snprintf(t, sizeof t, "BLUETOOTH %s", m.bleConnected ? "LINKED" : "NOT LINKED");
    c.text(t, 0, 16);
    snprintf(t, sizeof t, "%dHZ +-%.3fG FW%s", (int)lroundf(sps), sigma, fw);
    c.text(t, 0, 24);
}

void menu(Canvas &c, int index, int count, const char *title, const char *value, const char *hint) {
    c.clear();
    char t[32];
    snprintf(t, sizeof t, "%d/%d %s", index + 1, count, title);
    c.text(t, 0, 0);
    c.textCenter(value, 64, 10, 2);
    if (hint) c.textCenter(hint, 64, 25, 1);
    c.fill(0, 8, 128, 1);
}

}  // namespace Ui
