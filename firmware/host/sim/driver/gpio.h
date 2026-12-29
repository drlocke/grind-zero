#pragma once
#include <stdint.h>
using gpio_num_t = int;
enum { GPIO_INTR_LOW_LEVEL = 4 };
inline int gpio_hold_en(int) { return 0; }
inline int gpio_hold_dis(int) { return 0; }
inline void gpio_deep_sleep_hold_en() {}
inline void gpio_deep_sleep_hold_dis() {}
inline int gpio_sleep_sel_dis(int) { return 0; }
inline int gpio_wakeup_enable(int, int) { return 0; }
inline int gpio_wakeup_disable(int) { return 0; }
