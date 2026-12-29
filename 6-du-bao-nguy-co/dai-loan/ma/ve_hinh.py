# Vẽ hinh_nguong_345.png từ ket_qua_kiem_tra_2015_2024.csv: python ma/ve_hinh.py
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 9,
                     'xtick.labelsize': 8, 'ytick.labelsize': 8, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#9c9c9c', 'grid.color': '#e6e6e6', 'grid.linewidth': .7, 'axes.axisbelow': True})
MOI, DEM, KHAC = '#087f66', '#3d3d3d', '#6b6b6b'
QUY_TAC = {  # tên trong tệp kết quả: (nhãn trong hình, ký hiệu)
    'Quy tắc mới 3/4/5': ('Quy tắc 3/4/5', 'D'),
    'Chỉ biết khi nào, không biết nơi nào': ('Chỉ biết khi nào', 'o'),
    'Vượt cùng kỳ năm trước': ('Vượt cùng kỳ năm trước', '^'),
    'Ngược chiều 5/4/3': ('Ngược chiều 5/4/3', 's')}


def so(v, n=1):
    return f'{v:.{n}f}'.replace('.', ',').replace('-', '\u2212')


def ve():
    d = pd.read_csv(GOC / 'ket_qua_kiem_tra_2015_2024.csv', encoding='utf-8-sig')
    d = d[d.giai_doan == 'cả giai đoạn'].set_index('phuong_phap')
    f, (a, b) = plt.subplots(1, 2, figsize=(6.5, 3.3), width_ratios=(1.15, 1), layout='constrained')

    # a: độ trễ theo mức báo nhầm; đường xám là đếm cố định, nối thẳng giữa hai ngưỡng kề nhau như lúc chấm
    c = d.loc[[f'Đếm cố định {k} ca' for k in (3, 4, 5, 6)]]
    a.plot(c.bao_nham, c.tre_tb, '-', color=DEM, lw=1.6, zorder=2)
    a.plot(c.bao_nham, c.tre_tb, 'X', color=DEM, ms=7, mec='white', mew=.8, zorder=3)
    for k, (x, y), lech in zip((3, 4, 5, 6), c[['bao_nham', 'tre_tb']].values, ((2, 7), (-24, -10), (6, 5), (7, 2))):
        a.annotate(f'{k} ca', (x, y), lech, textcoords='offset points', fontsize=8, color=DEM)
    for ten, (nhan, kh) in QUY_TAC.items():
        x, y = d.loc[ten, ['bao_nham', 'tre_tb']]
        moi = ten.startswith('Quy')
        a.plot(x, y, kh, color=MOI if moi else KHAC, ms=8 if moi else 6.5, mfc=MOI if moi else 'white', mew=1.2, zorder=4)
    x, y, s = d.loc['Quy tắc mới 3/4/5', ['bao_nham', 'tre_tb', 'som_hon_cung_muc']]
    a.annotate('', (x, y + .45), (x, y + s), arrowprops=dict(arrowstyle='-', color=MOI, lw=1.4), zorder=3)
    a.annotate('Quy tắc 3/4/5:\nsớm hơn ' + so(s) + ' ngày', (x, y), (0, -9), textcoords='offset points', fontsize=8, color=MOI, ha='center', va='top',
               bbox=dict(fc='white', ec='none', pad=1.5))
    a.set(xlim=(0, 19), ylim=(5, 21.5), xlabel='Báo nhầm mỗi thành phố mỗi năm', ylabel='Độ trễ trung bình (ngày)')
    a.set_xticks(range(0, 19, 3))
    a.set_title('Cùng số lần báo nhầm, quy tắc 3/4/5\nbáo sớm hơn đếm cố định', loc='left')
    a.grid(axis='y')

    # b: số ngày sớm hơn đếm cố định ở cùng mức báo nhầm, kèm khoảng tin cậy 95% theo khối thành phố x năm
    for i, (ten, (nhan, kh)) in enumerate(QUY_TAC.items()):
        v, lo, hi = d.loc[ten, ['som_hon_cung_muc', 'lo_nam', 'hi_nam']]
        moi = ten.startswith('Quy')
        mau = MOI if moi else KHAC
        b.plot([lo, hi], [-i, -i], '-', color=mau, lw=2)
        b.plot(v, -i, kh, color=mau, ms=8 if moi else 6.5, mfc=mau if moi else 'white', mew=1.2)
    b.axvline(0, color='#9c9c9c', lw=1, zorder=1)
    b.set_yticks([-i for i in range(4)], [n for n, _ in QUY_TAC.values()])
    b.tick_params(axis='y', length=0)
    b.set(xlim=(-3.4, 3.4), ylim=(-3.5, .5), xlabel='Số ngày sớm hơn đếm cố định\n(dương là sớm hơn, KTC 95%)')
    b.xaxis.set_major_formatter(lambda v, _: so(v, 0))
    b.set_xticks(range(-3, 4))
    b.set_title('Chỉ quy tắc 3/4/5 có cả khoảng\ntin cậy nằm trên 0', loc='left')
    b.grid(axis='x')
    return f


if __name__ == '__main__':
    ve().savefig(GOC / 'hinh_nguong_345.png', dpi=300)
