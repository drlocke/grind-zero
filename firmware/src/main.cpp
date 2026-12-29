// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
// https://github.com/031devstudios/weighmybru2 - changed for GRIND ZERO: BLE only (no
// WiFi / web UI / ESP-NOW), new filter and tare, new UI, battery forecast, deep sleep.
//
// Cores: NimBLE host + controller on core 0, HX711 task and this loop on core 1
// (board C, ESP32-C3: everything on its single core).
#include <Arduino.h>
#include <HWCDC.h>
#include <Preferences.h>
#include <driver/gpio.h>
#include <esp_sleep.h>
#include <soc/soc_caps.h>
#if SOC_PM_SUPPORT_EXT_WAKEUP
#include <driver/rtc_io.h>
#endif
#include <esp_bt.h>
#include <esp_phy_init.h>
#include <esp_timer.h>

#include "Battery.h"
#include "BleScale.h"
#include "Buttons.h"
#include "Config.h"
#include "Oled.h"
#include "ScaleEngine.h"
#include "ShotTracker.h"
#include "ShownWeight.h"
#include "Ui.h"

namespace {

// ---------------------------------------------------------------- settings
const int SLEEP_CHOICES[] = {5, 10, 15, 20, 30, 60, 0};  // minutes, 0 = off
const uint8_t CONTRAST[] = {0x10, 0x50, 0xCF};
const char *const BRIGHT_NAMES[] = {"LOW", "MID", "HIGH"};
const uint8_t CONTRAST_DIM = 0x01;
const uint32_t DIM_AFTER_MS = 20000;
// Screen off after inactivity (seconds, 0 = never). The OLED is one of the largest consumers.
const int SCREEN_CHOICES[] = {30, 60, 120, 300, 0};
const uint32_t INFO_MS = 6000;
const uint32_t MENU_TIMEOUT_MS = 20000;
const uint32_t ALARM_SHOW_MS = 2500;
const uint32_t CHARGE_SHOW_MS = 4000;
const uint32_t LOW_REMIND_MS = 10UL * 60 * 1000;
const uint32_t CRIT_REMIND_MS = 3UL * 60 * 1000;
const float ACTIVITY_GRAMS = 0.5f;
const int CAL_WEIGHTS[] = {50, 100, 200, 250, 500};
const int CAL_N = 5;
const float RATIOS[] = {0, 1.5f, 2, 2.5f, 3};  // dose mode, 0 = off
const int RATIO_N = 5;
const uint32_t SUMMARY_MS = 8000;
// What counts as a shot for the summary (not: a tap on the plate, weighing beans).
const float SHOT_MIN_S = 10, SHOT_MIN_G = 8;
const uint32_t MACHINE_SLEEP_MS = 120000;  // the machine has been off for this long

struct Settings {
    int sleepMin = 15;
    int screenOffS = 60;
    int decimals = 2;
    int bright = 1;
    bool autoTimer = true;      // the timer follows the shot
    bool summary = true;        // show the finished shot
    int dose = 0;               // dose mode, index of RATIOS
    int links = 2;              // Bluetooth: 0 = off, else number of devices at the same time
    bool machineSleep = true;   // sleep when the machine is switched off
    void load() {
        Preferences p;
        p.begin("gz", true);
        sleepMin = p.getInt("sleep_m", 15);  // new key: the old 5 min default was too short
        screenOffS = p.getInt("scr_s", 60);
        decimals = p.getInt("decimals", 2);
        bright = p.getInt("bright", 1);
        autoTimer = p.getBool("autotimer", true);
        summary = p.getBool("summary", true);
        dose = p.getInt("dose", 0);
        links = p.getInt("links", 2);
        machineSleep = p.getBool("m_sleep", true);
        p.end();
        if (dose < 0 || dose >= RATIO_N) dose = 0;
        if (links < 0 || links > BleScale::MAX_LINKS) links = 2;
        if (bright < 0 || bright > 2) bright = 1;
        if (decimals != 1 && decimals != 2) decimals = 2;
    }
    void save() const {
        Preferences p;
        p.begin("gz", false);
        p.putInt("sleep_m", sleepMin);
        p.putInt("scr_s", screenOffS);
        p.putInt("decimals", decimals);
        p.putInt("bright", bright);
        p.putBool("autotimer", autoTimer);
        p.putBool("summary", summary);
        p.putInt("dose", dose);
        p.putInt("links", links);
        p.putBool("m_sleep", machineSleep);
        p.end();
    }
} settings;

// ---------------------------------------------------------------- objects
ScaleEngine scale;
BleScale ble;
Battery battery;
Buttons buttons;
Oled oled;
Canvas canvas;

enum class State : uint8_t { BOOT, MAIN, INFO, MENU, CAL_EMPTY, CAL_WEIGHT, MESSAGE, ALARM, CHARGE };
State state = State::BOOT;
uint32_t stateSince = 0;
uint32_t loopNow = 0;  // millis() at the start of the current loop pass; all timing uses it
uint32_t bootMs = 0;
bool readyLogged = false;
bool lastUsb = false;
float chargeCardGrams = 0;
uint32_t bootFrames = 0, bootLastFrame = 0, bootMaxGap = 0;

// Start-up record of the previous boot. Survives resets (not power loss), so the boot
// after a deep-sleep wake can be inspected although opening the USB port resets the chip.
struct BootRecord {
    uint32_t magic, wake, setupMs, readyMs, animMs, frames, maxGap;
};
RTC_NOINIT_ATTR BootRecord lastBoot;
BootRecord thisBoot;
const uint32_t BOOT_MAGIC = 0x475A4231;

// shot timer (same tap cycle as WeighMyBru²: start -> stop -> reset)
struct Timer {
    enum { STOPPED, RUNNING, PAUSED } s = STOPPED;
    uint32_t startMs = 0, heldMs = 0;
    bool automatic = false;  // run by the shot recognition, not by a key
    float seconds(uint32_t now) const {
        if (s == RUNNING) return (now - startMs) / 1000.0f;
        if (s == PAUSED) return heldMs / 1000.0f;
        return 0;
    }
    void start(uint32_t now) {
        if (s == RUNNING) return;
        startMs = now - (s == PAUSED ? heldMs : 0);
        s = RUNNING;
        automatic = false;
    }
    void stop(uint32_t now) {
        if (s != RUNNING) return;
        heldMs = now - startMs;
        s = PAUSED;
    }
    void reset() { s = STOPPED; heldMs = 0; }
    void cycle(uint32_t now) {
        if (s == STOPPED) start(now);
        else if (s == RUNNING) stop(now);
        else reset();
    }
} timer;

// commands from BLE (NimBLE task, core 0) -> handled in loop
volatile bool bleTimerStart = false, bleTimerStop = false, bleTimerReset = false, bleTare = false;

// display / activity
ShownWeight shown;

// shot recognition, dose mode
ShotTracker shot;
DoseTracker dose;
bool shotSinceTare = false, shotFinished = false;
uint32_t summaryUntil = 0, doseShownUntil = 0;  // drawn over the main screen, the keys keep working
float summaryGrams = 0, summarySeconds = 0;
float activityRef = 0;
uint32_t lastActivity = 0;
uint32_t lastBleCount = 0;
bool dimmed = false;
bool screenOff = false;
int menuIndex = 0;
int calWeightIdx = 1;
char msg1[24], msg2[24];
uint32_t msgUntil = 0;
State msgReturn = State::MAIN;
Battery::Level shownLevel = Battery::Level::OK;
uint32_t lastAlarmMs = 0;

// serial diagnostics
String cli;
uint32_t loopMaxUs = 0, loopSumUs = 0, loopCount = 0;  // work per loop pass, without the pause at its end
bool radioOn = false;                                  // Bluetooth was started at boot
uint32_t wakeAfterS = 0;                               // "sleep 3": wake up by timer
uint32_t clkStreamUntil = 0;
struct Noise {
    bool on = false;
    uint32_t until = 0, lastSample = 0;
    int n = 0;
    double s = 0, ss = 0, rs = 0, rss = 0;
} noise;

void setState(State s) {
    state = s;
    stateSince = loopNow;
}

// Elapsed time that never underflows (a timestamp taken later than `now` counts as 0).
uint32_t since(uint32_t now, uint32_t then) { return (int32_t)(now - then) > 0 ? now - then : 0; }

void showMessage(const char *a, const char *b, uint32_t ms, State back = State::MAIN) {
    strncpy(msg1, a, sizeof msg1 - 1);
    msg1[sizeof msg1 - 1] = 0;
    strncpy(msg2, b ? b : "", sizeof msg2 - 1);
    msg2[sizeof msg2 - 1] = 0;
    msgUntil = loopNow + ms;
    msgReturn = back;
    setState(State::MESSAGE);
}

void touchActivity() { lastActivity = loopNow; }

// Charging card: only on boards that know the charger state, and only with a cell.
void showCharge(float grams) {
    if (!battery.usb() || battery.charging() < 0 || !battery.present()) return;
    chargeCardGrams = grams;
    setState(State::CHARGE);
}

UiModel model(const ScaleEngine::Snapshot &s, uint32_t now) {
    UiModel m;
    m.now = now;
    m.grams = shown.grams();
    m.weightValid = s.ready;
    m.sensorOk = s.connected || now - bootMs < 2500;
    m.decimals = settings.decimals;
    m.timerS = timer.seconds(now);
    m.timerRunning = timer.s == Timer::RUNNING;
    m.flow = s.flow > 0 ? s.flow : 0;  // taking the cup away is not "negative flow"
    m.doseMode = settings.dose > 0;
    m.dose = dose.dose();
    m.ratio = RATIOS[settings.dose];
    m.battPct = battery.percent();
    m.battLevel = (int)battery.level();
    m.usb = battery.usb();
    m.charging = battery.charging();
    m.chargeFull = battery.full();
    m.minutesToFull = battery.minutesToFull();
    m.battPresent = battery.present();
    m.minutesLeft = battery.minutesLeft();
    m.battLearned = battery.learned();
    m.battV = battery.volts();
    m.bleConnected = ble.connected();
    return m;
}

// ---------------------------------------------------------------- shot, dose, timer
// After every tare, from a key or over Bluetooth.
void tared(bool overBle) {
    const uint32_t now = loopNow;
    shown.zero();
    dose.tared();
    shotSinceTare = false;
    summaryUntil = 0;
    if (overBle) doseShownUntil = 0;
    // The machine tares at the start of a shot: the timer starts anew, unless the user is running it.
    if (!overBle || (settings.autoTimer && !(timer.s == Timer::RUNNING && !timer.automatic))) timer.reset();
    // With a machine around only its tare announces a shot; a key may also be about weighing beans.
    const bool weighing = settings.dose > 0 && dose.dose() == 0;
    if (overBle || (!ble.machineLinked() && !weighing)) shot.arm(now);
    else shot.cancel();
}

void showDose() {
    shotFinished = false;
    summaryUntil = 0;
    doseShownUntil = loopNow + 1800;
}

void tareKey(const ScaleEngine::Snapshot &s) {
    if (shotFinished) dose.clear();  // the next beans
    shotFinished = false;
    if (settings.dose > 0 && !shotSinceTare && dose.tareKey(s.grams, s.stable)) showDose();
    scale.tare();
    tared(false);
}

void showSummary(float grams, float seconds) {
    if (seconds < SHOT_MIN_S || grams < SHOT_MIN_G) return;
    shotFinished = true;
    if (!settings.summary) return;
    summaryGrams = grams;
    summarySeconds = seconds;
    summaryUntil = loopNow + SUMMARY_MS;
    touchActivity();
}

void shotLoop(const ScaleEngine::Snapshot &s) {
    if (s.tarePending || !s.ready) return;
    const uint32_t now = loopNow;
    switch (shot.update(s.grams, s.flow, s.stable, now)) {
        case ShotTracker::STARTED:
            shotSinceTare = true;
            if (settings.autoTimer && timer.s != Timer::RUNNING) {
                timer.reset();
                timer.start(now);
                timer.startMs = shot.startMs();  // when the first drops fell
                timer.automatic = true;
            }
            break;
        case ShotTracker::RESUMED:
            summaryUntil = 0;
            if (timer.automatic && timer.s == Timer::PAUSED) timer.s = Timer::RUNNING;  // the pause counts
            break;
        case ShotTracker::STOPPED:
            if (timer.automatic && timer.s == Timer::RUNNING) {
                timer.s = Timer::PAUSED;
                timer.heldMs = shot.durationMs();
                showSummary(shot.grams(), timer.heldMs / 1000.0f);
            }
            break;
        default:
            break;
    }
    if (summaryUntil && timer.automatic) summaryGrams = shot.grams();  // the last drops
    if (settings.dose > 0 && state == State::MAIN && dose.update(s.grams, s.stable, shotSinceTare && dose.dose() > 0, now))
        showDose();
}

void timerKey(const ScaleEngine::Snapshot &s) {
    const bool wasRunning = timer.s == Timer::RUNNING;
    summaryUntil = doseShownUntil = 0;
    shot.cancel();  // the user takes over
    timer.cycle(loopNow);
    timer.automatic = false;
    if (wasRunning) showSummary(s.grams, timer.heldMs / 1000.0f);
}

// ---------------------------------------------------------------- sleep
void goToSleep(const char *why) {
    Serial.printf("sleep: %s\n", why);
    esp_sleep_disable_wakeup_source(ESP_SLEEP_WAKEUP_ALL);  // left over from loopPause()
    gpio_wakeup_disable((gpio_num_t)PIN_HX711_DOUT);
    if (wakeAfterS) esp_sleep_enable_timer_wakeup(wakeAfterS * 1000000ULL);
    battery.persist();
    ble.end();
    // switch-off animation from the current frame (skipped when the screen is already dark)
    Canvas from = canvas;
    const uint32_t t0 = millis();
    for (; !screenOff;) {
        const uint32_t t = millis() - t0;
        if (!Ui::sleep(canvas, from, t)) break;
        oled.show(canvas);
        delay(10);
    }
    canvas.clear();
    oled.show(canvas);
    oled.off();
    scale.powerDown();
    gpio_hold_en((gpio_num_t)PIN_HX711_SCK);  // keep HX711 powered down (SCK high)
    gpio_deep_sleep_hold_en();
#if PIN_RGB_LED >= 0
    neopixelWrite(PIN_RGB_LED, 0, 0, 0);
#endif
    // Without a clean goodbye the machine keeps the last weight until its link times out (~2.5 s).
    const uint32_t b = millis();
    while (ble.connected() && millis() - b < 300) delay(5);
    // Only the POWER key wakes the scale. Still held, it would do so at once.
    const uint32_t w = millis();
    while (digitalRead(PIN_BTN_POWER) && millis() - w < 3000) delay(10);
#ifdef GZ_BOARD_C
    // Besides the POWER key, USB wakes the scale only when it is absent now: a present USB would
    // wake it at once, and wake on LOW needs the internal pull resistors off (concept, section 12).
    uint64_t wake = 1ULL << PIN_BTN_POWER;
    if (!digitalRead(PIN_USB_PRESENT)) wake |= 1ULL << PIN_USB_PRESENT;
    gpio_hold_en((gpio_num_t)PIN_CHARGER_CE);  // keep the pull-ups of U0RXD / U0TXD off
    gpio_hold_en((gpio_num_t)PIN_SW_SENSE);
    esp_deep_sleep_enable_gpio_wakeup(wake, ESP_GPIO_WAKEUP_GPIO_HIGH);
#else
    esp_sleep_pd_config(ESP_PD_DOMAIN_RTC_PERIPH, ESP_PD_OPTION_ON);
    rtc_gpio_pullup_dis((gpio_num_t)PIN_BTN_POWER);
    rtc_gpio_pulldown_en((gpio_num_t)PIN_BTN_POWER);
    esp_sleep_enable_ext1_wakeup(1ULL << PIN_BTN_POWER, ESP_EXT1_WAKEUP_ANY_HIGH);
#endif
    Serial.flush();
    esp_deep_sleep_start();
}

// Pause at the end of a loop pass. Without Bluetooth and USB the chip sleeps meanwhile; the HX711 wakes it for
// every conversion, so the scale measures and reacts as fast as before. (With Bluetooth the radio needs the clocks.)
struct LightSleep {
    uint32_t forcedUntil = 0;  // "lp 10": test on USB
    uint32_t sleptUs = 0, sinceMs = 0, sleeps = 0, samples = 0;
} light;

void loopPause(uint32_t ms) {
#ifdef GZ_BOARD_C
    const bool forced = light.forcedUntil && (int32_t)(light.forcedUntil - millis()) > 0;
    if ((settings.links == 0 && !battery.usb()) || forced) {
        const uint32_t t0 = millis();
        vTaskDelay(1);  // the idle task needs its share (watchdog)
        for (;;) {
            scale.poll();  // higher priority: a finished conversion has been read when this returns
            const uint32_t gone = millis() - t0;
            if (gone >= ms) return;
            if (!digitalRead(PIN_HX711_DOUT)) {  // not read: sensor fault
                delay(ms - gone);
                return;
            }
            esp_sleep_enable_timer_wakeup((ms - gone) * 1000ULL);
            gpio_wakeup_enable((gpio_num_t)PIN_HX711_DOUT, GPIO_INTR_LOW_LEVEL);
            esp_sleep_enable_gpio_wakeup();
            const int64_t us = esp_timer_get_time();
            esp_light_sleep_start();
            light.sleptUs += (uint32_t)(esp_timer_get_time() - us);
            ++light.sleeps;
        }
    }
#endif
    delay(ms);
}

// ---------------------------------------------------------------- menu
enum MenuItem : int { M_SLEEP, M_SCREEN, M_DECIMALS, M_BRIGHT, M_TIMER, M_SUMMARY, M_DOSE, M_BLE, M_MACHINE, M_CAL, M_EXIT, MENU_N };
const char *const MENU_HINT = "TARE=NEXT  POWER=CHANGE";

void menuRender(Canvas &c) {
    char v[24];
    const auto item = [&c](const char *title, const char *value, const char *hint = MENU_HINT) {
        Ui::menu(c, menuIndex, MENU_N, title, value, hint);
    };
    const auto onOff = [](bool on) { return on ? "ON" : "OFF"; };
    switch (menuIndex) {
        case M_SLEEP:
            if (settings.sleepMin == 0) snprintf(v, sizeof v, "OFF");
            else snprintf(v, sizeof v, "%d MIN", settings.sleepMin);
            item("AUTO SLEEP", v);
            break;
        case M_SCREEN:
            if (settings.screenOffS == 0) snprintf(v, sizeof v, "NEVER");
            else if (settings.screenOffS < 60) snprintf(v, sizeof v, "%d S", settings.screenOffS);
            else snprintf(v, sizeof v, "%d MIN", settings.screenOffS / 60);
            item("SCREEN OFF", v);
            break;
        case M_DECIMALS: item("RESOLUTION", settings.decimals == 2 ? "0.01 G" : "0.1 G"); break;
        case M_BRIGHT: item("BRIGHTNESS", BRIGHT_NAMES[settings.bright]); break;
        case M_TIMER: item("AUTO TIMER", onOff(settings.autoTimer)); break;
        case M_SUMMARY: item("SHOT SUMMARY", onOff(settings.summary)); break;
        case M_DOSE:
            if (settings.dose == 0) snprintf(v, sizeof v, "OFF");
            else snprintf(v, sizeof v, "1:%.1f", RATIOS[settings.dose]);
            item("DOSE MODE", v);
            break;
        case M_BLE:
            item("BLUETOOTH", settings.links == 0 ? "OFF" : settings.links == 1 ? "1 DEVICE" : "2 DEVICES");
            break;
        case M_MACHINE: item("SLEEP WITH MACHINE", onOff(settings.machineSleep)); break;
        case M_CAL: item("CALIBRATE", "START", "TARE=NEXT  POWER=START"); break;
        default: item("DONE", "EXIT", "TARE=NEXT  POWER=EXIT"); break;
    }
}

template <typename T, int N> T nextOf(const T (&list)[N], T now) {
    int i = 0;
    while (i < N && list[i] != now) ++i;
    return list[(i + 1) % N];
}

void menuLeave() {
    settings.save();
    setState(State::MAIN);
    if ((settings.links > 0) != radioOn) {  // the radio is only set up or left out at start-up
        Ui::message(canvas, settings.links > 0 ? "BLUETOOTH ON" : "BLUETOOTH OFF", "RESTARTING");
        oled.show(canvas);
        ble.end();
        delay(1200);
        ESP.restart();
    }
    ble.setMaxLinks(settings.links);
    if (settings.dose == 0) dose.clear();
}

void menuChange() {
    switch (menuIndex) {
        case M_SLEEP: settings.sleepMin = nextOf(SLEEP_CHOICES, settings.sleepMin); break;
        case M_SCREEN: settings.screenOffS = nextOf(SCREEN_CHOICES, settings.screenOffS); break;
        case M_DECIMALS: settings.decimals = settings.decimals == 2 ? 1 : 2; break;
        case M_BRIGHT:
            settings.bright = (settings.bright + 1) % 3;
            oled.contrast(CONTRAST[settings.bright]);
            break;
        case M_TIMER: settings.autoTimer = !settings.autoTimer; break;
        case M_SUMMARY: settings.summary = !settings.summary; break;
        case M_DOSE: settings.dose = (settings.dose + 1) % RATIO_N; break;
        case M_BLE: settings.links = (settings.links + 2) % 3; break;  // 2 -> 1 -> off
        case M_MACHINE: settings.machineSleep = !settings.machineSleep; break;
        case M_CAL: setState(State::CAL_EMPTY); break;
        default: menuLeave(); break;
    }
}

// ---------------------------------------------------------------- serial CLI
void printInfo() {
    const auto s = scale.get();
    Serial.printf("GRIND ZERO %s (%s)  up %lus\n", GZ_FW_VERSION, GZ_BASE_VERSION, millis() / 1000);
    Serial.printf("scale: %s ready=%d %.3fg shown=%.2fg flow=%.2fg/s stable=%d sigma=%.4fg %.1fSPS factor=%.3f raw=%ld\n",
                  s.connected ? "ok" : "MISSING", s.ready, s.grams, shown.grams(), s.flow, s.stable, s.sigma, s.sps,
                  scale.factor(), (long)s.lastRaw);
    Serial.printf("battery: %.3fV %d%% level=%d usb=%d charging=%d left=%dmin rate=%.1f%%/h learned=%d\n",
                  battery.volts(), battery.percent(), (int)battery.level(), battery.usb(),
                  battery.charging(),
                  battery.minutesLeft(), battery.ratePctPerHour(), battery.learned());
    if (battery.charging() >= 0)
        Serial.printf("charge: full=%d gauge rate=%.1f%%/h to full=%dmin\n", battery.full(), battery.chargeRate(),
                      battery.minutesToFull());
    Serial.printf("ble: ready=%d links=%d/%d machine=%d connects=%lu name=\"%s\" addr=%s\n", ble.ready(), ble.links(),
                  settings.links, ble.machineLinked(),
                  (unsigned long)ble.connectCount(), BLE_NAME,
                  ble.ready() ? NimBLEDevice::getAddress().toString().c_str() : "-");
    Serial.printf("settings: sleep=%dmin screen_off=%ds decimals=%d bright=%d screen=%s\n", settings.sleepMin,
                  settings.screenOffS, settings.decimals, settings.bright, screenOff ? "off" : "on");
    Serial.printf("          timer=%d summary=%d dose=%.1f links=%d msleep=%d\n", settings.autoTimer, settings.summary,
                  RATIOS[settings.dose], settings.links, settings.machineSleep);
    Serial.println(GZ_KEYS_INFO);
    Serial.printf("loop: %lu us on average, %lu us at most (since the last info)\n",
                  (unsigned long)(loopCount ? loopSumUs / loopCount : 0), (unsigned long)loopMaxUs);
    loopMaxUs = loopSumUs = loopCount = 0;
    if (light.sleeps)
        Serial.printf("light sleep: %lu times, %.0f%% of the time, %.1f SPS\n", (unsigned long)light.sleeps,
                      light.sleptUs / 10.0f / (float)(light.sinceMs + 1), 1000.0f * light.samples / (float)(light.sinceMs + 1));
}

void handleCommand(String line) {
    line.trim();
    if (!line.length()) return;
    const int sp = line.indexOf(' ');
    const String cmd = sp < 0 ? line : line.substring(0, sp);
    const String arg = sp < 0 ? "" : line.substring(sp + 1);
    if (cmd == "help") {
        Serial.println("commands: info | tare | cal <grams> | factor [value] | batcal <volts> | noise [s] | blescan [s] | txp <dBm> | phycal | clk | raw [s] | rate <10|80> | oled <on|off> | radio off | lp [s]");
        Serial.println("          set sleep <min|0> | set screen <s|0> | set dec <1|2> | set bright <0..2>");
        Serial.println("          set timer <0|1> | set summary <0|1> | set dose <0|1.5|2|2.5|3> | set links <0|1|2> | set msleep <0|1> | fb | sleep | reboot");
    } else if (cmd == "info") {
        printInfo();
    } else if (cmd == "tare") {
        scale.tare();
        Serial.println("ok");
    } else if (cmd == "cal") {
        const float g = arg.toFloat();
        if (g > 0 && scale.calibrate(g)) {
            Preferences p;
            p.begin("scale", false);  // same key as WeighMyBru², calibration survives updates
            p.putFloat("calib", scale.factor());
            p.end();
            Serial.printf("calibrated: factor=%.4f\n", scale.factor());
        } else {
            Serial.println("calibration failed (load not steady or no grams given)");
        }
    } else if (cmd == "factor") {
        if (arg.length()) Serial.println("use 'cal <grams>' with a known weight instead");
        Serial.printf("factor=%.4f\n", scale.factor());
    } else if (cmd == "batcal") {
        const float v = arg.toFloat();
#ifdef GZ_BOARD_C
        Serial.println("not needed: the MAX17048 fuel gauge is factory calibrated");
        if (false) {
#else
        if (v > 3.0f && v < 4.4f) {
#endif
            battery.calibrate(v);
            Serial.printf("battery calibrated to %.3fV\n", v);
        } else {
            Serial.println("usage: batcal 3.95  (voltage measured with a multimeter)");
        }
    } else if (cmd == "noise") {
        noise = Noise();
        noise.on = true;
        noise.until = millis() + (arg.length() ? arg.toInt() : 10) * 1000UL;
        Serial.println("collecting... keep the scale untouched");
    } else if (cmd == "set") {
        const int s2 = arg.indexOf(' ');
        const String k = arg.substring(0, s2), v = arg.substring(s2 + 1);
        if (k == "sleep") settings.sleepMin = v.toInt();
        else if (k == "screen") settings.screenOffS = v.toInt();
        else if (k == "dec") settings.decimals = v.toInt() == 1 ? 1 : 2;
        else if (k == "bright") { settings.bright = constrain(v.toInt(), 0, 2); oled.contrast(CONTRAST[settings.bright]); }
        else if (k == "timer") settings.autoTimer = v.toInt();
        else if (k == "summary") settings.summary = v.toInt();
        else if (k == "msleep") settings.machineSleep = v.toInt();
        else if (k == "links") settings.links = constrain(v.toInt(), 0, BleScale::MAX_LINKS);
        else if (k == "dose") {
            settings.dose = 0;
            for (int i = 0; i < RATIO_N; ++i) if (fabsf(RATIOS[i] - v.toFloat()) < 0.05f) settings.dose = i;
        }
        menuLeave();
        printInfo();
    } else if (cmd == "blescan") {  // diagnostic: what does this board's radio hear?
        NimBLEScan *sc = NimBLEDevice::getScan();
        sc->setActiveScan(true);
        sc->setInterval(100);
        sc->setWindow(99);
        NimBLEScanResults r = sc->start(arg.length() ? arg.toInt() : 8, false);
        Serial.printf("blescan: %d devices\n", r.getCount());
        for (int i = 0; i < r.getCount(); ++i) {
            NimBLEAdvertisedDevice d = r.getDevice(i);
            Serial.printf("  %s rssi=%d name='%s'\n", d.getAddress().toString().c_str(), d.getRSSI(), d.getName().c_str());
        }
        sc->clearResults();
    } else if (cmd == "txp") {  // BLE TX power test in dBm (-24 .. +21, steps of 3; ESP32-S3 levels 0..15)
        const int dbm = constrain(arg.toInt(), -24, 21);
        const esp_power_level_t l = (esp_power_level_t)((dbm + 24) / 3);
        const esp_ble_power_type_t types[] = {ESP_BLE_PWR_TYPE_DEFAULT, ESP_BLE_PWR_TYPE_ADV, ESP_BLE_PWR_TYPE_SCAN,
                                              ESP_BLE_PWR_TYPE_CONN_HDL0, ESP_BLE_PWR_TYPE_CONN_HDL1};
        NimBLEDevice::stopAdvertising();
        for (auto t : types) esp_ble_tx_power_set(t, l);
        NimBLEDevice::startAdvertising();
        Serial.printf("ble tx power %d dBm (level %d), adv reads back level %d\n", -24 + 3 * (int)l, (int)l,
                      (int)esp_ble_tx_power_get(ESP_BLE_PWR_TYPE_ADV));
    } else if (cmd == "phycal") {  // erase stored RF calibration -> full calibration on next boot
        Serial.printf("erase phy cal data: %d, restarting\n", (int)esp_phy_erase_cal_data_in_nvs());
        Serial.flush();
        delay(200);
        ESP.restart();
    } else if (cmd == "clk") {  // stream the crystal-derived microsecond counter (ppm measurement vs. host)
        clkStreamUntil = millis() + (arg.length() ? arg.toInt() : 10) * 1000UL;
    } else if (cmd == "rate") {  // HX711 10 or 80 SPS (until the next restart)
        scale.setFast(arg.toInt() >= 40);
    } else if (cmd == "oled") {  // noise test: display and its charge pump off
        if (arg == "off") oled.off(); else oled.on();
    } else if (cmd == "radio") {  // noise test: Bluetooth controller off until the next restart
        NimBLEDevice::stopAdvertising();
        Serial.printf("radio off: %d\n", (int)esp_bt_controller_disable());
    } else if (cmd == "raw") {  // record every HX711 sample (blocks the display meanwhile)
        const uint32_t end = millis() + (arg.length() ? arg.toInt() : 10) * 1000UL;
        uint32_t i = scale.rawCount();
        Serial.printf("RAW begin factor=%.3f\n", scale.factor());
        while ((int32_t)(end - millis()) > 0) {
            for (; i != scale.rawCount(); ++i) Serial.printf("%ld\n", (long)scale.rawAt(i));
            delay(10);
        }
        Serial.println("RAW end");
    } else if (cmd == "fb") {  // frame buffer dump for screenshots (tools/render_preview.py)
        Serial.print("FB ");
        for (int i = 0; i < Canvas::BYTES; ++i) Serial.printf("%02x", canvas.buf[i]);
        Serial.println();
    } else if (cmd == "sleep") {
        wakeAfterS = max(0L, arg.toInt());  // "sleep 3": wake up by timer as well (test of the wake-up path)
        goToSleep("serial command");
    } else if (cmd == "lp") {  // light sleep between the conversions although USB is there (the port drops out)
        const uint32_t s = arg.length() ? arg.toInt() : 10;
        light = LightSleep();
        light.sinceMs = s * 1000;
        light.samples = scale.get().samples;
        light.forcedUntil = millis() + s * 1000;
    } else if (cmd == "reboot") {
        ESP.restart();
    } else {
        Serial.println("unknown command, try 'help'");
    }
}

void clkStream() {
    // Tight loop for the measurement: print the timer every 50 ms, nothing else runs meanwhile.
    while ((int32_t)(clkStreamUntil - millis()) > 0) {
        static int64_t next = 0;
        const int64_t now = esp_timer_get_time();
        if (now >= next) {
            Serial.printf("CLK %lld\n", (long long)now);
            next = now + 50000;
        }
        delayMicroseconds(200);
    }
    clkStreamUntil = 0;
}

void serialLoop() {
    while (Serial.available()) {
        const char ch = (char)Serial.read();
        if (ch == '\n' || ch == '\r') {
            handleCommand(cli);
            cli = "";
            if (clkStreamUntil) clkStream();
        } else if (cli.length() < 64) {
            cli += ch;
        }
    }
}

void noiseLoop(const ScaleEngine::Snapshot &s) {
    if (!noise.on) return;
    if (s.samples != noise.lastSample) {
        noise.lastSample = s.samples;
        const double rg = (s.lastRaw - (double)0) / scale.factor();
        noise.n++;
        noise.s += s.grams;
        noise.ss += (double)s.grams * s.grams;
        noise.rs += rg;
        noise.rss += rg * rg;
    }
    if (millis() >= noise.until) {
        noise.on = false;
        const double n = noise.n;
        if (n < 3) {
            Serial.println("noise: too few samples");
            return;
        }
        const double mf = noise.s / n, sf = sqrt(fmax(0, noise.ss / n - mf * mf));
        const double mr = noise.rs / n, sr = sqrt(fmax(0, noise.rss / n - mr * mr));
        Serial.printf("noise: n=%d %.1fSPS raw sigma=%.4fg  displayed sigma=%.4fg  mean=%.4fg\n",
                      (int)n, s.sps, sr, sf, mf);
    }
}

// ---------------------------------------------------------------- BLE boot task
void bleInitTask(void *) {
    const uint32_t t = millis();
    const bool ok = ble.begin(BLE_NAME, settings.links);
    Serial.printf("[%lu ms] ble %s (%lu ms)\n", millis(), ok ? "advertising" : "FAILED", millis() - t);
    vTaskDelete(nullptr);
}

}  // namespace

// ================================================================ setup / loop
void setup() {
    bootMs = millis();
    Serial.begin(115200);
    Serial.setTxTimeoutMs(0);  // never block when no USB host listens
#if PIN_RGB_LED >= 0
    neopixelWrite(PIN_RGB_LED, 0, 0, 0);
#endif
    settings.load();
    battery.begin();

    const bool displayOk = oled.begin(PIN_I2C_SDA, PIN_I2C_SCL, GZ_DISPLAY_FLIP);
    oled.contrast(CONTRAST[settings.bright]);

    const esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
    Serial.printf("\nGRIND ZERO %s (based on %s) wake=%d display=%d\n", GZ_FW_VERSION, GZ_BASE_VERSION,
                  (int)cause, displayOk);
    if (lastBoot.magic == BOOT_MAGIC)
        Serial.printf("previous boot: wake=%lu setup=%lums ready=%lums anim done=%lums frames=%lu max gap=%lums\n",
                      (unsigned long)lastBoot.wake, (unsigned long)lastBoot.setupMs, (unsigned long)lastBoot.readyMs,
                      (unsigned long)lastBoot.animMs, (unsigned long)lastBoot.frames, (unsigned long)lastBoot.maxGap);
    lastBoot.magic = 0;
    thisBoot = BootRecord{BOOT_MAGIC, (uint32_t)cause, 0, 0, 0, 0, 0};

    // Protect the cell: no start on an empty battery (ignored on USB power).
    const float v = battery.rawVolts();
    if (!battery.usb() && v > 2.5f && v < BATT_BOOT_MIN_V) {
        Serial.printf("battery %.2fV too low\n", v);
        UiModel m;
        m.battLevel = 3;
        m.battPct = 0;
        Ui::battAlarm(canvas, m);
        oled.show(canvas);
        delay(1500);
        goToSleep("battery empty at boot");
    }

    Preferences p;
    p.begin("scale", true);  // WeighMyBru² key: existing calibration is kept
    const float factor = p.getFloat("calib", DEFAULT_CAL_FACTOR);
    p.end();
    scale.begin(factor);

    ble.onCommand = [](BleScale::Cmd c) {
        switch (c) {
            case BleScale::Cmd::TARE: scale.tare(); bleTare = true; break;
            case BleScale::Cmd::TIMER_START: bleTimerStart = true; break;
            case BleScale::Cmd::TIMER_STOP: bleTimerStop = true; break;
            case BleScale::Cmd::TIMER_RESET: bleTimerReset = true; break;
        }
    };
    radioOn = settings.links > 0;
    if (radioOn) xTaskCreatePinnedToCore(bleInitTask, "bleinit", 6144, nullptr, 3, nullptr, 0);

    buttons.begin();
#ifdef GZ_BOARD_C
    // Pins keep their level and function in light sleep. Above all HX711 SCK: floating, its pull-up would switch the HX711 off.
    for (int pin : {PIN_HX711_SCK, PIN_HX711_DOUT, PIN_HX711_RATE, PIN_I2C_SDA, PIN_I2C_SCL, PIN_BTN_TARE, PIN_BTN_POWER,
                    PIN_USB_PRESENT, PIN_CHG, PIN_CHARGER_CE, PIN_SW_SENSE})
        gpio_sleep_sel_dis((gpio_num_t)pin);
#endif
    loopNow = millis();
    lastActivity = loopNow;
    setState(State::BOOT);
    thisBoot.setupMs = millis();
    lastBoot = thisBoot;
    Serial.printf("[%lu ms] setup done, factor=%.3f\n", millis(), factor);
}

void loop() {
    const uint32_t loopStartUs = micros();
    const uint32_t now = millis();
    loopNow = now;
    serialLoop();
    battery.loop();
    const ScaleEngine::Snapshot s = scale.get();
    noiseLoop(s);

    if (!readyLogged && s.ready) {
        readyLogged = true;
        Serial.printf("[%lu ms] scale ready: %.1f SPS\n", now, s.sps);
        thisBoot.readyMs = now;
        lastBoot = thisBoot;
    }

    // A tare waits up to 1 s for a steady load. Until then the old weight is already obsolete: the
    // machine could take a cup for a finished shot.
    const float grams = s.tarePending ? 0.0f : s.grams;
    WeightFilter::Out w;
    w.grams = grams;
    w.error = s.error;
    w.stable = s.stable;
    w.settled = s.settled;
    shown.update(w, settings.decimals == 2 && fabsf(grams) < 99.995f, now);

    // BLE: weight to the machine (filtered value, full resolution) + commands
    ble.loop(grams);
    shotLoop(s);
    if (bleTare) { bleTare = false; tared(true); touchActivity(); }
    if (bleTimerStart) { bleTimerStart = false; shot.cancel(); timer.start(now); touchActivity(); }
    if (bleTimerStop) { bleTimerStop = false; timer.stop(now); touchActivity(); }
    if (bleTimerReset) { bleTimerReset = false; timer.reset(); touchActivity(); }
    if (ble.connectCount() != lastBleCount) { lastBleCount = ble.connectCount(); touchActivity(); }

    // activity: keys, weight changes, running timer
    Buttons::Event ev = buttons.poll(now);
    if (fabsf(s.grams - activityRef) > ACTIVITY_GRAMS) {
        activityRef = s.grams;
        // A press on TARE moves the weight a little; that must not light a dark display either.
        const uint32_t tareMs = buttons.lastTareMs();
        if (!screenOff || !(buttons.tareDown() || (tareMs && now - tareMs < 1500))) touchActivity();
    }
    if (timer.s == Timer::RUNNING) touchActivity();
    const uint32_t keyMs = buttons.lastActivityMs(screenOff);  // dark display: POWER only
    if (keyMs > lastActivity) lastActivity = keyMs;

    // USB plugged in or out: light the display, show the charging card
    if (battery.usb() != lastUsb) {
        lastUsb = battery.usb();
        touchActivity();
        if (lastUsb && state == State::MAIN) showCharge(s.grams);
    }

    // display power: dim after 20 s, off after the configured time (main screen only)
    const uint32_t idle = since(now, lastActivity);
    const bool wantOff = settings.screenOffS > 0 && state == State::MAIN && idle > settings.screenOffS * 1000UL;
    if (wantOff != screenOff) {
        screenOff = wantOff;
        if (screenOff) {
            oled.off();
        } else {
            oled.on();
            dimmed = false;
            oled.contrast(CONTRAST[settings.bright]);
            // The key that woke the dark display does nothing else, also not on release.
            buttons.consume();
            ev = Buttons::NONE;
        }
    }
    if (screenOff) ev = Buttons::NONE;  // TARE on a dark display is ignored
    const bool wantDim = !screenOff && idle > DIM_AFTER_MS && state == State::MAIN;
    if (wantDim != dimmed) {
        dimmed = wantDim;
        oled.contrast(dimmed ? CONTRAST_DIM : CONTRAST[settings.bright]);
    }

    // battery: protective shutdown and alarms
    const Battery::Level lvl = battery.level();
    if (lvl == Battery::Level::EMPTY) {
        UiModel m = model(s, now);
        Ui::battAlarm(canvas, m);
        oled.on();
        screenOff = false;
        oled.contrast(CONTRAST[2]);
        oled.show(canvas);
        delay(2500);
        goToSleep("battery empty");
    }
    if (lvl != shownLevel) {
        const bool worse = (int)lvl > (int)shownLevel;
        shownLevel = lvl;
        if (worse) lastAlarmMs = 0;  // show at once
    }
    if (lvl == Battery::Level::LOW_ || lvl == Battery::Level::CRITICAL) {
        const uint32_t every = lvl == Battery::Level::CRITICAL ? CRIT_REMIND_MS : LOW_REMIND_MS;
        const bool busy = timer.s == Timer::RUNNING || fabsf(s.flow) > 0.3f;  // never during a shot
        if (state == State::MAIN && !busy && (lastAlarmMs == 0 || now - lastAlarmMs > every)) {
            lastAlarmMs = now;
            setState(State::ALARM);
        }
    }

    // auto sleep (a connected machine alone does not keep the scale awake)
    int autoSleepIn = -1;
    if (state == State::MAIN) {
#ifdef GZ_BOARD_C
        const bool stayOn = battery.usb();  // no button on the board: keep USB reachable
#else
        const bool stayOn = false;
#endif
        const char *why = nullptr;
        uint32_t limit = settings.sleepMin * 60000UL, passed = idle;
        if (limit) why = "auto sleep";
        // The machine was switched off (its link is gone) and nobody uses the scale.
        if (settings.machineSleep && ble.machineLostMs() && !ble.connected()) {
            const uint32_t p = min(idle, since(now, ble.machineLostMs()));
            if (!limit || (int32_t)(MACHINE_SLEEP_MS - p) < (int32_t)(limit - passed)) {
                limit = MACHINE_SLEEP_MS;
                passed = p;
                why = "machine off";
            }
        }
        if (why && !stayOn) {
            if (passed >= limit) goToSleep(why);
            if (limit - passed <= 5000) autoSleepIn = (limit - passed + 999) / 1000;
        }
    }

    // ------------------------------------------------ input per state
    switch (state) {
        case State::BOOT:  // keys are ignored, the animation is shorter than the sensor start
            break;
        case State::MAIN:
            if (ev == Buttons::TARE_TAP) {
                tareKey(s);  // starts a fresh shot (as WeighMyBru²)
            } else if (ev == Buttons::TARE_HOLD) {
                setState(State::INFO);
            } else if (ev == Buttons::POWER_TAP) {
                timerKey(s);
            } else if (ev == Buttons::POWER_HOLD) {
                goToSleep("power key");
            } else if (ev == Buttons::BOTH_HOLD) {
                menuIndex = 0;
                setState(State::MENU);
            }
            break;
        case State::INFO:
            if ((ev == Buttons::TARE_TAP || ev == Buttons::POWER_TAP) || since(now, stateSince) > INFO_MS)
                setState(State::MAIN);
            break;
        case State::MENU:
            if (ev == Buttons::TARE_TAP) { menuIndex = (menuIndex + 1) % MENU_N; stateSince = now; }
            else if (ev == Buttons::POWER_TAP) { menuChange(); stateSince = now; }
            else if (ev == Buttons::BOTH_HOLD || since(now, stateSince) > MENU_TIMEOUT_MS) menuLeave();
            break;
        case State::CAL_EMPTY:
            if (ev == Buttons::POWER_TAP) { scale.tare(); setState(State::CAL_WEIGHT); }
            else if (ev == Buttons::TARE_TAP || since(now, stateSince) > 60000) setState(State::MENU);
            break;
        case State::CAL_WEIGHT:
            if (ev == Buttons::TARE_TAP) { calWeightIdx = (calWeightIdx + 1) % CAL_N; stateSince = now; }
            else if (ev == Buttons::POWER_TAP) {
                Ui::message(canvas, "HOLD STILL", "MEASURING");
                oled.show(canvas);
                if (scale.calibrate((float)CAL_WEIGHTS[calWeightIdx])) {
                    Preferences p;
                    p.begin("scale", false);
                    p.putFloat("calib", scale.factor());
                    p.end();
                    char f[24];
                    snprintf(f, sizeof f, "FACTOR %.1f", scale.factor());
                    Serial.printf("calibrated with %dg: factor=%.4f\n", CAL_WEIGHTS[calWeightIdx], scale.factor());
                    showMessage("CALIBRATED", f, 2500);
                } else {
                    showMessage("CAL FAILED", "NOT STEADY", 2500, State::CAL_WEIGHT);
                }
            } else if (since(now, stateSince) > 120000) {
                setState(State::MAIN);
            }
            break;
        case State::MESSAGE:
            if ((int32_t)(now - msgUntil) >= 0 || ev == Buttons::TARE_TAP || ev == Buttons::POWER_TAP)
                setState(msgReturn);
            break;
        case State::CHARGE:  // a key or a load brings the weight back at once
            if (!battery.usb() || since(now, stateSince) > CHARGE_SHOW_MS || ev != Buttons::NONE ||
                fabsf(s.grams - chargeCardGrams) > 2.0f)
                setState(State::MAIN);
            break;
        case State::ALARM:
            if (since(now, stateSince) > ALARM_SHOW_MS || ev != Buttons::NONE) setState(State::MAIN);
            break;
    }

    // ------------------------------------------------ draw
    UiModel m = model(s, now);
    m.sleepHold = buttons.powerHoldProgress(now);
    m.autoSleepIn = autoSleepIn;
    switch (state) {
        case State::BOOT: {
            // Bean pass, then the full logo until the first weight is valid (no dashes ever).
            const uint32_t t = since(now, stateSince);
            if (t >= Ui::BOOT_PASS_MS + Ui::BOOT_HOLD_MS && (s.ready || t > 3000)) {
                setState(State::MAIN);
                Serial.printf("[%lu ms] start animation done (%lu frames, max gap %lu ms)\n", now,
                              (unsigned long)bootFrames, (unsigned long)bootMaxGap);
                thisBoot.animMs = now;
                thisBoot.frames = bootFrames;
                thisBoot.maxGap = bootMaxGap;
                lastBoot = thisBoot;
                showCharge(s.grams);  // switched on with the cable connected
                if (state == State::CHARGE) Ui::charge(canvas, m);
                else Ui::main(canvas, m);
            } else {
                Ui::boot(canvas, t);
                if (bootLastFrame) bootMaxGap = max(bootMaxGap, since(now, bootLastFrame));
                bootLastFrame = now;
                ++bootFrames;
            }
            break;
        }
        case State::MAIN:
            // Summary and dose are only drawn over the main screen: keys, tare and Bluetooth work as always.
            if (m.sleepHold <= 0 && doseShownUntil && (int32_t)(doseShownUntil - now) > 0) {
                char a[24], b[24];
                snprintf(a, sizeof a, "DOSE %.1fg", m.dose);
                snprintf(b, sizeof b, "TARGET %.1fg", m.dose * m.ratio);
                Ui::message(canvas, a, b);
            } else if (m.sleepHold <= 0 && summaryUntil && (int32_t)(summaryUntil - now) > 0) {
                Ui::summary(canvas, summaryGrams, summarySeconds, m.doseMode ? m.dose : 0, (summaryUntil - now) / (float)SUMMARY_MS);
            } else {
                Ui::main(canvas, m);
            }
            break;
        case State::INFO: Ui::info(canvas, m, s.sps, s.sigma, GZ_FW_VERSION); break;
        case State::MENU: menuRender(canvas); break;
        case State::CAL_EMPTY:
            Ui::menu(canvas, M_CAL, MENU_N, "CALIBRATE", "EMPTY PLATE", "POWER=OK  TARE=BACK");
            break;
        case State::CAL_WEIGHT: {
            char v[16], h[28];
            snprintf(v, sizeof v, "PUT %dG", CAL_WEIGHTS[calWeightIdx]);
            snprintf(h, sizeof h, "NOW %.2f  POWER=OK", s.grams);
            Ui::menu(canvas, M_CAL, MENU_N, "CALIBRATE  TARE=WEIGHT", v, h);
            break;
        }
        case State::MESSAGE: Ui::message(canvas, msg1, msg2); break;
        case State::ALARM: Ui::battAlarm(canvas, m); break;
        case State::CHARGE: Ui::charge(canvas, m); break;
    }
    if (!screenOff) oled.show(canvas);

    // ~100 Hz while animating or a key is down, ~50 Hz normally, ~20 Hz with the screen off
    // (the HX711 runs in its own task, BLE in the NimBLE task)
    const uint32_t us = micros() - loopStartUs;
    loopMaxUs = max(loopMaxUs, us);
    loopSumUs += us;
    ++loopCount;
    if (light.forcedUntil && (int32_t)(now - light.forcedUntil) >= 0) {
        light.forcedUntil = 0;
        light.samples = s.samples - light.samples;
    }
    loopPause(state == State::BOOT || buttons.anyDown() ? 8 : (screenOff ? 50 : 20));
}
