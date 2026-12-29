// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
//
// BLE scale service. UUIDs, characteristics, message formats and timings are those of
// WeighMyBru² BluetoothScale. GaggiMate and Gaggiuino (since dev-3cbd0ab, 2025-10-03) both
// drive it with the "weighmybru" driver of their esp-arduino-ble-scales fork: same name
// prefix, same protocol, so there is nothing to switch. Beanconqueror uses its own
// characteristic. Test with the original drivers: host/ble_driver_test.cpp.
#pragma once

#include <NimBLEDevice.h>

#include <functional>

class BleScale : public NimBLEServerCallbacks, public NimBLECharacteristicCallbacks {
public:
    enum class Cmd : uint8_t { TARE = 0x01, TIMER_START = 0x02, TIMER_STOP = 0x03, TIMER_RESET = 0x04 };

    // Called from the NimBLE host task (core 0): keep handlers short / thread safe.
    std::function<void(Cmd)> onCommand;

    // One link: whoever connects first. Two: machine and phone at the same time.
    static const int MAX_LINKS = 2;
    bool begin(const char *name, int maxLinks);  // can run in its own task during boot
    void setMaxLinks(int n) { maxLinks_ = n; }
    bool ready() const { return ready_; }
    void loop(float grams);        // call often; sends weight every 50 ms when connected
    bool connected() const { return links_ > 0; }
    int links() const { return links_; }
    // The machine is the client that listens to the WeighMyBru characteristic.
    bool machineLinked() const { return machine_ != NO_LINK; }
    // When a machine that had been linked for a while went away (millis), 0 = it is here or never was.
    uint32_t machineLostMs() const { return machineLostMs_; }
    uint32_t connectCount() const { return connectCount_; }
    void end();                    // before deep sleep: drop the link so the machine notices at once

    void onConnect(NimBLEServer *s, ble_gap_conn_desc *desc) override;
    void onDisconnect(NimBLEServer *s, ble_gap_conn_desc *desc) override;
    void onWrite(NimBLECharacteristic *c) override;
    void onSubscribe(NimBLECharacteristic *c, ble_gap_conn_desc *desc, uint16_t value) override;

private:
    void sendWeight(float grams);
    static uint8_t checksum(const uint8_t *d, size_t n);

    NimBLEServer *server_ = nullptr;
    NimBLECharacteristic *beanChr_ = nullptr;      // 6E400004: float32 LE (Beanconqueror)
    NimBLECharacteristic *gaggiChr_ = nullptr;     // 6E400002: WeighMyBru protocol (GaggiMate, Gaggiuino)
    NimBLECharacteristic *cmdChr_ = nullptr;       // 6E400003: commands
    NimBLEAdvertising *adv_ = nullptr;
    volatile bool ready_ = false;
    static const uint16_t NO_LINK = 0xFFFF;
    void machineGone();
    volatile int maxLinks_ = MAX_LINKS;
    volatile int links_ = 0;
    volatile uint16_t machine_ = NO_LINK;
    volatile uint32_t machineSinceMs_ = 0, machineLostMs_ = 0;
    int lastLinks_ = 0;
    uint32_t connectCount_ = 0;
    uint32_t linkChangeMs_ = 0;
    uint32_t lastWeightMs_ = 0;
    uint32_t advFastSinceMs_ = 0;  // fast advertising phase start
    enum AdvSpeed : uint8_t { FAST, SLOW, IDLE };
    AdvSpeed advSpeed_ = FAST;
    void setAdvSpeed(AdvSpeed s);
};
