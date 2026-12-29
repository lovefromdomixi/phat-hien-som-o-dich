# Đọc mã phần dữ liệu thật

Mã ở đây viết ngắn nên khó đọc. Tệp này cho biết nên đọc theo thứ tự nào, mỗi tệp làm gì và các tên viết tắt nghĩa là gì. Lệnh chạy nằm ở `../README.md`.

Không sửa mã cho dễ đọc hơn, vì `6-du-bao-nguy-co/dai-loan/` chép nguyên bốn tệp `det.py`, `ev.py`, `prep.py`, `du_lieu.py` và kiểm tra mã băm của chúng.

## Ý tưởng chung

Mỗi ngày, mỗi cách làm đưa ra các vùng nghi ngờ, mỗi vùng có một điểm. Điểm vượt ngưỡng thì báo động.

1. `det.py` chạy từng ngày và lưu mọi vùng nghi ngờ vào `cand.pkl`. Bước này chưa dùng ngưỡng.
2. `ev.py` đối chiếu các vùng đó với ổ dịch thật: vùng nào trúng, trúng sau bao nhiêu ngày, vùng nào là báo nhầm. Sau đó nó tìm ngưỡng để mọi cách có cùng số báo nhầm trên 2002-2014.
3. `fin.py` làm bước 2 cho sáu cách và sáu định nghĩa ổ dịch, lưu vào `fin.pkl`.
4. `fig.py` vẽ hình và ghi `../ket_qua.csv`.

## Sáu cách làm trong mã

Mỗi cách là một bộ số, ví dụ `('km', 20, 7, 365)`. Số cuối 365 là số ngày dùng làm mức nền.

| Trong mã | Cách làm | Ý nghĩa các số |
|---|---|---|
| `('km', 20, 7, 365)` | k-means++, k = 20 | 20 cụm, cửa sổ 7 ngày |
| `('km', -3, 28, 365)` | k-means++, k = số ca / 3 | số âm nghĩa là chia: k = số ca / 3; cửa sổ 28 ngày |
| `('mc', 300, 28, 365)` | Chỉ vi cụm có quên | gộp ca cách tâm không quá 300 m, trọng số giảm một nửa sau 28 ngày |
| `('px', 75, 28, 365, 2)` | Đề xuất: vi cụm + quét | gộp trong 75 m, giảm một nửa sau 28 ngày, quét 2 bán kính (150 và 300 m) |
| `('scan', 2, 28, 365)` | Quét Kulldorff | 2 bán kính, cửa sổ 28 ngày |
| `('rule', 0, 14, 0)` | Đếm cục bộ | số ca khởi phát trong 14 ngày, bán kính 150 m, không dùng mức nền |

## Các hàm trong `det.py`

| Hàm | Việc làm |
|---|---|
| `run` | Vòng lặp chính, đi từng ngày. Trả về bảng 5 cột: ngày, x, y, điểm, bán kính |
| `llr` | Điểm của một vùng khi thấy `c` ca mà kỳ vọng `e` ca, trên tổng `N` ca. Không nhiều hơn kỳ vọng thì điểm bằng 0 |
| `zone` | Quét: tính điểm quanh mỗi tâm ở từng bán kính, giữ điểm cao nhất |
| `km` | k-means++: thử 3 bộ tâm ban đầu, lặp tối đa 30 vòng, giữ bộ tốt nhất |
| `assign` | Đếm số ca thuộc tâm gần nhất |
| `absorb` | Vi cụm có quên: giảm trọng số cũ, xóa cụm còn quá nhẹ (từ 0,1 trở xuống), rồi gộp từng ca mới vào cụm gần nhất hoặc lập cụm mới |
| `zc` | Đếm số ca trong một bán kính |
| `nms` | Bỏ vùng có tâm nằm trong một vùng điểm cao hơn |
| `trong`, `gop` | Chỉ dùng cho phân tích bổ sung |

## Các hàm trong `ev.py`

| Hàm | Việc làm |
|---|---|
| `truth` | Danh sách ổ dịch: chùm có từ `m` ca |
| `prep` | Khớp vùng nghi ngờ với ổ dịch: cách một ca đã khởi phát của ổ không quá 500 m, và không muộn hơn 31 ngày sau ca cuối. Vùng không khớp ổ nào nằm trong `F` |
| `nfa` | Đếm báo nhầm. Các báo nhầm cách nhau không quá 500 m và 14 ngày tính là một |
| `thr` | Tìm ngưỡng để có `b` báo nhầm mỗi thành phố mỗi năm |
| `delay` | Độ trễ của từng ổ, tính bằng ngày; `inf` nghĩa là không bắt được |
| `rm` | Độ trễ trung bình, ổ trễ hơn 60 ngày tính là 60 |

## Tên viết tắt hay gặp

| Tên | Nghĩa |
|---|---|
| `don`, `drp` | Ngày khởi phát, ngày thông báo. Mọi ngày là số nguyên đếm từ 1/1/1998 |
| `D0`, `D1`, `SPLIT` | 1/1/2002, 31/12/2024, 1/1/2015 |
| `dev`, `test` | Năm chỉnh 2002-2014, năm kiểm tra 2015-2024 |
| `CIT` | Mã thành phố: 67000 là Đài Nam, 64000 là Cao Hùng |
| `W`, `H`, `N`, `nb` | Số ca hiện tại, số ca nền, tổng số ca hiện tại, tổng số ca nền |
| `M`, `V` | Trong `fin.py`: sáu cách làm, sáu định nghĩa ổ dịch |
| `A`, `B` | Hai cách gắn nhãn ổ dịch: chùm 150 m và 14 ngày; đợt theo phường/xã |

## Các tệp còn lại

| Tệp | Việc làm |
|---|---|
| `du_lieu.py` | Đọc `../ca_da_xu_ly.csv.gz` |
| `prep.py` | Tạo dữ liệu từ kho gốc kiang/dengue: lọc ca nội địa, nối ca thành chùm |
| `strat.py`, `quiet.py`, `bao_nham_theo_nam.py` | Tách kết quả theo đợt dịch, theo mùa, theo năm |
| `inj.py`, `chan_doan.py` | Cấy ổ dịch giả lập vào ca thật; tìm lý do k-means++ chậm vào mùa vắng |
| `bo_sung.py`, `kiem_tra_gop_y.py` | Phân tích bổ sung và các con số trả lời góp ý |
| `chong_lan.py` | Phần ca bị đếm ở cả hiện tại lẫn mức nền |
| `khoang_tin_cay.py` | Khoảng tin cậy khi lấy mẫu lại theo thành phố và năm |
| `noi_khac.py` | Thử trên các huyện, thành phố khác |
| `so_sanh_kmeans_thuong.py` | K-Means thường so với K-Means++ |

## Thử nhanh

Chạy trong thư mục này, mất vài giây. Đoạn mã in ra vùng đông ca nhất mỗi ngày ở Đài Nam theo cách đếm cục bộ. Kết quả là một ổ dịch lớn dần từ 2 ca (14/6/2023) lên 26 ca (24/6/2023).

```python
import pandas as pd
from det import run

ngay = lambda s: (pd.Timestamp(s) - pd.Timestamp('1998-01-01')).days
vung, _ = run('67000', ('rule', 0, 14, 0), d0=ngay('2023-06-14'), d1=ngay('2023-06-24'))
bang = pd.DataFrame(vung, columns=['ngay', 'x', 'y', 'so_ca', 'ban_kinh'])
bang['ngay'] = pd.Timestamp('1998-01-01') + pd.to_timedelta(bang.ngay, 'D')
print(bang.sort_values('so_ca').groupby('ngay').tail(1).sort_values('ngay'))
```
