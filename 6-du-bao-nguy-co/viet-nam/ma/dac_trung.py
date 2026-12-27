"""Đọc số liệu, tính mục tiêu "bất thường cao" và đặc trưng.

Mọi bảng rộng có hàng là tháng liên tục, cột là huyện. Bảng kết quả ghi theo
tháng mục tiêu s; dự báo làm cuối tháng t = s - 1, nên đặc trưng chỉ lấy bằng
shift(>= 1), không có shift âm.
"""
import numpy as np
import pandas as pd

COT_MUA = ["sin", "cos"]
COT_CA = ["ca_1", "ca_2", "ca_3", "ti_le_5nam", "lang_gieng", "nam_truoc"]
COT_TT = [f"{v}_{i}" for v in ("nhiet", "mua") for i in (1, 2, 3)]
COT = COT_MUA + COT_CA + COT_TT


def _rong(d, gia_tri):
    """Bảng dài -> bảng rộng, đủ mọi tháng liên tục; ô thiếu giữ là NaN."""
    r = d.pivot(index="thang", columns="areaid", values=gia_tri).astype(float)
    return r.reindex(pd.period_range(r.index.min(), r.index.max(), freq="M"))


def doc_ca(tep):
    d = pd.read_csv(tep, dtype={"areaid": str})
    d["thang"] = pd.PeriodIndex(d["date"], freq="M")
    ten = d.drop_duplicates("areaid").set_index("areaid")[["province", "district"]]
    return _rong(d, "cases"), ten


def doc_thoi_tiet(tep):
    d = pd.read_csv(tep, dtype={"areaid": str})
    d["thang"] = pd.PeriodIndex(d["Date"], freq="M")
    return {ten: _rong(d[d["variable"] == bien], "value") for ten, bien in (("nhiet", "Tmean"), ("mua", "PrecipMean"))}


def moc_5_nam(ca):
    """Trung bình, độ lệch chuẩn của tháng lịch +-1 trong 5 năm trước (>= 3 năm đủ 3 tháng)."""
    khoi = []
    for k in range(1, 6):
        ba_thang = np.stack([ca.shift(12 * k + j).to_numpy() for j in (-1, 0, 1)])
        ba_thang[:, np.isnan(ba_thang).any(axis=0)] = np.nan  # năm thiếu tháng thì không tính
        khoi.append(ba_thang)
    x = np.concatenate(khoi)
    n = (~np.isnan(x)).sum(axis=0)
    du = n >= 9
    with np.errstate(invalid="ignore", divide="ignore"):
        tb = np.where(du, np.nansum(x, axis=0) / n, np.nan)
        sd = np.where(du, np.sqrt(np.nansum((x - tb) ** 2, axis=0) / (n - 1)), np.nan)
    return pd.DataFrame(tb, ca.index, ca.columns), pd.DataFrame(sd, ca.index, ca.columns)


def bat_thuong(ca, n_sd=1):
    """1/0; NaN nếu thiếu ca hoặc thiếu lịch sử."""
    tb, sd = moc_5_nam(ca)
    kq = ((ca > tb + n_sd * sd) & (ca >= 5)).astype(float)
    return kq.where(ca.notna() & tb.notna())


def tao_bang(ca, thoi_tiet, tinh, tre=0, n_sd=1):
    """Mỗi dòng: huyện x tháng mục tiêu s. tre = 1: ca của tháng t chưa kịp báo cáo."""
    lc = np.log1p(ca)
    tb, _ = moc_5_nam(ca)
    bt = bat_thuong(ca, n_sd)
    lang_gieng = pd.DataFrame(
        {h: lc[[g for g in ca.columns if g != h and tinh[g] == tinh[h]]].mean(axis=1) for h in ca.columns})
    s1 = 1 + tre
    rong = {
        "y": bt, "ca_that": ca,
        "ca_1": lc.shift(s1), "ca_2": lc.shift(s1 + 1), "ca_3": lc.shift(s1 + 2),
        "ti_le_5nam": (lc - np.log1p(tb)).shift(s1),
        "lang_gieng": lang_gieng.shift(s1),
        "nam_truoc": lc.shift(12),
        "bt_nam_truoc": bt.shift(12), "bt_hien_tai": bt.shift(s1),
    }
    for v in ("nhiet", "mua"):
        for i in (1, 2, 3):
            rong[f"{v}_{i}"] = thoi_tiet[v].shift(i).reindex(index=ca.index, columns=ca.columns)
    bang = pd.concat({k: v.stack(future_stack=True) for k, v in rong.items()}, axis=1)
    bang.index.names = ["thang", "huyen"]
    bang = bang.reset_index()
    bang["tinh"] = bang["huyen"].map(tinh)
    bang["nam"], thang_lich = bang["thang"].dt.year, bang["thang"].dt.month
    bang["thang_lich"] = thang_lich
    bang["sin"], bang["cos"] = np.sin(2 * np.pi * thang_lich / 12), np.cos(2 * np.pi * thang_lich / 12)
    return bang
