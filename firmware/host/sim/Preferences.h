#pragma once
#include <map>
#include <string>
struct Preferences {
    static inline std::map<std::string, double> store;  // survives a "restart"
    std::string ns;
    bool begin(const char *n, bool) { ns = std::string(n) + "/"; return true; }
    void end() {}
    double get(const char *k, double d) { const auto i = store.find(ns + k); return i == store.end() ? d : i->second; }
    int getInt(const char *k, int d) { return (int)get(k, d); }
    bool getBool(const char *k, bool d) { return get(k, d) != 0; }
    float getFloat(const char *k, float d) { return (float)get(k, d); }
    void putInt(const char *k, int v) { store[ns + k] = v; }
    void putBool(const char *k, bool v) { store[ns + k] = v; }
    void putFloat(const char *k, float v) { store[ns + k] = v; }
};
