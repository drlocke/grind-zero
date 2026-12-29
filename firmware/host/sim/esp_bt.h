#pragma once
using esp_power_level_t = int;
using esp_ble_power_type_t = int;
enum { ESP_BLE_PWR_TYPE_DEFAULT, ESP_BLE_PWR_TYPE_ADV, ESP_BLE_PWR_TYPE_SCAN, ESP_BLE_PWR_TYPE_CONN_HDL0, ESP_BLE_PWR_TYPE_CONN_HDL1, ESP_BLE_PWR_TYPE_CONN_HDL2 };
inline int esp_ble_tx_power_set(int, int) { return 0; }
inline int esp_ble_tx_power_get(int) { return 0; }
inline int esp_bt_controller_disable() { return 0; }
