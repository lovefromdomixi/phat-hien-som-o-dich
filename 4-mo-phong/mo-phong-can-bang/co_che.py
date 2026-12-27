"""Tìm nguyên nhân cách đề xuất kém đi khi nhiều ca. python3 co_che.py <thư mục như phan_tich.py> <thư mục ghi>
px: O gộp vào vi cụm, E đếm ca nền chính xác. pxd: cả O và E đếm chính xác (cùng tâm, cùng nửa đời). pxe: cả O và E gộp cùng kiểu.
Ngưỡng = phân vị 95% của bộ chỉnh; mọi cách dùng chung các lần chạy (cùng số hạt giống)."""
import sys; SRC, DST = sys.argv[1:3]
src = open(__file__.replace('co_che', 'phan_tich')).read().split('rows, curve')[0]; exec(src)
import csv
R = []
for r in (40, 200, 500):
    N, L = load('null', r, .3), load('alt', r, .3); n0 = min(len(v) for m, v in N.items() if m in ('px', 'pxe', 'dscan')); N = {m: v[:n0] for m, v in N.items()}
    D = {m: delays(L[m], np.quantile(N[m], .95))[0] for m in ('px', 'pxe', 'pxd', 'pxw', 'dscan', 'scan')}
    for m, t in D.items():
        ok = ~np.isnan(t); b = ok & ~np.isnan(D['px']); d = cap(t[b]) - cap(D['px'][b]); lo, hi = boot(d, np.mean) if m != 'px' else (0, 0); a, z = boot(cap(t[ok]), np.mean)
        R.append(dict(ca_ngay=r, cach=m, so_lan_chinh=len(N[m]), so_lan_dich=len(t), nguong=round(np.quantile(N[m], .95), 2), tre_tb=round(cap(t[ok]).mean(), 2), tb_lo=round(a, 2), tb_hi=round(z, 2), lech_px=round(d.mean(), 2), lo=round(lo, 2), hi=round(hi, 2)))
os.makedirs(DST, exist_ok=True)
with open(f'{DST}/co_che.csv', 'w', newline='') as f: w = csv.DictWriter(f, R[0].keys()); w.writeheader(); w.writerows(R)
for q in R: print(*q.values(), sep='\t')
