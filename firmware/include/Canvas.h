// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// 1-bit 128x32 frame buffer in SSD1306 page layout (byte = 8 vertical pixels),
// so it can be sent to the display without conversion. Pure C++ (no Arduino),
// which lets tools/host render the exact same frames to PNG on a PC.
#pragma once

#include <stdint.h>
#include <string.h>

#include "Font4x7.h"

class Canvas {
public:
    static const int W = 128;
    static const int H = 32;
    static const int BYTES = W * H / 8;

    uint8_t buf[BYTES];

    void clear() { memset(buf, 0, sizeof(buf)); }

    void pixel(int x, int y, bool on = true) {
        if (x < 0 || y < 0 || x >= W || y >= H) return;
        uint8_t &b = buf[x + (y >> 3) * W];
        const uint8_t m = 1 << (y & 7);
        if (on) b |= m; else b &= ~m;
    }

    bool get(int x, int y) const {
        if (x < 0 || y < 0 || x >= W || y >= H) return false;
        return buf[x + (y >> 3) * W] & (1 << (y & 7));
    }

    void fill(int x, int y, int w, int h, bool on = true) {
        for (int j = y; j < y + h; ++j)
            for (int i = x; i < x + w; ++i) pixel(i, j, on);
    }

    void invert(int x, int y, int w, int h) {
        for (int j = y; j < y + h; ++j)
            for (int i = x; i < x + w; ++i) pixel(i, j, !get(i, j));
    }

    void rect(int x, int y, int w, int h, bool on = true) {
        fill(x, y, w, 1, on);
        fill(x, y + h - 1, w, 1, on);
        fill(x, y, 1, h, on);
        fill(x + w - 1, y, 1, h, on);
    }

    static const GzGlyph *glyph(char c) {
        for (int i = 0; i < GZ_FONT_COUNT; ++i)
            if (GZ_FONT[i].c == c) return &GZ_FONT[i];
        if (c >= 'a' && c <= 'z') return glyph(c - 'a' + 'A');  // uppercase fallback
        return nullptr;
    }

    // Draw one glyph scaled by s (each font pixel becomes an s x s block). Returns advance.
    int drawChar(char c, int x, int y, int s = 1, bool on = true, int cell = 0) {
        const GzGlyph *g = glyph(c);
        if (!g) return 0;
        int off = 0;
        if (cell > g->w) off = (cell - g->w) / 2;  // tabular digits: centre narrow glyphs
        for (int r = 0; r < 7; ++r)
            for (int col = 0; col < g->w; ++col)
                if (g->rows[r] & (1 << (g->w - 1 - col)))
                    fill(x + (off + col) * s, y + r * s, s, s, on);
        const int w = cell > g->w ? cell : g->w;
        return (w + 1) * s;
    }

    // Text width in pixels without the trailing gap.
    static int textWidth(const char *t, int s = 1, bool tabular = false) {
        int w = 0;
        for (; *t; ++t) {
            const GzGlyph *g = glyph(*t);
            if (!g) continue;
            int gw = g->w;
            if (tabular && *t >= '0' && *t <= '9') gw = 4;
            w += (gw + 1) * s;
        }
        return w > 0 ? w - s : 0;
    }

    int text(const char *t, int x, int y, int s = 1, bool on = true, bool tabular = false) {
        const int x0 = x;
        for (; *t; ++t) {
            const bool digit = *t >= '0' && *t <= '9';
            x += drawChar(*t, x, y, s, on, (tabular && digit) ? 4 : 0);
        }
        return x - x0;
    }

    int textRight(const char *t, int xr, int y, int s = 1, bool tabular = false) {
        const int w = textWidth(t, s, tabular);
        text(t, xr - w, y, s, true, tabular);
        return w;
    }

    int textCenter(const char *t, int cx, int y, int s = 1) {
        const int w = textWidth(t, s);
        text(t, cx - w / 2, y, s);
        return w;
    }

    // Bitmap given as rows of '#'/' ' strings (used for logo and icons).
    void bitmap(const char *const *rows, int nrows, int x, int y, int s = 1, bool on = true) {
        for (int r = 0; r < nrows; ++r)
            for (int c = 0; rows[r][c]; ++c)
                if (rows[r][c] == '#') fill(x + c * s, y + r * s, s, s, on);
    }
};
