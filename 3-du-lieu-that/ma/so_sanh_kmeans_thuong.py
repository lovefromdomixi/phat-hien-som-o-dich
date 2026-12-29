"""So K-Means thường (chọn tâm ban đầu ngẫu nhiên) với K-Means++ trên ca thật. Thêm ngày 28/12/2026, sau khi đã biết kết quả.

Chỉ đổi bước chọn tâm ban đầu. Dữ liệu, tham số, ngưỡng và cách chấm lấy nguyên từ det.py và ev.py.
Mỗi cách chạy ba lần với số ngẫu nhiên khác nhau. Chạy khoảng 2 đến 3 phút với 4 nhân, không cần tệp nào khác:

    python so_sanh_kmeans_thuong.py      # ghi ket_qua_kmeans_thuong.csv
"""
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from numba import njit

import det
import ev
from du_lieu import GOC, doc_ca

KMEANS_PP = det.km                      # hàm gốc của repo: K-Means++
CAU_HINH = {                            # (loại, k, cửa sổ, nền): hai thiết lập đã khóa trong bài
    "k = 20": ("km", 20, 7, 365),
    "k = n/3": ("km", -3, 28, 365),
}
HAT_GIONG = [0, 1_000_000, 2_000_000]   # lần 1 trùng với kết quả chính của bài
SO_LAN_THU = 3                          # như bản gốc: thử 3 bộ tâm, giữ bộ có tổng khoảng cách nhỏ nhất
SO_VONG_LAP = 30


@njit
def kmeans_thuong(X, Y, W, k, seed):
    """Giống det.km, chỉ khác: k tâm ban đầu là k vị trí khác nhau, chọn ngẫu nhiên theo số ca."""
    np.random.seed(seed)
    n = len(X)
    tot_nhat = np.inf
    BX, BY = np.zeros(k), np.zeros(k)
    for _ in range(SO_LAN_THU):
        cx, cy = np.zeros(k), np.zeros(k)
        p = W.copy()
        for a in range(k):
            v = np.random.random() * p.sum()
            i = 0
            while i < n - 1:
                v -= p[i]
                if v <= 0:
                    break
                i += 1
            cx[a], cy[a] = X[i], Y[i]
            p[i] = 0.0                  # không chọn lại vị trí này

        for _ in range(SO_VONG_LAP):
            tong_x, tong_y, so_ca = np.zeros(k), np.zeros(k), np.zeros(k)
            sai_so = 0.0
            for j in range(n):          # gán mỗi ca vào tâm gần nhất
                gan, d_gan = 0, np.inf
                for a in range(k):
                    d = (X[j] - cx[a]) ** 2 + (Y[j] - cy[a]) ** 2
                    if d < d_gan:
                        gan, d_gan = a, d
                tong_x[gan] += X[j] * W[j]
                tong_y[gan] += Y[j] * W[j]
                so_ca[gan] += W[j]
                sai_so += d_gan * W[j]
            dich = 0.0
            for a in range(k):          # dời tâm về trung bình của cụm
                if so_ca[a] > 0:
                    x, y = tong_x[a] / so_ca[a], tong_y[a] / so_ca[a]
                    dich += abs(x - cx[a]) + abs(y - cy[a])
                    cx[a], cy[a] = x, y
            if dich < 1:                # tâm dời chưa tới 1 mét thì dừng
                break
        if sai_so < tot_nhat:
            tot_nhat, BX, BY = sai_so, cx, cy
    return BX, BY


def chay(thanh_pho, cau_hinh, ham, lech):
    det.km = lambda X, Y, W, k, ngay: ham(X, Y, W, k, ngay + lech)
    return det.run(thanh_pho, cau_hinh)[0]


def khoang_tin_cay(x):
    """KTC 95% của trung bình, lấy mẫu lại từng ổ dịch 5.000 lần như trong bo_sung.py."""
    i = np.random.default_rng(0).integers(len(x), size=(5000, len(x)))
    return np.quantile(x[i].mean(1), [.025, .975])


if __name__ == "__main__":
    ca = doc_ca()
    CACH = {"K-Means thường": kmeans_thuong, "K-Means++": KMEANS_PP}
    viec = [(t, c, s, tp) for t in CAU_HINH for s in HAT_GIONG for c in CACH for tp in ev.CIT]
    ra = Parallel(4)(delayed(chay)(tp, CAU_HINH[t], CACH[c], s) for t, c, s, tp in viec)
    ra = dict(zip(viec, ra))

    dong = []
    for t in CAU_HINH:
        for lan, s in enumerate(HAT_GIONG, 1):
            tre = {}
            for c in CACH:
                Q = [ev.prep(ca[ca.city == tp], "A", 10, ra[t, c, s, tp]) for tp in ev.CIT]
                nguong = ev.thr(Q, 12, "dev")       # chỉnh trên 2002-2014: 12 lần báo nhầm mỗi thành phố mỗi năm
                d = ev.delay(Q, nguong, "test")     # kiểm tra trên 300 ổ dịch 2015-2024
                tre[c] = np.minimum(d, 60)          # không bắt được, hoặc quá 60 ngày, thì tính là 60
                dong.append(dict(so_cum=t, cach=c, lan_chay=lan, bao_nham=ev.fa(Q, nguong, "test") / 20,
                                 tre_trung_vi=np.quantile(d, .5, method="nearest"), tre_trung_binh=round(tre[c].mean(), 2),
                                 bat_duoc=int(np.isfinite(d).sum())))
            hieu = tre["K-Means++"] - tre["K-Means thường"]     # âm nghĩa là K-Means++ báo sớm hơn
            thap, cao = khoang_tin_cay(hieu)
            dong[-1].update(chenh_so_voi_thuong=round(hieu.mean(), 2), ktc_thap=round(thap, 2), ktc_cao=round(cao, 2))
    bang = pd.DataFrame(dong)
    bang.to_csv(GOC / "ket_qua_kmeans_thuong.csv", index=False, encoding="utf-8-sig")
    print(bang.to_string(index=False))
    print("\nTrung bình ba lần chạy")
    print(bang.groupby(["so_cum", "cach"], sort=False)[["bao_nham", "tre_trung_binh", "bat_duoc"]].mean().round(2).to_string())
