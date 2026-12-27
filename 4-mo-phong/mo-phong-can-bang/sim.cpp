// Bản C++ của run.js (cùng bộ sinh số ngẫu nhiên, cùng thuật toán) để chạy được nhiều lần hơn.
// g++ -O3 -march=native -fopenmp-simd -ffp-contract=off sim.cpp -o sim
// ./sim <null|test|alt> <số ca nền/ngày> <nhiễu> <tốc độ tăng> <từ> <đến> <tệp ra> [all|extra|base|mech|fix] [số ngày]
// extra: chỉ chạy hai biến thể tách tác dụng (dscan = quét đầy đủ, ca giảm trọng số nửa đời 4 ngày; pxw = quét tại tâm vi cụm, cửa sổ 7 ngày)
// mech: dscan, pxw và hai biến thể tìm nguyên nhân, cùng tâm và cùng nửa đời với px:
//   pxd = số quan sát đếm từng ca gốc (có giảm trọng số), kỳ vọng đếm từng ca nền; pxe = cả hai đều gộp vào vi cụm cùng một kiểu (ca nền cách mọi tâm quá eps thì lập vi cụm mới)
// fix: chỉ pxd và pxe
// base: chỉ chạy hai mốc so sánh (kmn3 = k-means++ với k = số ca trong cửa sổ / 3; cnt = số ca nhiều nhất trong bán kính 0,04 quanh một ca, cửa sổ 7 ngày, không trừ mức nền)
#include <bits/stdc++.h>
using namespace std;
int DAYS = 60;
const int BASE = 40, WIN = 7, G = 24, NM = 14;
const double R2[4] = {.0004, .0016, .0064, .0225}, PI = 3.141592653589793;
const char* NAME[NM] = {"mc", "px", "km8", "km20", "kmr20", "km50", "kmr50", "scan", "dscan", "pxw", "kmn3", "cnt", "pxd", "pxe"};
struct Rng {
  uint32_t a;
  double u() { a += 0x6D2B79F5u; uint32_t t = (a ^ a >> 15) * (1 | a); t = (t + (t ^ t >> 7) * (61 | t)) ^ t; return (t ^ t >> 14) / 4294967296.0; }
  double n() { double p = u(), q = u(); return sqrt(-2 * log(1 - p)) * cos(2 * PI * q); }
  int pois(double m) {
    if (m > 60) return max(0.0, floor(m + sqrt(m) * n() + .5));
    double L = exp(-m), p = 1; int k = 0; do { k++; p *= u(); } while (p > L); return k - 1;
  }
};
struct Pts { vector<double> x, y; size_t n() const { return x.size(); } void add(double a, double b) { x.push_back(a); y.push_back(b); } void app(const Pts& o) { x.insert(x.end(), o.x.begin(), o.x.end()); y.insert(y.end(), o.y.begin(), o.y.end()); } };
struct World {
  Rng r; double tx[8], ty[8], w[8], sd[8], rate, noise, growth; Pts hist; vector<Pts> recent;
  World(uint32_t seed, double rt, double nz, double g) : r{seed}, rate(rt), noise(nz), growth(g) {
    double tot = 0;
    for (int i = 0; i < 8; i++) { tx[i] = r.u() * .8 + .1; ty[i] = r.u() * .8 + .1; double p = 1 - r.u(), q = 1 - r.u(); w[i] = -log(p * q); sd[i] = .02 + r.u() * .04; }
    for (double v : w) tot += v; for (double& v : w) v /= tot;
    for (int d = 0; d < BASE; d++) hist.app(background());
    for (int d = 0; d < WIN - 1; d++) recent.push_back(background());
  }
  Pts background() {
    Pts o;
    for (int i = r.pois(rate); i > 0; i--) {
      if (r.u() < noise) { double a = r.u(), b = r.u(); o.add(a, b); continue; }
      double v = r.u(); int t = 7; for (int q = 0; q < 8; q++) if ((v -= w[q]) < 0) { t = q; break; }
      double a = tx[t] + r.n() * sd[t], b = ty[t] + r.n() * sd[t]; o.add(a, b);
    }
    return o;
  }
  Pts day(int d, bool ob, double ox, double oy) {
    Pts o = background();
    if (ob && d >= 20) for (int i = r.pois(min(2 * pow(1 + growth, d - 20), 25.0)); i > 0; i--) { double a = ox + r.n() * .015, b = oy + r.n() * .015; o.add(a, b); }
    return o;
  }
};
int cell(double v) { return max(0, min(G - 1, (int)floor(v * 20) + 2)); }
struct Grid {  // lưới ô 0,05; w rỗng nghĩa là mỗi điểm nặng 1
  vector<int> st; vector<double> x, y, w;
  Grid(const Pts& P, const vector<double>* W = 0) : st(G * G + 1), x(P.n()), y(P.n()), w(P.n(), 1) {
    vector<int> c(P.n()); for (size_t i = 0; i < P.n(); i++) st[(c[i] = cell(P.y[i]) * G + cell(P.x[i])) + 1]++;
    partial_sum(st.begin(), st.end(), st.begin()); auto p = st;
    for (size_t i = 0; i < P.n(); i++) { int j = p[c[i]]++; x[j] = P.x[i]; y[j] = P.y[i]; if (W) w[j] = (*W)[i]; }
  }
  array<double, 4> count(double cx, double cy) const {
    double a = 0, b = 0, c = 0, e = 0; int x0 = cell(cx - .15), x1 = cell(cx + .15), y1 = cell(cy + .15); const double *X = x.data(), *Y = y.data(), *W = w.data();
    for (int r = cell(cy - .15); r <= y1; r++) { int hi = st[r * G + x1 + 1];
      #pragma omp simd reduction(+ : a, b, c, e)
      for (int i = st[r * G + x0]; i < hi; i++) { double u = X[i] - cx, v = Y[i] - cy, q = u * u + v * v; a += q <= R2[0] ? W[i] : 0; b += q <= R2[1] ? W[i] : 0; c += q <= R2[2] ? W[i] : 0; e += q <= R2[3] ? W[i] : 0; }
    }
    array<double, 4> n{a, b, c, e};
    return n;
  }
};
double llr(double c, double e, double N) { e = min(e, N - 1e-9); if (c <= e) return 0; c = min(c, N - 1e-9); return c * log(c / e) + (N - c) * log((N - c) / (N - e)); }
struct Best { double s = -1, x = 0, y = 0, ms = 0; void take(double v, double a, double b) { if (v > s) s = v, x = a, y = b; } };
int nearest(double px, double py, const double* x, const double* y, int n, double& q) {
  static thread_local vector<double> D; if ((int)D.size() < n) D.resize(n * 2 + 16);
  double* d = D.data(); for (int i = 0; i < n; i++) { double u = px - x[i], v = py - y[i]; d[i] = u * u + v * v; }
  double m = 1e9;
  #pragma omp simd reduction(min : m)
  for (int i = 0; i < n; i++) m = d[i] < m ? d[i] : m;
  q = m; for (int i = 0; i < n; i++) if (d[i] == m) return i; return -1;
}
struct MC { Pts c; vector<double> w; double eps;
  void absorb(const Pts& P) {
    size_t j = 0; for (size_t i = 0; i < w.size(); i++) { double v = w[i] * pow(2, -.25); if (v > .1) { w[j] = v; c.x[j] = c.x[i]; c.y[j++] = c.y[i]; } }
    w.resize(j); c.x.resize(j); c.y.resize(j);
    for (size_t p = 0; p < P.n(); p++) { double q; int i = nearest(P.x[p], P.y[p], c.x.data(), c.y.data(), w.size(), q);
      if (i >= 0 && q <= eps * eps) { w[i]++; c.x[i] += (P.x[p] - c.x[i]) / w[i]; c.y[i] += (P.y[p] - c.y[i]) / w[i]; } else { c.add(P.x[p], P.y[p]); w.push_back(1); } }
  }
};
Pts kmeans(const Pts& P, int k, Rng& r) {
  Pts best; double bc = -1; int n = P.n(); vector<double> D(n);
  for (int s = 0; s < 3; s++) {
    Pts C; int f = floor(r.u() * n); C.add(P.x[f], P.y[f]);
    for (int j = 0; j < n; j++) { double u = P.x[j] - C.x[0], v = P.y[j] - C.y[0]; D[j] = u * u + v * v; }
    while ((int)C.n() < k) {
      double t = 0; for (double q : D) t += q; double v = r.u() * t; int i = 0; while (i < n - 1 && (v -= D[i]) > 0) i++;
      double a = P.x[i], b = P.y[i]; C.add(a, b); for (int j = 0; j < n; j++) { double u = P.x[j] - a, w = P.y[j] - b, q = u * u + w * w; D[j] = q < D[j] ? q : D[j]; }
    }
    double cost = 0;
    for (int it = 0; it < 30; it++) {
      vector<double> X(k), Y(k), W(k); cost = 0;
      for (int i = 0; i < n; i++) { double q; int j = nearest(P.x[i], P.y[i], C.x.data(), C.y.data(), k, q); X[j] += P.x[i]; Y[j] += P.y[i]; W[j]++; cost += q; }
      double mv = 0; for (int j = 0; j < k; j++) if (W[j]) { double a = X[j] / W[j], b = Y[j] / W[j]; mv += (C.x[j] - a) * (C.x[j] - a) + (C.y[j] - b) * (C.y[j] - b); C.x[j] = a; C.y[j] = b; }
      if (mv < 1e-9) break;
    }
    if (bc < 0 || cost < bc) bc = cost, best = C;
  }
  return best;
}
double now() { return chrono::duration<double, milli>(chrono::steady_clock::now().time_since_epoch()).count(); }
int main(int c, char** v) {
  string kind = v[1]; double rate = atof(v[2]), noise = atof(v[3]), growth = atof(v[4]); int A = atoi(v[5]), B = atoi(v[6]);
  uint32_t off = kind == "null" ? 1e7 : kind == "test" ? 2e7 : 3e7; bool alt = kind == "alt"; string tmp = string(v[7]) + ".tmp"; bool ex = c > 8 && string(v[8]) == "extra"; bool ba = c > 8 && string(v[8]) == "base", al = !ex && !ba; bool me = c > 8 && string(v[8]) == "mech"; bool fx = c > 8 && string(v[8]) == "fix"; if (fx) me = true; if (me) ex = true, al = false; int M0 = fx ? 12 : ex ? 8 : ba ? 10 : 0, M1 = me ? 14 : ex ? 10 : 12; Rng rn{0}; if (c > 9) DAYS = atoi(v[9]); FILE* f = fopen(tmp.c_str(), "w"); fprintf(f, "[");
  for (int run = A; run < B; run++) {
    uint32_t seed = off + run; World w(seed, rate, noise, growth); Grid H(w.hist); double nb = w.hist.n();
    MC mc{{}, {}, .04}, px{{}, {}, .015}; for (auto& d : w.recent) mc.absorb(d), px.absorb(d); deque<Pts> win(w.recent.begin(), w.recent.end()), lng = win;
    Rng kr[3]; int KS[3] = {8, 20, 50}; for (int i = 0; i < 3; i++) kr[i].a = seed ^ (uint32_t)(KS[i] * 0x9e3779b1u);
    rn.a = seed ^ 0x51ed270bu; double ox = 0, oy = 0; if (alt) ox = w.r.u() * .8 + .1, oy = w.r.u() * .8 + .1;
    vector<array<Best, NM>> L;
    for (int d = 0; d < DAYS; d++) {
      Pts cs = w.day(d, alt, ox, oy); win.push_back(cs); if ((int)win.size() > WIN) win.pop_front(); lng.push_back(cs); if ((int)lng.size() > 14) lng.pop_front(); array<Best, NM> o;
      double t = now(), W = 0; if (al) mc.absorb(cs); for (double q : mc.w) W += q;
      for (size_t i = 0; al && i < mc.w.size(); i++) { auto h = H.count(mc.c.x[i], mc.c.y[i]); o[0].take(llr(mc.w[i], (h[1] + .5) / (nb + 1) * W, W), mc.c.x[i], mc.c.y[i]); }
      o[0].ms = now() - t;
      auto multi = [&](const Pts& C, const Grid& g, double N, Best& b) { for (size_t i = 0; i < C.n(); i++) { auto a = g.count(C.x[i], C.y[i]), h = H.count(C.x[i], C.y[i]); for (int j = 0; j < 4; j++) b.take(llr(a[j], (h[j] + .5) / (nb + 1) * N, N), C.x[i], C.y[i]); } };
      t = now(); if (!ba) px.absorb(cs); double ta = now() - t; W = 0; for (double q : px.w) W += q; if (al) multi(px.c, Grid(px.c, &px.w), W, o[1]); o[1].ms = now() - t;
      Pts P; for (auto& q : win) P.app(q); double N = P.n();
      for (int z = 0; al && z < 3; z++) {
        int k = KS[z], id = z == 0 ? 2 : z == 1 ? 3 : 5; t = now(); Pts C = kmeans(P, k, kr[z]); double tk = now() - t; t = now();
        vector<double> a(k), h(k); double q; for (size_t i = 0; i < P.n(); i++) a[nearest(P.x[i], P.y[i], C.x.data(), C.y.data(), k, q)]++;
        for (size_t i = 0; i < w.hist.n(); i++) h[nearest(w.hist.x[i], w.hist.y[i], C.x.data(), C.y.data(), k, q)]++;
        for (int j = 0; j < k; j++) o[id].take(llr(a[j], (h[j] + .5) / (nb + .5 * k) * N, N), C.x[j], C.y[j]);
        o[id].ms = tk + now() - t; if (z) { t = now(); multi(C, Grid(P), N, o[id + 1]); o[id + 1].ms = tk + now() - t; }
      }
      t = now(); if (al) multi(P, Grid(P), N, o[7]); o[7].ms = now() - t;
      if (!ba) { t = now(); Pts Q; vector<double> qw; double QW = 0; for (size_t a = 0; a < lng.size(); a++) { double e = pow(2, -.25 * (lng.size() - 1 - a)); Q.app(lng[a]); for (size_t i = 0; i < lng[a].n(); i++) qw.push_back(e), QW += e; }
      if (!fx) multi(Q, Grid(Q, &qw), QW, o[8]); o[8].ms = now() - t; t = now(); if (!fx) multi(px.c, Grid(P), N, o[9]); o[9].ms = ta + now() - t;
        if (me) {
          double eps = px.eps; t = now(); multi(px.c, Grid(Q, &qw), QW, o[12]); o[12].ms = ta + now() - t; t = now();
          Pts C = px.c; int m0 = C.n(); vector<double> hw(m0);
          for (size_t i = 0; i < w.hist.n(); i++) { double q; int j = nearest(w.hist.x[i], w.hist.y[i], C.x.data(), C.y.data(), C.n(), q); if (q <= eps * eps) hw[j]++; else { C.add(w.hist.x[i], w.hist.y[i]); hw.push_back(1); } }
          Grid go(px.c, &px.w), ge(C, &hw);
          for (int i = 0; i < m0; i++) { auto a = go.count(C.x[i], C.y[i]), h = ge.count(C.x[i], C.y[i]); for (int j = 0; j < 4; j++) o[13].take(llr(a[j], (h[j] + .5) / (nb + 1) * W, W), C.x[i], C.y[i]); }
          o[13].ms = ta + now() - t;
        } }
      if (!ex) {
        int k = max(1, (int)round(N / 3)); t = now(); Pts C = kmeans(P, k, rn); vector<double> a(k), h(k); double q;
        for (size_t i = 0; i < P.n(); i++) a[nearest(P.x[i], P.y[i], C.x.data(), C.y.data(), k, q)]++;
        for (size_t i = 0; i < w.hist.n(); i++) h[nearest(w.hist.x[i], w.hist.y[i], C.x.data(), C.y.data(), k, q)]++;
        for (int j = 0; j < k; j++) o[10].take(llr(a[j], (h[j] + .5) / (nb + .5 * k) * N, N), C.x[j], C.y[j]);
        o[10].ms = now() - t; t = now(); Grid g(P); for (size_t i = 0; i < P.n(); i++) o[11].take(g.count(P.x[i], P.y[i])[1], P.x[i], P.y[i]); o[11].ms = now() - t;
      }
      L.push_back(o);
    }
    fprintf(f, "%s{\"ms\":{", run > A ? "," : "");
    for (int m = M0; m < M1; m++) if (!me || m < 10 || m > 11) { double s = 0; for (auto& o : L) s += o[m].ms; fprintf(f, "%s\"%s\":%.4f", m > M0 ? "," : "", NAME[m], s / DAYS); }
    fprintf(f, alt ? "},\"log\":{" : "},\"max\":{");
    for (int m = M0; m < M1; m++) if (!me || m < 10 || m > 11) { fprintf(f, "%s\"%s\":", m > M0 ? "," : "", NAME[m]);
      if (alt) { for (int d = 0; d < DAYS; d++) fprintf(f, "%s[%.3f,%.3f]", d ? "," : "[", L[d][m].s, hypot(L[d][m].x - ox, L[d][m].y - oy)); fprintf(f, "]"); }
      else { double s = 0; for (auto& o : L) s = max(s, o[m].s); fprintf(f, "%.4f", s); } }
    fprintf(f, "}}");
  }
  fprintf(f, "]"); fclose(f); rename(tmp.c_str(), v[7]);
}
