# Đề cương đánh giá trên dữ liệu thật

Viết ngày 25/12/2026, TRƯỚC khi mở tệp dữ liệu. Mọi thay đổi sau đó ghi ở mục "Thay đổi".

## Dữ liệu
- Ca sốt xuất huyết xác định hằng ngày từ 1998, CDC Đài Loan ([bộ 179294](https://data.gov.tw/dataset/179294); thay cho mã cũ 21025 và bản tiếng Anh 73178 đã ngừng niêm yết). Giấy phép: Open Government Data License v1.0.
- Trường dùng: ngày khởi phát, ngày thông báo, tọa độ tâm khu thống kê nhỏ nhất nơi ở, có phải ca nhập cảnh không, số ca.
- Chỉ lấy ca nội địa ở Đài Nam và Cao Hùng. Ca thiếu tọa độ bị loại và được đếm.
- Mỗi ca "đến" hệ thống vào NGÀY THÔNG BÁO, không phải ngày khởi phát, vì trước đó hệ thống chưa biết.

## Ngày bắt đầu ổ dịch
Theo định nghĩa chùm ca của CDC Đài Loan (Hướng dẫn phòng chống sốt xuất huyết, chương 5): hai ca cách nhau không quá 150 m và khởi phát cách nhau không quá 14 ngày thì cùng chùm; ca mới nhập chùm nếu thỏa điều kiện đó với một ca bất kỳ trong chùm.
- Ổ dịch thật: chùm đạt từ 10 ca trở lên. Mốc 10 là lựa chọn của mình, nên chạy lại với 5 và 20.
- Ngày bắt đầu: ngày khởi phát của ca ĐẦU TIÊN trong chùm.
- Nhãn này được tính hồi cứu trên toàn bộ dữ liệu; các phương pháp không được thấy.

## Báo động
- Mỗi ngày, mỗi phương pháp chấm điểm mọi vùng (LLR Poisson); vùng vượt ngưỡng là một báo động có vị trí.
- Bắt đúng: báo động cách một ca đã khởi phát của ổ dịch không quá 500 m, từ ngày bắt đầu đến 31 ngày sau ca cuối (chạy lại với 250 m và 1000 m).
- Báo nhầm: báo động không khớp ổ dịch nào. Các báo nhầm trong vòng 500 m và 14 ngày gộp thành một.
- Độ trễ = ngày báo động đầu tiên trừ ngày bắt đầu. Không bắt được: tính riêng, không bỏ khỏi mẫu.

## So sánh
- k-means++ mỗi ngày (k = 8, 20, và k theo số ca, chọn trên năm chỉnh), vi cụm có quên, vi cụm + quét đa bán kính (đề xuất), quét Kulldorff đầy đủ.
- Thêm mốc đơn giản: đếm số ca trong 150 m, 14 ngày. Nếu mốc này thắng thì phải nói ra.
- Ngưỡng và tham số chọn trên các năm chỉnh, để mọi phương pháp cùng số báo nhầm mỗi năm; báo cáo trên các năm kiểm tra riêng.
- Khoảng tin cậy: bootstrap theo ổ dịch, hiệu số ghép cặp với k-means++.

## Kiểm tra thêm
- Cấy ổ dịch giả lập có ngày bắt đầu biết chắc vào nền dữ liệu thật.

## Thay đổi
Các mục 1 đến 5 ghi sau khi xem số lượng ca và số chùm theo năm, nhưng TRƯỚC khi chạy bất kỳ phương pháp nào.
1. Nguồn tệp: máy chủ od.cdc.gov.tw ngắt kết nối từ môi trường làm việc, nên dùng bản sao công khai trên GitHub kiang/dengue, commit 6ca7d3d9016f9065c0a307956bd8395972669b7e. Bản mới hơn của kho này bị mất tọa độ trước 2022 và thiếu ca.
2. Năm chỉnh 2002-2014, năm kiểm tra 2015-2024, gộp cả hai thành phố. Ổ dịch xếp theo năm bắt đầu.
3. Mức báo nhầm chính: trung bình 12 lần mỗi thành phố mỗi năm trên các năm chỉnh. Cũng báo cáo 6, 24, 52.
4. Tham số chọn trên năm chỉnh theo độ trễ trung bình cắt ở 60 ngày (không bắt được tính 60). Kỳ vọng nền lấy từ các ca trước cửa sổ (365 ngày hoặc toàn bộ quá khứ, chọn trên năm chỉnh), dùng chung cho mọi phương pháp.
5. Mỗi ngày chỉ giữ các vùng không chồng tâm nhau (vùng điểm cao hơn được giữ), áp dụng cho mọi phương pháp. Nhãn phụ để kiểm tra độ bền: đợt ca trong một phường/xã (里), nghỉ trên 31 ngày thì tính đợt mới.
6. Ghi sau khi xem kết quả trên NĂM CHỈNH, trước khi xem năm kiểm tra: nhiều phương pháp chọn giá trị ở mép lưới tham số, nên mở rộng lưới đều cho mọi bên (cửa sổ 56 ngày; nửa đời 28 ngày; k = số ca/3), và cho hai cách quét được chọn bộ bán kính (chỉ 150 m; 150 và 300 m; hoặc cả bốn mức 150-1200 m). Sau bước này khóa tham số rồi mới xem năm kiểm tra.
7. Tham số khóa trước khi xem năm kiểm tra (nền 365 ngày): k-means++ k cố định 20, cửa sổ 7 ngày; k-means++ k = số ca/3, cửa sổ 28 ngày; vi cụm 300 m, nửa đời 28 ngày; đề xuất: vi cụm 75 m, nửa đời 28 ngày, quét nhiều bán kính; quét Kulldorff cửa sổ 28 ngày; đếm cục bộ: từ 4 ca trong 150 m, 14 ngày.
8. Bộ bán kính được chọn cho cả đề xuất và quét Kulldorff là 150 và 300 m.

## Phân tích bổ sung (25/12/2026, SAU khi đã xem kết quả năm kiểm tra)
Làm theo góp ý phản biện. Kết quả chính ở trên giữ nguyên; các mục dưới là phân tích thêm và phải gọi đúng tên như vậy trong bài. (28/12/2026: đánh lại số từ 8-13 thành 9-14 vì trùng số 8 với phần trên; nội dung không đổi.)
9. Đếm cục bộ với cửa sổ 14 ngày tính theo ngày thông báo, để xem lợi thế của cách đếm có đến từ việc lọc theo ngày khởi phát không.
10. Bỏ khử trùng lặp theo bán kính cho mọi phương pháp.
11. Cho mức nền của mọi phương pháp cửa sổ 28 ngày kết thúc ở cùng một mốc (trước 28, 42 hoặc 56 ngày). Trong kết quả chính, vi cụm và đề xuất dùng 56 ngày, còn quét Kulldorff và k-means++ k=n/3 dùng 28 ngày. Đây là bất đối xứng do cài đặt, chưa được khai báo từ đầu.
12. Khớp báo động chỉ với ca khởi phát trong 31 ngày gần nhất, để giảm ảnh hưởng của các chùm nối dài nhiều tháng.
13. Kiểm tra trên dữ liệu chưa từng dùng: các huyện, thành phố khác ngoài Đài Nam và Cao Hùng, 2002-2024. Viết trước khi chạy, mới chỉ xem số ổ dịch (36 ổ từ 10 ca, 93 ổ từ 5 ca). Ngưỡng và tham số giữ nguyên từ năm chỉnh của Đài Nam và Cao Hùng, không chỉnh lại. So sánh chính: đề xuất với mức nền kết thúc trước 28 ngày và 42 ngày so với k-means++ k=n/3, quét Kulldorff và hai cách đếm.
14. Tách nguyên nhân: k-means++ k=n/3 với kỳ vọng chỉ đếm trong bán kính của cụm; quét 150 và 300 m tại tâm k-means++; và cho phương pháp đề xuất đếm ca mới và ca nền theo cùng một kiểu. Với các huyện ở mục 13, sau khi thấy số báo nhầm quá lệch nhau thì chạy thêm bản khớp số báo nhầm; bản này không có trong kế hoạch.

## Phân tích bổ sung (28/12/2026, SAU khi đã xem kết quả năm kiểm tra)
15. So K-Means thường (chọn tâm ban đầu ngẫu nhiên) với K-Means++ ở hai thiết lập đã khóa: k = 20 và k = số ca/3. Chỉ đổi bước chọn tâm ban đầu; ngưỡng vẫn chọn trên 2002-2014. Mỗi cách chạy ba lần với số ngẫu nhiên khác nhau. Kết quả: `ket_qua_kmeans_thuong.csv`.
