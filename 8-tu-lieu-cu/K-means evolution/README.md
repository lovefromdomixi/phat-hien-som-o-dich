# Nghiên cứu Tiến hóa K-Means & K-Means++ (Streaming · Federated · Outliers · XAI · Fairness · Deep)

Thư mục dự án tổng hợp, kiểm toán và trực quan hóa **25 công bố khoa học (2003–2026)** xoay quanh mở rộng thuật toán K-Means và K-Means++.

## Cấu trúc Tệp Sản phẩm

| Tệp | Mô tả |
|:---|:---|
| [`Bao_cao_Nghien_cuu_Mo_rong_KMeans.md`](Bao_cao_Nghien_cuu_Mo_rong_KMeans.md) | Báo cáo nghiên cứu tổng hợp chi tiết bằng Tiếng Việt học thuật: trực giác hình học, toán học, bảng đối chứng xác minh (`[Full-PDF Verified]` vs `[Metadata & Abstract Verified via Web]`), kiểm toán lỗi bản cũ và đề xuất kiến trúc **FedDenStream-DP**. |
| [`Bao_cao_Nghien_cuu_Mo_rong_KMeans.tex`](Bao_cao_Nghien_cuu_Mo_rong_KMeans.tex) | Mã nguồn bài báo LaTeX chuẩn học thuật (`T5` Tiếng Việt + `amsmath`/`booktabs`), liên kết trực tiếp 6 biểu đồ độ phân giải cao trong `figures/`. |
| [`Mo_phong_Mo_rong_KMeans.html`](Mo_phong_Mo_rong_KMeans.html) | Phòng thí nghiệm mô phỏng tương tác **100% ngoại tuyến (Zero-CDN)** gồm 6 module: K-Means vs K-Means++ (`D²` & Monte Carlo), Streaming (`DenStream`, `CluStream`, `StreamKM++` Coreset Tree & Dynamic $K$), Federated (`DP-FedC` NMF + `k-FED` One-Shot), `k-means--` (khởi tạo công bằng), `IMM/ExKMC`, `Fairlets/Clusterlets`, `DEC/IDEC/DECS` và bảng lọc 25 tài liệu. |
| [`Thuyet_trinh_Mo_rong_KMeans.pptx`](Thuyet_trinh_Mo_rong_KMeans.pptx) | Bộ 14 slide thuyết trình học thuật kèm ghi chú diễn giả (`speaker notes`) và 6 biểu đồ trích xuất từ số liệu gốc. |
| `figures/fig1..fig6_*.png` | 6 biểu đồ khoa học 240 DPI dựng bằng `matplotlib` từ số liệu kiểm chứng trực tiếp trong các bài báo gốc. |
