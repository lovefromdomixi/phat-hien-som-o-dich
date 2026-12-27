import nbformat as nf
C=[];md=lambda s:C.append(nf.v4.new_markdown_cell(s.strip()));co=lambda s:C.append(nf.v4.new_code_cell(s.strip()))
md("""
# Phát hiện sớm và dự báo ổ dịch sốt xuất huyết

Notebook này trình bày **bên cạnh trang web mô phỏng**. Trang web dùng ca giả lập để minh họa các cách làm; notebook chạy các cách đó trên **ca bệnh thật**, rồi thêm phần dự báo.

| Phần | Nội dung | Dữ liệu |
|---|---|---|
| 1 | So sánh cũ: k-means++, vi cụm, quét Kulldorff, đếm ca | Đài Nam và Cao Hùng (Đài Loan), từng ca theo ngày |
| 2 | Dự báo nguy cơ và ngưỡng báo động 3/4/5 ca | như phần 1, thêm thời tiết |
| 3 | Thử dự báo trước một tháng trên số liệu cũ của Việt Nam | 62 quận, huyện cũ (trước 01/7/2025), số ca theo tháng, 1998–2021 |

**Cách chạy:** chọn *Runtime → Run all* (*Thời gian chạy → Chạy tất cả*). Ô đầu tiên sẽ hỏi tệp `du_lieu_va_ma.zip`, hãy chọn tệp đó. Không cần GPU. Toàn bộ mất khoảng 5–10 phút (ước tính).

Việt Nam chưa có dữ liệu công khai vừa theo ngày vừa có tọa độ từng ca, nên phần 1 và 2 phải dùng dữ liệu Đài Loan.
""")
co("""
import os, sys, zipfile
if not os.path.exists('ct'):
    tep = 'du_lieu_va_ma.zip'
    if not os.path.exists(tep):
        from google.colab import files
        tep = next(iter(files.upload()))          # chọn tệp du_lieu_va_ma.zip
    zipfile.ZipFile(tep).extractall('.')
sys.path[:0] = ['ct/dai_loan/ma', 'ct/viet_nam/ma']

import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from joblib import Parallel, delayed
import det, ev
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.titlesize': 11, 'axes.titlelocation': 'left', 'legend.fontsize': 10, 'xtick.labelsize': 9,
                     'ytick.labelsize': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'figure.dpi': 110})
print('Đã sẵn sàng')
""")
md("""
## Phần 1. So sánh các cách phát hiện trên ca thật

Mỗi ngày từ 2002 đến 2024, từng cách nhìn các ca đã được thông báo và quyết định có báo động không. Tham số của mỗi cách được chọn trên 2002–2014. Kết quả tính trên 300 ổ dịch (từ 10 ca trở lên) bắt đầu trong 2015–2024.
""")
co("""
CACH = {'k-means++ (k=20)': det.KHOA[0], 'k-means++ (k=n/3)': det.KHOA[1], 'Vi cụm có quên': det.KHOA[2],
        'Đề xuất (vi cụm + quét)': det.KHOA[3], 'Quét Kulldorff': det.KHOA[4], 'Đếm cục bộ': det.KHOA[5]}
ca = det.doc_ca(); THANH_PHO = ev.CIT
viec = [(ten, tp) for ten in CACH for tp in THANH_PHO]
ra = Parallel(-1)(delayed(det.run)(tp, CACH[ten]) for ten, tp in viec)
print(f'{len(ca):,} ca thật, {len(viec)} lượt chạy xong'.replace(',', '.', 1))
""")
md("""
Để so công bằng, ngưỡng của mỗi cách được đặt trên **2002–2014** sao cho báo nhầm khoảng 12 lần mỗi thành phố mỗi năm, rồi giữ nguyên khi chấm 2015–2024, đúng như bài báo. Vì vậy số lần báo nhầm trong bảng (tính trên 2015–2024) không bằng nhau. Riêng cách đếm ca chỉ nhận ngưỡng số nguyên (từ 4 ca), nên báo nhầm ít hơn.

*Độ trễ* là số ngày từ ca đầu tiên của ổ dịch đến lúc báo động. Ổ không được phát hiện, hoặc phát hiện sau 60 ngày, tính là 60 ngày khi lấy trung bình.
""")
co("""
tre = {}; bang = []
for i, ten in enumerate(CACH):
    Q = [ev.prep(ca[ca.city == tp], 'A', 10, ra[2*i + j][0]) for j, tp in enumerate(THANH_PHO)]
    nguong = ev.thr(Q, 12, 'dev', ten == 'Đếm cục bộ')
    tre[ten] = d = ev.delay(Q, nguong, 'test')
    bang.append((ten, ev.fa(Q, nguong, 'test')/20, len(d), int(np.isfinite(d).sum()), np.median(d), ev.rm(d)))
bang = pd.DataFrame(bang, columns=['Cách làm', 'Báo nhầm mỗi năm', 'Số ổ dịch', 'Phát hiện được', 'Trễ trung vị (ngày)', 'Trễ trung bình (ngày)'])

khoa = pd.read_csv('ct/dai_loan/ket_qua_cu_da_khoa.csv').query("dinh_nghia=='chính' and muc_bao_nham==12 and nguong_chinh_tren=='dev'").set_index('phuong_phap').loc[list(CACH)]
khop = np.allclose(bang['Trễ trung bình (ngày)'], khoa.tre_tb_cat60, atol=.006) and (bang['Phát hiện được'].values == khoa.phat_hien.values).all()
print('Khớp Bảng 3 của bài báo:', 'CÓ' if khop else 'KHÔNG')
bang.sort_values('Trễ trung bình (ngày)').style.hide(axis='index').format(precision=1, decimal=',').format(lambda v: f'{v:.0f}' if np.isfinite(v) else 'quá nửa không phát hiện', subset=['Trễ trung vị (ngày)'])
""")
co("""
MAU = {'k-means++ (k=20)': ('#257de0', '--'), 'k-means++ (k=n/3)': ('#3f7fc4', ':'), 'Vi cụm có quên': ('#c4560f', '--'),
       'Đề xuất (vi cụm + quét)': ('#6a4ce2', '-'), 'Quét Kulldorff': ('#d0312d', '-.'), 'Đếm cục bộ': ('#222222', '-')}
f, a = plt.subplots(figsize=(8, 4.6)); x = np.arange(61)
for ten in sorted(tre, key=lambda t: ev.rm(tre[t])):
    a.plot(x, [(tre[ten] <= t).mean()*100 for t in x], color=MAU[ten][0], ls=MAU[ten][1], lw=2.6 if ten == 'Đếm cục bộ' else 1.8, label=ten)
a.set(xlabel='Số ngày kể từ ca đầu tiên của ổ dịch', ylabel='Ổ dịch đã phát hiện (%)', xlim=(0, 60), ylim=(0, 102), title='Đếm ca trong 150 m phát hiện sớm nhất, k-means++ (k = 20) chậm nhất')
a.grid(axis='y', color='#e6e6e6'); a.legend(loc='center left', bbox_to_anchor=(1.01, .5)); plt.show()
""")
md("""
### Vì sao k-means++ chậm?

Cùng một ngày, cùng một thành phố. K-means++ chia **cả** thành phố thành k vùng. Khi ca tăng, mỗi vùng rộng hàng km và ổ dịch nhỏ bị hòa vào ca xung quanh. Đếm ca chỉ nhìn vòng tròn 150 m. Có thể đổi ngày và k ở hai dòng đầu. Phần lớn các ngày ngoài mùa dịch có rất ít hoặc không có ca; khi đó ô này sẽ báo và gợi ý ngày gần nhất đủ ca.
""")
co("""
NGAY = '2015-08-17'   #@param {type:"date"}
K = 20                #@param {type:"slider", min:4, max:40, step:1}
from scipy.spatial import cKDTree, Voronoi, voronoi_plot_2d
MOC = pd.Timestamp('1998-01-01'); dn = ca[ca.city == '67000']

def ca_7_ngay(t):
    return dn[(dn.drp <= t) & (dn.drp > t - 7)][['x', 'y']].values

def so_sanh_ban_do(t, K):
    P = ca_7_ngay(t); V = dn[(dn.drp <= t) & (dn.don > t - 14)][['x', 'y']].values
    U, w = np.unique(P, axis=0, return_counts=True); k = min(K, len(U)); tam = np.c_[det.km(U[:, 0], U[:, 1], w.astype(float), k, t)]
    so = np.array([len(z) for z in cKDTree(V).query_ball_point(V, 150)])
    xa, cum = cKDTree(tam).query(P); r = [xa[cum == i].max() for i in np.unique(cum) if (cum == i).sum() >= 4]
    f, ax = plt.subplots(1, 2, figsize=(11, 5.6), sharex=True, sharey=True, layout='constrained')
    voronoi_plot_2d(Voronoi(tam/1000), ax[0], show_points=False, show_vertices=False, line_colors='#257de0', line_width=1)
    ax[0].plot(*P.T/1000, 'o', ms=3, color='#555', alpha=.6, label=f'Ca 7 ngày qua ({len(P)})'); ax[0].plot(*tam.T/1000, 'X', ms=9, color='#257de0', mec='white', label='Tâm cụm')
    ax[1].plot(*V.T/1000, 'o', ms=3, color='#555', alpha=.6, label=f'Ca 14 ngày qua ({len(V)})'); ax[1].plot(*V[so >= 4].T/1000, 'o', ms=8, mfc='none', mec='#d0312d', mew=1, label='Nơi có từ 4 ca trong 150 m')
    rong = f', bán kính thường gặp {np.median(r)/1000:.1f} km'.replace('.', ',') if r else ''
    for q, ten in zip(ax, (f'K-means++ chia thành {k} vùng{rong}', 'Đếm ca trong vòng 150 m')):
        q.set(title=ten, aspect='equal', xlabel='km (đông – tây)'); q.legend(loc='upper center', bbox_to_anchor=(.5, -.13), ncols=2)
    lo, hi = np.percentile(V, [4, 96], axis=0)/1000; ax[0].set(ylabel='km (nam – bắc)', xlim=(lo[0] - 1, hi[0] + 1), ylim=(lo[1] - 1, hi[1] + 1))
    f.suptitle(f'Đài Nam, ngày {pd.Timestamp(NGAY):%d/%m/%Y}', fontsize=11); plt.show()

t = (pd.Timestamp(NGAY) - MOC).days; du_ca = lambda t: len(np.unique(ca_7_ngay(t), axis=0)) >= 4
if du_ca(t):
    so_sanh_ban_do(t, K)
else:
    gan = next(u for u in sorted(np.unique(dn.drp), key=lambda u: abs(u - t)) if du_ca(u))
    print(f'Trong 7 ngày đến {pd.Timestamp(NGAY):%d/%m/%Y}, Đài Nam chỉ có {len(ca_7_ngay(t))} ca, quá ít để chia cụm nên không vẽ hình.')
    print(f'Ngày gần nhất đủ ca: {MOC + pd.Timedelta(days=int(gan)):%d/%m/%Y}. Các đợt dịch lớn: tháng 7–12/2015 và tháng 6–12/2023.')
""")
md("""
## Phần 2. Dự báo nguy cơ và ngưỡng 3/4/5 ca

Phần 1 cho thấy đếm từ 4 ca là cách sớm nhất. Phần này dùng một mô hình học máy (hồi quy logistic) để dự báo **khả năng có ổ dịch mới quanh mỗi nơi trong 14 ngày tới**, rồi chỉnh ngưỡng báo động:

- nguy cơ cao: báo động từ **3 ca**
- bình thường: từ **4 ca**
- nguy cơ thấp: từ **5 ca**

Mô hình dùng mùa trong năm, số ca gần đây của thành phố và quanh 1–3 km, lịch sử dịch của nơi đó và thời tiết. Khi xem năm nào, mô hình **chỉ học từ các ca được thông báo trước ngày 1/1 của năm đó**. Có thể đổi thành phố, năm và ngày.
""")
co("""
THANH_PHO_XEM = 'Đài Nam'     #@param ["Đài Nam", "Cao Hùng"]
NGAY_XEM = '2023-08-01'       #@param {type:"date"}
import tien_ich as ti
NAM = int(NGAY_XEM[:4]); assert 2007 <= NAM <= 2024, 'Chọn ngày trong 2007–2024'
B = ti.chuan_bi(THANH_PHO_XEM, NAM)
M = ti.ban_do(B, NGAY_XEM)
print(f'{THANH_PHO_XEM}, {NGAY_XEM}: 10 ô 500 m có nguy cơ cao nhất')
M.nlargest(10, 'xac_suat')[['vi_do', 'kinh_do', 'xac_suat', 'nguong']].rename(columns={'vi_do': 'Vĩ độ', 'kinh_do': 'Kinh độ', 'xac_suat': 'Khả năng có ổ dịch mới', 'nguong': 'Báo động từ (ca)'}).style.hide(axis='index').format({'Khả năng có ổ dịch mới': '{:.0%}', 'Vĩ độ': '{:.4f}', 'Kinh độ': '{:.4f}'})
""")
co("""
t = ti.so_ngay(NGAY_XEM); d = B['d']; g = ev.truth(d, 'A', 10); g = g[(g.s > t) & (g.s <= t + 14)]
dau = d.sort_values('don', kind='stable').groupby('A')[['x', 'y']].first().loc[g.index]
f, a = plt.subplots(figsize=(10, 6.2), layout='constrained')
for n, mau, chu in ((5, '#d9e4ec', 'Nguy cơ thấp: báo từ 5 ca'), (4, '#8fb4cc', 'Bình thường: báo từ 4 ca'), (3, '#0b4f7a', 'Nguy cơ cao: báo từ 3 ca')):
    q = M[M.nguong == n]; a.scatter(q.x/1000, q.y/1000, s=20, marker='s', color=mau, label=f'{chu} ({len(q)} ô)', lw=0)
a.scatter(dau.x/1000, dau.y/1000, s=70, marker='o', facecolor='none', edgecolor='#e0561b', lw=1.8, label=f'Ổ dịch thật bắt đầu trong 14 ngày sau ({len(dau)})')
lo, hi = np.percentile(np.r_[M[['x', 'y']].values, np.repeat(dau.values, 50, 0)], [3, 97], axis=0)/1000 + [[-1], [1]]     # bỏ vài ô ở rất xa
a.set(aspect='equal', xlim=(lo[0], hi[0]), ylim=(lo[1], hi[1]), xlabel='km (đông – tây)', ylabel='km (nam – bắc)', title=f'Bản đồ ngưỡng báo động, {THANH_PHO_XEM}, {pd.Timestamp(NGAY_XEM):%d/%m/%Y}')
a.legend(loc='upper left', bbox_to_anchor=(1.01, 1), markerscale=1.3); plt.show()
""")
md("""
### So hai quy tắc trong năm đã chọn

Quy tắc mới báo sớm hơn nhưng cũng báo nhầm nhiều hơn. Bảng ngay dưới **chưa** cân bằng mức báo nhầm; con số công bằng nằm ở bảng kế tiếp.
""")
co("""
s = ti.so_sanh(B).rename(columns={'quy_tac': 'Quy tắc', 'o_dich': 'Số ổ dịch', 'bat_duoc': 'Phát hiện được', 'tre_tb': 'Trễ trung bình (ngày)', 'bao_nham': 'Số lần báo nhầm'})
print(THANH_PHO_XEM, NAM); s.style.hide(axis='index').format(precision=1, decimal=',', na_rep='không có ổ dịch')
""")
md("""
### Kết quả chính, 2015–2024, cả hai thành phố

Ô dưới chạy lại toàn bộ 10 năm với thiết lập đã khóa, khoảng 2–5 phút. Đây là **chạy lại để kiểm tra**, không phải một lần thử mới: thiết lập đã được khóa trước khi xem các năm này. Cột *Sớm hơn* so với cách đếm ca cố định **ở cùng mức báo nhầm**.
""")
co("""
CHAY_LAI = True   #@param {type:"boolean"}
import json, kiem_tra as kt
cu = pd.read_csv('ct/dai_loan/ket_qua_moi_da_khoa.csv'); cu = cu[cu.giai_doan == 'cả giai đoạn'].set_index('phuong_phap')
moi = cu
if CHAY_LAI:
    moi = kt.chay(json.load(open('ct/dai_loan/thiet_lap_khoa.json')), range(2015, 2025), det.D1 + 1)[0]
    moi = moi[moi.giai_doan == 'cả giai đoạn'].set_index('phuong_phap')
    cot = ['bao_nham', 'tre_tb', 'som_hon_cung_muc']
    print('Khớp kết quả đã khóa:', 'CÓ' if np.allclose(moi[cot], cu.loc[moi.index, cot], atol=.0006, equal_nan=True) else 'KHÔNG')
XEM = ['Đếm cố định 3 ca', 'Đếm cố định 4 ca', 'Đếm cố định 5 ca', 'Quy tắc mới 3/4/5', 'Vượt cùng kỳ năm trước', 'k-means++ (k=số ca/3)', 'k-means++ (k=20)']
b = moi.loc[XEM].reset_index()[['phuong_phap', 'bao_nham', 'tre_tb', 'som_hon_cung_muc', 'lo_nam', 'hi_nam']]
b.columns = ['Cách làm', 'Báo nhầm mỗi năm', 'Trễ trung bình (ngày)', 'Sớm hơn (ngày)', 'Khoảng tin cậy 95%: từ', 'đến']
b.style.hide(axis='index').format(precision=1, decimal=',')
""")
md("""
**Đọc kết quả:** ở cùng mức báo nhầm, quy tắc 3/4/5 sớm hơn khoảng **1,6 ngày** (khoảng tin cậy 0,2 đến 2,9). Mục tiêu 1–2 ngày đã đạt, nhưng bằng chứng còn mỏng:

- gần như toàn bộ ổ dịch nằm trong hai đợt dịch lớn, 2015 và 2023; riêng Cao Hùng 2023 hầu như không sớm hơn;
- quy tắc mới báo động trên nhiều vòng tròn hơn. Nếu so ở cùng số vòng báo động thay vì cùng số lần báo nhầm, nó chậm hơn khoảng 0,6 ngày;
- thêm thời tiết không làm kết quả tốt hơn.
""")
md("""
## Phần 3. Việt Nam: thử dự báo trước một tháng trên số liệu cũ

**Lưu ý về địa giới:** từ 01/7/2025 cả nước bỏ cấp huyện, chỉ còn cấp tỉnh và cấp xã. Số liệu ở đây được ghi trong 1998–2021, theo quận, huyện và tỉnh của thời đó, nên notebook gọi là *huyện cũ*. Đây là phép thử trên quá khứ, **không phải dự báo cho hiện nay**. Số liệu gốc không có số ca theo xã, phường; notebook không tự chia ca của huyện cũ xuống xã, phường mới, vì như vậy là bịa số. Muốn dùng cho hiện nay cần số ca theo xã, phường mới và phải học lại mô hình.

62 huyện cũ ở Hà Nội, Đắk Lắk, Khánh Hòa và Đồng Nai, số ca theo tháng (Gibb và cộng sự 2023, CC BY 4.0, doi:10.5281/zenodo.10159289). *Có dịch* nghĩa là số ca vượt trung bình 5 năm cùng kỳ cộng một độ lệch chuẩn, và ít nhất 5 ca. Mô hình học trên 1998–2012, kiểm tra trên 2013–2019.
""")
co("""
import chay as vn
from sklearn.metrics import roc_auc_score
b, diem, _ = vn.cham_diem(vn.lap_bang()); kt_vn = b.nam.between(2013, 2019)
TEN = {vn.CHINH: 'Mô hình dự báo (logistic)', 'mot so': 'Chỉ lấy số ca tháng này chia trung bình 5 năm', 'moc: giu nguyen hien tai': 'Đoán tháng sau giống tháng này',
       'moc: k-means++ (k=4)': 'K-means++ (k = 4)', 'moc: cung ky nam truoc': 'Giống cùng kỳ năm trước'}
diem['mot so'] = b.ti_le_5nam
auc = pd.DataFrame([(TEN[m], roc_auc_score(b.y[kt_vn], diem.loc[kt_vn, m])) for m in TEN], columns=['Cách làm', 'Điểm xếp hạng (AUC)'])
print(f'{int(b.y[kt_vn].sum()):,} lượt có dịch trong {int(kt_vn.sum()):,} huyện cũ x tháng. AUC: 1 là xếp hạng hoàn hảo, 0,5 là đoán mò')
auc.style.hide(axis='index').format(precision=3, decimal=',')
""")
md("""
Mô hình xếp hạng tốt, nhưng **không hơn** cách đơn giản là lấy số ca tháng này chia cho trung bình 5 năm. K-means++ kém hơn rõ. Ô dưới chọn một tháng trong quá khứ, xem các huyện cũ có nguy cơ cao nhất và đối chiếu với thực tế.
""")
co("""
THANG = '2015-07'   #@param {type:"string"}
v = b.assign(p=diem[vn.CHINH])[kt_vn]; dau15 = v.sort_values('p', ascending=False).groupby('thang').head(15)
print(f'Cả 84 tháng 2013–2019: {dau15.y.mean():.0%} số huyện cũ trong nhóm 15 cao nhất thực sự có dịch; chọn bừa thì được {v.y.mean():.0%}')
q = v[v.thang == pd.Period(THANG)].nlargest(15, 'p')[::-1]; assert len(q) and int(THANG[:4]) >= 2013, 'Chọn tháng trong 2013-01 đến 2019-12'
co_dich = q.y == 1; f, a = plt.subplots(figsize=(8, 5), layout='constrained')
a.barh(q.ten_huyen + ' (' + q.tinh + ')', q.p*100, color=np.where(co_dich, '#0b4f7a', 'white'), edgecolor='#0b4f7a')
a.barh([0], [0], color='#0b4f7a', edgecolor='#0b4f7a', label='Thực tế có dịch'); a.barh([0], [0], color='white', edgecolor='#0b4f7a', label='Thực tế không có dịch')
a.set(xlabel='Khả năng có dịch theo dự báo làm từ tháng trước (%)', title=f'15 huyện cũ nguy cơ cao nhất, tháng {THANG[5:]}/{THANG[:4]} (thử trên quá khứ)', xlim=(0, 100)); a.tick_params(axis='y', length=0)
f.legend(loc='outside lower center', ncols=2); plt.show()
""")
md("""
## Nguồn và giới hạn

- Ca bệnh Đài Loan: CDC Đài Loan, lấy qua bản sao công khai github.com/kiang/dengue. Tọa độ là tâm khu thống kê nhỏ nhất, không phải địa chỉ nhà.
- Ca bệnh Việt Nam: Gibb và cộng sự 2023, doi:10.5281/zenodo.10159289, CC BY 4.0.
- Thời tiết: ERA5 qua Open-Meteo (Đài Loan).
- Phần 3 dùng địa giới trước 01/7/2025, khi còn cấp huyện.
- Quy tắc 3/4/5 chưa được thử trên ca bệnh theo ngày của Việt Nam. Đây là công cụ nghiên cứu, chưa dùng để ra quyết định phòng dịch.
""")
n=nf.v4.new_notebook(cells=C,metadata={'colab':{'name':'du_bao_o_dich.ipynb','provenance':[]},'kernelspec':{'name':'python3','display_name':'Python 3'},'language_info':{'name':'python'}})
for i,c in enumerate(C):c['id']=f'o{i:02d}'
nf.write(n,'du_bao_o_dich.ipynb')
