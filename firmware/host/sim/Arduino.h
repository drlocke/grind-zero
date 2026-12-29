// Stand-in for the Arduino core of the ESP32-C3, for host/sim.cpp. Time moves in delay(), vTaskDelay() and sleep.
#pragma once
#include <algorithm>
#include <string>

#include "../fake/Arduino.h"

using std::max;
using std::min;
#define constrain(v, lo, hi) ((v) < (lo) ? (lo) : (v) > (hi) ? (hi) : (v))
#define RTC_DATA_ATTR
#define RTC_NOINIT_ATTR
enum { LOW, HIGH, INPUT, OUTPUT, INPUT_PULLUP, INPUT_PULLDOWN };

inline uint32_t micros() { return fakeMs * 1000; }
void delay(uint32_t ms);
inline void delayMicroseconds(uint32_t) {}
int digitalRead(int pin);
inline void digitalWrite(int, int) {}
inline void pinMode(int, int) {}

struct String {
    std::string s;
    String(const char *c = "") : s(c) {}
    String(const std::string &c) : s(c) {}
    int length() const { return (int)s.size(); }
    int indexOf(char c, int from = 0) const { const auto p = s.find(c, from); return p == std::string::npos ? -1 : (int)p; }
    String substring(int a) const { return a >= length() ? String() : String(s.substr(a)); }
    String substring(int a, int b) const { return String(s.substr(a, b - a)); }
    void trim() {
        while (!s.empty() && isspace(s.back())) s.pop_back();
        while (!s.empty() && isspace(s.front())) s.erase(0, 1);
    }
    void toLowerCase() { for (char &c : s) c = tolower(c); }
    long toInt() const { return atol(s.c_str()); }
    float toFloat() const { return atof(s.c_str()); }
    const char *c_str() const { return s.c_str(); }
    String &operator+=(char c) { s += c; return *this; }
    String &operator=(const char *c) { s = c; return *this; }
    bool operator==(const char *c) const { return s == c; }
    bool operator!=(const char *c) const { return s != c; }
};

struct SerialPort {
    std::string in, out;
    void begin(int) {}
    void setTxTimeoutMs(int) {}
    int available() { return (int)in.size(); }
    int read() { const char c = in[0]; in.erase(0, 1); return c; }
    void flush() {}
    void print(const char *t) { out += t; }
    void println(const char *t = "") { out += t; out += '\n'; }
    void println(const String &t) { println(t.c_str()); }
    void printf(const char *f, ...) __attribute__((format(printf, 2, 3))) {
        char b[400];
        va_list a;
        va_start(a, f);
        vsnprintf(b, sizeof b, f, a);
        va_end(a);
        out += b;
    }
    operator bool() const { return true; }
};
inline SerialPort Serial;

struct DeepSleep {};
struct Restart {};
struct EspClass {
    [[noreturn]] void restart() { throw Restart(); }
};
inline EspClass ESP;

// FreeRTOS: the scale task runs whenever time moves or it is notified.
using TaskHandle_t = void *;
using SemaphoreHandle_t = void *;
using TickType_t = uint32_t;
struct portMUX_TYPE {};
#define portMUX_INITIALIZER_UNLOCKED {}
#define portMAX_DELAY 0xFFFFFFFFu
void scaleTask();
inline void xTaskNotifyGive(TaskHandle_t) { scaleTask(); }
inline void vTaskDelay(uint32_t ticks) { delay(ticks); }
inline void vTaskDelete(TaskHandle_t) {}
inline int xTaskCreatePinnedToCore(void (*f)(void *), const char *, int, void *arg, int, TaskHandle_t *, int) { f(arg); return 1; }
