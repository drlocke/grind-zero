// Bluetooth side of an espresso machine for an over-the-air test of the scale, see platformio.ini.
// Prints once per second: weight, weights per second, longest gap. Tares twice, 50 ms apart, 5 s after connecting
// (as at the start of a shot) and whenever "t" arrives on the serial port. "d" disconnects.
#include <Arduino.h>
#include <NimBLEDevice.h>
#include <scales/weighmybru.h>

static RemoteScalesScanner scanner;
static std::unique_ptr<RemoteScales> scale;
static volatile uint32_t count = 0, lastMs = 0, maxGap = 0;
static uint32_t searchSince = 0, connectedAt = 0, reportAt = 0, updateAt = 0;
static bool tared = false;

static void onWeight(float) {
    const uint32_t now = millis();
    if (lastMs && now - lastMs > maxGap) maxGap = now - lastMs;
    lastMs = now;
    count = count + 1;
}

static void search() {
    searchSince = millis();
    scanner.initializeAsyncScan();
    Serial.println("searching...");
}

static void tareTwice() {
    const float before = scale->getWeight();
    scale->tare();
    delay(50);
    scale->tare();
    const uint32_t t0 = millis();
    while (millis() - t0 < 2000 && fabsf(scale->getWeight()) > 0.05f) delay(5);
    Serial.printf("TARE %.2f g -> %.2f g after %lu ms\n", before, scale->getWeight(), millis() - t0);
}

void setup() {
    Serial.begin(115200);
    Serial.setTxTimeoutMs(0);
    delay(1500);
    Serial.printf("\nBluetooth side of a %s\n", MACHINE);
    NimBLEDevice::init("scale-test");
    WeighMyBrewScalePlugin::apply();
    search();
}

void loop() {
    const uint32_t now = millis();
    if (!scale) {
        const auto found = scanner.getDiscoveredScales();
        if (found.empty()) return delay(20);
        scanner.stopAsyncScan();
        Serial.printf("FOUND '%s' %s after %lu ms\n", found[0].getName().c_str(), found[0].getAddress().toString().c_str(),
                      now - searchSince);
        scale = RemoteScalesFactory::getInstance()->create(found[0]);
        scale->setWeightUpdatedCallback(onWeight);
        const bool ok = scale->connect();
        connectedAt = reportAt = millis();
        Serial.printf("%s after %lu ms\n", ok ? "CONNECTED" : "CONNECT FAILED", connectedAt - now);
        tared = false;
        count = lastMs = maxGap = 0;
        if (!ok) {
            scale.release();  // the Gaggiuino library cannot delete a scale (destructor not virtual)
            search();
        }
        return;
    }
    if (!scale->isConnected()) {
        Serial.printf("LINK LOST, last weight %lu ms ago\n", now - lastMs);
        scale->disconnect();
        scale.release();
        return search();
    }
    if (now - updateAt >= 100) {
        updateAt = now;
        scale->update();
    }
    if (now - reportAt >= 1000) {
        Serial.printf("%8.2f g  %2lu/s  max gap %lu ms\n", scale->getWeight(), (unsigned long)count, (unsigned long)maxGap);
        reportAt += 1000;
        count = maxGap = 0;
    }
    const int c = Serial.read();
    if (c == 'd') return scale->disconnect();
    if (c == 't' || (!tared && now - connectedAt > 5000)) {
        tared = true;
        tareTwice();
    }
    delay(5);
}
