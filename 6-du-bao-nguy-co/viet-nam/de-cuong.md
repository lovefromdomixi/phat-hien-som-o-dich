# Đề cương: dự báo nguy cơ sốt xuất huyết theo tháng, cấp huyện, Việt Nam

Viết ngày 27/12/2026, trước khi xem bất kỳ kết quả nào trên các năm kiểm tra (2013 trở đi).
Trước khi viết, mình chỉ xem cấu trúc tệp, số ô thiếu của mọi năm, tổng số ca các năm đến 2012 và phạm vi thời gian của thời tiết.

## Câu hỏi
Kiểu dự báo dùng trong phần Đài Loan (hồi quy logistic trên mùa, ca gần đây, huyện lân cận, lịch sử, cùng kỳ năm trước, thời tiết trễ) có dùng được trên dữ liệu Việt Nam không?
Số liệu là **theo tháng và theo huyện**, nên phần này **không thể** nói gì về việc báo sớm hơn 1-2 ngày.

## Dữ liệu
- Ca: `gibb2023_dengue_districts_19982020.csv`, 62 huyện, 5/1998-4/2021. Ô thiếu giữ là thiếu, không thay bằng 0, không nội suy.
- Thời tiết: nhiệt độ trung bình (`Tmean`) và lượng mưa (`PrecipMean`) ERA5-Land theo huyện, 1/1997-12/2021, đủ mọi tháng.
- Không dùng SPEI: tác giả tính chỉ số này bằng cách khớp trên cả chuỗi 1981-2021, nên giá trị năm cũ có chứa thông tin của năm sau.

## Đơn vị và thời điểm
Huyện i, tháng t. Cuối tháng t dự báo cho tháng s = t+1. Chỉ dùng ca đến hết t và thời tiết đến hết t.

## Mục tiêu "bất thường cao"
- Mốc so sánh: các tháng s-1, s, s+1 (theo lịch) của 5 năm trước. Một năm chỉ được tính khi có đủ cả 3 tháng. Cần ít nhất 3 năm.
- Bất thường = 1 khi ca(s) > trung bình + 1 độ lệch chuẩn (ddof = 1) **và** ca(s) >= 5. Kiểm tra độ nhạy: 2 độ lệch chuẩn.
- Thiếu ca(s) hoặc thiếu lịch sử thì bỏ dòng. Báo cáo số dòng bỏ.

## Chia thời gian
- Học: tháng mục tiêu 1998-2012. Kiểm tra: 2013-2019, chạy một lần. COVID-19: 1/2020-4/2021, báo cáo riêng.
- Chọn tham số chỉ bằng walk-forward trong các năm học: kiểm từng năm 2008-2012, mỗi lần học trên mọi năm trước đó, lấy AUC trung bình cao nhất.
  - C của hồi quy logistic (phạt L2): {0,01; 0,1; 1; 10}.
  - k của k-means++: {2, 3, 4, 5}. Đề bài nêu k = 3; nếu walk-forward chọn số khác thì báo cáo cả hai.
- Bản chính: khớp một lần. Độ nhạy: khớp lại mỗi năm trên dữ liệu quá khứ, giữ C.

## Đặc trưng (chuẩn hóa bằng trung bình và độ lệch chuẩn của các năm học)
1. sin, cos của tháng s.
2. log(1+ca) tháng t, t-1, t-2.
3. log((1+ca(t)) / (1+trung bình 5 năm của tháng t)), trung bình tính như trên.
4. Trung bình log(1+ca(t)) của các huyện khác cùng tỉnh (chỉ các huyện có số liệu).
5. log(1+ca) cùng tháng s của năm trước.
6. Nhiệt độ và mưa trễ 1, 2, 3 tháng so với s (tức t, t-1, t-2).

Mô hình: đầy đủ (1-6); bỏ thời tiết (1-5); chỉ mùa và thời tiết (1 và 6). Mọi mô hình dùng cùng tập dòng (đủ mọi đặc trưng).

## Mốc so sánh
- Cùng kỳ năm trước: tháng s-12 có bất thường không.
- Tỷ lệ nền: tỷ lệ bất thường của huyện và tháng lịch trong các năm học.
- Giữ nguyên hiện tại: tháng t có bất thường không.
- k-means++: cụm trên cùng đặc trưng đã chuẩn hóa của mô hình đầy đủ, điểm mỗi cụm là tỷ lệ bất thường trong các năm học.
Hai mốc có/không được đổi thành xác suất bằng tỷ lệ bất thường tương ứng trong các năm học (cần cho Brier).

## Thước đo
- AUC, average precision (AP) kèm tỷ lệ bất thường, Brier.
- Gắn cờ khoảng 20% huyện-tháng nguy cơ cao nhất. Ngưỡng là giá trị điểm có tỷ lệ gắn cờ gần 20% nhất trên các năm học, không tính trường hợp gắn cờ tất cả. Mốc có/không vì vậy gắn cờ khi "có", tỷ lệ cờ có thể khác 20%; báo cáo kèm.
- Độ nhạy, PPV, số báo nhầm trên mỗi huyện-năm, tỷ lệ cờ.
- So thêm cho công bằng: mô hình đầy đủ với ngưỡng đặt để tỷ lệ cờ trên các năm học bằng từng mốc.
- KTC 95% và hiệu số cặp (mô hình đầy đủ trừ từng mô hình khác): bootstrap 2000 lần, khối là tỉnh x năm (2013-2019: 4 x 7 = 28 khối). Kết quả theo tỉnh chỉ có 7 khối, KTC chỉ để tham khảo.
- Kết luận "tốt hơn" chỉ khi KTC 95% của hiệu số không chứa 0.

## Độ nhạy
(a) báo cáo chậm: ca chỉ đến t-1, thời tiết đến t; (b) ngưỡng 2 độ lệch chuẩn; (c) khớp lại mỗi năm; (d) giai đoạn COVID-19. C và k giữ như bản chính.

## Nhật ký thay đổi
1. (Trước khi chạy năm kiểm tra) Chốt tham số bằng walk-forward 2008-2012, AUC trung bình: C = 0,1 (0,8789; các giá trị khác 0,8749-0,8786). k = 4 (0,7353), k = 3 được 0,7328, gần như bằng nhau. Theo quy tắc ở trên, dùng k = 4 và báo cáo thêm k = 3.
2. (Trước khi chạy năm kiểm tra) Tỷ lệ bất thường trong các năm học là 12,5%, nên hai mốc có/không sẽ gắn cờ khoảng 12%, thấp hơn 20%. Vì vậy phần "so cùng tỷ lệ cờ" là phép so công bằng cho độ nhạy và PPV với hai mốc này.
3. (**Sau khi xem kết quả năm kiểm tra**) Thêm phần "khám phá" vì AUC so điểm liên tục với mốc chỉ có hai giá trị là chưa công bằng, và ngưỡng 20% đặt trên năm học đã gắn cờ 34% trên năm kiểm tra: (a) so với "giữ nguyên hiện tại" ở đúng cùng số cờ trên tập kiểm tra; (b) so với xếp hạng chỉ bằng ca(t) / trung bình 5 năm; (c) riêng các tháng khởi đầu (tháng t chưa bất thường). Không đổi mô hình, tham số hay kết quả chính. Phần này chỉ để hiểu kết quả.
4. Phép khớp lại mỗi năm: ngưỡng gắn cờ và các mốc cũng được tính lại trên dữ liệu trước năm đó (đề cương chưa nói rõ).
