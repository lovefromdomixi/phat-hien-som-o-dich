# Đọc mã phần dự báo và ngưỡng 3/4/5 ca

Mã ở đây viết ngắn nên khó đọc. Tệp này cho biết nên đọc theo thứ tự nào và mỗi hàm làm gì. Lệnh chạy nằm ở `../README.md`.

**Đừng sửa** `nguy_co.py`, `kiem_tra.py`, `det.py`, `ev.py`, `prep.py`, `du_lieu.py`, kể cả sửa chú thích hay khoảng trắng. Chương trình kiểm tra mã băm của sáu tệp này và hai tệp dữ liệu theo `../thiet_lap_khoa.json`, và sẽ dừng nếu có thay đổi. Bốn tệp `det.py`, `ev.py`, `prep.py`, `du_lieu.py` chép nguyên từ `3-du-lieu-that/ma/`, đã giải thích ở `README.md` của thư mục đó.

## Thứ tự làm việc

| Bước | Tệp | Việc làm |
|---|---|---|
| 1 | `thoi_tiet.py` | Tải nhiệt độ và mưa, ghi `../thoi_tiet_dai_loan.csv` (đã có sẵn) |
| 2 | `chinh.py` | Dự báo thử cho 2007-2014, mỗi năm chỉ học từ các năm trước. Ghi `dev.pkl` |
| 3 | `xem_dev.py`, `xem_dev2.py` | So các cách tính nguy cơ trên 2007-2014 để chọn thiết lập |
| 4 | `khoa.py` | Chọn hai mức cắt rồi khóa lại trong `../thiet_lap_khoa.json` |
| 5 | `kiem_tra.py` | Chấm điểm: `--thu` cho 2007-2014, `--that` cho 2015-2024 (chỉ chạy được một lần) |
| 6 | `bo_sung.py`, `ty_le_nguong.py`, `ve_hinh.py` | Làm sau khi đã biết kết quả: phân tích thăm dò, tỷ lệ dùng ngưỡng 3, 4, 5 và hình |

Phần lõi nằm ở `nguy_co.py`.

## Mỗi ngày quy tắc quyết định thế nào

1. `ung_vien` lấy mọi vòng 150 m có từ 2 ca khởi phát trong 14 ngày.
2. `dac_trung` tính 14 con số cho mỗi vòng (bảng dưới).
3. `cham` đổi 14 con số đó thành một điểm: điểm càng cao thì càng dễ có ổ dịch mới gần đó trong 14 ngày tới.
4. Lấy điểm trừ 0,5 × log(`muc_nen`). Bước này giảm bớt lợi thế của nơi vốn đã nhiều ca.
5. `nguong` chọn ngưỡng: từ 0,32 trở lên thì báo từ 3 ca, dưới -3,10 thì chờ 5 ca, còn lại 4 ca.
6. Vòng nào có đủ số ca thì báo động.

## 14 con số đầu vào

| Tên trong mã | Ý nghĩa |
|---|---|
| `sin`, `cos` | Ngày trong năm, viết thành hai số để cuối tháng 12 nằm sát đầu tháng 1 |
| `ca_tp_14` | Số ca cả thành phố trong 14 ngày qua |
| `xu_huong` | 14 ngày qua so với 14 ngày trước đó: tăng hay giảm |
| `quanh_1km`, `quanh_3km` | Số ca trong 28 ngày qua, cách tâm vòng 150 m-1 km và 1-3 km |
| `cung_ky` | Số ca trong 500 m vào cùng kỳ năm trước (351 đến 379 ngày trước) |
| `lich_su` | Số ca trong 500 m từ 380 ngày trước trở về trước |
| `nhiet_1`, `nhiet_2`, `nhiet_3` | Nhiệt độ trung bình của ba khoảng 30 ngày, khoảng gần nhất kết thúc 10 ngày trước |
| `mua_1`, `mua_2`, `mua_3` | Lượng mưa trung bình của ba khoảng đó |

Các số đếm ca và lượng mưa được lấy log(1 + giá trị) để vài ngày quá đông ca không lấn át phần còn lại.

## Các hàm khác trong `nguy_co.py`

| Hàm | Việc làm |
|---|---|
| `o_dich`, `nhan` | Tìm ổ dịch từ 10 ca; đánh dấu nơi nào sắp có ổ mới (trong 14 ngày, cách không quá 500 m) |
| `mau`, `khop` | Tạo mẫu học và khớp hồi quy logistic. Mẫu chỉ lấy từ ca thông báo trước ngày học, và dừng 45 ngày trước ngày đó để biết chắc nơi nào đã có ổ |
| `du_bao` | Chấm điểm nhiều năm, mỗi năm dùng mô hình học trước năm đó |
| `do_luong`, `noi_suy` | Đo báo nhầm và độ trễ; tính độ trễ của đếm cố định ở đúng mức báo nhầm cần so |
| `chi_thoi_diem` | Mốc so sánh "chỉ biết khi nào": mọi vòng trong ngày dùng chung điểm trung bình |
| `dem_cung_ky` | Mốc so sánh "vượt cùng kỳ năm trước" |
| `chia_ngau_nhien` | Mốc so sánh: chia ngưỡng 3, 4, 5 ngẫu nhiên theo cùng tỷ lệ |
| `thiet_lap_khoa` | Đọc thiết lập đã khóa, dừng nếu mã hoặc dữ liệu đã đổi |
| `khung`, `gan_diem` | Khớp vòng với ổ dịch một lần rồi thay điểm nhiều lần, để chạy nhanh |

Trong `kiem_tra.py`, `khoi` đếm kết quả theo từng thành phố và từng năm, còn `som_hon_khoi` lấy mẫu lại các khối đó 4.000 lần để ra khoảng tin cậy.
