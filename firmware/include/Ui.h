// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// All screens. Pure C++ drawing into a Canvas: the firmware and the PC preview
// tool (tools/host) use exactly this code.
#pragma once

#include <stdint.h>

#include "Canvas.h"

struct UiModel {
    uint32_t now = 0;
    // weight
    float grams = 0;
    bool weightValid = false;  // scale ready (boot tare done)
    bool sensorOk = true;
    int decimals = 2;          // user setting: 2 = 0.01 g, 1 = 0.1 g
    // shot
    float timerS = 0;
    bool timerRunning = false;
    float flow = 0;
    // dose mode
    bool doseMode = false;
    float dose = 0;            // g, 0 = not weighed yet
    float ratio = 2;           // 1:ratio
    // battery
    int battPct = 100;
    int battLevel = 0;         // 0 ok, 1 low, 2 critical, 3 empty
    bool usb = false;
    int charging = -1;         // -1 unknown, 0 not charging, 1 charging
    bool chargeFull = false;   // on USB, charge finished
    int minutesToFull = -1;    // -1 = unknown
    bool battPresent = true;
    int minutesLeft = -1;
    bool battLearned = false;
    float battV = 0;
    // link
    bool bleConnected = false;
    // transient
    float sleepHold = 0;       // 0..1 while POWER is held
    int autoSleepIn = -1;      // seconds, shown in the last few seconds
};

namespace Ui {
// Startup animation: the bean rolls through and leaves "GRIND ZERO" behind. After
// BOOT_PASS_MS the full wordmark stands; the caller switches to the main screen once
// BOOT_HOLD_MS have passed AND the first weight is valid.
static const uint32_t BOOT_PASS_MS = 650;
static const uint32_t BOOT_HOLD_MS = 150;
void boot(Canvas &c, uint32_t t);
// Main weight screen.
void main(Canvas &c, const UiModel &m);
// "Switch off" animation based on the current frame; returns false when done.
static const uint32_t SLEEP_ANIM_MS = 360;
bool sleep(Canvas &c, const Canvas &from, uint32_t t);
// Finished shot: weight, time, mean flow; `left` = 1..0 is the time the screen still stays.
void summary(Canvas &c, float grams, float seconds, float dose, float left);
// Two-line message, both lines large if they fit.
void message(Canvas &c, const char *l1, const char *l2);
// Battery alarm card.
void battAlarm(Canvas &c, const UiModel &m);
// Charging card (after plugging in USB or switching on with USB connected).
void charge(Canvas &c, const UiModel &m);
// Info page (battery, forecast, link, sensor).
void info(Canvas &c, const UiModel &m, float sps, float sigma, const char *fw);
// Settings menu entry.
void menu(Canvas &c, int index, int count, const char *title, const char *value, const char *hint);
// Helpers used by several screens.
void formatMinutes(char *out, int minutes);
void formatHours(char *out, int minutes);  // "1.5h"
void battIcon(Canvas &c, int x, int y, int pct, bool hollowBlink);
}  // namespace Ui
