# Thử trên dữ liệu thật (sốt xuất huyết Đài Loan)

## Kết quả chính (tham số khóa trước khi xem năm kiểm tra)
- `ket_qua.csv`: mọi phương pháp x mức báo nhầm x định nghĩa ổ dịch. `nguong_chinh_tren=dev` là kết quả chính; `test` là khớp mức báo nhầm ngay trên năm kiểm tra, chỉ để đối chiếu. `inf` = không phát hiện.
- `ket_qua_cay.csv`: 300 ổ dịch cấy.
- `hinh1_*`, `hinh2_*`: bản vi và en, PNG và PDF.
- `de-cuong-danh-gia.md`: đề cương và các thay đổi, theo thứ tự thời gian.

## Phân tích bổ sung (làm sau khi đã xem kết quả)
- `ket_qua_bo_sung.csv`: đếm theo ngày thông báo, bỏ khử trùng, dời mức nền, khớp 31 ngày, đếm O và E cùng kiểu.
- `ket_qua_chong_lan.csv` (26/12): phần ca nằm ở cả số đếm hiện tại lẫn mức nền, và kết quả khi bỏ phần đó. `bỏ chồng lấn` = chỉ đếm ca mới hơn khoảng cách; `trừ khỏi nền` = trừ phần trọng số còn giữ.
- `ket_qua_khoang_tin_cay_theo_nam.csv` (27/12): khoảng tin cậy khi lấy mẫu lại cả cụm thành phố và năm thay vì từng ổ. Chỉ có 6 cụm nên còn thô.
- `ket_qua_noi_khac.csv`: các huyện chưa dùng tới. `giu` = giữ ngưỡng cũ; `khop` = khớp số báo nhầm, chỉ để đối chiếu.
- `ket_qua_cay_bo_sung.csv`, `chan_doan_mua_vang.csv`: vì sao k-means++ chậm vào mùa vắng.
- `ket_qua_kmeans_thuong.csv` (28/12): K-Means thường so với K-Means++, mỗi cách chạy ba lần.
- `bao_nham_theo_nam.csv` (28/12): số báo nhầm của từng cách trong từng năm kiểm tra, trung bình hai thành phố. Lưu ý: trung bình 10 năm cộng từ bảng này cao hơn nhẹ 0,25–0,70/năm ở một số phương pháp so với `ket_qua.csv`, vì bước khử trùng 14 ngày chạy tách riêng theo từng năm lịch nên không gộp các đợt báo nhầm vắt qua ranh giới 31/12–01/01.

## Dữ liệu
`ca_da_xu_ly.csv.gz` (Đài Nam, Cao Hùng: 96.900 ca), `ca_noi_khac.csv.gz` (nơi khác: 5.063 ca). Nguồn: Taiwan CDC, [bộ 179294](https://data.gov.tw/dataset/179294), qua github.com/kiang/dengue commit 6ca7d3d9016f9065c0a307956bd8395972669b7e. Tọa độ `x_m`, `y_m` tính bằng mét, để nguyên độ chính xác vì làm tròn sẽ đổi kết quả chút ít.

## Chạy lại
Muốn hiểu mã, đọc `ma/README.md` trước.

Cần Python 3 với numpy, pandas, scipy, numba, joblib, matplotlib. Đặt hai tệp `.csv.gz` ở thư mục cha của `ma/`, rồi vào `ma/`:

    python det.py            # khoảng 1 phút, 4 nhân
    python fin.py            # khoảng 1 phút
    python fig.py            # ket_qua.csv và hình; ket_qua.csv ra giống hệt từng byte
    python bo_sung.py        # khoảng 5 phút, cần fin.py
    python chong_lan.py      # khoảng 5 phút, không cần tệp nào khác
    python khoang_tin_cay.py # vài giây, cần fin.py
    python noi_khac.py       # cần bo_sung.py
    python kiem_tra_gop_y.py # cần bo_sung.py
    python inj.py 0          # ổ dịch cấy mùa vắng, dưới 1 phút
    python inj.py 1          # mùa dịch, khoảng 25 phút; xong cả hai thì ghi ket_qua_cay.csv
    python chan_doan.py      # khoảng 4 phút, cần bo_sung.py
    python so_sanh_kmeans_thuong.py  # khoảng 2 phút, không cần tệp nào khác
    python bao_nham_theo_nam.py      # dưới 1 phút, cần fin.py

`strat.py` (từng đợt dịch, tốc độ) và `quiet.py` (báo nhầm theo mùa) cần `fin.py`. Chọn lại tham số: `python det.py --luoi` rồi `python ev.py`. `prep.py` tạo `cases.pkl` từ kho GitHub gốc; không cần nếu dùng tệp `.csv.gz`.
