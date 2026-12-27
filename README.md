# Phát hiện sớm ổ dịch sốt xuất huyết: k-means++ và các cách thay thế

Nghiên cứu này so sánh k-means++ với các cách khác để báo động ổ dịch sớm, trên dữ liệu mô phỏng và trên ca sốt xuất huyết thật ở Đài Loan. Phần tiếp theo dùng dự báo nguy cơ để chỉnh độ nhạy của báo động.

## Kết quả chính

**So sánh các cách, ca thật ở Đài Nam và Cao Hùng.** Tham số chọn trên 2002-2014, kiểm tra trên 300 ổ dịch bắt đầu trong 2015-2024. Độ trễ tính từ ca đầu tiên; ổ không phát hiện được, hoặc trễ hơn 60 ngày, tính là 60 ngày trong trung bình.

| Cách làm | Trễ trung bình (ngày) | Phát hiện được | Báo nhầm mỗi thành phố mỗi năm |
|---|---|---|---|
| Đếm cục bộ (*Local count*: từ 4 ca trong 150 m, 14 ngày) | 12,0 | 298/300 | 6,7 |
| Quét Kulldorff (*Full spatial scan* / Kulldorff's spatial scan statistic) | 18,7 | 281/300 | 9,0 |
| Đề xuất: vi cụm + quét (*Micro-clusters + scan*, proposed) | 21,7 | 282/300 | 7,8 |
| k-means++ (k = số ca / 3; *adaptive k = n/3*) | 22,2 | 279/300 | 10,4 |
| Vi cụm có quên (*Micro-clusters only* / decayed micro-clusters) | 33,5 | 220/300 | 7,8 |
| k-means++ (k = 20; *fixed k*) | 41,1 | 154/300 | 15,6 |

- Cách đếm ca đơn giản báo sớm nhất. Phương pháp đề xuất sớm hơn hẳn k-means++ có k cố định, nhưng không sớm hơn quét Kulldorff. Quét Kulldorff sớm hơn trung bình 3,0 ngày, song điều này chưa chắc chắn: khi lấy mẫu lại theo từng thành phố và năm, khoảng tin cậy chứa số 0.
- Phương pháp đề xuất ngang với k-means++ có k = số ca / 3. Kết quả ngang này phụ thuộc cách chọn mức nền; xem bài báo và `3-du-lieu-that/tra-loi-gop-y.md`.

**Ngưỡng 3/4/5 ca theo dự báo nguy cơ.** Ở cùng mức báo nhầm, cách này sớm hơn đếm cố định khoảng 1,6 ngày (khoảng tin cậy 95%: 0,2 đến 2,9). Bằng chứng còn mỏng: gần như toàn bộ ổ dịch nằm trong hai đợt dịch lớn, 2015 và 2023. Nếu so ở cùng số vòng báo động thay vì cùng số lần báo nhầm, nó chậm hơn khoảng 0,6 ngày.

**Việt Nam.** Mới thử dự báo theo tháng trên 62 huyện cũ (địa giới trước 01/7/2025), số liệu 1998-2021. Phần này không chứng minh được việc báo sớm theo ngày.

## Cấu trúc thư mục và tệp

| Đường dẫn | Nội dung |
|---|---|
| `1-bai-bao/` | Bài báo bản nháp tiếng Việt (`Bai-bao_VI.docx`) và tiếng Anh (`Bai-bao_EN.docx`), hình (`hinh/`), trả lời góp ý (`Tra-loi-gop-y.docx`), chuỗi tìm tài liệu (`chuoi-tim-tai-lieu.md`) (*Manuscript drafts EN/VI, figures, reviewer responses & search strings*) |
| `2-ban-nhan-dinh/` | Nhận định ban đầu để chọn hướng (`Chon-huong-thay-the-k-means.docx`). Viết trước khi có dữ liệu thật, nên vài kết luận đã cũ (*Initial scoping memo prior to real-data experiments; some conclusions superseded*) |
| `3-du-lieu-that/` | So sánh trên ca thật ở Đài Loan: dữ liệu, mã (`ma/`), kết quả, đối chiếu với SaTScan (`doi-chieu-satscan/`) (*Taiwan real-data benchmark: data, code, results & SaTScan cross-check*) |
| `4-mo-phong/` | Mô phỏng ở cùng tỷ lệ báo nhầm (`mo-phong-can-bang/`) và thử nghiệm đầu tiên (`thu-nghiem-nhanh-ban-dau/`) (*Matched-false-alarm simulation & early prototype*) |
| `5-web-mo-phong/` | Web mô phỏng, tải về rồi mở `index.html` bằng trình duyệt. Dùng ca giả lập (*Interactive browser simulator with synthetic cases; open `index.html` locally*) |
| `6-du-bao-nguy-co/` | Dự báo nguy cơ và ngưỡng 3/4/5 ca (`dai-loan/`), dự báo theo tháng (`viet-nam/`), dữ liệu ca/thời tiết và nhật ký tìm tài liệu (*Risk forecasting: Taiwan adaptive 3/4/5 threshold & Vietnam monthly district forecast*) |
| `7-notebook-colab/` | Notebook trình bày trên ca thật (`du_bao_o_dich.ipynb`), gói `du_lieu_va_ma.zip` và mã nguồn tạo notebook (`nguon/`) (*Colab showcase notebook & bundled data/code*) |
| `8-tu-lieu-cu/` | Mô phỏng, phụ lục S1 bản cũ và báo cáo k-means trước đó (*Archived earlier k-means reports, simulations & legacy Appendix S1*) |
| `app-du-doan-o-dich/` | Ứng dụng web demo dự đoán ổ dịch sốt xuất huyết trên Windows + SQL Server (TDE, Always Encrypted, bản đồ Leaflet, phân quyền và bộ kiểm thử; xem `HUONG-DAN.md`) (*Windows + SQL Server outbreak prediction demo app with Leaflet map, RBAC, encryption & tests*) |
| `README.md` | Tổng quan nghiên cứu, kết quả chính và hướng dẫn chạy lại (*Project overview, key results & reproduction guide*) |
| `TAI-LIEU-THAM-KHAO.md` | Liên kết tới các bài báo tham khảo về phân cụm (*Reference links on stream, federated, explainable/fair, deep & outlier clustering*) |
| `LICENSE` | Giấy phép mã nguồn mở MIT (*MIT License*) |
| `.gitignore` | Bỏ qua file tạm Python, `.pytest_cache/`, `.ipynb_checkpoints/`, `*.pkl`, `~$*` (*Git ignore rules*) |
| `.gitattributes` | Cấu hình `* -text` để giữ nguyên từng byte, tránh đổi mã băm SHA của các tệp đã khóa trên Windows (*Preserves raw bytes via `* -text` so locked SHA hashes stay unchanged on Windows*) |

## Chạy lại

- **Notebook:** mở `7-notebook-colab/du_bao_o_dich.ipynb` bằng Google Colab, bấm Run all, rồi chọn tệp `du_lieu_va_ma.zip` ở cùng thư mục khi được hỏi. Bảng và hình đã lưu sẵn, nên xem được mà không cần chạy.
- **Từng phần:** xem `README.md` hoặc `GHI-CHU.md` trong thư mục đó. Cần Python 3 với numpy, pandas, scipy, numba, joblib, matplotlib, scikit-learn, pytest.

## Nguồn dữ liệu

| Dữ liệu | Nguồn | Giấy phép |
|---|---|---|
| Ca sốt xuất huyết Đài Loan (đã xử lý) | CDC Đài Loan, [bộ 21025](https://data.gov.tw/en/datasets/21025), qua bản sao [kiang/dengue](https://github.com/kiang/dengue) commit 6ca7d3d9 | Open Government Data License 1.0 |
| Ca và thời tiết theo huyện cũ, Việt Nam | [Gibb và cộng sự 2023](https://doi.org/10.5281/zenodo.10159289) | CC BY 4.0 |
| Thời tiết ERA5 | Copernicus Climate Change Service, qua [Open-Meteo trên AWS](https://registry.opendata.aws/open-meteo/) | CC BY 4.0 |
| Mưa IMERG (chỉ trong `6-du-bao-nguy-co/thoi-tiet`) | NASA, qua bản sao POWER trên AWS | CC BY 4.0 |

Tọa độ ca Đài Loan là tâm khu thống kê nhỏ nhất, không phải địa chỉ nhà.

Đây là kết quả nghiên cứu, chưa dùng để ra quyết định phòng dịch.
