// Phần thuật toán: chạy được cả trong trang web lẫn trong Node.
const BASE = 40, DAYS = 60, WIN = 7, RADII = [.02, .04, .08, .15];
const METHODS = ['km', 'mc', 'px', 'scan', 'cnt'];

function rng(seed) {
  let a = seed >>> 0;
  const u = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const n = () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u());
  const pois = m => { if (m > 60) return Math.max(0, Math.round(m + Math.sqrt(m) * n())); const L = Math.exp(-m); let k = 0, p = 1; do { k++; p *= u(); } while (p > L); return k - 1; };
  return { u, n, pois };
}

// Tạo 8 khu dân cư và BASE ngày số ca nền.
function makeWorld(seed, cfg) {
  const r = rng(seed), towns = [];
  for (let i = 0; i < 8; i++) towns.push({ x: r.u() * .8 + .1, y: r.u() * .8 + .1, w: -Math.log((1 - r.u()) * (1 - r.u())), sd: .02 + r.u() * .04 });
  const tot = towns.reduce((s, t) => s + t.w, 0);
  towns.forEach(t => t.w /= tot);
  const w = { r, towns, cfg, hist: [] };
  for (let d = 0; d < BASE; d++) w.hist.push(...background(w).map(p => ({ x: p.x, y: p.y })));
  // 7 ngày cuối của giai đoạn nền dùng làm cửa sổ đầu tiên
  w.recent = [];
  for (let d = 0; d < WIN - 1; d++) w.recent.push(background(w));
  return w;
}
function background(w) {
  const { r, towns, cfg } = w, out = [];
  for (let i = r.pois(cfg.rate); i > 0; i--) {
    if (r.u() < cfg.noise) { out.push({ x: r.u(), y: r.u() }); continue; }
    let v = r.u(), t = towns[7];
    for (const q of towns) { if ((v -= q.w) < 0) { t = q; break; } }
    out.push({ x: t.x + r.n() * t.sd, y: t.y + r.n() * t.sd });
  }
  return out;
}
// Ca bệnh của một ngày: ca nền cộng ca từ các ổ dịch đang hoạt động.
function dayCases(w, day, outbreaks) {
  const out = background(w);
  for (const o of outbreaks) if (day >= o.day)
    for (let i = w.r.pois(Math.min(2 * Math.pow(1 + w.cfg.growth, day - o.day), 25)); i > 0; i--)
      out.push({ x: o.x + w.r.n() * .015, y: o.y + w.r.n() * .015, ob: true });
  return out;
}

const d2 = (a, b) => { const u = a.x - b.x, v = a.y - b.y; return u * u + v * v; };
// Tỷ số hợp lý Poisson của Kulldorff: c ca quan sát, e ca kỳ vọng, tổng N.
function llr(c, e, N) {
  e = Math.min(e, N - 1e-9); if (c <= e) return 0;
  c = Math.min(c, N - 1e-9);
  return c * Math.log(c / e) + (N - c) * Math.log((N - c) / (N - e));
}
function ringCounts(c, pts, weight) {
  const n = [0, 0, 0, 0];
  for (const p of pts) { const u = p.x - c.x, v = p.y - c.y, q = u * u + v * v; if (q > .0225) continue; const w = weight ? p.w : 1; n[3] += w; if (q <= .0064) { n[2] += w; if (q <= .0016) { n[1] += w; if (q <= .0004) n[0] += w; } } }
  return n;
}

// Lưới ô 0,05 để đếm ca nền quanh một điểm mà không phải duyệt toàn bộ lịch sử.
const G = 24, cell = v => Math.max(0, Math.min(G - 1, Math.floor(v * 20) + 2));
function makeGrid(H) {
  const g = Array.from({ length: G * G }, () => []);
  for (const p of H) g[cell(p.y) * G + cell(p.x)].push(p.x, p.y);
  return g.map(a => Float64Array.from(a));
}
function gridCounts(c, g) {
  let a = 0, b = 0, d = 0, e = 0;
  const x0 = cell(c.x - .15), x1 = cell(c.x + .15), y1 = cell(c.y + .15);
  for (let y = cell(c.y - .15); y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const A = g[y * G + x];
    for (let i = 0; i < A.length; i += 2) {
      const u = A[i] - c.x, v = A[i + 1] - c.y, q = u * u + v * v;
      if (q <= .0225) { e++; if (q <= .0064) { d++; if (q <= .0016) { b++; if (q <= .0004) a++; } } }
    }
  }
  return [a, b, d, e];
}

function kmeans(P, k, r) {
  let best = null;
  for (let s = 0; s < 3; s++) {
    let C = [P[Math.floor(r.u() * P.length)]];
    const D = P.map(p => d2(p, C[0]));
    while (C.length < k) {                         // khởi tạo k-means++
      let v = r.u() * D.reduce((a, b) => a + b, 0), i = 0;
      while (i < P.length - 1 && (v -= D[i]) > 0) i++;
      C.push(P[i]); P.forEach((p, j) => { D[j] = Math.min(D[j], d2(p, P[i])); });
    }
    C = C.map(c => ({ x: c.x, y: c.y }));
    let cost;
    for (let it = 0; it < 30; it++) {              // các vòng lặp Lloyd
      const S = C.map(() => [0, 0, 0]); cost = 0;
      for (const p of P) { const [j, q] = nearest(p, C); S[j][0] += p.x; S[j][1] += p.y; S[j][2]++; cost += q; }
      let mv = 0;
      C = C.map((c, j) => { if (!S[j][2]) return c; const m = { x: S[j][0] / S[j][2], y: S[j][1] / S[j][2] }; mv += d2(c, m); return m; });
      if (mv < 1e-9) break;
    }
    if (!best || cost < best.cost) best = { cost, C };
  }
  return best.C;
}
function nearest(p, C) { let b = -1, q = 1e9; for (let i = 0; i < C.length; i++) { const u = p.x - C[i].x, v = p.y - C[i].y, t = u * u + v * v; if (t < q) { q = t; b = i; } } return [b, q]; }

function newDetector(w, seed) {
  const s = { w, r: rng(seed ^ 0x5bd1e995), win: w.recent.slice(), mc: [], px: [], nb: w.hist.length, g: makeGrid(w.hist) };
  for (const day of w.recent) { absorb(s.mc, day, .04); absorb(s.px, day, .015); }
  return s;
}
// Vi cụm có quên: giảm trọng số cũ (nửa đời 4 ngày) rồi cộng từng ca mới.
function absorb(M, pts, eps) {
  for (const m of M) m.w *= 2 ** -.25;
  for (let i = M.length - 1; i >= 0; i--) if (M[i].w <= .1) M.splice(i, 1);
  for (const p of pts) {
    const [i, q] = nearest(p, M);
    if (i >= 0 && q <= eps * eps) { const m = M[i]; m.w++; m.x += (p.x - m.x) / m.w; m.y += (p.y - m.y) / m.w; }
    else M.push({ x: p.x, y: p.y, w: 1 });
  }
}
const now = () => performance.now();
// Xử lý một ngày; trả về điểm số cao nhất, vị trí, bán kính và thời gian tính của từng cách.
function step(s, cases, which = METHODS) {
  s.win.push(cases); if (s.win.length > WIN) s.win.shift();
  const P = s.win.flat(), N = P.length, H = s.w.hist, nb = s.nb, out = {};
  const best = () => ({ s: -1 }), take = (b, v, c, rad) => { if (v > b.s) { b.s = v; b.x = c.x; b.y = c.y; b.rad = rad; } };
  if (which.includes('km')) {
    const t = now(), k = s.w.cfg.k === 'n3' ? Math.max(1, Math.round(N / 3)) : s.w.cfg.k, C = kmeans(P, k, s.r), c = Array(k).fill(0), h = Array(k).fill(0), b = best();
    for (const p of P) c[nearest(p, C)[0]]++;
    for (const p of H) h[nearest(p, C)[0]]++;       // đếm lại ca nền theo cụm mới
    C.forEach((q, j) => { const v = llr(c[j], (h[j] + .5) / (nb + .5 * k) * N, N); if (v > b.s) b.j = j; take(b, v, q); });
    s.C = C; b.ms = now() - t; out.km = b;
  }
  for (const [m, eps] of [['mc', .04], ['px', .015]]) if (which.includes(m)) {
    const t = now(), M = s[m], b = best(); absorb(M, cases, eps);
    const W = M.reduce((a, q) => a + q.w, 0);
    for (const q of M) {
      const h = gridCounts(q, s.g);
      if (m === 'mc') take(b, llr(q.w, (h[1] + .5) / (nb + 1) * W, W), q, .04);
      else ringCounts(q, M, true).forEach((c, j) => take(b, llr(c, (h[j] + .5) / (nb + 1) * W, W), q, RADII[j]));
    }
    b.ms = now() - t; out[m] = b;
  }
  // scan: quét Kulldorff quanh từng ca. cnt: số ca nhiều nhất trong bán kính 0,04, không trừ mức nền.
  if (which.includes('scan') || which.includes('cnt')) {
    const t = now(), b = best(), q = best();
    for (const p of P) {
      const n = ringCounts(p, P); take(q, n[1], p, .04);
      if (which.includes('scan')) { const h = gridCounts(p, s.g); n.forEach((c, j) => take(b, llr(c, (h[j] + .5) / (nb + 1) * N, N), p, RADII[j])); }
    }
    b.ms = q.ms = now() - t; out.scan = b; out.cnt = q;
  }
  return out;
}
// Một lần chạy trọn vẹn, dùng cho việc chỉnh ngưỡng và cho nút chạy 100 lần.
function runOnce(seed, cfg, outbreak) {
  const w = makeWorld(seed, cfg), s = newDetector(w, seed), obs = [];
  if (outbreak) obs.push({ x: w.r.u() * .8 + .1, y: w.r.u() * .8 + .1, day: 20 });
  const log = [];
  for (let d = 0; d < DAYS; d++) log.push(step(s, dayCases(w, d, obs)));
  return { log, ob: obs[0] };
}
// Tóm tắt nhiều lần chạy theo ngưỡng thr = {km, mc, px, scan, cnt}.
function verdict(run, thr, m) {
  const { log, ob } = run;
  for (let d = 0; d < DAYS; d++) if (log[d][m].s > thr[m]) {
    if (d < ob.day) return { early: true };
    return { delay: d - ob.day, hit: Math.sqrt(d2(log[d][m], ob)) < .06 };
  }
  return { missed: true, delay: DAYS - ob.day };
}
const quant = (a, q) => { a = [...a].sort((x, y) => x - y); if (!a.length) return NaN; const i = (a.length - 1) * q, l = Math.floor(i); return a[l] + (a[Math.min(l + 1, a.length - 1)] - a[l]) * (i - l); };
