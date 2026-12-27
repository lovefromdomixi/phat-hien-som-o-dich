import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import average_precision_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ma"))
import dac_trung as dt
import danh_gia as dg
import mo_hinh as mh


@pytest.fixture
def du_lieu():
    """Bốn huyện giả, hai tỉnh, 1998-2016. Dữ liệu chỉ để kiểm tra code."""
    rng = np.random.default_rng(0)
    thang = pd.period_range("1998-01", "2016-12", freq="M")
    huyen = ["a", "b", "c", "d"]
    ca = pd.DataFrame(rng.poisson(12, (len(thang), 4)).astype(float), thang, huyen)
    tt = {v: pd.DataFrame(rng.normal(size=(len(thang), 4)), thang, huyen) for v in ("nhiet", "mua")}
    return ca, tt, pd.Series(["X", "X", "Y", "Y"], huyen)


# ---- mục tiêu ----
def ca_tay():
    thang = pd.period_range("2000-01", "2006-12", freq="M")
    ca = pd.DataFrame(0.0, thang, ["a"])
    # tháng 5, 6, 7 của 2001-2005 đều là 2, 4, 6: trung bình 4, độ lệch chuẩn = sqrt(40/14) = 1,690
    for nam in range(2001, 2006):
        ca.loc[f"{nam}-05":f"{nam}-07", "a"] = [2, 4, 6]
    return ca


def test_muc_tieu_tinh_tay():
    ca = ca_tay()
    s = pd.Period("2006-06")
    tb, sd = dt.moc_5_nam(ca)
    assert tb.loc[s, "a"] == pytest.approx(4)
    assert sd.loc[s, "a"] == pytest.approx((40 / 14) ** 0.5)
    for so_ca, n_sd, mong_doi in [(5, 1, 0), (6, 1, 1), (7, 2, 0), (8, 2, 1)]:
        ca.loc[s, "a"] = so_ca
        assert dt.bat_thuong(ca, n_sd).loc[s, "a"] == mong_doi


def test_muc_tieu_can_it_nhat_5_ca():
    ca = pd.DataFrame(0.0, pd.period_range("2000-01", "2006-12", freq="M"), ["a"])
    ca.loc["2006-06", "a"] = 4
    assert dt.bat_thuong(ca).loc["2006-06", "a"] == 0
    ca.loc["2006-06", "a"] = 5
    assert dt.bat_thuong(ca).loc["2006-06", "a"] == 1


def test_muc_tieu_can_3_nam_du_so_lieu():
    ca = ca_tay()
    ca.loc["2006-06", "a"] = 50
    ca.loc[["2001-06", "2002-05"], "a"] = np.nan  # còn 3 năm đủ
    assert dt.bat_thuong(ca).loc["2006-06", "a"] == 1
    ca.loc["2003-07", "a"] = np.nan  # còn 2 năm
    assert np.isnan(dt.bat_thuong(ca).loc["2006-06", "a"])


# ---- thiếu không thành 0 ----
def test_thieu_khong_thanh_0(du_lieu):
    ca, tt, tinh = du_lieu
    ca.loc["2010-03", "a"] = np.nan
    bang = dt.tao_bang(ca, tt, tinh).set_index(["huyen", "thang"])
    assert np.isnan(bang.loc[("a", pd.Period("2010-03")), "y"])
    for s, cot in [("2010-04", "ca_1"), ("2010-05", "ca_2"), ("2010-06", "ca_3"),
                   ("2010-04", "ti_le_5nam"), ("2011-03", "nam_truoc")]:
        assert np.isnan(bang.loc[("a", pd.Period(s)), cot])
    # huyện b chỉ có láng giềng a: láng giềng thiếu thì đặc trưng cũng thiếu
    assert np.isnan(bang.loc[("b", pd.Period("2010-04")), "lang_gieng"])


def test_doc_ca_giu_nguyen_o_thieu(tmp_path):
    f = tmp_path / "ca.csv"
    f.write_text("areaid,province,district,date,cases\n1,X,a,2000-01-01,NA\n1,X,a,2000-02-01,0\n1,X,a,2000-03-01,3\n")
    ca, _ = dt.doc_ca(f)
    assert np.isnan(ca.iloc[0, 0]) and list(ca.iloc[1:, 0]) == [0, 3]


# ---- không lọt tương lai ----
@pytest.mark.parametrize("tre", [0, 1])
def test_khong_dung_du_lieu_sau_thang_t(du_lieu, tre):
    ca, tt, tinh = du_lieu
    s = pd.Period("2014-07")  # dự báo làm cuối tháng 6
    goc = dt.tao_bang(ca, tt, tinh, tre=tre)
    mo = mh.khop(goc, dt.COT, nam_cuoi=2012, C=1)
    ca2, tt2 = ca.copy(), {k: v.copy() for k, v in tt.items()}
    ca2.loc[s - tre:] = 999.0  # có trễ thì cả ca của tháng t cũng chưa được dùng
    for v in tt2.values():
        v.loc[s:] = 999.0
    moi = dt.tao_bang(ca2, tt2, tinh, tre=tre)
    a, b = (x[x.thang == s].reset_index(drop=True) for x in (goc, moi))
    cot = dt.COT + ["bt_nam_truoc", "bt_hien_tai"]
    pd.testing.assert_frame_equal(a[cot], b[cot])
    np.testing.assert_array_equal(mo.du_bao(a), mo.du_bao(b))


def test_du_bao_co_dung_ca_thang_t(du_lieu):
    ca, tt, tinh = du_lieu
    ca2 = ca.copy()
    ca2.loc["2014-06"] = 999.0
    a, b = (dt.tao_bang(x, tt, tinh).query("thang == '2014-07'") for x in (ca, ca2))
    assert (a.ca_1.values != b.ca_1.values).all()


def test_so_lieu_hoc_khong_doi_khi_doi_nam_kiem_tra(du_lieu):
    ca, tt, tinh = du_lieu
    ca2, tt2 = ca.copy(), {k: v.copy() for k, v in tt.items()}
    ca2.loc["2013-01":] *= 50
    for v in tt2.values():
        v.loc["2013-01":] += 50
    b1, b2 = dt.tao_bang(ca, tt, tinh), dt.tao_bang(ca2, tt2, tinh)
    for loai in ("logit", "kmeans"):
        m1, m2 = (mh.khop(b, dt.COT, 2012, C=1, k=3, loai=loai) for b in (b1, b2))
        np.testing.assert_array_equal(m1.tb, m2.tb)
        np.testing.assert_array_equal(m1.sd, m2.sd)
        x = b1[b1.nam == 2015].dropna()
        np.testing.assert_array_equal(m1.du_bao(x), m2.du_bao(x))
    assert mh.ti_le_nen(b1, 2012).equals(mh.ti_le_nen(b2, 2012))


# ---- thước đo ----
def test_auc_ap_khop_sklearn_co_diem_trung():
    rng = np.random.default_rng(1)
    y, p, w = rng.integers(0, 2, 300), rng.integers(0, 6, 300) / 6, rng.integers(0, 3, 300)
    k = dg.chi_so(y, p, p >= 0.5, w[None, :].astype(float))
    assert k["AUC"][0] == pytest.approx(roc_auc_score(y, p, sample_weight=w))
    assert k["AP"][0] == pytest.approx(average_precision_score(y, p, sample_weight=w))


def test_chi_so_gan_co_tinh_tay():
    y, co = np.array([1, 1, 0, 0, 0, 0] * 2), np.array([1, 0, 1, 0, 0, 0] * 2)
    k = dg.chi_so(y, co * 0.5, co, np.ones((1, 12)))
    assert [k[c][0] for c in ("do_nhay", "PPV", "bao_nham_huyen_nam", "ti_le_co")] == pytest.approx([0.5, 0.5, 2, 1 / 3])


def test_nguong_gan_20_phan_tram():
    assert dg.nguong(np.arange(100), 0.2) == 80
    assert dg.nguong(np.array([0.1] * 95 + [0.4] * 5), 0.2) == 0.4  # có/không: không gắn cờ tất cả
