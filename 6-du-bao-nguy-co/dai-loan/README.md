# Ngưỡng 3/4/5 ca theo dự báo nguy cơ (Đài Nam, Cao Hùng)

- `de-cuong.md`: cách kết luận, ghi trước khi chạy năm kiểm tra. `thiet_lap_khoa.json`: thiết lập đã khóa và mã băm.
- `ket_qua_kiem_tra_2015_2024.csv`: kết quả chính, chạy một lần (`DA_CHAY_NAM_KIEM_TRA.txt` ghi giờ chạy, UTC). `lo_nam`, `hi_nam`: khoảng tin cậy 95% theo khối thành phố x năm.
- `ket_qua_chay_thu_2007_2014.csv`: năm cũ, không phải bằng chứng.
- `ket_qua_bo_sung_tham_do.csv`: làm SAU khi xem kết quả (bỏ từng nhóm biến, so ở cùng số đợt và cùng số vòng báo động).
- `ty_le_nguong_2015_2024.csv` (thêm 28/12/2026): trong các lượt báo động, bao nhiêu phần trăm dùng ngưỡng 3, 4 hay 5 ca, theo thành phố và năm. Năm 2023, Đài Nam dùng ngưỡng 3 ca ở 90% lượt, còn Cao Hùng dùng ngưỡng 4 ca ở 83% lượt.
- `hinh_nguong_345.png`: hình tóm tắt, vẽ từ `ket_qua_kiem_tra_2015_2024.csv`.
- `ma/det.py`, `ev.py`, `prep.py`, `du_lieu.py` chép nguyên từ nghiên cứu trước. Muốn hiểu mã, đọc `ma/README.md`.

Chạy lại: cần numpy, pandas, scipy, numba, joblib, scikit-learn, pytest. Chép `ca_da_xu_ly.csv.gz` từ `../../3-du-lieu-that/` vào thư mục này, rồi `python -m pytest test`, `python ma/chinh.py`, `python ma/kiem_tra.py --thu`, `python ma/bo_sung.py`, `python ma/ty_le_nguong.py`, `python ma/ve_hinh.py` (cần thêm matplotlib). `--that` tự dừng vì năm kiểm tra đã chạy; `ma/khoa.py` tự dừng vì đã khóa.
Thời tiết: ERA5 qua Open-Meteo trên AWS, CC BY 4.0 (`ma/thoi_tiet.py`, cần omfiles, fsspec, s3fs).
