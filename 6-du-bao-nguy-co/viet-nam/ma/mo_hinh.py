"""Hồi quy logistic, k-means++ và các mốc so sánh."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

import dac_trung as dt


class MoHinh:
    """Chuẩn hóa bằng số liệu học, rồi cho điểm bằng logistic hoặc bằng cụm."""

    def __init__(self, hoc, cot, loai, C, k):
        self.cot, self.loai = cot, loai
        x = hoc[cot].to_numpy()
        self.tb, self.sd = x.mean(axis=0), x.std(axis=0)
        z, y = (x - self.tb) / self.sd, hoc["y"].to_numpy()
        if loai == "logit":
            self.m = LogisticRegression(C=C, max_iter=1000).fit(z, y)
        else:
            self.m = KMeans(k, init="k-means++", n_init=10, random_state=0).fit(z)
            self.ti_le = np.array([y[self.m.labels_ == c].mean() for c in range(k)])

    def du_bao(self, bang):
        z = (bang[self.cot].to_numpy() - self.tb) / self.sd
        if self.loai == "logit":
            return self.m.predict_proba(z)[:, 1]
        return self.ti_le[self.m.predict(z)]


def dong_hoc(bang, nam_cuoi):
    """Dòng học: năm mục tiêu <= nam_cuoi, đủ mục tiêu và mọi đặc trưng."""
    return bang[bang["nam"] <= nam_cuoi].dropna(subset=["y"] + dt.COT)


def khop(bang, cot, nam_cuoi, C=1.0, k=3, loai="logit"):
    return MoHinh(dong_hoc(bang, nam_cuoi), cot, loai, C, k)


def ti_le_nen(bang, nam_cuoi):
    """Tỷ lệ bất thường theo huyện x tháng lịch trong các năm học."""
    return dong_hoc(bang, nam_cuoi).groupby(["huyen", "thang_lich"])["y"].mean()


def diem_ti_le_nen(bang, nam_cuoi):
    khoa = pd.MultiIndex.from_frame(bang[["huyen", "thang_lich"]])
    chung = dong_hoc(bang, nam_cuoi)["y"].mean()  # huyện-tháng chưa có số liệu học
    return ti_le_nen(bang, nam_cuoi).reindex(khoa).fillna(chung).to_numpy()


def diem_co_khong(bang, cot, nam_cuoi):
    """Đổi mốc 0/1 thành xác suất bằng tỷ lệ bất thường tương ứng trong các năm học."""
    ti_le = dong_hoc(bang, nam_cuoi).groupby(cot)["y"].mean()  # dòng thiếu mốc tự bị bỏ
    return bang[cot].map(ti_le).to_numpy()


def chon_tham_so(bang, nam_kiem=range(2008, 2013)):
    """Walk-forward trong các năm học: AUC trung bình của từng lựa chọn."""
    kq = []
    for loai, ten, ds in (("logit", "C", (0.01, 0.1, 1, 10)), ("kmeans", "k", (2, 3, 4, 5))):
        for gt in ds:
            for nam in nam_kiem:
                kiem = dong_hoc(bang, nam).query("nam == @nam")
                p = khop(bang, dt.COT, nam - 1, loai=loai, **{ten: gt}).du_bao(kiem)
                kq.append((ten, gt, nam, roc_auc_score(kiem["y"], p)))
    return pd.DataFrame(kq, columns=["tham_so", "gia_tri", "nam", "AUC"])
