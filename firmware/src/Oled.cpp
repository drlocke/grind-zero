// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "Oled.h"

#include <Wire.h>

#include "Config.h"

bool Oled::cmd(uint8_t c) { return cmds(&c, 1); }

bool Oled::cmds(const uint8_t *c, size_t n) {
    Wire.beginTransmission(OLED_ADDR);
    Wire.write((uint8_t)0x00);  // control byte: command stream
    Wire.write(c, n);
    return Wire.endTransmission() == 0;
}

bool Oled::begin(int sda, int scl, bool flip) {
    Wire.begin(sda, scl, I2C_HZ);
    // frame = 512 bytes: ~6.5 ms at 800 kHz instead of ~13 ms -> less visible tearing
    Wire.setTimeOut(20);
    const uint8_t init[] = {
        0xAE,              // display off
        0xD5, 0x80,        // clock divide / oscillator
        0xA8, 0x1F,        // multiplex 32
        0xD3, 0x00,        // display offset
        0x40,              // start line 0
        0x8D, 0x14,        // charge pump on
        0x20, 0x00,        // horizontal addressing
        (uint8_t)(flip ? 0xA0 : 0xA1),  // segment remap
        (uint8_t)(flip ? 0xC0 : 0xC8),  // COM scan direction
        0xDA, 0x02,        // COM pins for 128x32
        0x81, 0x8F,        // contrast
        0xD9, 0xF1,        // pre-charge
        0xDB, 0x40,        // VCOMH
        0xA4,              // RAM content
        0xA6,              // normal (not inverted)
        0x2E,              // no scrolling
    };
    ok_ = cmds(init, sizeof(init));
    if (!ok_) return false;
    lastValid_ = false;
    Canvas blank;
    blank.clear();
    show(blank);
    on();
    return true;
}

bool Oled::show(const Canvas &c) {
    if (!ok_) return false;
    if (lastValid_ && memcmp(last_, c.buf, sizeof(last_)) == 0) return false;
    const uint8_t win[] = {0x21, 0, 127, 0x22, 0, 3};
    cmds(win, sizeof(win));
    // Wire's buffer is 128 bytes: send 64 data bytes per transaction.
    for (int i = 0; i < Canvas::BYTES; i += 64) {
        Wire.beginTransmission(OLED_ADDR);
        Wire.write((uint8_t)0x40);
        Wire.write(c.buf + i, 64);
        Wire.endTransmission();
    }
    memcpy(last_, c.buf, sizeof(last_));
    lastValid_ = true;
    return true;
}

void Oled::contrast(uint8_t v) {
    const uint8_t c[] = {0x81, v};
    if (ok_) cmds(c, 2);
}

void Oled::on() {
    if (!ok_) return;
    const uint8_t c[] = {0x8D, 0x14, 0xAF};
    cmds(c, sizeof(c));
    on_ = true;
}

void Oled::off() {
    if (!ok_) return;
    const uint8_t c[] = {0xAE, 0x8D, 0x10};
    cmds(c, sizeof(c));
    on_ = false;
}
