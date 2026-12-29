#pragma once
#include <stdint.h>
using esp_sleep_wakeup_cause_t = int;
enum { ESP_SLEEP_WAKEUP_ALL, ESP_GPIO_WAKEUP_GPIO_HIGH };
inline uint64_t simSleepUs = 0;
inline int esp_sleep_get_wakeup_cause() { return 0; }
inline int esp_sleep_disable_wakeup_source(int) { return 0; }
inline int esp_sleep_enable_timer_wakeup(uint64_t us) { simSleepUs = us; return 0; }
inline int esp_sleep_enable_gpio_wakeup() { return 0; }
inline int esp_deep_sleep_enable_gpio_wakeup(uint64_t, int) { return 0; }
int esp_light_sleep_start();
[[noreturn]] void esp_deep_sleep_start();
