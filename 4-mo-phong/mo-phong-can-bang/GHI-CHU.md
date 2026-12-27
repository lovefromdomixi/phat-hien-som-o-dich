# Mô phỏng với tỷ lệ báo nhầm ngang nhau

Toàn bộ là dữ liệu giả lập. Kết quả chỉ đúng trong phạm vi các thiết lập dưới đây.

## Thiết lập

- Bản đồ là hình vuông cạnh 1, có 8 khu dân cư ngẫu nhiên (độ lệch chuẩn 0,02 đến 0,06). 30% ca nền rải đều khắp bản đồ; có thêm một bộ với 10%.
- 40 ngày lịch sử làm mức nền, 6 ngày khởi động, rồi 60 ngày theo dõi. Mức nền không đổi, không có mùa hay thứ trong tuần.
- Ổ dịch bắt đầu ngày 21, vị trí ngẫu nhiên, độ lệch chuẩn 0,015. Số ca trung bình là min(2 × 1,12^t, 25) mỗi ngày; có thêm mức tăng 6% và 20% ở 40 ca/ngày.
- Độ trễ = ngày báo động trừ ngày dịch bắt đầu; báo ngay ngày đầu tính là 0. Đúng chỗ = vị trí báo động cách tâm ổ dịch dưới 0,06.
- Lần chạy báo động trước khi có dịch bị loại khỏi độ trễ của cách đó. Lần chạy không phát hiện được tính là 40 ngày trong trung bình.

| Ca nền/ngày | Chỉnh ngưỡng | Kiểm tra báo nhầm | Có dịch |
|---|---|---|---|
| 20, 40, 80 | 2.000 | 2.000 | 1.000 |
| 200 | 2.000 | 2.000 | 500 |
| 500 | 500 | 500 | 300 |

Riêng mức 200, bốn biến thể pxe, pxd, pxw và dscan có 1.000 lần chỉnh và 1.000 lần kiểm tra.

Số hạt giống: 10.000.000 + i (chỉnh), 20.000.000 + i (kiểm tra), 30.000.000 + i (có dịch).

## Các cách so sánh

| Mã | Ý nghĩa |
|---|---|
| km8, km20, km50 | K-means++ (*fixed k*) chạy lại mỗi ngày trên cửa sổ 7 ngày, 3 lần khởi tạo |
| kmn3 | Như trên, k = số ca trong cửa sổ / 3 (*k-means++, adaptive k = n/3*) |
| kmr20, kmr50 | Tâm k-means++, rồi quét bốn bán kính 0,02; 0,04; 0,08; 0,15 (*k-means++ centres + scan*) |
| mc | Vi cụm có quên (*Micro-clusters only*), eps 0,04, nửa đời 4 ngày, một bán kính 0,04 |
| px | Cách đề xuất (*Micro-clusters + scan, proposed*): vi cụm eps 0,015, nửa đời 4 ngày, quét bốn bán kính trên trọng số vi cụm |
| pxe | Chẩn đoán làm thêm sau (*Proposed, observed and baseline cases counted alike*): như px, nhưng ca nền (E) cũng được gộp vào vi cụm giống ca mới (O) |
| pxd | Chẩn đoán làm thêm sau (*Proposed, case-level counting*): tâm và nửa đời của px, nhưng O đếm từng ca gốc, E đếm từng ca nền |
| pxw | Tâm của px, nhưng đếm ca gốc trong cửa sổ 7 ngày (*Micro-cluster centres, original cases in a 7-day window*) |
| scan | Quét Kulldorff đầy đủ quanh từng ca, cửa sổ 7 ngày (*Full spatial scan*) |
| dscan | Như scan, nhưng ca giảm trọng số với nửa đời 4 ngày, giữ 14 ngày (*Full scan with decayed weights*) |
| cnt | Đếm cục bộ (*Local count*): số ca nhiều nhất trong bán kính 0,04 và 7 ngày, không trừ mức nền |

kmn3 và cnt chỉ có kết quả độ trễ ở mức 20, 40, 80 với 30% nhiễu và tốc độ tăng 12%.

## Công thức kỳ vọng

- k-means++: E = (h + 0,5) / (n0 + 0,5k) × N, để tổng E của k cụm bằng N.
- Các cách còn lại: E = (h + 0,5) / (n0 + 1) × N. Với cách có giảm trọng số, N là tổng trọng số.

## Vì sao cách đề xuất kém đi khi nhiều ca

px đếm O theo cả khối vi cụm (tâm trong bán kính quét thì tính hết trọng số), còn E đếm từng ca nền. Ở vùng đông ca, hai cách đếm này lệch nhau theo tỷ lệ, nên điểm giả tăng theo số ca và ngưỡng phải tăng theo. Trong 12 lần chạy không có dịch ở mức 500, điểm cực đại của px đều nằm ở bán kính 0,02. Khi O và E đếm cùng một kiểu (pxe hoặc pxd), ngưỡng ở mức 500 giảm từ 31,4 xuống khoảng 13,3. Câu "gộp ca làm mất chi tiết vị trí" trong bản ghi chú trước là sai.

## Tệp

- `bang/do_tre.csv`: cột `bo` = `main` (ngưỡng từ bộ chỉnh, kèm tỷ lệ báo nhầm trên bộ kiểm tra), `gop` (ngưỡng từ bộ chỉnh và bộ kiểm tra gộp lại, dùng để so độ trễ ở cùng mức 5%), `toc_do` (tăng 6% và 20%). `lech_km20` và `lech_px` là chênh lệch ghép cặp so với k-means++ k = 20 và so với cách đề xuất, `lech_scan` là so với quét Kulldorff đầy đủ; số âm là sớm hơn. Khoảng tin cậy 95% bằng bootstrap 4.000 lần.
- `bang/nguong_bao_nham.csv`: ngưỡng và tỷ lệ báo nhầm, khoảng tin cậy Wilson.
- `bang/duong_bao_nham_do_tre.csv`: độ trễ ở mức báo nhầm 1, 2, 5, 10, 20, 30%.
- `bang/bang6.md`: độ trễ trung bình theo số ca mỗi ngày, KTC 95%, dòng `gop`.
- `bang/co_che.csv`: so các biến thể chẩn đoán, ngưỡng chỉ lấy từ bộ chỉnh.
- `bang/thoi_gian.csv`: mili giây mỗi ngày, C++ một luồng, đo trên máy chủ dùng chung. Mức 4.000 chỉ đo 2 lần chạy, mỗi lần 2 ngày, nên chỉ xem như ước lượng thô.
- `hinh/`: ba hình, bản tiếng Việt và tiếng Anh.
- `sim.cpp`: chương trình chạy. Đã đối chiếu điểm số và vị trí từng ngày với bản JavaScript trên web: trùng khớp cho 8 cách chính, mỗi mức 2 lần chạy.
- `ket_qua_tho.tar.xz`: kết quả từng lần chạy. Giải nén: `tar -xf ket_qua_tho.tar.xz`.
