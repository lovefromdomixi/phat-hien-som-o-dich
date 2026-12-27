"""Đọc out/ và outx/, tính ngưỡng, tỷ lệ báo nhầm, độ trễ; ghi bang/*.csv và tom_tat.json.
python3 phan_tich.py <thư mục chứa out, oute, outx, outb, outm, outf, outk> <thư mục ghi>"""
import json, glob, sys, csv, os
import numpy as np
SRC, DST = sys.argv[1], sys.argv[2]
ORDER = ['km8', 'km20', 'km50', 'kmr20', 'kmr50', 'mc', 'px', 'pxe', 'pxd', 'pxw', 'dscan', 'scan', 'kmn3', 'cnt']
START, DAYS, HIT, B, REF = 20, 60, .06, 4000, 'km20'
CFG = [(40, .3), (40, .1), (20, .3), (80, .3), (200, .3), (500, .3)]
def load(kind, r, z, g=.12):
    """Ghép mọi thư mục kết quả; mỗi cách lấy các tệp theo thứ tự lần chạy, phải liền nhau từ 0."""
    P = {}
    for d in ('out', 'oute', 'outx', 'outb', 'outm', 'outf', 'outk'):
        for f in glob.glob(f'{SRC}/{d}/{kind}_{r}_{z}_{g}_*.json'):
            R = json.load(open(f)); i = int(f[:-5].rsplit('_', 1)[1]); key = 'log' if kind == 'alt' else 'max'
            for m in R[0][key]:
                v = np.array([q[key][m] for q in R]); o = P.setdefault(m, {})
                if i in o: assert np.allclose(o[i], v), (f, m)
                o[i] = v
    out = {}
    for m, o in P.items():
        n = 0
        for i in sorted(o): assert i == n, (kind, r, z, g, m, i, n); n += len(o[i])
        out[m] = np.concatenate([o[i] for i in sorted(o)])
    return out
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = p + z*z/2/n; h = z*np.sqrt(p*(1-p)/n + z*z/4/n/n); return (c-h)/d, (c+h)/d
def delays(L, thr):
    """trễ (ngày) mỗi lần chạy; nan nếu báo trước khi có dịch; inf nếu không báo; kèm khoảng cách tới ổ dịch lúc báo"""
    ov = L[:, :, 0] > thr; any_ = ov.any(1); d = ov.argmax(1)
    t = np.where(any_, d - START, np.inf).astype(float); t[any_ & (d < START)] = np.nan
    return t, np.where(any_, L[np.arange(len(L)), d, 1], np.nan)
cap = lambda t: np.where(np.isinf(t), DAYS - START, t)
rg = np.random.default_rng(2025)
def boot(x, f):
    s = [f(x[rg.integers(0, len(x), len(x))]) for _ in range(B)]; return np.percentile(s, [2.5, 97.5])
rows, curve, thr_out = [], [], []
def analyse(r, z, g, T, L, FA=None, tag='main'):
    D = {m: delays(L[m], T[m]) for m in ORDER if m in L and m in T and (FA is None or m in FA)}; ref = D[REF][0]
    for m, (t, dist) in D.items():
        ok = ~np.isnan(t); c = cap(t[ok]); both = ok & ~np.isnan(ref); df = cap(t[both]) - cap(ref[both]); lo, hi = boot(df, np.mean); ml, mh = boot(c, np.mean)
        pb = ok & ~np.isnan(D['px'][0]); dp = cap(t[pb]) - cap(D['px'][0][pb]); pl, ph = boot(dp, np.mean)
        sb = ok & ~np.isnan(D['scan'][0]); ds = cap(t[sb]) - cap(D['scan'][0][sb]); sl, sh = boot(ds, np.mean)
        det = ok & np.isfinite(t)
        row = dict(bo=tag,  ca_ngay=r, nhieu=z, tang=g, cach=m, nguong=round(T[m], 3), so_lan_dich=len(t), bao_truoc_dich=int((~ok).sum()), khong_bao=round(np.isinf(t[ok]).mean(), 4),
            tre_trung_vi=np.median(c), q1=np.percentile(c, 25), q3=np.percentile(c, 75), tre_tb=c.mean().round(3), tb_lo=ml.round(3), tb_hi=mh.round(3),
            bao_trong_3_ngay=round((c <= 3).mean(), 4), dung_cho=round((dist[det] < HIT).mean(), 4),
            lech_km20=df.mean().round(3), lech_lo=lo.round(3), lech_hi=hi.round(3), lech_px=dp.mean().round(3), lech_px_lo=pl.round(3), lech_px_hi=ph.round(3), lech_scan=ds.mean().round(3), lech_scan_lo=sl.round(3), lech_scan_hi=sh.round(3))
        if FA: row.update(FA[m])
        rows.append(row)
for r, z in CFG:
    N, S, L = load('null', r, z), load('test', r, z), load('alt', r, z)
    if not (N and S and L): print('thiếu', r, z); continue
    T = {m: np.quantile(N[m], .95) for m in N}; FA = {}
    for m in N:
        if m not in S or m not in L: continue
        k, n = int((S[m] > T[m]).sum()), len(S[m]); lo, hi = wilson(k, n); FA[m] = dict(so_lan_chinh=len(N[m]), so_lan_kiem=n, bao_nham=round(k/n, 4), bn_lo=round(lo, 4), bn_hi=round(hi, 4))
        thr_out.append(dict(ca_ngay=r, nhieu=z, cach=m, nguong=round(T[m], 4), **FA[m]))
    analyse(r, z, .12, T, L, FA)
    # ngưỡng từ gộp hai bộ không có dịch: tỷ lệ báo nhầm bằng nhau đúng 5% trên bộ gộp
    P = {m: np.concatenate([N[m], S[m]]) for m in N if m in S and m in L}; analyse(r, z, .12, {m: np.quantile(P[m], .95) for m in P}, L, tag='gop')
    for a in (.01, .02, .05, .1, .2, .3):
        for m in P:
            if m not in L: continue
            t = delays(L[m], np.quantile(P[m], 1 - a))[0]; c = cap(t[~np.isnan(t)]); lo, hi = boot(c, np.mean)
            curve.append(dict(ca_ngay=r, nhieu=z, cach=m, bao_nham=a, tre_tb=c.mean().round(3), lo=lo.round(3), hi=hi.round(3), trung_vi=np.median(c)))
    if (r, z) == (40, .3):
        for g in (.06, .2): analyse(r, z, g, T, load('alt', r, z, g), FA, tag='toc_do')
os.makedirs(DST, exist_ok=True)
for name, R in (('do_tre', rows), ('nguong_bao_nham', thr_out), ('duong_bao_nham_do_tre', curve)):
    keys = list(dict.fromkeys(k for q in R for k in q))
    with open(f'{DST}/{name}.csv', 'w', newline='') as f: w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(R)
