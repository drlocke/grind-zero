// The whole firmware (main.cpp, keys, filter, Bluetooth, screens) on the PC: a simulated load cell, keys, battery and a
// machine play complete stories. Prints the frames for tools/render_preview.py, the results go to stderr.
#include "../src/main.cpp"

#include <functional>
#include <random>

// ------------------------------------------------------------------ hardware
static std::function<float(float)> load = [](float) { return 0.0f; };  // g at t seconds of the story
static uint32_t storyMs = 0;
static float vibration = 0.05f;
static bool pins[48], simUsb = false, converted = false;
static uint32_t nextConversionMs = 0, conversions = 0, missed = 0, lightMs = 0;
static Canvas screen;
static bool screenOn = false;
static int frames = 0;
static std::function<void()> onFrame;  // for host/record.cpp
static std::mt19937 rng(7);
static ScaleEngine *engine = nullptr;
static std::function<void()> scaleRead;

static float storyS() { return (fakeMs - storyMs) / 1000.0f; }
static void tick() {
    ++fakeMs;
    if ((int32_t)(fakeMs - nextConversionMs) >= 0) {
        nextConversionMs = fakeMs + 11;  // 90 SPS
        if (converted) ++missed;
        converted = true;
        ++conversions;
    }
}
void scaleTask() { if (converted && scaleRead) { converted = false; scaleRead(); } }
void delay(uint32_t ms) { while (ms--) { tick(); scaleTask(); } }
int digitalRead(int pin) { return pin == PIN_HX711_DOUT ? !converted : pins[pin]; }
int esp_light_sleep_start() {
    const uint32_t end = fakeMs + (uint32_t)(simSleepUs / 1000);
    while (fakeMs < end && !converted) { tick(); ++lightMs; }
    return 0;
}
void esp_deep_sleep_start() { throw DeepSleep(); }

void ScaleEngine::begin(float factor) {
    handle_ = this;
    filter_.setFactor(factor);
    scaleRead = [this] {
        std::normal_distribution<float> n(0, 0.06f);
        const float g = load(storyS()) + n(rng) + vibration * sinf(0.3f * fakeMs);
        const int32_t raw = 100000 + (int32_t)lroundf(g * filter_.factor());
        if (++ringN_ == 4) { filter_.configure(90); filter_.requestTare(); }
        if (ringN_ < 4) return;
        if (tareReq_) { tareReq_ = false; filter_.requestTare(); }
        filter_.feed(raw, fakeMs);
        const auto o = filter_.out();
        snap_.grams = o.grams; snap_.flow = o.flow; snap_.sigma = o.sigma; snap_.error = o.error;
        snap_.stable = o.stable; snap_.settled = o.settled; snap_.connected = true; snap_.sps = 90;
        snap_.tarePending = filter_.tarePending();
        if (!snap_.tarePending) snap_.ready = true;
        ++snap_.samples;
        snap_.updatedMs = fakeMs;
    };
}
ScaleEngine::Snapshot ScaleEngine::get() { return snap_; }
void ScaleEngine::tare() { tareReq_ = true; snap_.tarePending = true; }
bool ScaleEngine::calibrate(float g) { return filter_.calibrate(g); }
float ScaleEngine::factor() { return filter_.factor(); }
void ScaleEngine::powerDown() {}
double ScaleEngine::meanRaw() { return 0; }
void ScaleEngine::setFast(bool) {}

bool Oled::begin(int, int, bool) { ok_ = true; on(); return true; }
bool Oled::show(const Canvas &c) {
    if (!memcmp(&screen, &c, sizeof c)) return false;
    ++frames;
    screen = c;
    if (onFrame) onFrame();
    delay(7);  // 512 bytes at 800 kHz
    return true;
}
void Oled::contrast(uint8_t) {}
void Oled::on() { screenOn = true; }
void Oled::off() { screenOn = false; }

void Battery::begin() { loop(); }
void Battery::loop() { usb_ = simUsb; volts_ = 3.9f; pct_ = 78; }
int Battery::minutesToFull() const { return -1; }
int Battery::minutesLeft() const { return 900; }
float Battery::rawVolts() { return 3.9f; }
void Battery::calibrate(float) {}
void Battery::persist() {}

// --------------------------------------------------------------------- story
static int failed = 0, checks = 0;
static void check(bool ok, const char *what) {
    ++checks;
    failed += !ok;
    fprintf(stderr, "%s  %s\n", ok ? "PASS" : "FAIL", what);
}
static void dump(const char *name) {
    printf("%s ", name);
    for (uint8_t b : screen.buf) printf("%02x", b);
    printf("\n");
}
static void runTo(float s) { while (storyS() < s) loop(); }
static void run(float s) { runTo(storyS() + s); }
static void press(int pin, float s = 0.12f) { pins[pin] = true; run(s); pins[pin] = false; run(0.08f); }
static void both() { pins[PIN_BTN_TARE] = pins[PIN_BTN_POWER] = true; run(1.4f); pins[PIN_BTN_TARE] = pins[PIN_BTN_POWER] = false; run(0.2f); }
static bool shows(const char *name, const Canvas &c) {
    if (!memcmp(&screen, &c, sizeof c)) return true;
    fprintf(stderr, "      unexpected screen instead of: %s\n", name);
    return false;
}
static void boot() {  // fresh start with the stored settings
    settings = Settings(); timer = Timer(); shot = ShotTracker(); dose = DoseTracker(); buttons = Buttons(); shown = ShownWeight();
    scale = ScaleEngine(); battery = Battery(); state = State::BOOT; screenOff = dimmed = false; summaryUntil = doseShownUntil = 0;
    shotSinceTare = shotFinished = readyLogged = false; light = LightSleep(); radioOn = false; bootLastFrame = 0; lastBleCount = 0;
    ble.~BleScale(); new (&ble) BleScale();
    NimBLEDevice::server = NimBLEServer(); NimBLEDevice::advertising = NimBLEAdvertising();
    load = [](float) { return 0.0f; };
    storyMs = fakeMs;
    pins[PIN_BTN_TARE] = pins[PIN_BTN_POWER] = false;
    setup();
    runTo(3);
}
static bool slept(float s) { try { run(s); } catch (DeepSleep) { return true; } return false; }

// First drops at t0, flow q until t1, then dripping.
static float pour(float t, float t0, float t1, float q) {
    if (t < t0) return 0;
    const float b = fminf(t, t1) - t0;
    float g = b < 2 ? q * b * b / 4 : q * (b - 1);
    if (t > t1) { const float d = fminf(t - t1, 4); g += q * 0.35f * (d - d * d / 8); }
    return g;
}

struct Machine {  // what GaggiMate and Gaggiuino do
    NimBLEClient client;
    NimBLERemoteCharacteristic *chr(const char *u) { return client.getService("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")->getCharacteristic(u); }
    float grams = 0;
    bool connect() {
        return client.connect() && chr("6E400002-B5A3-F393-E0A9-E50E24DCCA9E")->subscribe(true, [this](NimBLERemoteCharacteristic *, uint8_t *d, size_t, bool) {
            grams = ((d[7] << 16) | (d[8] << 8) | d[9]) / (d[6] == 45 ? -100.0f : 100.0f);
        });
    }
    void leave() { NimBLEDevice::server.drop(client.handle); }
    void tare() {
        const uint8_t c[] = {0x03, 0x0a, 0x01, 0x01, 0x00, 0x09};
        chr("6E400003-B5A3-F393-E0A9-E50E24DCCA9E")->writeValue(c, 6, true);
        run(0.05f);
        chr("6E400003-B5A3-F393-E0A9-E50E24DCCA9E")->writeValue(c, 6, true);
    }
};

#ifndef SIM_NO_MAIN  // host/record.cpp has its own stories
int main(int argc, char **argv) {
    if (argc > 1) rng.seed(atoi(argv[1]));  // other noise
    fprintf(stderr, "-- defaults\n");
    boot();
    check(state == State::MAIN && settings.autoTimer && settings.summary && settings.dose == 0 && settings.links == 2 && settings.machineSleep,
          "auto timer, summary, two devices, sleep with machine on; dose mode off");

    fprintf(stderr, "-- shot with a machine\n");
    {
        Machine m;
        check(m.connect(), "machine connects");
        load = [](float t) { return (t < 5 ? 0 : 180) + pour(t, 16, 40, 1.6f); };
        runTo(10);
        m.tare();
        run(0.6f);
        check(fabsf(m.grams) < 0.05f && timer.s == Timer::STOPPED, "machine tares at the start of the shot, timer at 0");
        runTo(15.5f);
        check(timer.s == Timer::STOPPED, "timer waits for the first drops");
        runTo(18);
        check(timer.s == Timer::RUNNING && fabsf(timer.seconds(fakeMs) - 2) < 1.2f, "timer runs, counted from the first drops");
        runTo(30);
        dump("sim_shot");
        const float at30 = timer.seconds(fakeMs);
        check(fabsf(at30 - 14) < 1.2f, "14 s after the first drops: 14 s on the timer");
        bool seen = false;
        while (storyS() < 48 && !seen) { loop(); seen = summaryUntil != 0; }
        check(seen && storyS() < 46, "summary comes by itself");
        run(1.5f);
        dump("sim_summary");
        fprintf(stderr, "      summary: %.2f s, %.2f g (poured %.2f g)\n", summarySeconds, summaryGrams, pour(60, 16, 40, 1.6f));
        check(fabsf(summarySeconds - 24) < 1.5f && fabsf(summaryGrams - pour(60, 16, 40, 1.6f)) < 0.2f, "24 s and the weight in the cup");
        run(7.5f);
        check(shows("main", [] { Canvas c; UiModel x = model(scale.get(), loopNow); Ui::main(c, x); return c; }()), "back to the weight after 8 s");
        dump("sim_after");
        m.leave();
    }

    fprintf(stderr, "-- summary does not get in the way\n");
    boot();
    load = [](float t) { return (t < 50 ? 180 : 100) + pour(t, 12, 40, 1.5f); };
    press(PIN_BTN_TARE);
    runTo(45);
    check(summaryUntil != 0, "summary shown without a machine (armed by the TARE key)");
    press(PIN_BTN_TARE, 0.06f);
    check(summaryUntil == 0 && fabsf(shown.grams()) < 0.02f && timer.s == Timer::STOPPED, "TARE works at once and closes it");

    fprintf(stderr, "-- user runs the timer\n");
    boot();
    load = [](float t) { return 180 + pour(t, 12, 40, 1.5f); };
    press(PIN_BTN_TARE);
    runTo(8);
    press(PIN_BTN_POWER);
    const uint32_t started = timer.startMs;
    runTo(20);
    check(timer.s == Timer::RUNNING && timer.startMs == started, "automatic leaves a timer started by hand alone");
    runTo(55);
    check(timer.s == Timer::RUNNING, "... and does not stop it");
    press(PIN_BTN_POWER);
    check(timer.s == Timer::PAUSED && summaryUntil != 0, "stopped by hand: summary as well");

    fprintf(stderr, "-- switched off in the menu\n");
    boot();
    both();
    check(state == State::MENU, "both keys open the menu");
    const char *names[] = {"sim_menu0", "sim_menu1", "sim_menu2", "sim_menu3", "sim_menu4", "sim_menu5", "sim_menu6", "sim_menu7", "sim_menu8", "sim_menu9", "sim_menu10"};
    for (int i = 0; i < MENU_N; ++i) {
        dump(names[i]);
        if (i == M_TIMER || i == M_SUMMARY || i == M_MACHINE) press(PIN_BTN_POWER);
        if (i == M_EXIT) press(PIN_BTN_POWER); else press(PIN_BTN_TARE);
    }
    check(state == State::MAIN && !settings.autoTimer && !settings.summary && !settings.machineSleep, "three functions off");
    boot();
    check(!settings.autoTimer && !settings.summary && !settings.machineSleep && settings.dose == 0 && settings.links == 2, "stored over a restart");
    load = [](float t) { return 180 + pour(t, 12, 40, 1.5f); };
    press(PIN_BTN_TARE);
    runTo(60);
    check(timer.s == Timer::STOPPED && summaryUntil == 0, "no timer, no summary");
    Preferences::store.clear();

    fprintf(stderr, "-- dose mode\n");
    Preferences::store["gz/dose"] = 2;
    boot();
    {
        Machine m;
        m.connect();
        run(0.3f);
        dump("sim_dose1");
        load = [](float t) {  // cup 80 g, beans in three portions, lifted off; glass, shot
            if (t < 5) return 0.0f; if (t < 9) return 80.0f; if (t < 10.5f) return 89.0f; if (t < 12) return 96.5f;
            if (t < 16) return 98.2f; if (t < 22) return 0.0f;
            return 180 + pour(t, 32, 58, 1.45f); };
        runTo(7);
        press(PIN_BTN_TARE);
        runTo(15);
        dump("sim_dose2");
        check(dose.dose() == 0, "no dose while the beans are on the scale");
        runTo(16.6f);
        check(fabsf(dose.dose() - 18.2f) < 0.06f && doseShownUntil, "lifted off: dose 18.2 g");
        dump("sim_dose3");
        runTo(17.0f);
        press(PIN_BTN_TARE, 0.06f);
        check(fabsf(shown.grams()) < 0.05f, "TARE works at once under the confirmation");
        runTo(21);
        check(fabsf(dose.dose() - 18.2f) < 0.06f, "dose is kept after the tare");
        dump("sim_dose4");
        runTo(26);
        m.tare();
        runTo(45);
        dump("sim_dose5");
        check(timer.s == Timer::RUNNING && fabsf(dose.dose() - 18.2f) < 0.06f, "shot runs, dose unchanged");
        while (storyS() < 70 && !summaryUntil) loop();
        run(1);
        dump("sim_dose6");
        check(summaryUntil && fabsf(summaryGrams / dose.dose() - pour(90, 32, 58, 1.45f) / 18.2f) < 0.03f, "summary with the ratio");
        run(9);
        dump("sim_dose7");
        press(PIN_BTN_TARE);
        check(dose.dose() == 0, "next TARE asks for new beans");
        m.leave();
    }
    Preferences::store.clear();

    fprintf(stderr, "-- sleep with the machine\n");
    boot();
    {
        Machine m;
        m.connect();
        runTo(60);
        m.leave();
        check(!slept(100), "stays on for a while after the machine is gone");
        check(slept(30), "sleeps after 2 minutes");
        boot();
        Machine n;
        n.connect(); runTo(60); n.leave(); run(60);
        Machine again;
        check(again.connect() && !slept(300), "machine came back: stays on");
        again.leave();
        check(!slept(110), "...");
        press(PIN_BTN_POWER);
        check(timer.s == Timer::STOPPED, "first key press only lights the dark display");
        press(PIN_BTN_POWER);
        check(!slept(200), "a running timer keeps it awake");
        Preferences::store["gz/m_sleep"] = 0;
        boot();
        Machine o;
        o.connect(); runTo(60); o.leave();
        check(!slept(400), "switched off: stays on until the normal auto sleep");
        check(slept(600), "which still works");
        Preferences::store.clear();
        boot();
        Machine p;
        p.connect(); runTo(60); p.leave(); simUsb = true;
        check(!slept(400), "on USB it stays on");
        simUsb = false;
        check(!slept(60), "cable pulled: not asleep at once");
        check(slept(70), "but 2 minutes later");
    }

    fprintf(stderr, "-- Bluetooth off\n");
    boot();
    const auto speed = [](float &sps, float &loops, float &tareS) {
        load = [](float t) { return t < 10 ? 0.0f : 50.0f; };
        runTo(5);
        const uint32_t c0 = conversions, s0 = scale.get().samples, l0 = loopCount, m0 = missed;
        run(4);
        sps = (scale.get().samples - s0) / 4.0f;
        loops = (loopCount - l0) / 4.0f;
        check(missed == m0 && conversions - c0 - (scale.get().samples - s0) <= 1, "no conversion lost");
        runTo(10);
        while (fabsf(shown.grams() - 50) > 0.05f) loop();
        tareS = storyS() - 10;
    };
    float sps1, sps2, l1, l2, t1, t2;
    speed(sps1, l1, t1);
    bool restarted = false;
    run(1);
    both();
    for (int i = 0; i < M_BLE; ++i) press(PIN_BTN_TARE);
    press(PIN_BTN_POWER); press(PIN_BTN_POWER);
    dump("sim_ble_off");
    check(settings.links == 0, "two taps: Bluetooth off");
    try { both(); run(3); } catch (Restart) { restarted = true; dump("sim_ble_restart"); }
    check(restarted, "restarts without the radio");
    boot();
    check(!ble.ready() && !NimBLEDevice::advertising.on, "nothing is sent");
    lightMs = 0;
    const uint32_t from = fakeMs;
    speed(sps2, l2, t2);
    fprintf(stderr, "      with Bluetooth %.1f SPS, %.1f loops/s, 50 g after %.2f s; without %.1f SPS, %.1f loops/s, %.2f s; asleep %.0f%%\n",
            sps1, l1, t1, sps2, l2, t2, 100.0f * lightMs / (fakeMs - from));
    check(sps2 > sps1 - 0.6f && l2 > l1 - 2 && t1 < 0.6f && t2 < 0.6f, "as fast as with Bluetooth");  // 200 noises: median 0.09 s both, worst 0.47 / 0.41
    check(lightMs > 0.4f * (fakeMs - from), "sleeps between the conversions");
    dump("sim_ble_off_main");
    press(PIN_BTN_POWER);
    check(timer.s == Timer::RUNNING, "keys work in light sleep");
    fprintf(stderr, "%d checks\n%s\n", checks, failed ? "FAILED" : "ALL PASS");
    return failed != 0;
}
#endif
