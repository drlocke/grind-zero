// Runs the original scale driver of a machine (GaggiMate or Gaggiuino) against BleScale.cpp on the PC, over the
// stand-in in host/fake. The drivers are not part of this repository; see README, "Test with the machine drivers".
#include <scales/weighmybru.h>

#include "BleScale.h"
#include "Config.h"

static int failed = 0;
static void check(bool ok, const char *what) {
    printf("%s  %s\n", ok ? "PASS" : "FAIL", what);
    failed += !ok;
}
static int complaints = 0;

// Beanconqueror (weighMyBruScale.ts): listens to 6E400004, four bytes float, writes the commands to 6E400003.
struct Phone {
    NimBLEClient client;
    float grams = NAN;
    int updates = 0;
    NimBLERemoteCharacteristic *chr(const char *u) {
        return client.getService("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")->getCharacteristic(u);
    }
    bool connect() {
        return client.connect() && chr("6E400004-B5A3-F393-E0A9-E50E24DCCA9E")->subscribe(true, [this](NimBLERemoteCharacteristic *, uint8_t *d, size_t n, bool) {
            if (n >= 4) { memcpy(&grams, d, 4); ++updates; }
        });
    }
    void tare() {
        const uint8_t c[] = {0x03, 0x0a, 0x01, 0x01, 0x00};
        chr("6E400003-B5A3-F393-E0A9-E50E24DCCA9E")->writeValue(c, 5, true);
    }
};

int main() {
    setvbuf(stdout, nullptr, _IONBF, 0);
    BleScale ble;
    int tares = 0, others = 0;
    ble.onCommand = [&](BleScale::Cmd c) { c == BleScale::Cmd::TARE ? ++tares : ++others; };
    check(ble.begin(BLE_NAME, 2), "scale starts");
    auto &adv = NimBLEDevice::advertising;
    check(adv.adv.size() <= 31 && adv.rsp.size() <= 31, "both advertising packets fit into 31 bytes");

    // Finding: also when only the first packet arrives (a scanner may ignore a device it first saw without a name).
    WeighMyBrewScalePlugin::apply();
    for (bool passive : {true, false}) {
        RemoteScalesScanner scanner;
        scanner.initializeAsyncScan();
        for (int i = 0; i < 3; ++i) NimBLEDevice::advertiseOnce(passive);
        check(scanner.getDiscoveredScales().size() == 1, passive ? "found by its first packet alone" : "found with scan response");
        scanner.stopAsyncScan();
    }

    NimBLEAdvertisedDevice device(adv.adv);
    auto scale = RemoteScalesFactory::getInstance()->create(DiscoveredDevice(&device));
    check(scale != nullptr, "driver accepts the name");
    if (!scale) return 1;
    scale->setLogCallback([](std::string m) {
        if (m.find("Checksum failed") != std::string::npos || m.find("Unknown message") != std::string::npos) ++complaints;
    });
    static int updates;
    scale->setWeightUpdatedCallback([](float) { ++updates; });

    // The main loop of the scale (20 ms) and the update of the machine (100 ms).
    auto run = [&](float grams, uint32_t ms) {
        for (uint32_t t = 0; t < ms; t += 20, fakeMs += 20) {
            ble.loop(grams);
            if (t % 100 == 0 && scale->isConnected()) scale->update();
        }
    };

    for (int round = 1; round <= 2; ++round) {
        printf("-- connection %d\n", round);
        check(scale->connect() && ble.connected(), "connects");
        check(ble.machineLinked() && ble.links() == 1, "recognised as the machine");
        check(!adv.on, "advertising stops with the connection");
        run(0, 1000);
        check(adv.on && adv.minItvl == 1600, "then slow advertising for a phone");
        bool exact = true;
        for (float g : {0.0f, 0.01f, 17.999f, 36.05f, 99.99f, 250.37f, 1999.99f, -0.004f, -5.5f, -204.56f}) {
            run(g, 200);
            if (fabsf(scale->getWeight() - g) > 0.0055f) {
                exact = false;
                printf("      sent %.3f received %.3f\n", g, scale->getWeight());
            }
        }
        check(exact, "weights arrive rounded to 0.01 g, both signs");
        updates = tares = others = 0;
        run(12.34f, 10000);
        printf("      %.1f weights/s\n", updates / 10.0f);
        check(updates >= 195 && updates <= 201, "20 weights per second for 10 s");
        check(tares == 0 && others == 0, "heartbeats trigger nothing");
        check(scale->tare() && tares == 1, "tare arrives once");
        scale->tare();
        fakeMs += 50;
        scale->tare();
        check(tares == 3 && others == 0, "double tare at the start of a shot arrives twice");
        run(0, 200);
        check(fabsf(scale->getWeight()) < 0.001f && complaints == 0, "0.00 after the tare, no protocol errors");
        if (round == 1) {
            scale->disconnect();
            check(!ble.connected() && adv.on, "machine disconnects, scale can be found again");
            run(0, 1000);
            check(adv.on && adv.minItvl == 48, "fast advertising again");
        }
    }
    printf("-- machine and phone\n");
    {
        Phone phone;
        check(phone.connect() && ble.links() == 2 && scale->isConnected(), "phone connects next to the machine");
        check(ble.machineLinked(), "the machine is still the machine");
        run(0, 1000);
        check(!adv.on, "two links: no more advertising");
        updates = phone.updates = tares = 0;
        run(21.37f, 10000);
        printf("      machine %.1f/s, phone %.1f/s\n", updates / 10.0f, phone.updates / 10.0f);
        check(updates >= 195 && updates <= 201 && phone.updates >= 195, "both get 20 weights per second");
        check(fabsf(scale->getWeight() - 21.37f) < 0.0055f && fabsf(phone.grams - 21.37f) < 0.0055f, "both get the right weight");
        phone.tare();
        scale->tare();
        check(tares == 2 && complaints == 0, "both can tare, the machine sees no odd message");
        run(0, 31000);
        scale->disconnect();
        const uint32_t lost = fakeMs;
        check(ble.links() == 1 && !ble.machineLinked() && ble.machineLostMs() == lost, "machine off: noticed, phone stays");
        run(3, 1000);
        check(adv.on && adv.minItvl == 48 && fabsf(phone.grams - 3) < 0.0055f, "machine can come back quickly");
        check(scale->connect() && ble.machineLinked() && ble.machineLostMs() == 0, "machine back");
        run(0, 5000);
        NimBLEDevice::server.drop(phone.client.handle);
        check(ble.links() == 1 && ble.machineLinked(), "phone leaves, machine stays");
        run(0, 1000);
        scale->disconnect();
        check(ble.links() == 0 && ble.machineLostMs() == 0, "a short link of the machine does not count");
        run(0, 1000);
        ble.setMaxLinks(1);
        check(scale->connect(), "one device only: machine connects");
        run(0, 3000);
        check(!adv.on && !Phone().client.connect(), "a second one cannot");
    }
    ble.end();
    check(!scale->isConnected() && !adv.on, "going to sleep: link closed at once, no advertising");
    run(5, 200);
    check(!adv.on, "stays silent");
    printf("CCCD writes rejected: %d\n%s\n", NimBLERemoteDescriptor::rejected, failed ? "FAILED" : "ALL PASS");
    scale.release();  // deleting it is undefined in the Gaggiuino library (abstract class, destructor not virtual)
    return failed;
}
