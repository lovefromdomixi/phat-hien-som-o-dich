# Dự báo nguy cơ sốt xuất huyết theo tháng, cấp huyện, Việt Nam

Cuối mỗi tháng, dự báo xem tháng sau số ca của từng huyện có "bất thường cao" so với 5 năm trước không. 62 huyện của Hà Nội, Đắk Lắk, Đồng Nai, Khánh Hòa. Học trên 1998-2012, kiểm tra trên 2013-2019.

**Phần này không chứng minh được việc báo sớm hơn 1-2 ngày**, vì số liệu là theo tháng và theo huyện. Nó chỉ xem kiểu dự báo của phần Đài Loan có dùng được trên dữ liệu Việt Nam không.

## Kết quả chính (2013-2019, 5.208 huyện-tháng, 20,4% bất thường)

| Mô hình | AUC (KTC 95%) | AP (KTC 95%) | Brier |
|---|---|---|---|
| Logistic đầy đủ (*Full logistic regression*) | 0,932 (0,912-0,950) | 0,826 (0,763-0,870) | 0,075 |
| Bỏ thời tiết (*Without weather*) | 0,931 (0,911-0,950) | 0,823 (0,752-0,868) | 0,076 |
| Chỉ mùa và thời tiết (*Season & weather only*) | 0,636 (0,549-0,708) | 0,287 (0,164-0,429) | 0,161 |
| Giữ nguyên hiện tại (*Persistence baseline*) | 0,848 (0,822-0,869) | 0,622 (0,520-0,691) | 0,086 |
| k-means++ (k = 4) | 0,728 (0,667-0,779) | 0,332 (0,226-0,443) | 0,143 |
| Tỷ lệ nền huyện x tháng (*District × month baseline rate*) | 0,615 (0,551-0,680) | 0,260 (0,165-0,374) | 0,172 |
| Cùng kỳ năm trước (*Same month last year*) | 0,493 (0,444-0,536) | 0,201 (0,125-0,296) | 0,170 |

Đọc kết quả thế nào:
- Mô hình hơn rõ cùng kỳ năm trước, tỷ lệ nền và k-means++.
- So với "giữ nguyên hiện tại" (tháng này bất thường thì báo tháng sau cũng bất thường), mô hình có AUC cao hơn, nhưng khi gắn **cùng số cờ** thì ngang nhau: độ nhạy 74,5% so với 75,8%, PPV 74,2% so với 75,5% (phép so thêm sau khi xem kết quả).
- Chỉ xếp hạng bằng một con số, ca tháng này chia trung bình 5 năm, đã đạt AUC 0,931. Phần lớn sức dự báo đến từ việc dịch kéo dài sang tháng sau.
- Thời tiết không giúp thêm điều gì đo được (AUC +0,001, KTC từ -0,003 đến 0,005).
- Riêng các tháng khởi đầu (tháng này chưa bất thường): AUC 0,82, PPV khoảng 20%, tức 5 cờ thì 1 cờ đúng.
- Ngưỡng "20%" đặt trên năm học đã gắn cờ 34% huyện-tháng ở năm kiểm tra, vì giai đoạn sau có nhiều tháng bất thường hơn. Muốn dùng thật phải chỉnh ngưỡng theo thời gian.

## Tệp
- `de-cuong.md`: đề cương viết trước khi chạy, kèm nhật ký thay đổi.
- `ket_qua.csv`: mọi thước đo với KTC 95%. Cột `tru_di` có tên mô hình nghĩa là dòng đó là hiệu số (`mo_hinh` trừ `tru_di`). Dòng bắt đầu bằng "kham pha" được thêm sau khi xem kết quả. Dòng "[so co nhu X]" là mô hình đầy đủ với ngưỡng cho cùng tỷ lệ cờ với X trên các năm học.
- `du_bao_nam_kiem_tra.csv`: dự báo từng huyện-tháng 2013-4/2021 (`p:` là xác suất, `co:` là có gắn cờ).
- `ma/`: code và `thoi_tiet_62_huyen.csv` (nhiệt độ °C, mưa m/ngày, trích từ kho của Gibb). `test/`: kiểm tra tự động.

## Chạy lại
Cần Python 3 với pandas, scikit-learn, pytest (đã chạy với Python 3.13, pandas 3.0.5, scikit-learn 1.10.0) và tệp ca ở `../du-lieu-ca/gibb2023_dengue_districts_19982020.csv`.

```
python3 -m pytest -q test
python3 ma/chay.py chon        # chỉ dùng các năm học
python3 ma/chay.py kiem-tra    # khoảng 1 phút, ghi lại hai tệp CSV
```

## Nguồn và giấy phép
- Ca bệnh (ca nghi ngờ) và thời tiết theo huyện: Gibb và cộng sự 2023, bản v1.0.0, https://doi.org/10.5281/zenodo.10159289, giấy phép **CC BY 4.0**. Đã lọc 62 huyện và hai biến thời tiết, không sửa giá trị.
- Thời tiết gốc: ERA5-Land, Copernicus Climate Change Service.
