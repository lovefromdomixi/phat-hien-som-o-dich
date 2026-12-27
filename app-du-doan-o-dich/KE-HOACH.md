# Kế hoạch bản đầu

**Goal:** app web chạy trên một máy Windows: ca bệnh trong SQL Server, mô hình Python dự đoán, bản đồ và báo động theo vai trò.
**Architecture:** Một database, bốn schema (`danh_tinh`, `an_danh`, `ket_qua`, `bao_mat`). Mỗi vai trò một SQL login riêng. Mô hình đã khóa được chép nguyên vào `mo_hinh/khoa/`; `mo_hinh/chay.py` đọc database, chạy, ghi kết quả. Flask chỉ đọc kết quả.
**Tech stack:** SQL Server 2025, ODBC Driver 18, Python 3.12, pyodbc, Flask, waitress, scikit-learn, numba, Leaflet.
**Global constraints:** học từ ca thông báo từ 1998-01-01, dự đoán từ năm 2007; ngưỡng 3/4/5 và mã trong `khoa/` không được sửa; mô hình không đọc được danh tính; người xem chỉ thấy số theo tuần, 1-4 ca ghi "<5"; ca chỉ được dùng từ ngày thông báo.

1. `sql/*.sql`, `cai_dat.py`, `csdl.py` -> `tests/test_quyen.py`: từng ô của bảng phân quyền, dữ liệu mã hóa, thiếu khu thì không ra dòng nào.
2. `du_lieu/`, `mo_hinh/chay.py` -> `tests/test_mo_hinh.py`: kết quả từ database trùng khít bản phát lại Đài Nam 2023 đã kiểm tra; không dùng ca chưa thông báo.
3. `web/` -> `tests/test_web.py`: đăng nhập, khóa tài khoản, CSRF, mỗi vai trò chỉ vào được phần của mình, nhập ca rồi có báo động.
4. `HUONG-DAN.md`: cài trên Windows, kịch bản trình bày.
