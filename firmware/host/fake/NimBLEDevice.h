// Host stand-in for NimBLE: one scale (server side as in NimBLE-Arduino 1.4) and one machine (client side as in 1.4 and
// 2.x) in the same process. It copies the behaviour the drivers depend on: the CCCD rejects unknown bits, notify()
// only reaches subscribers, setValue() sends nothing, writes need the matching property.
#pragma once
#include <algorithm>
#include <functional>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "Arduino.h"

#define ESP_PWR_LVL_N0 0
#define BLE_HS_ADV_F_DISC_GEN 0x02
#define BLE_HS_ADV_F_BREDR_UNSUP 0x04
namespace NIMBLE_PROPERTY {
enum { READ = 2, WRITE_NR = 4, WRITE = 8, NOTIFY = 16, INDICATE = 32 };
}

struct NimBLEUUID {
    std::string s;
    NimBLEUUID(const char *u) : s(u) {}
    NimBLEUUID(uint16_t u) : s(std::to_string(u)) {}
    bool operator<(const NimBLEUUID &o) const { return s < o.s; }
};

struct NimBLEAddress {
    uint8_t b[6] = {0xea, 7, 0xe4, 0xc7, 0x68, 0xcc};
    const uint8_t *getNative() const { return b; }
    const uint8_t *getVal() const { return b; }
    const uint8_t *getBase() const { return b; }
    std::string toString() const { return "cc:68:c7:e4:07:ea"; }
};

// ------------------------------------------------------------------ scale side
class NimBLEServer;
class NimBLECharacteristic;
struct ble_gap_conn_desc {
    uint16_t conn_handle;
};
struct NimBLEServerCallbacks {
    virtual ~NimBLEServerCallbacks() = default;
    virtual void onConnect(NimBLEServer *, ble_gap_conn_desc *) {}
    virtual void onDisconnect(NimBLEServer *, ble_gap_conn_desc *) {}
};
struct NimBLECharacteristicCallbacks {
    virtual ~NimBLECharacteristicCallbacks() = default;
    virtual void onWrite(NimBLECharacteristic *) {}
    virtual void onSubscribe(NimBLECharacteristic *, ble_gap_conn_desc *, uint16_t) {}
};
class NimBLECharacteristic {
public:
    explicit NimBLECharacteristic(uint32_t p) : props(p) {}
    void setCallbacks(NimBLECharacteristicCallbacks *c) { cb = c; }
    void setValue(const uint8_t *d, size_t n) { value.assign((const char *)d, n); }
    std::string getValue() const { return value; }
    void notify() {  // reaches every subscribed client
        const std::string v = value;
        for (auto &s : std::map<uint16_t, Subscriber>(subs)) {
            if (!(s.second.cccd & 1) || !s.second.sink) continue;
            ++sent;
            std::string copy = v;
            s.second.sink((uint8_t *)copy.data(), copy.size());
        }
    }
    void subscribe(uint16_t client, uint16_t cccd) {
        if (subs[client].cccd == cccd) return;
        subs[client].cccd = cccd;
        ble_gap_conn_desc d{client};
        if (cb) cb->onSubscribe(this, &d, cccd);
    }
    struct Subscriber {
        uint16_t cccd = 0;
        std::function<void(uint8_t *, size_t)> sink;
    };
    uint32_t props;
    std::map<uint16_t, Subscriber> subs;  // by connection
    int sent = 0;
    std::string value;
    NimBLECharacteristicCallbacks *cb = nullptr;
};
struct NimBLEService {
    std::map<NimBLEUUID, NimBLECharacteristic *> chr;
    NimBLECharacteristic *createCharacteristic(const char *u, uint32_t p) { return chr[u] = new NimBLECharacteristic(p); }
    void start() {}
};
struct NimBLEAdvertisementData {
    std::string raw;
    void add(uint8_t type, const std::string &d) { raw += (char)(d.size() + 1); raw += (char)type; raw += d; }
    void setFlags(uint8_t f) { add(1, std::string(1, (char)f)); }
    void setName(const std::string &n) { add(9, n); }
    void setCompleteServices(const NimBLEUUID &) { add(7, std::string(16, 'u')); }
    void addData(const char *d, size_t n) { raw.append(d, n); }
};
struct NimBLEAdvertising {
    std::string adv, rsp;
    int minItvl = 0, maxItvl = 0;
    bool on = false;
    void setAdvertisementData(const NimBLEAdvertisementData &d) { adv = d.raw; }
    void setScanResponseData(const NimBLEAdvertisementData &d) { rsp = d.raw; }
    void setMinInterval(int v) { minItvl = v; }
    void setMaxInterval(int v) { maxItvl = v; }
    bool isAdvertising() const { return on; }
    bool start() { return on = true; }
    bool stop() { on = false; return true; }
};
class NimBLEServer {
public:
    void setCallbacks(NimBLEServerCallbacks *c, bool) { cb = c; }
    NimBLEService *createService(const char *u) { return svc[u] = new NimBLEService; }
    void advertiseOnDisconnect(bool on) { again = on; }
    bool startAdvertising();
    std::vector<uint16_t> getPeerDevices() const { return peers; }
    int disconnect(uint16_t client) { drop(client); return 0; }
    bool has(uint16_t client) const { return std::count(peers.begin(), peers.end(), client) > 0; }
    bool link(uint16_t client);
    void drop(uint16_t client);
    std::map<NimBLEUUID, NimBLEService *> svc;
    NimBLEServerCallbacks *cb = nullptr;
    std::vector<uint16_t> peers;
    bool again = true;
};

// ---------------------------------------------------------------- machine side
class NimBLEAdvertisedDevice {
public:
    explicit NimBLEAdvertisedDevice(const std::string &p) {
        for (size_t i = 0; i + 1 < p.size(); i += (uint8_t)p[i] + 1)
            if (p[i + 1] == 9) name = p.substr(i + 2, (uint8_t)p[i] - 1);
    }
    std::string getName() const { return name; }
    const NimBLEAddress &getAddress() const {  // static: GaggiMate's scanner keeps a pointer into a temporary
        static const NimBLEAddress a;
        return a;
    }
    std::string getManufacturerData() const { return ""; }
    int getRSSI() const { return -50; }
private:
    std::string name;
};
struct NimBLEScanCallbacks {  // 2.x
    virtual ~NimBLEScanCallbacks() = default;
    virtual void onResult(const NimBLEAdvertisedDevice *) {}
};
struct NimBLEAdvertisedDeviceCallbacks {  // 1.4
    virtual ~NimBLEAdvertisedDeviceCallbacks() = default;
    virtual void onResult(NimBLEAdvertisedDevice *) {}
};
struct NimBLEScanResults {
    int getCount() const { return 0; }
    NimBLEAdvertisedDevice getDevice(int) const { return NimBLEAdvertisedDevice(""); }
};
struct NimBLEScan {
    std::function<void(NimBLEAdvertisedDevice *)> cb;
    bool on = false;
    void setScanCallbacks(NimBLEScanCallbacks *c, bool) { cb = [c](NimBLEAdvertisedDevice *d) { c->onResult(d); }; }
    void setAdvertisedDeviceCallbacks(NimBLEAdvertisedDeviceCallbacks *c, bool) {
        cb = [c](NimBLEAdvertisedDevice *d) { c->onResult(d); };
    }
    void setInterval(int) {}
    void setWindow(int) {}
    void setMaxResults(int) {}
    void setDuplicateFilter(bool) {}
    void setActiveScan(bool) {}
    bool start(int) { return on = true; }
    NimBLEScanResults start(int, bool) { on = true; return {}; }
    bool start(int, void (*)(NimBLEScanResults), bool) { return on = true; }
    void stop() { on = false; }
    void clearResults() {}
};
struct NimBLERemoteDescriptor {
    NimBLECharacteristic *c;
    uint16_t client;
    bool writeValue(const uint8_t *d, size_t n, bool) {
        if (n != 2) return false;
        const uint16_t flags = d[0] | d[1] << 8, allowed = (c->props & 16 ? 1 : 0) | (c->props & 32 ? 2 : 0);
        if (flags & ~allowed) { ++rejected; return false; }  // ble_gatts_clt_cfg_access()
        c->subscribe(client, flags);
        return true;
    }
    static inline int rejected = 0;
};
class NimBLERemoteCharacteristic {
public:
    using Notify = std::function<void(NimBLERemoteCharacteristic *, uint8_t *, size_t, bool)>;
    NimBLERemoteCharacteristic(NimBLECharacteristic *chr, uint16_t cl) : c(chr), client(cl), cccd{chr, cl} {}
    bool canNotify() const { return c->props & NIMBLE_PROPERTY::NOTIFY; }
    NimBLERemoteDescriptor *getDescriptor(const NimBLEUUID &) { return &cccd; }
    bool subscribe(bool, Notify n, bool = true) {
        c->subs[client].sink = [this, n](uint8_t *d, size_t len) { n(this, d, len, true); };
        const uint8_t on[2] = {1, 0};
        return cccd.writeValue(on, 2, true);
    }
    bool writeValue(const uint8_t *d, size_t n, bool response = false) {
        if (!(c->props & (response ? NIMBLE_PROPERTY::WRITE : NIMBLE_PROPERTY::WRITE_NR))) return false;
        c->setValue(d, n);
        if (c->cb) c->cb->onWrite(c);
        return true;
    }
private:
    NimBLECharacteristic *c;
    uint16_t client;
    NimBLERemoteDescriptor cccd;
};
struct NimBLERemoteService {
    std::map<NimBLEUUID, std::unique_ptr<NimBLERemoteCharacteristic>> chr;
    NimBLERemoteCharacteristic *getCharacteristic(const NimBLEUUID &u) {
        const auto it = chr.find(u);
        return it == chr.end() ? nullptr : it->second.get();
    }
};
class NimBLEClient {
public:
    bool connect(bool = true, bool = false, bool = true);
    void setConnectTimeout(int) {}
    bool isConnected() const;
    int getRssi() const { return -50; }
    NimBLERemoteService *getService(const NimBLEUUID &u);
    const uint16_t handle = next++;
private:
    static inline uint16_t next = 0;
    std::map<NimBLEUUID, NimBLERemoteService> svc;
};

struct NimBLEDevice {
    static inline NimBLEServer server;
    static inline NimBLEAdvertising advertising;
    static inline NimBLEScan scan;
    static void init(const std::string &) {}
    static void setPower(int) {}
    static NimBLEAddress getAddress() { return {}; }
    static NimBLEServer *createServer() { return &server; }
    static NimBLEAdvertising *getAdvertising() { return &advertising; }
    static bool startAdvertising() { return advertising.start(); }
    static bool stopAdvertising() { return advertising.stop(); }
    static NimBLEScan *getScan() { return &scan; }
    static NimBLEClient *createClient(const NimBLEAddress &) { return new NimBLEClient; }
    static void deleteClient(NimBLEClient *c) {
        if (c->isConnected()) server.drop(c->handle);
        delete c;
    }
    // One advertising event reaches the scanner. passive: without the scan response.
    static void advertiseOnce(bool passive) {
        if (!advertising.on || !scan.on) return;
        NimBLEAdvertisedDevice d(advertising.adv + (passive ? "" : advertising.rsp));
        scan.cb(&d);
    }
};
inline bool NimBLEServer::startAdvertising() { return NimBLEDevice::advertising.start(); }
inline bool NimBLEServer::link(uint16_t client) {
    if (has(client) || !NimBLEDevice::advertising.on) return false;
    NimBLEDevice::advertising.on = false;  // the controller stops advertising with every connection
    peers.push_back(client);
    ble_gap_conn_desc d{client};
    if (cb) cb->onConnect(this, &d);
    return true;
}
inline void NimBLEServer::drop(uint16_t client) {
    if (!has(client)) return;
    peers.erase(std::find(peers.begin(), peers.end(), client));
    for (auto &s : svc)
        for (auto &c : s.second->chr) c.second->subs.erase(client);
    ble_gap_conn_desc d{client};
    if (cb) cb->onDisconnect(this, &d);
    if (again) startAdvertising();
}
inline bool NimBLEClient::connect(bool, bool, bool) { return NimBLEDevice::server.link(handle); }
inline bool NimBLEClient::isConnected() const { return NimBLEDevice::server.has(handle); }
inline NimBLERemoteService *NimBLEClient::getService(const NimBLEUUID &u) {
    const auto it = NimBLEDevice::server.svc.find(u);
    if (it == NimBLEDevice::server.svc.end()) return nullptr;
    NimBLERemoteService &r = svc[u];
    for (auto &c : it->second->chr)
        if (!r.chr.count(c.first)) r.chr[c.first] = std::make_unique<NimBLERemoteCharacteristic>(c.second, handle);
    return &r;
}
