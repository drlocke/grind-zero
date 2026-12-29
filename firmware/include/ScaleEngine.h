// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// HX711 sampling task (pinned to core 1, the BLE stack runs on core 0; the ESP32-C3 has one core).
// Reads every conversion the HX711 delivers (10 or 80 SPS, detected
// automatically), runs WeightFilter and publishes a snapshot.
#pragma once

#include <Arduino.h>

#include "WeightFilter.h"

class ScaleEngine {
public:
    struct Snapshot {
        float grams = 0;
        float flow = 0;
        float sigma = 0;
        float error = 0;
        bool stable = false;
        bool settled = false;
        bool ready = false;      // first tare after power-up done
        bool connected = false;  // HX711 answers
        bool tarePending = false;
        float sps = 0;
        int32_t lastRaw = 0;
        uint32_t samples = 0;
        uint32_t updatedMs = 0;
    };

    void begin(float calFactor);  // starts the task
    Snapshot get();
    void tare();                  // thread safe, non-blocking
    bool calibrate(float grams);  // blocks max ~2 s waiting for a steady load
    float factor();
    void powerDown();             // HX711 sleep (SCK high), used before deep sleep
    double meanRaw();
    void poll() { if (handle_) xTaskNotifyGive(handle_); }  // look for a conversion now, not at the next poll
    void setFast(bool fast);      // HX711 rate, only on boards with PIN_HX711_RATE
    // Every raw sample, for recordings ("raw" on the serial console).
    static const uint32_t RING = 64;
    uint32_t rawCount() const { return ringN_; }
    int32_t rawAt(uint32_t i) const { return ring_[i % RING]; }

private:
    static void taskEntry(void *self);
    void task();
    bool readRaw(int32_t &v);

    WeightFilter filter_;
    Snapshot snap_;
    portMUX_TYPE mux_ = portMUX_INITIALIZER_UNLOCKED;
    SemaphoreHandle_t lock_ = nullptr;  // protects filter_ for calibrate()
    volatile int32_t ring_[RING] = {0};
    volatile uint32_t ringN_ = 0;
    volatile bool tareReq_ = false;
    volatile bool stop_ = false;
    volatile bool reprobe_ = false;
    TaskHandle_t handle_ = nullptr;
};
