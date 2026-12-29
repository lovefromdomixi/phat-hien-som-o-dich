// node run.js <null|test|alt> <số ca nền/ngày> <nhiễu> <tốc độ tăng> <từ> <đến>  -> out/*.json
// Dùng nguyên core.js của trang web; thêm k-means++ với k = 8, 50 và biến thể "k-means++ và quét" (kmr) để tách tác dụng của bước quét.
const fs = require('fs');
const F = new Function('require', fs.readFileSync(__dirname + '/core.js', 'utf8') +
  ';return {makeWorld,newDetector,step,dayCases,rng,d2,kmeans,nearest,llr,gridCounts,cell,G,RADII,DAYS}')(require);
const { llr, nearest, G, cell, RADII } = F;
const [, , kind, rate, noise, growth, a, b] = process.argv;
const OFF = { null: 1e7, test: 2e7, alt: 3e7 }[kind], KS = [8, 20, 50];
const now = () => performance.now();

// Đếm ca trong cửa sổ bằng lưới ô: cùng kết quả với ringCounts trong core.js, chỉ nhanh hơn.
function winGrid(P) { const g = Array.from({ length: G * G }, () => []); for (const p of P) g[cell(p.y) * G + cell(p.x)].push(p.x, p.y); return g; }
function multi(points, P, s) {
  const g = winGrid(P), N = P.length, nb = s.nb, o = { s: -1 };
  for (const p of points) {
    const c = F.gridCounts(p, g), h = F.gridCounts(p, s.g);
    for (let j = 0; j < 4; j++) { const v = llr(c[j], (h[j] + .5) / (nb + 1) * N, N); if (v > o.s) { o.s = v; o.x = p.x; o.y = p.y; } }
  }
  return o;
}
function day(s, ks, cases) {
  const out = F.step(s, cases, ['mc', 'px']), P = s.win.flat(), N = P.length, H = s.w.hist, nb = s.nb;
  for (const k of KS) {
    let t = now(); const C = F.kmeans(P, k, ks[k]), c = Array(k).fill(0), h = Array(k).fill(0), o = { s: -1 };
    const tk = now() - t; t = now();
    for (const p of P) c[nearest(p, C)[0]]++;
    for (const p of H) h[nearest(p, C)[0]]++;
    C.forEach((q, j) => { const v = llr(c[j], (h[j] + .5) / (nb + .5 * k) * N, N); if (v > o.s) { o.s = v; o.x = q.x; o.y = q.y; } });
    o.ms = tk + now() - t; out['km' + k] = o;
    if (k > 8) { t = now(); out['kmr' + k] = multi(C, P, s); out['kmr' + k].ms = tk + now() - t; }
  }
  const t = now(); out.scan = multi(P, P, s); out.scan.ms = now() - t;
  return out;
}
module.exports = { F, day, multi };
if (require.main === module) {
  const res = [], cfg = { rate: +rate, noise: +noise, growth: +growth, k: 20 };
  for (let i = +a; i < +b; i++) {
    const seed = OFF + i, w = F.makeWorld(seed, cfg), s = F.newDetector(w, seed), obs = [];
    const ks = Object.fromEntries(KS.map(k => [k, F.rng(seed ^ (k * 0x9e3779b1))]));
    if (kind === 'alt') obs.push({ x: w.r.u() * .8 + .1, y: w.r.u() * .8 + .1, day: 20 });
    const log = [];
    for (let d = 0; d < F.DAYS; d++) log.push(day(s, ks, F.dayCases(w, d, obs)));
    const M = Object.keys(log[0]), ms = Object.fromEntries(M.map(m => [m, +(log.reduce((z, o) => z + o[m].ms, 0) / log.length).toFixed(3)]));
    if (kind === 'alt') res.push({ ms, log: Object.fromEntries(M.map(m => [m, log.map(o => [+o[m].s.toFixed(3), +Math.sqrt(F.d2(o[m], obs[0])).toFixed(3)])])) });
    else res.push({ ms, max: Object.fromEntries(M.map(m => [m, +Math.max(...log.map(o => o[m].s)).toFixed(4)])) });
  }
  fs.mkdirSync(`${__dirname}/out`, { recursive: true });
  const f = `${__dirname}/out/${kind}_${rate}_${noise}_${growth}_${a}.json`;
  fs.writeFileSync(f + '.tmp', JSON.stringify(res)); fs.renameSync(f + '.tmp', f);
}
