# Đề cương phần Đài Loan: ngưỡng 3/4/5 theo dự báo nguy cơ

Ghi ngày 27/12/2026, sau khi khóa thiết lập và TRƯỚC khi chạy năm kiểm tra 2015-2024.

## Đã khóa (thiet_lap_khoa.json, có mã băm của mã và dữ liệu)
- Điểm nhóm = log tỷ lệ cược có ổ mới - 0,5 x log(mức nền). Cao hơn 0,32: ngưỡng 3; thấp hơn -3,10: ngưỡng 5; còn lại 4.
- Mô hình học lại vào ngày 1/1 mỗi năm, chỉ từ ca thông báo trước ngày đó.

## Cách kết luận
- Con số chính: số ngày sớm hơn đếm cố định ở CÙNG mức báo nhầm, cả giai đoạn 2015-2024. Khoảng tin cậy bốc lại khối thành phố x năm, gồm cả báo nhầm lẫn độ trễ (cột lo_nam, hi_nam).
- Đạt: từ 1 ngày trở lên và cận dưới > 0. Có cải thiện nhưng không đạt mốc: dưới 1 ngày, cận dưới > 0. Còn lại: không đạt.
- Chỉ được nói "biết NƠI có nguy cơ" nếu quy tắc mới hơn mốc "chỉ biết khi nào" và cận dưới > 0.
- 2015 và 2023 báo riêng. Trong 300 ổ có 298 ổ ở hai năm này, nên khoảng tin cậy chỉ là ước chừng.

## Thay đổi so với thiết kế
1. Tính nguy cơ quanh tâm vòng 150 m (bán kính 500 m) thay vì theo ô lưới cố định, để không phụ thuộc vị trí ô.
2. Trọng số mức nền w chọn trong {0; 0,5; 1} trên năm cũ bằng cách bỏ ra từng năm.
3. Chọn thiết lập trên 2007-2014, vì các năm 2002-2006 dùng để học lần đầu.
4. Sau góp ý rà mã: thêm mốc "chỉ biết khi nào" (thay điểm từng nơi bằng trung bình thành phố trong ngày, điểm cắt riêng), đổi khoảng tin cậy sang bốc khối, chia ngẫu nhiên giữ nguyên theo ô 500 m và 28 ngày.
5. Vòng chồng nhau được loại trước, ngưỡng áp dụng sau: vòng 3 ca nằm sát vòng nhiều ca hơn sẽ không tự báo.

## Kết quả năm cũ (không phải bằng chứng, vì thiết lập chọn trên chính các năm này)
Quy tắc mới sớm hơn 1,34 ngày; mốc "chỉ biết khi nào" sớm hơn 1,43 ngày. Phần nhờ biết nơi: -0,09 ngày.
