// Records what the display really shows: the whole firmware runs on the PC (host/sim.cpp) and every new frame is written
// with its time. tools/render_anims.py turns the output into the GIFs of the README and the data of the web page.
//   sh host/record.sh       Output: <clip> <ms> <hex of 512 bytes>
#define SIM_NO_MAIN
#include "sim.cpp"

struct Clip {  // records from its creation to its end; speed > 1: time lapse
    const char *name;
    float speed;
    uint32_t from = fakeMs, last = 0;
    bool any = false;
    Clip(const char *n, float s = 1) : name(n), speed(s) { write(); onFrame = [this] { frame(); }; }
    ~Clip() { onFrame = nullptr; write(); }
    uint32_t now() const { return (uint32_t)((fakeMs - from) / speed); }
    void frame() { if (now() - last >= (speed > 1 ? 40 : 15)) write(); }
    void write() {
        last = now();
        printf("%s %u ", name, last);
        for (uint8_t b : screen.buf) printf("%02x", b);
        printf("\n");
    }
};
static void start() { memset(screen.buf, 0, sizeof screen.buf); boot(); }

int main() {
    {
        memset(screen.buf, 0, sizeof screen.buf);
        Clip c("boot");
        boot();
    }
    {   // cup on, the machine tares, 36 g in 24 s, summary
        start();
        Machine m;
        load = [](float t) { return (t < 4.5f ? 0 : 184) + pour(t, 9, 33, 1.519f); };
        runTo(3.5f);
        Clip c("shot", 3);
        m.connect();
        runTo(6.5f);
        m.tare();
        while (storyS() < 60 && !summaryUntil) loop();
        c.speed = 1; c.from = fakeMs - c.last;  // summary in real time
        run(3);
        fprintf(stderr, "shot: %.2f s, %.2f g\n", summarySeconds, summaryGrams);
        onFrame = nullptr;
        m.leave();
    }
    Preferences::store["gz/dose"] = 2;
    {   // beans: cup, tare, three portions, lifted off
        start();
        Machine m;
        m.connect();
        load = [](float t) { return t < 4.5f ? 0.0f : t < 8 ? 80.0f : t < 9 ? 88.4f : t < 10 ? 95.1f : t < 12 ? 98.0f : 0.0f; };
        runTo(3.4f);
        Clip c("beans", 1.5f);
        runTo(6);
        press(PIN_BTN_TARE);
        runTo(14.6f);
        fprintf(stderr, "beans: %.2f g\n", dose.dose());
        press(PIN_BTN_TARE);
        run(1.5f);
        onFrame = nullptr;
        m.leave();
    }
    Preferences::store.clear();
    {   // through the menu
        start();
        Clip c("menu");
        both();
        for (int i = 0; i < M_CAL; ++i) { run(0.75f); press(PIN_BTN_TARE); }
        run(0.9f);
    }
    {   // timer by hand
        start();
        load = [](float) { return 18.0f; };
        run(1);
        Clip c("timer");
        run(0.4f);
        press(PIN_BTN_POWER);
        run(4);
        press(PIN_BTN_POWER);
        run(1.5f);
    }
    {   // POWER held: sleep
        start();
        run(0.5f);
        Clip c("sleep");
        run(0.5f);
        pins[PIN_BTN_POWER] = true;
        try { run(6); } catch (DeepSleep) {}
        pins[PIN_BTN_POWER] = false;
    }
    fflush(stdout);
    return 0;
}
