// GRIND ZERO firmware - based on WeighMyBru² by 031devstudios (CC BY-NC-SA 4.0)
#include "BleScale.h"

#include <Arduino.h>

namespace {
const char *SERVICE_UUID = "6E400001-B5A3-F393-E0A9-E50E24DCCA9E";
const char *GAGGI_UUID = "6E400002-B5A3-F393-E0A9-E50E24DCCA9E";   // GaggiMate, Gaggiuino
const char *CMD_UUID = "6E400003-B5A3-F393-E0A9-E50E24DCCA9E";
const char *BEAN_UUID = "6E400004-B5A3-F393-E0A9-E50E24DCCA9E";    // Beanconqueror
const uint8_t PRODUCT_NUMBER = 0x03;
const uint8_t MSG_SYSTEM = 0x0A;
const uint8_t MSG_WEIGHT = 0x0B;
const size_t PROTOCOL_LENGTH = 20;
const uint32_t WEIGHT_INTERVAL_MS = 50;
const uint32_t READVERTISE_DELAY_MS = 500; // after a link came or went
// Advertising: fast (30-60 ms) for 30 s after start / disconnect so the machine finds the scale
// at once, then 200-250 ms to save power. GaggiMate and Gaggiuino scan 100 ms of every 500 ms.
const uint32_t ADV_FAST_MS = 30000;
// With the machine linked only a phone can still come: once per second is enough.
const uint16_t ADV_MIN[] = {48, 320, 1600}, ADV_MAX[] = {96, 400, 1760};  // FAST, SLOW, IDLE in 0.625 ms
const uint32_t MACHINE_MIN_MS = 30000;  // shorter links do not count as "the machine was here"
}  // namespace

bool BleScale::begin(const char *name, int maxLinks) {
    maxLinks_ = maxLinks;
    NimBLEDevice::init(name);
    NimBLEDevice::setPower(ESP_PWR_LVL_N0);  // 0 dBm, as in WeighMyBru² (serial "txp" changes it)

    server_ = NimBLEDevice::createServer();
    if (!server_) return false;
    server_->setCallbacks(this, false);
    NimBLEService *svc = server_->createService(SERVICE_UUID);
    gaggiChr_ = svc->createCharacteristic(
        GAGGI_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY | NIMBLE_PROPERTY::INDICATE);
    beanChr_ = svc->createCharacteristic(
        BEAN_UUID, NIMBLE_PROPERTY::READ | NIMBLE_PROPERTY::NOTIFY | NIMBLE_PROPERTY::INDICATE);
    cmdChr_ = svc->createCharacteristic(
        CMD_UUID, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR | NIMBLE_PROPERTY::NOTIFY);
    if (!gaggiChr_ || !beanChr_ || !cmdChr_) return false;
    gaggiChr_->setCallbacks(this);  // onSubscribe: tells the machine from a phone
    // Receive only. Never notify or set a value here: both machine drivers subscribe to it and feed
    // it into the weight parser, where a system message triggers a tare. A value set from loop()
    // could also replace a command before onWrite() reads it.
    cmdChr_->setCallbacks(this);
    svc->start();

    // Same content as WeighMyBru², different packing: the NAME goes into the primary
    // advertising packet, the 128-bit service UUID and the preferred connection interval
    // (7.5-22.5 ms, unchanged) into the scan response. Both machines match scales by
    // name only. GaggiMate's shared NimBLE scanner can be left in passive mode by its controller link scan - a passive
    // scan never sees a name that sits in the scan response - and Gaggiuino's scanner remembers a device
    // it first saw without a name and ignores it from then on.
    adv_ = NimBLEDevice::getAdvertising();
    NimBLEAdvertisementData adv;
    adv.setFlags(BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP);
    adv.setName(name);
    NimBLEAdvertisementData rsp;
    rsp.setCompleteServices(NimBLEUUID(SERVICE_UUID));
    char itvl[] = {0x05, 0x12, 0x06, 0x00, 0x12, 0x00};  // slave connection interval range
    rsp.addData(itvl, sizeof itvl);
    adv_->setAdvertisementData(adv);
    adv_->setScanResponseData(rsp);
    adv_->setMinInterval(ADV_MIN[FAST]);
    adv_->setMaxInterval(ADV_MAX[FAST]);
    adv_->start();
    advFastSinceMs_ = millis();
    ready_ = true;
    return true;
}

void BleScale::setAdvSpeed(AdvSpeed s) {
    if (s == advSpeed_) return;
    advSpeed_ = s;
    const bool running = adv_->isAdvertising();
    if (running) adv_->stop();
    adv_->setMinInterval(ADV_MIN[s]);
    adv_->setMaxInterval(ADV_MAX[s]);
    if (running) adv_->start();
}

uint8_t BleScale::checksum(const uint8_t *d, size_t n) {
    uint8_t c = d[0];
    for (size_t i = 1; i < n; ++i) c ^= d[i];
    return c;
}

void BleScale::sendWeight(float grams) {
    // WeighMyBru protocol: grams * 100, sign byte, 24-bit big endian, XOR checksum
    const int32_t w = (int32_t)lroundf(grams * 100);
    uint8_t p[PROTOCOL_LENGTH] = {0};
    p[0] = PRODUCT_NUMBER;
    p[1] = MSG_WEIGHT;
    p[6] = w >= 0 ? 43 : 45;
    const uint32_t a = (uint32_t)abs(w);
    p[7] = (a >> 16) & 0xFF;
    p[8] = (a >> 8) & 0xFF;
    p[9] = a & 0xFF;
    p[PROTOCOL_LENGTH - 1] = checksum(p, PROTOCOL_LENGTH - 1);
    gaggiChr_->setValue(p, PROTOCOL_LENGTH);
    gaggiChr_->notify();
    // Beanconqueror: plain float32 little endian
    union { float f; uint8_t b[4]; } u;
    u.f = grams;
    beanChr_->setValue(u.b, 4);
    beanChr_->notify();
}

void BleScale::loop(float grams) {
    if (!ready_) return;
    const uint32_t now = millis();
    const int links = links_;
    if (links != lastLinks_) {
        if (links > lastLinks_) ++connectCount_;
        lastLinks_ = links;
        linkChangeMs_ = advFastSinceMs_ = now;
    }
    if (links < maxLinks_) {  // a link ends the advertising: go on for the second one
        setAdvSpeed(machineLinked() ? IDLE : now - advFastSinceMs_ < ADV_FAST_MS ? FAST : SLOW);
        if (now - linkChangeMs_ >= READVERTISE_DELAY_MS && !adv_->isAdvertising()) adv_->start();
    } else if (adv_->isAdvertising()) {
        adv_->stop();
    }
    if (!links) return;
    if (now - lastWeightMs_ >= WEIGHT_INTERVAL_MS) {
        sendWeight(grams);
        lastWeightMs_ += WEIGHT_INTERVAL_MS;  // keeps 20 per second although the main loop is coarser
        if (now - lastWeightMs_ >= WEIGHT_INTERVAL_MS) lastWeightMs_ = now;
    }
}

void BleScale::end() {
    if (!ready_) return;
    ready_ = false;  // loop() stops sending
    server_->advertiseOnDisconnect(false);
    NimBLEDevice::stopAdvertising();
    for (const uint16_t id : server_->getPeerDevices()) server_->disconnect(id);
}

void BleScale::onConnect(NimBLEServer *, ble_gap_conn_desc *) { links_ = links_ + 1; }

void BleScale::onDisconnect(NimBLEServer *, ble_gap_conn_desc *desc) {
    if (links_ > 0) links_ = links_ - 1;
    if (desc->conn_handle == machine_) machineGone();
}

void BleScale::onSubscribe(NimBLECharacteristic *chr, ble_gap_conn_desc *desc, uint16_t value) {
    if (chr != gaggiChr_) return;
    if (value) {
        if (machine_ == desc->conn_handle) return;
        machine_ = desc->conn_handle;
        machineSinceMs_ = millis();
        machineLostMs_ = 0;
    } else if (machine_ == desc->conn_handle) {
        machineGone();
    }
}

void BleScale::machineGone() {
    const uint32_t now = millis();
    machine_ = NO_LINK;
    machineLostMs_ = now - machineSinceMs_ >= MACHINE_MIN_MS ? now : 0;
}

void BleScale::onWrite(NimBLECharacteristic *chr) {
    const std::string v = chr->getValue();
    if (v.size() < 4) return;
    const uint8_t *d = (const uint8_t *)v.data();
    // Accept product numbers 0x02 and 0x03, SYSTEM messages only. The heartbeats of the machine
    // drivers are shorter or start with another byte and end here.
    if ((d[0] != 0x02 && d[0] != PRODUCT_NUMBER) || d[1] != MSG_SYSTEM) return;
    if (d[3] != 0x01) return;  // command trigger
    switch (d[2]) {
        case 0x01: case 0x02: case 0x03: case 0x04:
            if (onCommand) onCommand((Cmd)d[2]);
            break;
        default:
            break;
    }
}
