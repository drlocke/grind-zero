// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "ScaleEngine.h"

#include <driver/gpio.h>

#include "Config.h"

namespace {
const uint32_t NO_SENSOR_MS = 1500;  // no conversion for this long -> HX711 missing
// The HX711 signals its first conversion only after its own settling time, and 10 vs
// 80 SPS differ by 8x, so one discarded and three timed conversions are enough.
const int DISCARD_AFTER_POWERUP = 1;
const int RATE_PROBE = 3;
}  // namespace

void ScaleEngine::begin(float calFactor) {
    lock_ = xSemaphoreCreateMutex();
    filter_.setFactor(calFactor);
    // Leave the HX711 power-down state from deep sleep, if any.
    gpio_hold_dis((gpio_num_t)PIN_HX711_SCK);
    pinMode(PIN_HX711_SCK, OUTPUT);
    digitalWrite(PIN_HX711_SCK, LOW);  // SCK low = HX711 powered up
    pinMode(PIN_HX711_DOUT, INPUT);
    xTaskCreatePinnedToCore(taskEntry, "scale", 4096, this, 5, &handle_, portNUM_PROCESSORS - 1);
}

void ScaleEngine::taskEntry(void *self) { static_cast<ScaleEngine *>(self)->task(); }

bool ScaleEngine::readRaw(int32_t &out) {
    if (digitalRead(PIN_HX711_DOUT)) return false;  // conversion not ready
    uint32_t v = 0;
    // SCK must not stay high > 60 us (that powers the HX711 down): no interrupts here.
    portDISABLE_INTERRUPTS();
    for (int i = 0; i < 24; ++i) {
        digitalWrite(PIN_HX711_SCK, HIGH);
        delayMicroseconds(1);
        v = (v << 1) | (digitalRead(PIN_HX711_DOUT) ? 1u : 0u);
        digitalWrite(PIN_HX711_SCK, LOW);
        delayMicroseconds(1);
    }
    digitalWrite(PIN_HX711_SCK, HIGH);  // 25th pulse: channel A, gain 128
    delayMicroseconds(1);
    digitalWrite(PIN_HX711_SCK, LOW);
    portENABLE_INTERRUPTS();
    if (v == 0x7FFFFF || v == 0x800000) return false;  // saturated
    if (v & 0x800000) v |= 0xFF000000u;
    out = (int32_t)v;
    return true;
}

void ScaleEngine::setFast(bool fast) {
#ifdef PIN_HX711_RATE
    pinMode(PIN_HX711_RATE, OUTPUT);
    digitalWrite(PIN_HX711_RATE, fast ? HIGH : LOW);
    reprobe_ = true;
#else
    (void)fast;
#endif
}

void ScaleEngine::task() {
    uint32_t lastSampleMs = millis();
    uint32_t probe[RATE_PROBE];
    int probeN = 0;
    int discard = DISCARD_AFTER_POWERUP;
    bool configured = false;
    bool bootTareDone = false;
    TickType_t pollTicks = 1;

    for (;;) {
        if (stop_) {
            digitalWrite(PIN_HX711_SCK, HIGH);
            vTaskSuspend(nullptr);
        }
        if (reprobe_) {  // rate changed: settle again (4 conversions), then measure the rate
            reprobe_ = false;
            configured = false;
            probeN = 0;
            discard = 5;
        }
        int32_t raw;
        const uint32_t now = millis();
        if (!readRaw(raw)) {
            if (now - lastSampleMs > NO_SENSOR_MS) {
                portENTER_CRITICAL(&mux_);
                snap_.connected = false;
                portEXIT_CRITICAL(&mux_);
            }
            ulTaskNotifyTake(pdTRUE, pollTicks);
            continue;
        }
        lastSampleMs = now;
        ring_[ringN_ % RING] = raw;
        ringN_ = ringN_ + 1;
        if (discard > 0) {  // first conversions after power-up are not settled
            --discard;
            continue;
        }

        if (!configured) {
            probe[probeN++] = now;
            if (probeN < RATE_PROBE) continue;
            const float sps = 1000.0f * (RATE_PROBE - 1) / (float)(probe[RATE_PROBE - 1] - probe[0]);
            xSemaphoreTake(lock_, portMAX_DELAY);
            filter_.configure(sps);
            filter_.requestTare();  // zero at power-up
            xSemaphoreGive(lock_);
            configured = true;
            // Poll at roughly a sixth of the conversion period.
            pollTicks = sps > 40 ? 2 : 10;
            portENTER_CRITICAL(&mux_);
            snap_.sps = sps;
            portEXIT_CRITICAL(&mux_);
        }

        xSemaphoreTake(lock_, portMAX_DELAY);
        if (tareReq_) {
            tareReq_ = false;
            filter_.requestTare();
        }
        filter_.feed(raw, now);
        const WeightFilter::Out o = filter_.out();
        const bool pending = filter_.tarePending();
        xSemaphoreGive(lock_);
        if (!pending) bootTareDone = true;

        portENTER_CRITICAL(&mux_);
        snap_.grams = o.grams;
        snap_.flow = o.flow;
        snap_.sigma = o.sigma;
        snap_.error = o.error;
        snap_.stable = o.stable;
        snap_.settled = o.settled;
        snap_.ready = bootTareDone;
        snap_.connected = true;
        snap_.tarePending = pending || tareReq_;
        snap_.lastRaw = raw;
        snap_.samples++;
        snap_.updatedMs = now;
        portEXIT_CRITICAL(&mux_);
        ulTaskNotifyTake(pdTRUE, pollTicks);
    }
}

ScaleEngine::Snapshot ScaleEngine::get() {
    portENTER_CRITICAL(&mux_);
    Snapshot s = snap_;
    portEXIT_CRITICAL(&mux_);
    return s;
}

void ScaleEngine::tare() {
    tareReq_ = true;
    portENTER_CRITICAL(&mux_);
    snap_.tarePending = true;
    portEXIT_CRITICAL(&mux_);
}

bool ScaleEngine::calibrate(float grams) {
    const uint32_t t0 = millis();
    while (!get().stable && millis() - t0 < 3000) delay(50);
    xSemaphoreTake(lock_, portMAX_DELAY);
    const bool ok = filter_.calibrate(grams);
    xSemaphoreGive(lock_);
    return ok;
}

float ScaleEngine::factor() {
    xSemaphoreTake(lock_, portMAX_DELAY);
    const float f = filter_.factor();
    xSemaphoreGive(lock_);
    return f;
}

double ScaleEngine::meanRaw() {
    xSemaphoreTake(lock_, portMAX_DELAY);
    const double m = filter_.meanRaw();
    xSemaphoreGive(lock_);
    return m;
}

void ScaleEngine::powerDown() {
    stop_ = true;
    delay(30);  // let the task park SCK high
    digitalWrite(PIN_HX711_SCK, HIGH);
}
