# Đối chiếu với SaTScan (25/12/2026)

- Phần mềm: SaTScan 10.3.3, biên dịch từ github.com/scanstatistics/satscan, commit ae85d13684153653401489bdd883612c3fcc50b3, boost 1.83.
- Bản `satscan64_all` chỉ sửa phần xuất kết quả: AnalysisRun.cpp dòng 1647, `std::min(10,` thành `std::min(100000,`, vì khi không chạy Monte Carlo SaTScan chỉ in 10 cụm đầu. Phần tính toán giữ nguyên.
- `ver.py`, `ver2.py`, `ver2.csv`: đối chiếu công thức điểm trên 180 bộ dữ liệu.
- `stp.py`: chạy SaTScan (hoán vị không gian-thời gian, tiến cứu) cho từng ngày có ca mới. Tham số: bán kính tối đa (m), cửa sổ tối đa (ngày), số lần Monte Carlo, tệp ra; `--dev` là 2002-2014, `--test` là 2015-2024.
- `own.py`: chạy lại các phương pháp của bài. `evs.py`, `e2.py`, `e3.py`, `e4.py`: chấm điểm. `e4.log`: kết quả cuối.
- Chấm lại kết quả đã lưu (không cần cài SaTScan), chạy trong thư mục này, khoảng 1 phút: `python mk.py`, `python own.py`, `python e4.py`. Các tệp này tự lấy `det.py`, `ev.py`, `fin.py` trong `../ma/`.
- Chỉ `ver.py`, `ver2.py`, `stp.py` cần phần mềm SaTScan: đặt biến môi trường `SATSCAN` là đường dẫn tới tệp chạy (`satscan64`, riêng `stp.py` cần `satscan64_all`).
- `e4.log` chạy lại ngày 27/12/2026 trên `../ca_da_xu_ly.csv.gz`. Bản trước dùng tọa độ làm tròn đến 0,1 m nên k-means++ k = n/3 ra 277 ổ thay vì 279; dòng SaTScan không đổi.

Kết quả chọn thiết lập trên 2002-2014, 12 lần báo nhầm mỗi thành phố mỗi năm. Trung bình tính độ trễ, chặn ở 60 ngày.

| Bán kính tối đa | Cửa sổ tối đa | Trung bình (ngày) | Phát hiện |
| --- | --- | --- | --- |
| 300 m | 7 ngày | 23,42 | 230/254 |
| 300 m | 14 ngày | 23,31 | 229/254 |
| 300 m | 28 ngày | 24,20 | 224/254 |
| 1000 m | 28 ngày | 27,54 | 206/254 |
| 150 m | 28 ngày | 28,39 | 216/254 |

Thiết lập 300 m / 28 ngày đã được chấm trên 2015-2024 trước khi thử các thiết lập khác (trung vị 25 ngày, 262/300).
