"""Chạy: python3 chay.py chon      (chỉ dùng các năm học, ghi walk_forward ra màn hình)
        python3 chay.py kiem-tra  (dùng C, K đã chốt bên dưới, ghi hai tệp CSV ra thư mục cha)
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

import dac_trung as dt
import danh_gia as dg
import mo_hinh as mh

warnings.filterwarnings("ignore", category=FutureWarning)  # sklearn 1.10 đổi tên C
GOC = Path(__file__).resolve().parents[1]
TEP_CA = GOC.parent / "du-lieu-ca" / "gibb2023_dengue_districts_19982020.csv"
TEP_TT = GOC / "ma" / "thoi_tiet_62_huyen.csv"

NAM_CUOI = 2012
C, K = 0.1, 4  # chốt bằng walk-forward 2008-2012, trước khi xem năm kiểm tra
CHINH = "logistic day du"


def lap_bang(**tuy_chon):
    ca, ten = dt.doc_ca(TEP_CA)
    bang = dt.tao_bang(ca, dt.doc_thoi_tiet(TEP_TT), ten["province"], **tuy_chon)
    bang["ten_huyen"] = bang["huyen"].map(ten["district"])
    return bang


def cham_diem(bang, nam_cuoi=NAM_CUOI):
    """Điểm của mọi mô hình cho mọi dòng đủ số liệu; chỉ học trên các năm <= nam_cuoi."""
    b = bang.dropna(subset=["y"] + dt.COT).reset_index(drop=True)
    diem = {CHINH: mh.khop(b, dt.COT, nam_cuoi, C=C).du_bao(b),
            "logistic bo thoi tiet": mh.khop(b, dt.COT_MUA + dt.COT_CA, nam_cuoi, C=C).du_bao(b),
            "logistic chi mua + thoi tiet": mh.khop(b, dt.COT_MUA + dt.COT_TT, nam_cuoi, C=C).du_bao(b),
            "moc: cung ky nam truoc": mh.diem_co_khong(b, "bt_nam_truoc", nam_cuoi),
            "moc: ti le nen": mh.diem_ti_le_nen(b, nam_cuoi),
            "moc: giu nguyen hien tai": mh.diem_co_khong(b, "bt_hien_tai", nam_cuoi),
            f"moc: k-means++ (k={K})": mh.khop(b, dt.COT, nam_cuoi, k=K, loai="kmeans").du_bao(b)}
    if K != 3:  # đề bài nêu k = 3, báo cáo thêm
        diem["moc: k-means++ (k=3)"] = mh.khop(b, dt.COT, nam_cuoi, k=3, loai="kmeans").du_bao(b)
    hoc = (b["nam"] <= nam_cuoi).to_numpy()
    co = {}
    for m, p in diem.items():
        d = p[hoc][~np.isnan(p[hoc])]
        co[m] = p >= dg.nguong(d, 0.2)
        if m.startswith("moc"):  # mô hình đầy đủ, cắt cùng tỷ lệ cờ trên các năm học
            co[f"{CHINH} [so co nhu {m[5:]}]"] = diem[CHINH] >= dg.nguong(diem[CHINH][hoc], (d >= dg.nguong(d, 0.2)).mean())
    return b, pd.DataFrame(diem), pd.DataFrame(co)


def danh_gia(phan_tich, b, diem, co, chon, theo_tinh=False):
    """Giá trị, KTC 95% và hiệu số (mô hình đầy đủ trừ mô hình khác) trên các dòng `chon`."""
    dong = []
    pham_vi = [("Chung", chon)]
    if theo_tinh:
        pham_vi += [(t, chon & (b["tinh"] == t)) for t in sorted(b["tinh"].unique())]
    for ten, c in pham_vi:
        y = b.loc[c, "y"].to_numpy()
        w, n_khoi = dg.trong_so_khoi(b.loc[c, "tinh"] + b.loc[c, "nam"].astype(str))
        kq = {}
        for m in co:
            # bản "số cờ như" chỉ khác ở ngưỡng, dùng lại điểm của mô hình đầy đủ
            p = diem.loc[c, m if m in diem else CHINH].to_numpy()
            assert not np.isnan(p).any(), m
            kq[m] = dg.chi_so(y, p, co.loc[c, m], w)

        def ghi(m, so_voi, cs, v):
            lo, hi = np.nanpercentile(v[1:], [2.5, 97.5])
            dong.append((phan_tich, ten, m, so_voi, cs, v[0], lo, hi, len(y), int(y.sum()), y.mean(), n_khoi))

        for m in kq:
            for cs in dg.TEN:
                if m in diem or cs in dg.TEN[3:]:
                    ghi(m, "", cs, kq[m][cs])
        for m in diem:
            if m == CHINH:
                continue
            for cs in dg.TEN:
                ghi(CHINH, m, cs, kq[CHINH][cs] - kq[m][cs])
            cung_co = f"{CHINH} [so co nhu {m[5:]}]"
            if cung_co in kq:
                for cs in dg.TEN[3:]:
                    ghi(cung_co, m, cs, kq[cung_co][cs] - kq[m][cs])
    return dong


def kham_pha(b, diem, co, chon):
    """THÊM SAU KHI XEM KẾT QUẢ, chỉ để hiểu kết quả chính, không dùng để kết luận.

    (1) mô hình đầy đủ gắn đúng bằng số cờ của mốc "giữ nguyên" ngay trên tập kiểm tra;
    (2) xếp hạng chỉ bằng một con số: ca tháng t so với trung bình 5 năm;
    (3) riêng các tháng khởi đầu: tháng t chưa bất thường.
    """
    dong = []
    moc = "moc: giu nguyen hien tai"

    def tinh(ten, c, cac_diem, cac_co, cs_dung, tru):
        y = b.loc[c, "y"].to_numpy()
        w, n_khoi = dg.trong_so_khoi(b.loc[c, "tinh"] + b.loc[c, "nam"].astype(str))
        kq = {m: dg.chi_so(y, cac_diem[m], cac_co[m], w) for m in cac_diem}
        cac_dong = [(m, "", cs, kq[m][cs]) for m in kq for cs in cs_dung]
        cac_dong += [(tru[0], tru[1], cs, kq[tru[0]][cs] - kq[tru[1]][cs]) for cs in cs_dung]
        for m, so_voi, cs, v in cac_dong:
            lo, hi = np.nanpercentile(v[1:], [2.5, 97.5])
            dong.append((ten, "Chung", m, so_voi, cs, v[0], lo, hi, len(y), int(y.sum()), y.mean(), n_khoi))

    p, f = diem.loc[chon, CHINH].to_numpy(), co.loc[chon, moc].to_numpy()
    cung_so = p >= np.sort(p)[::-1][f.sum() - 1]
    tinh("kham pha: cung so co tren tap kiem tra", chon, {CHINH: p, moc: diem.loc[chon, moc]},
         {CHINH: cung_so, moc: f}, dg.TEN[3:], (CHINH, moc))
    mot_so = "mot con so: ca thang t / trung binh 5 nam"
    for ten, c in (("kham pha: xep hang bang mot con so", chon),
                   ("kham pha: chi thang khoi dau", chon & (b["bt_hien_tai"] == 0))):
        cc = co.loc[c, CHINH]
        tinh(ten, c, {CHINH: diem.loc[c, CHINH], mot_so: b.loc[c, "ti_le_5nam"]}, {CHINH: cc, mot_so: cc},
             ["AUC", "AP"], (CHINH, mot_so))
        if "khoi dau" in ten:
            tinh(ten, c, {CHINH: diem.loc[c, CHINH], "logistic bo thoi tiet": diem.loc[c, "logistic bo thoi tiet"]},
                 {m: co.loc[c, m] for m in (CHINH, "logistic bo thoi tiet")}, dg.TEN[3:], (CHINH, "logistic bo thoi tiet"))
    return dong


def khop_lai_moi_nam(bang):
    """Mỗi năm kiểm tra Y: học và đặt ngưỡng trên các năm < Y."""
    phan = []
    for nam in range(2013, 2020):
        b, diem, co = cham_diem(bang[bang["nam"] <= nam], nam - 1)
        c = b["nam"] == nam
        phan.append((b[c], diem[c], co[c]))
    return [pd.concat(x, ignore_index=True) for x in zip(*phan)]


def main():
    if sys.argv[1] == "chon":
        bang = lap_bang()
        # chỉ đếm số dòng, không xem kết quả của các năm kiểm tra
        for ten, a, z in (("hoc 1998-2012", 1998, 2012), ("kiem tra 2013-2019", 2013, 2019), ("COVID 2020-4/2021", 2020, 2021)):
            x = bang[bang["nam"].between(a, z)]
            print(ten, "| tong", len(x), "| thieu ca thang s", x["ca_that"].isna().sum(), "| thieu muc tieu", x["y"].isna().sum(),
                  "| con lai", len(x.dropna(subset=["y"] + dt.COT)), "| thieu bt_nam_truoc", x.dropna(subset=["y"] + dt.COT)["bt_nam_truoc"].isna().sum())
        hoc = mh.dong_hoc(bang, NAM_CUOI)
        print(hoc.groupby("tinh")["y"].agg(["size", "mean"]), hoc["y"].mean())
        kq = mh.chon_tham_so(bang[bang["nam"] <= NAM_CUOI])
        print(kq.pivot_table(index=["tham_so", "gia_tri"], columns="nam", values="AUC", margins=True).round(4))
        return

    dong = []
    bang = lap_bang()
    b, diem, co = cham_diem(bang)
    kt, covid = b["nam"].between(2013, 2019), b["nam"] >= 2020
    dong += danh_gia("chinh 2013-2019", b, diem, co, kt, theo_tinh=True)
    dong += danh_gia("COVID 1/2020-4/2021", b, diem, co, covid)
    for ten, tuy_chon in (("bao cao cham 1 thang", {"tre": 1}), ("nguong 2 SD", {"n_sd": 2})):
        b2, d2, c2 = cham_diem(lap_bang(**tuy_chon))
        dong += danh_gia(ten, b2, d2, c2, b2["nam"].between(2013, 2019))
    b3, d3, c3 = khop_lai_moi_nam(bang)
    dong += danh_gia("khop lai moi nam", b3, d3, c3, b3["nam"] > 0)

    dong += kham_pha(b, diem, co, kt)

    pd.DataFrame(dong, columns=["phan_tich", "pham_vi", "mo_hinh", "tru_di", "chi_so", "gia_tri", "ktc_thap", "ktc_cao",
                                "so_huyen_thang", "so_bat_thuong", "ti_le_bat_thuong", "so_khoi"]
                 ).round(5).to_csv(GOC / "ket_qua.csv", index=False)
    ra = b[["tinh", "ten_huyen", "huyen"]].rename(columns={"huyen": "areaid"})
    ra["thang_lam_du_bao"], ra["thang_muc_tieu"] = b["thang"] - 1, b["thang"]
    ra["giai_doan"] = np.where(covid, "COVID", "kiem tra")
    ra["so_ca"], ra["bat_thuong"] = b["ca_that"].astype(int), b["y"].astype(int)
    ra = pd.concat([ra, diem.round(5).add_prefix("p: "), co[list(diem)].astype(int).add_prefix("co: ")], axis=1)
    ra[kt | covid].to_csv(GOC / "du_bao_nam_kiem_tra.csv", index=False)


if __name__ == "__main__":
    main()
