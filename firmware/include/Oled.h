// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// Minimal SSD1306 128x32 driver. The frame buffer (Canvas) already has the
// controller's page layout; rotation is done by the controller itself
// (segment remap / COM scan direction), so drawing code never rotates.
#pragma once

#include <Arduino.h>

#include "Canvas.h"

class Oled {
public:
    bool begin(int sda, int scl, bool flip);
    bool ok() const { return ok_; }
    // Sends the frame only if it differs from the last one. Returns true if sent.
    bool show(const Canvas &c);
    void contrast(uint8_t v);
    void on();
    void off();  // display off + charge pump off (~10 uA)

private:
    bool cmd(uint8_t c);
    bool cmds(const uint8_t *c, size_t n);
    bool ok_ = false;
    bool on_ = false;
    uint8_t last_[Canvas::BYTES];
    bool lastValid_ = false;
};
