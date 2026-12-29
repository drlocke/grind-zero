// Host stand-in for the few Arduino calls of BleScale.cpp and the scale drivers. Time only moves when a test says so.
#pragma once
#include <math.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
inline uint32_t fakeMs = 1000;
inline uint32_t millis() { return fakeMs; }
