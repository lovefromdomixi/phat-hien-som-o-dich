# Trả lời góp ý, phần dữ liệu thật (25/12/2026)

Mọi phân tích thêm đều làm SAU khi đã xem kết quả 2015-2024, nên trong bài phải gọi là thăm dò. Kết quả chính (cấu hình khóa) không đổi. Chênh lệch là hiệu ghép cặp của độ trễ trung bình (cắt ở 60 ngày), KTC 95% bootstrap; âm là sớm hơn. "Báo nhầm" tính trên mỗi thành phố mỗi năm, năm kiểm tra.

## Tóm tắt

| Mục | Góp ý | Kết luận | Đã làm |
| --- | --- | --- | --- |
| A1 | Đếm cục bộ lọc theo ngày khởi phát, các cách khác theo ngày thông báo | Đúng về mã; nghi ngờ rằng nhờ vậy mà nó thắng thì sai | Khai báo, thêm dòng đối chứng |
| A2 | Bán kính khử trùng và công thức E khác nhau | Đúng; bỏ khử trùng không đổi thứ hạng | Khai báo |
| A2 | Mức nền kết thúc ở mốc khác nhau (56 và 28 ngày) | Đúng, và nặng hơn góp ý nêu: làm đổi kết luận so với k-means++ k=n/3 | Khai báo, thêm bảng, phải sửa tóm tắt |
| B1 | Chùm khổng lồ chi phối | Đúng về quy mô; thứ hạng theo độ trễ mỗi ổ không đổi | Khai báo, thêm kiểm tra |
| B2 | Cơ chế nb = 0 vào mùa vắng | Số ngày đúng, nhưng chỉ rơi vào 6,1% và 1,5% số ngày có ca mới | Thay bằng cơ chế đã kiểm chứng |
| C | Mã không chạy lại được | Đúng | Đã sửa; ket_qua.csv ra giống hệt từng byte |
| 3.2 | 6 hay 6,5 ngày | 6,5 đúng | Đã sửa |
| 3.3 | Màu Hình 2 | Đúng | Đã vẽ lại |

## A1. Đếm theo ngày thông báo
- Tỷ lệ ca trong cửa sổ bị loại do lọc theo khởi phát, 2015-2024: Đài Nam 14,1% (gộp) hoặc 21,8% (trung bình theo ngày); Cao Hùng 18,1% hoặc 24,5%.
- Từ 4 ca trong 150 m, 14 ngày theo ngày thông báo: trung vị 9 ngày [2; 16], trung bình 10,6, báo nhầm 7,6, 299/300 ổ.
- So với k-means++ k=n/3: -11,6 [-13,4; -10,0]. So với quét Kulldorff: -8,1 [-9,7; -6,6]. So với bản theo khởi phát: -1,4 [-1,9; -0,9], đổi lại báo nhầm nhiều hơn một chút (7,6 so với 6,7).
- Từ 5 ca: báo nhầm 3,7, trung vị 12.

VI: "Quy tắc đếm lọc ca theo ngày khởi phát, trong khi các cách khác dùng ngày thông báo. Khi cho quy tắc đếm dùng ngày thông báo (phân tích sau khi đã xem kết quả), độ trễ trung vị là 9 ngày với 7,6 báo nhầm mỗi thành phố mỗi năm, nên kết luận không đổi."

EN: "The counting rule windows cases by onset date, whereas the other methods use notification date. In a post hoc check with notification dates, its median delay was 9 days at 7.6 false alarms per city-year, so the conclusion is unchanged."

## A2. Khử trùng và công thức kỳ vọng
- Bán kính khử trùng: k-means++ 0; đếm cục bộ 150 m; đề xuất và quét 150-300 m; vi cụm 300 m. Bỏ hẳn bước này: đề xuất so với k=n/3 -1,6 [-3,2; -0,2]; quét -4,0 [-5,5; -2,6]; đếm -10,5 [-12,3; -8,8]. Thứ hạng giữ nguyên.
- E: k-means++ (b+0,5)/(nb+0,5K)·N; các cách khác (b+0,5)/(nb+1)·N.
- Ngày không có ca mới bị bỏ qua ở mọi phương pháp.

## A2. Khoảng cách mức nền (quan trọng nhất)
Cấu hình khóa: mức nền của đề xuất và vi cụm kết thúc trước 56 ngày, của quét và k=n/3 trước 28 ngày. Cho cùng khoảng cách, chỉnh lại ngưỡng trên 2002-2014:

| Khoảng cách | Trung vị đề xuất | Báo nhầm | so với k=n/3 | so với quét | so với đếm |
| --- | --- | --- | --- | --- | --- |
| khóa (56 và 28) | 17 | 7,8 | -0,5 [-1,9; 1,0] | 3,0 [1,7; 4,4] | 9,8 [8,1; 11,6] |
| 28 | 13 | 7,9 | -5,1 [-6,7; -3,6] | -1,6 [-2,5; -0,8] | 5,1 [3,5; 6,9] |
| 42 | 15 | 8,6 | -5,4 [-6,9; -3,9] | -1,1 [-1,9; -0,3] | 6,5 [4,9; 8,2] |
| 56 | 17 | 7,8 | -4,2 [-5,6; -2,8] | -0,4 [-1,1; 0,2] | 9,8 [8,1; 11,6] |

- Theo đợt dịch (28 ngày, so với k=n/3): Đài Nam 2015 -10,6 [-13,7; -7,6]; Cao Hùng 2015 -2,5 [-5,5; 0,7]; Đài Nam 2023 -6,5 [-9,2; -3,9]; Cao Hùng 2023 +1,6 [0,1; 3,4]. Không đều giữa các đợt.
- 20 huyện, thành phố chưa dùng (36 ổ từ 10 ca), khoảng cách 28 ngày, so với k=n/3: giữ ngưỡng +1,6 [-5,1; 8,5] với tổng báo nhầm 42 so với 132; khớp báo nhầm ở 36 thì -5,3 [-12,6; 2,3]. Chưa xác nhận được. Đếm cục bộ so với k=n/3 khi khớp báo nhầm: -10,4 [-16,0; -5,3].

Tóm tắt và kết luận KHÔNG nên viết trơn "ngang với k-means++ đã chỉnh k".

VI: "Ở cấu hình khóa trước, phương pháp đề xuất ngang với k-means++ có k = n/3. Tuy nhiên mức nền của hai bên kết thúc ở hai mốc khác nhau (56 và 28 ngày). Khi cho cùng mốc (phân tích thăm dò), phương pháp đề xuất sớm hơn khoảng 4 đến 5 ngày và gần ngang quét Kulldorff, nhưng vẫn muộn hơn quy tắc đếm. Lợi thế này chưa được xác nhận trên 36 ổ dịch ở các địa phương khác."

EN: "In the pre-specified configuration the proposed method tied with k-means++ using k = n/3. However, the two baselines ended at different lags (56 and 28 days). With equal lags (exploratory analysis), the proposed method was about 4 to 5 days earlier and close to the full Kulldorff scan, but still later than the counting rule. This advantage was not confirmed on 36 outbreaks in other counties."

Bài báo bản cuối ghi 3 đến 5 ngày. Lý do: khi bỏ cả phần ca bị đếm trùng ở số ca hiện tại và mức nền, phương pháp đề xuất còn sớm hơn từ 3,0 đến 4,5 ngày (`ket_qua_chong_lan.csv`, 26/12/2026).

## O và E đếm cùng một kiểu
Đề xuất đã khóa, điểm nền gán vào vi cụm gần nhất trong 75 m rồi cộng nguyên khối; điểm xa hơn giữ chỗ cũ. Ngưỡng chỉnh lại 6,56; báo nhầm 7,7; 279/300 ổ; trung vị 18 [7; 35]; trung bình 22,3.
- So với đề xuất gốc: +0,6 [0,0; 1,1]; khi khớp báo nhầm trên năm kiểm tra 0,0 [-0,3; 0,3].
- Độ trễ trung bình k=n/3 là 22,2 và quét 18,7, nên hiệu là khoảng +0,1 và +3,6.
- Đếm O theo từng ca: trung bình 22,2, +0,5 [0,0; 1,0] so với gốc.

Vậy lệch O/E giải thích được kết quả mô phỏng ở 200 ca/ngày nhưng không ảnh hưởng trên dữ liệu thật.

EN: "Counting observed and baseline cases in the same way did not improve the proposed method on real data (+0.6 days, 95% CI 0.0 to 1.1; exploratory)."

## B1. Chùm khổng lồ
- 5 chùm lớn nhất: 36.563 trong 51.131 ca của các ổ dịch (71,5%). Lớn nhất: Đài Nam 2015, 15.752 ca, 197 ngày.
- 31-57% báo động chỉ khớp với chùm từ 1.000 ca.
- Chỉ khớp với ca khởi phát trong 31 ngày gần nhất: đề xuất so với k=n/3 -0,4 [-1,9; 1,1]; quét -3,3 [-4,7; -1,9]; đếm -10,3 [-12,1; -8,6]. Bỏ 5 chùm: độ trễ trung bình đổi không quá 0,2 ngày.
- Tính trung bình theo số ca thì thứ hạng đổi: đếm theo thông báo 19,5; quét 21,2; đề xuất 26,8; đếm theo khởi phát 27,1; k=n/3 27,6; vi cụm 29,8; k=20 37,2. Nên nêu, và nói rõ 5 chùm này chi phối.

EN: "Single linkage chained cases into very large clusters: five clusters held 71.5% of outbreak cases. Rankings by mean delay per outbreak were unchanged when these were excluded or when alarms were matched only to cases with onset in the previous 31 days."

VI: "Cách ghép đơn nối các ca thành những chùm rất lớn: năm chùm chứa 71,5% số ca của các ổ dịch. Thứ hạng theo độ trễ trung bình mỗi ổ không đổi khi bỏ năm chùm này, hoặc khi chỉ khớp báo động với ca khởi phát trong 31 ngày gần nhất."

## B2. Vì sao k-means++ chậm vào mùa vắng
- nb = 0 ở 36,6% số ngày lịch (Đài Nam) và 18,4% (Cao Hùng), nhưng chỉ 27/445 (6,1%) và 9/587 (1,5%) số ngày có ca mới, là những ngày duy nhất được tính điểm.
- 150 ổ dịch cấy mùa vắng, xét ngày quy tắc đếm báo động: K không quá 2 ở 66% số ổ, K = 1 ở 20/150, điểm cụm chứa ổ dịch bằng 0 ở 52/150. Khi nb > 0, ô Voronoi chứa ổ dịch gom khoảng 27-31% (trung vị) mức nền cả thành phố, so với 0,4-4% trong vòng tròn 300 m.
- Đối chứng: giữ tâm k-means++, chỉ quét 150 và 300 m quanh tâm, thì trung vị mùa vắng giảm từ 16 xuống 8 ngày (quét đầy đủ 7); trên năm kiểm tra sớm hơn k=n/3 2,6 ngày [-3,9; -1,2]. Tâm tốt, cách chia vùng mới là vấn đề. Chỉ sửa E mà giữ ô Voronoi thì không đủ (trung vị 10,5 mùa vắng, và kém hơn trên năm kiểm tra).
- Khi nb = 0 (49/150 ổ cấy), mọi cách dựa vào mức nền đều chậm lại: quét 15, đề xuất 13, k=n/3 29 ngày; quy tắc đếm vẫn 8.

VI: "Vào mùa vắng, số ca ít làm k rất nhỏ, nên mỗi ô Voronoi phủ một phần lớn thành phố và số ca kỳ vọng của nó bị thổi lên. Khi giữ nguyên tâm k-means++ nhưng chỉ quét trong 150 và 300 m quanh tâm, độ trễ trung vị giảm từ 16 xuống 8 ngày."

EN: "In quiet periods few cases make k very small, so each Voronoi cell covers a large part of the city and its expected count is inflated. Keeping the k-means++ centres but scanning only 150 and 300 m around them cut the median delay from 16 to 8 days."

## 3.2
Đề xuất vào mùa vắng: trung vị 6,5 ngày, trung bình 7,9. Số 6 là do làm tròn khi in.

## Hình 2
`hinh1_phat_hien_theo_ngay_{vi,en}.{png,pdf}`. Màu: k-means++ k=20 #257de0, k=n/3 #8fc1f5, vi cụm #f47230, đề xuất #6a4ce2, quét #ec4647, đếm #3d3d3d.

Số liệu gốc: `ket_qua_bo_sung.csv`, `ket_qua_noi_khac.csv`, `ket_qua_cay_bo_sung.csv`, `chan_doan_mua_vang.csv`.
