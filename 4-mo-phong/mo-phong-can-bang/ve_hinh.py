"""python3 ve_hinh.py <thư mục có do_tre.csv, duong_bao_nham_do_tre.csv> <thư mục ghi hình>"""
import sys, os
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S, D = sys.argv[1:3]; os.makedirs(D, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#9c9c9c', 'axes.grid': True, 'grid.color': '#e6e6e6', 'grid.linewidth': .7, 'axes.axisbelow': True, 'text.color': '#222', 'xtick.color': '#555', 'ytick.color': '#555', 'axes.labelcolor': '#222'})
d, c = pd.read_csv(f'{S}/do_tre.csv'), pd.read_csv(f'{S}/duong_bao_nham_do_tre.csv')
STY = {'km20': ('#257de0', 'o'), 'mc': ('#f47230', 's'), 'kmr20': ('#00b894', '^'), 'px': ('#6a4ce2', 'D'), 'scan': ('#ec4647', 'v')}
T = {'vi': dict(km8='k-means++, k = 8', km20='k-means++, k = 20', km50='k-means++, k = 50', kmr20='Tâm k-means++ + quét, k = 20', kmr50='Tâm k-means++ + quét, k = 50', mc='Chỉ vi cụm', px='Vi cụm + quét (đề xuất)', pxe='Đề xuất, đếm ca quan sát\nvà ca nền cùng một cách', pxd='Đề xuất, đếm từng ca', pxw='Tâm vi cụm, ca gốc\ntrong cửa sổ 7 ngày', dscan='Quét đầy đủ với trọng số giảm dần', scan='Quét không gian đầy đủ', kmn3='k-means++, k = n/3', cnt='Đếm cục bộ',
        fa='Tỷ lệ lần chạy bị báo nhầm trong 60 ngày (%)', dl='Độ trễ báo động trung bình (ngày)', rate='Số ca nền trung bình mỗi ngày'),
     'en': dict(km8='k-means++, k = 8', km20='k-means++, k = 20', km50='k-means++, k = 50', kmr20='k-means++ centres + scan, k = 20', kmr50='k-means++ centres + scan, k = 50', mc='Micro-clusters only', px='Micro-clusters + scan (proposed)', pxe='Proposed, observed and\nbaseline cases counted alike', pxd='Proposed, case-level counting', pxw='Micro-cluster centres, original\ncases in a 7-day window', dscan='Full scan with decayed weights', scan='Full spatial scan', kmn3='k-means++, k = n/3', cnt='Local count',
        fa='Runs with a false alarm within 60 days (%)', dl='Mean detection delay (days)', rate='Mean background cases per day')}
def save(f, n): f.savefig(f'{D}/{n}.png', dpi=300, bbox_inches='tight'); f.savefig(f'{D}/{n}.pdf', bbox_inches='tight'); plt.close(f)
def lines(df, x, y, lo, hi, L, xl, n, ticks, pct=1, extra={}):
    f, a = plt.subplots(figsize=(5.6, 3.7))
    for m, (col, mk) in {**STY, **extra}.items():
        dash = m in extra
        q = df[df.cach == m].sort_values(x)
        a.fill_between(q[x] * pct, q[lo], q[hi], color=col, alpha=.13, lw=0); a.plot(q[x] * pct, q[y], color=col, marker=mk, ms=6, lw=2, ls='--' if dash else '-', mfc='white' if dash else col, mec=col if dash else 'white', mew=1.3 if dash else .8, label=L[m].replace('centres + scan', 'centres\n+ scan'))
    a.set_xscale('log'); a.set_xticks(ticks, [str(t) for t in ticks]); a.minorticks_off(); a.set_ylim(0); a.grid(axis='x', visible=False); a.set_xlabel(xl); a.set_ylabel(L['dl'])
    a.legend(frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(.5, -.17)); save(f, n)
for lang, L in T.items():
    lines(c[(c.ca_ngay == 40) & (c.nhieu == .3)], 'bao_nham', 'tre_tb', 'lo', 'hi', L, L['fa'], f'hinh1_bao_nham_do_tre_{lang}', [1, 2, 5, 10, 20, 30], 100)
    lines(d[(d.bo == 'gop') & (d.nhieu == .3)], 'ca_ngay', 'tre_tb', 'tb_lo', 'tb_hi', L, L['rate'], f'hinh3_so_ca_moi_ngay_{lang}', sorted(d.ca_ngay.unique()), extra={'pxe': ('#6a4ce2', 'D')} if len(d[(d.bo == 'gop') & (d.nhieu == .3) & (d.cach == 'pxe')]) == 5 else {})
    q = d[(d.bo == 'gop') & (d.ca_ngay == 40) & (d.nhieu == .3)].sort_values('tre_tb', ascending=False).reset_index()
    f, a = plt.subplots(figsize=(5.6, 4.8))
    for i, r in q.iterrows():
        col = '#6a4ce2' if r.cach == 'px' else '#7a7a7a'; a.plot([r.tb_lo, r.tb_hi], [i, i], color=col, lw=2); a.plot(r.tre_tb, i, 'o', color=col, ms=5); s = f'{r.tre_tb:.2f}'; a.text(r.tb_hi + .12, i, s.replace('.', ',') if lang == 'vi' else s, va='center')
    a.set_yticks(range(len(q)), [L[m] for m in q.cach]); a.grid(axis='y', visible=False); a.set_xlim(0, q.tb_hi.max() + .8); a.set_xlabel(L['dl']); a.tick_params(axis='y', length=0); save(f, f'hinh2_tung_cach_{lang}')
