# Trong các lượt báo động của quy tắc 3/4/5, bao nhiêu phần dùng ngưỡng 3, 4, 5 ca? Chia theo thành phố và năm.
# Thăm dò, thêm ngày 28/12/2026 sau khi đã biết kết quả. Chỉ gọi lại nguy_co.py với thiết lập đã khóa; ghi ty_le_nguong_2015_2024.csv.
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from nguy_co import CIT, EP, GOC, cham, dac_trung, khop, mau, muc_nen, nam, nguong, thiet_lap_khoa, thoi_tiet, ung_vien
from det import D1

if __name__ == '__main__':
    khoa = thiet_lap_khoa(GOC / 'thiet_lap_khoa.json')
    cac_nam = range(2015, 2025)
    ung = ung_vien(D1 + 1)  # mỗi thành phố: (ca bệnh, các vòng 150 m có từ 2 ca)
    troi = thoi_tiet()
    # mỗi năm một mô hình, học từ ca thông báo trước ngày 1/1 năm đó
    viec = [(c, y) for y in cac_nam for c in CIT]
    mau_hoc = dict(zip(viec, Parallel(4)(delayed(mau)(ung[c][0], troi[c], nam(y)) for c, y in viec)))
    dong = []
    for y in cac_nam:
        mo_hinh = khop([mau_hoc[c, y] for c in CIT])
        for c in CIT:
            ca, vong = ung[c]
            vong = vong[(vong[:, 0] >= nam(y)) & (vong[:, 0] < nam(y + 1))]
            diem = cham(mo_hinh, dac_trung(ca, troi[c], vong)) - khoa['w'] * np.log(muc_nen(ca, vong) + .01)
            ng = nguong(diem, khoa['thap'], khoa['cao'])
            ng = ng[vong[:, 3] >= ng]  # chỉ giữ các vòng có báo động
            dong.append(dict(ma_thanh_pho=c, nam=y, luot_bao_dong=len(ng),
                             **{f'phan_tram_nguong_{k}': round(100 * (ng == k).mean(), 1) if len(ng) else None for k in (3, 4, 5)}))
    kq = pd.DataFrame(dong).sort_values(['ma_thanh_pho', 'nam'], ascending=[False, True])
    kq.to_csv(GOC / 'ty_le_nguong_2015_2024.csv', index=False, encoding='utf-8-sig')
    print(kq.to_string(index=False))
