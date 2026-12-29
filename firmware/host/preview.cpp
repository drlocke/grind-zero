// Renders the firmware screens on a PC (exact same drawing code) to raw frames.
// Output: one line per frame: "<name> <hex of 512 bytes>". tools/render_preview.py makes PNG/GIF.
#include <cstdio>
#include "Ui.h"

static void dump(const char *name, const Canvas &c) {
    printf("%s ", name);
    for (int i = 0; i < Canvas::BYTES; ++i) printf("%02x", c.buf[i]);
    printf("\n");
}

int main() {
    Canvas c;
    UiModel m; m.now = 0; m.weightValid = true; m.battPct = 78; m.bleConnected = true;
    m.grams = 0; Ui::main(c, m); dump("main_zero", c);
    m.grams = 32.00f; Ui::main(c, m); dump("main_dose", c);
    m.grams = 36.42f; m.timerS = 27.4f; m.flow = 1.8f; Ui::main(c, m); dump("main_shot", c);
    m.grams = 312.6f; m.timerS = 0; m.flow = 0; Ui::main(c, m); dump("main_heavy", c);
    m.grams = -4.07f; Ui::main(c, m); dump("main_negative", c);
    m.grams = 36.4f; m.decimals = 1; m.timerS = 27.4f; m.flow = 1.8f; Ui::main(c, m); dump("main_0.1g", c);
    m.decimals = 2; m.grams = 0;  m.timerS = 0; m.flow = 0;
    m.battLevel = 1; m.battPct = 13; m.minutesLeft = 82; Ui::main(c, m); dump("main_low", c);
    m.usb = true; Ui::main(c, m); dump("main_usb", c);
    {   // board C on USB
        UiModel u = m; u.battLevel = 0; u.battPct = 72; u.charging = 1; u.minutesToFull = 89;
        Ui::main(c, u); dump("charge_main", c);
        u.grams = 312.6f; u.timerS = 27.4f; u.flow = 1.8f; Ui::main(c, u); dump("charge_main_heavy", c);
        u.grams = -45.07f; u.timerS = 0; u.flow = 0; u.minutesToFull = 200; Ui::main(c, u); dump("charge_main_negative", c);
        u.grams = 0; u.minutesToFull = 89; u.now = 500; Ui::charge(c, u); dump("charge_card", c);
        u.battPct = 100; u.charging = 0; u.chargeFull = true; Ui::charge(c, u); dump("charge_card_full", c);
        Ui::main(c, u); dump("charge_main_full", c);
    }
    m.usb = false;
    m.battLevel = 0; m.battPct = 78; m.sleepHold = 0.6f; Ui::main(c, m); dump("main_sleephold", c); m.sleepHold = 0;
    m.autoSleepIn = 3; Ui::main(c, m); dump("main_autosleep", c); m.autoSleepIn = -1;
    m.battLevel = 1; m.battPct = 13; m.minutesLeft = 82; Ui::battAlarm(c, m); dump("alarm_low", c);
    m.battLevel = 2; m.battPct = 4; m.minutesLeft = 21; Ui::battAlarm(c, m); dump("alarm_critical", c);
    m.battLevel = 0; m.battPct = 78; m.minutesLeft = 465; m.battV = 3.95f;
    Ui::info(c, m, 10, 0.012f, "1.0.0"); dump("info", c);
    Ui::menu(c, 0, 5, "AUTO SLEEP", "10 MIN", "TARE=NEXT  POWER=CHANGE"); dump("menu_sleep", c);
    Ui::menu(c, 3, 5, "CALIBRATE", "PUT 100G", "POWER=OK  TARE=WEIGHT"); dump("menu_cal", c);
    Ui::message(c, "CALIBRATED", "OK"); dump("msg_cal", c);
    {   // dose mode and shot summary
        UiModel d; d.weightValid = true; d.battPct = 78; d.bleConnected = true; d.doseMode = true; d.ratio = 2;
        d.grams = 0; Ui::main(c, d); dump("dose_ask", c);
        d.grams = 18.02f; Ui::main(c, d); dump("dose_weigh", c);
        d.dose = 18.02f; d.grams = 0; Ui::main(c, d); dump("dose_ready", c);
        d.grams = 21.37f; d.timerS = 17.4f; d.flow = 1.6f; Ui::main(c, d); dump("dose_shot", c);
        d.grams = 36.11f; d.timerS = 27.4f; d.flow = 0.4f; Ui::main(c, d); dump("dose_reached", c);
        d.grams = -80.25f; d.timerS = 0; d.flow = 0; Ui::main(c, d); dump("dose_negative", c);
        Ui::message(c, "DOSE 18.0g", "TARGET 36.0g"); dump("dose_taken", c);
        Ui::summary(c, 36.42f, 27.4f, 0, 0.7f); dump("summary", c);
        Ui::summary(c, 36.42f, 27.4f, 18.02f, 0.4f); dump("summary_dose", c);
        Ui::summary(c, 112.6f, 128.4f, 0, 1); dump("summary_long", c);
        Ui::menu(c, 4, 11, "AUTO TIMER", "ON", "TARE=NEXT  POWER=CHANGE"); dump("menu_timer", c);
        Ui::menu(c, 6, 11, "DOSE MODE", "1:2.0", "TARE=NEXT  POWER=CHANGE"); dump("menu_dose", c);
        Ui::menu(c, 7, 11, "BLUETOOTH", "2 DEVICES", "TARE=NEXT  POWER=CHANGE"); dump("menu_bluetooth", c);
        Ui::menu(c, 8, 11, "SLEEP WITH MACHINE", "ON", "TARE=NEXT  POWER=CHANGE"); dump("menu_machine", c);
    }
    // animations
    UiModel b; b.weightValid = true; b.battPct = 78; b.grams = 0;
    char n[32];
    for (uint32_t t = 0; t <= Ui::BOOT_PASS_MS + Ui::BOOT_HOLD_MS + 40; t += 20) {
        if (t < Ui::BOOT_PASS_MS + Ui::BOOT_HOLD_MS) Ui::boot(c, t); else Ui::main(c, b);
        snprintf(n, sizeof n, "boot_%04u", t); dump(n, c);
    }
    Canvas from; b.grams = 0; Ui::main(from, b);
    for (uint32_t t = 0; t <= Ui::SLEEP_ANIM_MS + 20; t += 20) {
        Ui::sleep(c, from, t); snprintf(n, sizeof n, "sleep_%04u", t); dump(n, c);
    }
}
