// Small path tracer for the product pictures: soft studio light, brushed aluminium, shadow on a transparent ground.
//   c++ -std=c++17 -O3 -ffast-math -pthread render.cpp -o render && ./render scene.txt out.rgba
// Scene file, one item per line (millimetres, z up, colours as sRGB hex without #):
//   size W H samples | camera cx cy cz tilt turn distance fov (fov < 0: parallel view, -fov = height of the picture in mm)
//   denoise 1 (edge-keeping filter for few samples per pixel, for films)
//   ground z (or: ground none) | exposure e | lights k (1 = full studio light)
//   mesh file(.off or binary .stl) colour roughness metal(0..1) brushed(0/1) [dx dy dz [rx ry rz]]     (turned about the origin, then moved)
//   screen file.txt x0 y0 x1 y1 z colour brightness       (rows of 0 and 1, first row = far edge)
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

struct V { float x = 0, y = 0, z = 0; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static float len(V a) { return std::sqrt(dot(a, a)); }
static V norm(V a) { float l = len(a); return l > 0 ? a * (1 / l) : V{0, 0, 1}; }
static float lum(V c) { return 0.2126f * c.x + 0.7152f * c.y + 0.0722f * c.z; }
static float smooth(float a, float b, float x) { x = std::clamp((x - a) / (b - a), 0.f, 1.f); return x * x * (3 - 2 * x); }

struct Rng { uint64_t s; float operator()() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (float)((s >> 40) & 0xFFFFFF) / 16777216.f; } };
struct Mat { V col; float rough = 0.5f, metal = 0; bool brushed = false; };
struct Tri { V a, e1, e2, n[3], g; int m; };
struct Node { V lo, hi; int left = 0, first = 0, count = 0; };
struct Hit { float t = 1e30f, u = 0, v = 0; int tri = -1; };

static std::vector<Tri> tris; static std::vector<Node> nodes; static std::vector<Mat> mats;
static std::vector<std::string> screen; static float sx0, sy0, sx1, sy1, sz = -1e9f, sGain = 0; static V sCol;
static float groundZ = 0, lights = 1; static bool hasGround = true;

static V hex(const std::string& h) {
    auto f = [&](int i) { float c = std::stoi(h.substr(i, 2), nullptr, 16) / 255.f; return c <= 0.04045f ? c / 12.92f : std::pow((c + 0.055f) / 1.055f, 2.4f); };
    return {f(0), f(2), f(4)};
}

static void load(const std::string& file, int m, V move, V turn) {
    std::vector<V> p; std::vector<std::array<int, 3>> t; std::string w;
    std::ifstream f(file, std::ios::binary); if (!f) { std::cerr << "cannot read " << file << "\n"; std::exit(1); }
    if (file.size() > 4 && file.substr(file.size() - 4) == ".stl") {
        char head[80]; uint32_t n = 0; f.read(head, 80); f.read((char*)&n, 4);
        for (uint32_t i = 0; i < n; ++i) { float b[12]; uint16_t a; f.read((char*)b, 48); f.read((char*)&a, 2); int k = (int)p.size(); for (int c = 1; c < 4; ++c) p.push_back({b[3 * c], b[3 * c + 1], b[3 * c + 2]}); t.push_back({k, k + 1, k + 2}); }
    } else {
        size_t nv, nf, ne; f >> w; if (w.substr(0, 3) != "OFF" || !(f >> nv >> nf >> ne)) { std::cerr << "not an OFF file: " << file << "\n"; std::exit(1); }
        p.resize(nv); for (V& v : p) f >> v.x >> v.y >> v.z;
        std::getline(f, w);
        for (size_t i = 0; i < nf && std::getline(f, w); ++i) {
            std::istringstream l(w); int n, a, b, c; l >> n >> a >> b;
            for (int k = 2; k < n; ++k) { l >> c; t.push_back({a, b, c}); b = c; }
        }
    }
    const float D = 3.14159265f / 180; auto rot = [&](float& a, float& b, float w) { float c = std::cos(w * D), s = std::sin(w * D), x = a * c - b * s; b = a * s + b * c; a = x; };
    for (V& v : p) { if (turn.x != 0) rot(v.y, v.z, turn.x); if (turn.y != 0) rot(v.z, v.x, turn.y); if (turn.z != 0) rot(v.x, v.y, turn.z); v = v + move; }
    // smooth normals: average the faces round a point that differ by less than 32 degrees
    std::map<std::array<int, 3>, std::vector<int>> at; std::vector<V> g(t.size());
    auto key = [&](int i) { return std::array<int, 3>{(int)std::lround(p[i].x * 2000), (int)std::lround(p[i].y * 2000), (int)std::lround(p[i].z * 2000)}; };
    for (size_t i = 0; i < t.size(); ++i) { g[i] = cross(p[t[i][1]] - p[t[i][0]], p[t[i][2]] - p[t[i][0]]); for (int c : t[i]) at[key(c)].push_back((int)i); }
    for (size_t i = 0; i < t.size(); ++i) {
        if (len(g[i]) < 1e-9f) continue;
        Tri r; r.a = p[t[i][0]]; r.e1 = p[t[i][1]] - r.a; r.e2 = p[t[i][2]] - r.a; r.g = norm(g[i]); r.m = m;
        for (int c = 0; c < 3; ++c) { V s; for (int j : at[key(t[i][c])]) if (dot(norm(g[j]), r.g) > 0.848f) s = s + g[j]; r.n[c] = norm(s); }
        tris.push_back(r);
    }
}

static void build(int id, int first, int count) {
    V lo{1e30f, 1e30f, 1e30f}, hi{-1e30f, -1e30f, -1e30f}, cl = lo, ch = hi;
    auto grow = [](V& l, V& h, V p) { l = {std::min(l.x, p.x), std::min(l.y, p.y), std::min(l.z, p.z)}; h = {std::max(h.x, p.x), std::max(h.y, p.y), std::max(h.z, p.z)}; };
    auto mid = [](const Tri& t) { return t.a + (t.e1 + t.e2) * (1 / 3.f); };
    for (int i = first; i < first + count; ++i) { const Tri& t = tris[i]; grow(lo, hi, t.a); grow(lo, hi, t.a + t.e1); grow(lo, hi, t.a + t.e2); grow(cl, ch, mid(t)); }
    nodes[id].lo = lo; nodes[id].hi = hi; nodes[id].first = first; nodes[id].count = count;
    if (count <= 4) return;
    V d = ch - cl; int ax = d.x > d.y ? (d.x > d.z ? 0 : 2) : (d.y > d.z ? 1 : 2);
    auto c = [&](const Tri& t) { V q = mid(t); return ax == 0 ? q.x : ax == 1 ? q.y : q.z; };
    float a0 = ax == 0 ? cl.x : ax == 1 ? cl.y : cl.z, w = ax == 0 ? d.x : ax == 1 ? d.y : d.z;
    if (w < 1e-6f) return;
    // surface area heuristic with 16 bins
    constexpr int B = 16; int n[B] = {}; V bl[B], bh[B]; for (int i = 0; i < B; ++i) { bl[i] = {1e30f, 1e30f, 1e30f}; bh[i] = {-1e30f, -1e30f, -1e30f}; }
    auto bin = [&](const Tri& t) { return std::min(B - 1, (int)((c(t) - a0) / w * B)); };
    for (int i = first; i < first + count; ++i) { const Tri& t = tris[i]; int b = bin(t); ++n[b]; grow(bl[b], bh[b], t.a); grow(bl[b], bh[b], t.a + t.e1); grow(bl[b], bh[b], t.a + t.e2); }
    auto area = [](V l, V h) { V e = h - l; return e.x < 0 ? 0.f : e.x * e.y + e.y * e.z + e.z * e.x; };
    float best = 1e30f; int cut = -1;
    for (int s = 1; s < B; ++s) {
        V l1{1e30f, 1e30f, 1e30f}, h1{-1e30f, -1e30f, -1e30f}, l2 = l1, h2 = h1; int n1 = 0, n2 = 0;
        for (int i = 0; i < B; ++i) if (n[i]) { if (i < s) { grow(l1, h1, bl[i]); grow(l1, h1, bh[i]); n1 += n[i]; } else { grow(l2, h2, bl[i]); grow(l2, h2, bh[i]); n2 += n[i]; } }
        if (n1 && n2) { float k = area(l1, h1) * n1 + area(l2, h2) * n2; if (k < best) { best = k; cut = s; } }
    }
    if (cut < 0) return;
    int m = (int)(std::partition(tris.begin() + first, tris.begin() + first + count, [&](const Tri& t) { return bin(t) < cut; }) - tris.begin());
    int l = (int)nodes.size(); nodes.push_back({}); nodes.push_back({}); nodes[id].left = l; nodes[id].count = 0;
    build(l, first, m - first); build(l + 1, m, first + count - m);
}

static Hit trace(V o, V d) {
    Hit h; V inv{1 / d.x, 1 / d.y, 1 / d.z}; int st[64], n = 0; st[n++] = 0;
    auto box = [&](const Node& b) {
        float a = (b.lo.x - o.x) * inv.x, c = (b.hi.x - o.x) * inv.x, t0 = std::min(a, c), t1 = std::max(a, c);
        a = (b.lo.y - o.y) * inv.y; c = (b.hi.y - o.y) * inv.y; t0 = std::max(t0, std::min(a, c)); t1 = std::min(t1, std::max(a, c));
        a = (b.lo.z - o.z) * inv.z; c = (b.hi.z - o.z) * inv.z; t0 = std::max(t0, std::min(a, c)); t1 = std::min(t1, std::max(a, c));
        return t1 >= std::max(t0, 0.f) && t0 < h.t ? t0 : 1e30f;
    };
    if (box(nodes[0]) == 1e30f) return h;
    while (n) {
        const Node& b = nodes[st[--n]];
        if (b.left) { float l = box(nodes[b.left]), r = box(nodes[b.left + 1]); int i = b.left, j = i + 1; if (l > r) { std::swap(l, r); std::swap(i, j); } if (r < 1e30f) st[n++] = j; if (l < 1e30f) st[n++] = i; continue; }
        for (int i = b.first; i < b.first + b.count; ++i) {
            const Tri& t = tris[i]; V p = cross(d, t.e2); float det = dot(t.e1, p); if (std::fabs(det) < 1e-12f) continue;
            float q = 1 / det; V s = o - t.a; float u = dot(s, p) * q; if (u < -1e-5f || u > 1.00001f) continue;
            V r = cross(s, t.e1); float v = dot(d, r) * q; if (v < -1e-5f || u + v > 1.00001f) continue;
            float k = dot(t.e2, r) * q; if (k > 1e-4f && k < h.t) { h.t = k; h.u = u; h.v = v; h.tri = i; }
        }
    }
    return h;
}

// Studio: soft boxes on planes round the scale, soft edges, and a dim room.
static float softbox(V o, V d, V c, V n, V right, float w, float h, float edge) {
    float k = dot(d, n); if (std::fabs(k) < 1e-5f) return 0;
    float t = dot(c - o, n) / k; if (t <= 0) return 0;
    V p = o + d * t - c, up = cross(n, right); float a = std::fabs(dot(p, right)), b = std::fabs(dot(p, up));
    return (1 - smooth(w - edge, w + edge, a)) * (1 - smooth(h - edge, h + edge, b));
}
static V light(V o, V d) {
    float up = 0.5f + 0.5f * d.z;
    V c = V{0.30f, 0.31f, 0.33f} * (0.35f + 0.9f * up);
    c = c + V{1.00f, 0.985f, 0.96f} * (4.6f * softbox(o, d, {-60, 330, 520}, {0, 0, -1}, {1, 0, 0}, 330, 230, 150));                             // above, behind
    c = c + V{1.00f, 0.98f, 0.95f} * (4.2f * softbox(o, d, {-120, -260, 520}, {0, 0, -1}, {1, 0, 0}, 260, 170, 110));                            // above, in front
    c = c + V{1.00f, 0.97f, 0.92f} * (3.2f * softbox(o, d, {-520, -260, 260}, norm({0.9f, 0.45f, -0.35f}), norm({-0.45f, 0.9f, 0}), 190, 170, 90));   // key, front left
    c = c + V{0.90f, 0.95f, 1.00f} * (1.5f * softbox(o, d, {560, -140, 200}, norm({-1, 0.2f, -0.25f}), norm({0.2f, 1, 0}), 120, 200, 80));            // rim, right
    return c * lights;
}

static void frame(V n, V& t, V& b) { V a = std::fabs(n.x) < 0.9f ? V{1, 0, 0} : V{0, 1, 0}; t = norm(a - n * dot(a, n)); b = cross(n, t); }
static float streak(float y, float x) {     // brushing: noise that is long in x and fine in y
    auto h = [](int i, int j) { uint32_t k = (uint32_t)i * 374761393u + (uint32_t)j * 668265263u; k = (k ^ (k >> 13)) * 1274126177u; return (float)((k ^ (k >> 16)) & 0xFFFF) / 32768.f - 1.f; };
    int j = (int)std::floor(y * 9.f); float off = 40.f * h(j, 7), u = (x + off) / 26.f; int i = (int)std::floor(u); float f = u - i; f = f * f * (3 - 2 * f);
    return h(i, j) * (1 - f) + h(i + 1, j) * f;
}

// Radiance along a ray that does not start at the camera sees the lights; rays from the camera that miss are transparent.
struct Guide { V col, n, emit; float grain = 1; };   // what the camera sees first: steers the noise filter
static V radiance(V o, V d, Rng& rnd, Hit first, Guide& guide) {
    bool haveFirst = true;
    V thr{1, 1, 1}, out;
    for (int depth = 0; depth < 9; ++depth) {
        Hit h = haveFirst ? first : trace(o, d); haveFirst = false;
        float tg = hasGround && d.z < 0 ? (groundZ - o.z) / d.z : 1e30f;
        if (h.tri < 0 && tg > 1e29f) return out + thr * light(o, d);
        V p, n, g; Mat m;
        if (tg < h.t) { p = o + d * tg; n = g = {0, 0, 1}; m = {{0.62f, 0.62f, 0.63f}, 0.9f, 0, false}; if (len(p) > 900) return out + thr * V{0.55f, 0.55f, 0.56f} * lights; }
        else {
            const Tri& t = tris[h.tri]; p = o + d * h.t; m = mats[t.m]; g = t.g; p = p - g * dot(p - t.a, g); n = norm(t.n[0] * (1 - h.u - h.v) + t.n[1] * h.u + t.n[2] * h.v);
            if (dot(g, d) > 0) { g = g * -1; n = n * -1; }
            if (dot(n, d) > -0.01f) n = norm(n - d * (dot(n, d) + 0.02f));
            if (p.z > sz - 0.3f && p.z < sz + 0.06f && p.x > sx0 && p.x < sx1 && p.y > sy0 && p.y < sy1 && g.z > 0.9f && !screen.empty()) {
                float u = (p.x - sx0) / (sx1 - sx0) * screen[0].size(), v = (sy1 - p.y) / (sy1 - sy0) * screen.size();
                float fu = u - std::floor(u), fv = v - std::floor(v);
                if (screen[(size_t)v][(size_t)u] == '1' && fu > 0.07f && fu < 0.93f && fv > 0.07f && fv < 0.93f) { if (depth) out = out + thr * sCol * sGain; else guide.emit = sCol * sGain; }
            }
        }
        V T, B; frame(n, T, B);
        float a = std::max(0.02f, m.rough * m.rough), ax = a, ay = a;
        if (m.brushed && g.z > 0.9f) {
            n = norm(n + V{0, 0.06f * streak(p.y, p.x), 0}); T = norm(V{1, 0, 0} - n * n.x); B = cross(n, T);
            ax = a * 0.42f; ay = a * 1.6f; if (!depth) guide.grain = 1 + 0.045f * streak(p.y, p.x);
        }
        if (!depth) { guide.col = m.col; guide.n = n; }
        V f0 = V{0.022f, 0.022f, 0.022f} * (1 - m.metal) + m.col * m.metal; V w{-dot(d, T), -dot(d, B), -dot(d, n)}; w.z = std::max(w.z, 1e-3f);
        float fr = std::pow(1 - std::min(1.f, w.z), 5.f), F = lum(f0) + (1 - lum(f0)) * fr * (1 - m.rough * 0.7f);
        float ps = m.metal > 0.5f ? 1.f : std::clamp(F * 1.5f + 0.1f, 0.1f, 0.9f);
        V nd; float r1 = rnd(), r2 = rnd();
        if (rnd() < ps) {   // GGX, sampled by the visible normals
            V vh = norm({ax * w.x, ay * w.y, w.z}); float l2 = vh.x * vh.x + vh.y * vh.y; V t1 = l2 > 0 ? V{-vh.y, vh.x, 0} * (1 / std::sqrt(l2)) : V{1, 0, 0}, t2 = cross(vh, t1);
            float r = std::sqrt(r1), ph = 6.2831853f * r2, p1 = r * std::cos(ph), p2 = r * std::sin(ph), s = 0.5f * (1 + vh.z); p2 = (1 - s) * std::sqrt(std::max(0.f, 1 - p1 * p1)) + s * p2;
            V nh = t1 * p1 + t2 * p2 + vh * std::sqrt(std::max(0.f, 1 - p1 * p1 - p2 * p2)), hh = norm({ax * nh.x, ay * nh.y, std::max(1e-6f, nh.z)});
            float wh = std::max(0.f, dot(w, hh)); V l = hh * (2 * wh) - w; if (l.z <= 0) return out;
            float c5 = std::pow(1 - wh, 5.f) * (1 - m.rough * 0.7f); V fv = f0 + (V{1, 1, 1} - f0) * c5;
            float lam = 0.5f * (std::sqrt(1 + (ax * ax * l.x * l.x + ay * ay * l.y * l.y) / (l.z * l.z)) - 1), lav = 0.5f * (std::sqrt(1 + (ax * ax * w.x * w.x + ay * ay * w.y * w.y) / (w.z * w.z)) - 1);
            thr = thr * fv * ((1 + lav) / (1 + lav + lam) / ps); nd = T * l.x + B * l.y + n * l.z;
        } else {
            float r = std::sqrt(r1), ph = 6.2831853f * r2; nd = T * (r * std::cos(ph)) + B * (r * std::sin(ph)) + n * std::sqrt(1 - r1);
            thr = thr * m.col * ((1 - m.metal) * (1 - F) / (1 - ps));
        }
        if (dot(nd, g) <= 0) return out;
        o = p + g * 2e-3f; d = norm(nd);
        { float q = std::min(depth > 3 ? 0.95f : 1.f, (depth > 3 ? 1.f : 6.f) * std::max({thr.x, thr.y, thr.z})); if (rnd() > q) return out; thr = thr * (1 / q); }   // dark paths end early
    }
    return out;
}

template <class F> static void rows(int H, F f) {
    std::atomic<int> row{0}; std::vector<std::thread> th;
    for (unsigned i = 0; i < std::max(1u, std::thread::hardware_concurrency()); ++i) th.emplace_back([&] { for (int y; (y = row++) < H;) f(y); });
    for (auto& t : th) t.join();
}

struct Pixel { V c, e, col, n; float z = 0, var = 0, a = 0, g = 1, gvar = 0, grain = 1; };   // light, own light, colour, normal, distance, variance; brushing; share of the object; ground: light left
// One pass of an a-trous filter: averages neighbours of the same colour, direction and distance whose light differs by no more than the noise.
static void smoothen(std::vector<Pixel>& px, int W, int H, int step) {
    static const float K[3] = {0.375f, 0.25f, 0.0625f}; std::vector<Pixel> in = px;
    rows(H, [&](int y) {
        for (int x = 0; x < W; ++x) {
            const Pixel& p = in[(size_t)y * W + x]; Pixel& o = px[(size_t)y * W + x]; V c; float sw = 0, sv = 0, g = 0, gw = 0, gv = 0, lp = lum(p.c), nv = 0, nw = 0;
            for (int j = -1; j <= 1; ++j) for (int i = -1; i <= 1; ++i) {   // the noise itself, from the neighbours: a pixel that is dark by chance does not know it is noisy
                int u = x + i, v = y + j; if (u < 0 || v < 0 || u >= W || v >= H) continue; const Pixel& q = in[(size_t)v * W + u]; V dc = p.col - q.col;
                if (q.a > 0 && dot(dc, dc) < 0.01f) { nv += q.var; ++nw; }
            }
            const float sl = 1 / (3.f * std::sqrt(nw > 0 ? nv / nw : 0) + 2e-3f), sg = 1 / (3.f * std::sqrt(p.gvar) + 1e-3f);
            for (int j = -2; j <= 2; ++j) for (int i = -2; i <= 2; ++i) {
                int u = x + i * step, v = y + j * step; if (u < 0 || v < 0 || u >= W || v >= H) continue;
                const Pixel& q = in[(size_t)v * W + u]; float k = K[std::abs(i)] * K[std::abs(j)];
                if (p.a > 0 && q.a > 0) {
                    V dc = p.col - q.col, dn = p.n - q.n;
                    float w = k * q.a * std::exp(-dot(dc, dc) * 400 - dot(dn, dn) * 60 - std::fabs(p.z - q.z) / (1.2f * step) - std::fabs(lp - lum(q.c)) * sl); c = c + q.c * w; sw += w; sv += w * w * q.var;
                }
                if (p.a < 1 && q.a < 1) { float w = k * (1 - q.a) * std::exp(-std::fabs(p.g - q.g) * sg); g += q.g * w; gw += w; gv += w * w * q.gvar; }
            }
            if (sw > 0) { o.c = c * (1 / sw); o.var = sv / (sw * sw); }
            if (gw > 0) { o.g = g / gw; o.gvar = gv / (gw * gw); }
        }
    });
}

int main(int argc, char** argv) {
    if (argc != 3) { std::cerr << "usage: render scene.txt out.rgba\n"; return 1; }
    int W = 800, H = 600, N = 64; V c{0, 0, 0}; float tilt = 50, turn = -30, dist = 500, fov = 22, expo = 1; int denoise = 0;
    std::ifstream f(argv[1]); std::string line;
    while (std::getline(f, line)) {
        std::istringstream l(line); std::string k, file, col; l >> k;
        if (k == "size") l >> W >> H >> N;
        else if (k == "camera") l >> c.x >> c.y >> c.z >> tilt >> turn >> dist >> fov;
        else if (k == "ground") { l >> file; hasGround = file != "none"; if (hasGround) groundZ = std::stof(file); }
        else if (k == "denoise") l >> denoise;
        else if (k == "lights") l >> lights;
        else if (k == "exposure") l >> expo;
        else if (k == "mesh") { Mat m; int b = 0; l >> file >> col >> m.rough >> m.metal >> b; if (l.fail()) { std::cerr << "bad line: " << line << "\n"; return 1; }
            V mv, tn; l >> mv.x >> mv.y >> mv.z >> tn.x >> tn.y >> tn.z; l.clear(); m.col = hex(col); m.brushed = b; mats.push_back(m); load(file, (int)mats.size() - 1, mv, tn); }
        else if (k == "screen") { l >> file >> sx0 >> sy0 >> sx1 >> sy1 >> sz >> col >> sGain; sCol = hex(col); std::ifstream s(file); std::string r; while (s >> r) screen.push_back(r); }
        if (l.fail()) { std::cerr << "bad line: " << line << "\n"; return 1; }
    }
    nodes.reserve(tris.size() * 2 + 2); nodes.push_back({}); build(0, 0, (int)tris.size());
    const float D = 3.14159265f / 180; tilt *= D; turn *= D;
    V back{std::sin(tilt) * std::sin(turn), -std::sin(tilt) * std::cos(turn), std::cos(tilt)}, right{std::cos(turn), std::sin(turn), 0}, up = cross(back, right), eye0 = c + back * dist; const bool ortho = fov < 0;
    std::vector<uint8_t> img((size_t)W * H * 4); std::vector<Pixel> px((size_t)W * H); float s = ortho ? -fov / H : std::tan(fov * D / 2) / (H / 2.f);
    auto tone = [&](float v) { v *= expo; v = v < 0.7f ? v : 0.7f + 0.3f * (1 - std::exp(-(v - 0.7f) / 0.3f)); return v <= 0.0031308f ? 12.92f * v : 1.055f * std::pow(v, 1 / 2.4f) - 0.055f; };
    rows(H, [&](int y) {
        for (int x = 0; x < W; ++x) {
            Rng rnd{(uint64_t)(y * 73856093ull ^ (x + 1) * 19349663ull) * 0x9E3779B97F4A7C15ull | 1}; for (int i = 0; i < 4; ++i) rnd();
            Pixel& o = px[(size_t)y * W + x]; float cov = 0, lit = 0, all = 0, sq = 0; int q = std::max(1, (int)std::sqrt((float)N)), n = q * q;
            for (int i = 0; i < n; ++i) {
                float dx = x + (i % q + rnd()) / q - W / 2.f, dy = H / 2.f - y - (i / q + rnd()) / q; V sh2 = right * (dx * s) + up * (dy * s), d = ortho ? back * -1 : norm(sh2 - back), eye = ortho ? eye0 + sh2 : eye0;
                Hit h = trace(eye, d); float tg = hasGround && d.z < 0 ? (groundZ - eye.z) / d.z : 1e30f;
                if (h.tri >= 0 && h.t < tg) {
                    Guide g; V r = radiance(eye, d, rnd, h, g); float m = std::max({r.x, r.y, r.z}), l; if (m > 12) r = r * (12 / m);
                    l = lum(r); o.c = o.c + r; o.e = o.e + g.emit; o.col = o.col + g.col; o.n = o.n + g.n; o.z += h.t; o.grain += g.grain; sq += l * l; ++cov;
                }
                else if (tg < 1e29f) {   // ground: only remember how much light the scale takes away
                    V p = eye + d * tg; p.z += 2e-3f; float r1 = rnd(), r = std::sqrt(r1), ph = 6.2831853f * rnd(); V w{r * std::cos(ph), r * std::sin(ph), std::sqrt(1 - r1)}; float e = lum(light(p, w));
                    all += e; if (trace(p, w).tri < 0) lit += e;
                }
            }
            if (cov) { float k = 1 / cov; o.c = o.c * k; o.e = o.e * k; o.col = o.col * k; o.n = o.n * k; o.z *= k; o.grain = (o.grain - 1) * k; float l = lum(o.c); o.var = std::max(0.f, sq * k - l * l) * k; }
            o.a = cov / n; o.g = all > 0 ? lit / all : 1; o.gvar = std::max(0.002f, o.g * (1 - o.g)) / std::max(1.f, n - cov);
        }
    });
    if (denoise) for (int step = 1; step <= 16; step *= 2) smoothen(px, W, H, step);
    for (size_t i = 0; i < px.size(); ++i) {
        const Pixel& p = px[i]; float a = p.a, sh = 1 - std::pow(std::max(0.f, p.g), 1 / 2.2f), A = a + (1 - a) * sh; uint8_t* o = &img[i * 4];
        if (A > 0) { V m = p.c * (denoise ? p.grain : 1.f) + p.e; float k = a / A; o[0] = (uint8_t)std::lround(255 * k * tone(m.x)); o[1] = (uint8_t)std::lround(255 * k * tone(m.y)); o[2] = (uint8_t)std::lround(255 * k * tone(m.z)); }
        o[3] = (uint8_t)std::lround(255 * std::min(1.f, A));
    }
    std::ofstream(argv[2], std::ios::binary).write((const char*)img.data(), (std::streamsize)img.size());
    std::cerr << tris.size() << " triangles, " << W << "x" << H << ", " << N << " samples\n";
}
