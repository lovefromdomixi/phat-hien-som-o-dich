"""Thước đo có trọng số và bootstrap theo khối tỉnh x năm."""
import numpy as np

TEN = ["AUC", "AP", "Brier", "do_nhay", "PPV", "bao_nham_huyen_nam", "ti_le_co"]


def nguong(diem_hoc, muc):
    """Giá trị điểm có tỷ lệ gắn cờ (điểm >= ngưỡng) gần `muc` nhất, trừ trường hợp gắn cờ tất cả."""
    gt, dem = np.unique(diem_hoc, return_counts=True)
    ti_le = dem[::-1].cumsum()[::-1] / dem.sum()
    if len(gt) > 1:
        gt, ti_le = gt[1:], ti_le[1:]
    return gt[np.argmin(np.abs(ti_le - muc))]


def chi_so(y, p, co, w):
    """w: (số lần lặp) x (số dòng). Trả về mảng một giá trị cho mỗi lần lặp."""
    y, p, co = np.asarray(y, float), np.asarray(p, float), np.asarray(co, float)
    P, N = w @ y, w @ (1 - y)
    # gộp các dòng cùng điểm rồi xếp điểm từ cao xuống thấp
    thu_tu = np.argsort(-p, kind="stable")
    dau = np.flatnonzero(np.r_[True, np.diff(p[thu_tu]) != 0])
    ws, ys = w[:, thu_tu], y[thu_tu]
    duong = np.add.reduceat(ws * ys, dau, axis=1)
    am = np.add.reduceat(ws * (1 - ys), dau, axis=1)
    cd, ca = duong.cumsum(axis=1), am.cumsum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        auc = (am * (cd - duong / 2)).sum(axis=1) / (P * N)
        ppv_doc = np.where(cd + ca > 0, cd / (cd + ca), 0)
        ap = (duong * ppv_doc).sum(axis=1) / P
        tp, fp, tong = w @ (co * y), w @ (co * (1 - y)), w.sum(axis=1)
        return dict(zip(TEN, [auc, ap, w @ (p - y) ** 2 / tong, tp / P, tp / (tp + fp),
                              fp / (tong / 12), (tp + fp) / tong]))


def trong_so_khoi(khoi, lan=2000, hat=0):
    """Dòng đầu là số liệu gốc (trọng số 1), các dòng sau là bootstrap có hoàn lại theo khối."""
    ma, so = np.unique(np.asarray(khoi, str), return_inverse=True)
    n = len(ma)
    rut = np.random.default_rng(hat).multinomial(n, np.full(n, 1 / n), size=lan)
    return np.vstack([np.ones(n), rut])[:, so], n
