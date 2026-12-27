# Tổng hợp Nghiên cứu & Phân tích Chuyên sâu: Sự Tiến hóa của K-Means và K-Means++ hướng tới Dữ liệu Luồng, Học Liên bang Bảo mật và Các Mở rộng Hiện đại

> **Mục tiêu tài liệu:** Báo cáo này hệ thống hóa 25 tài liệu học thuật (17 bài báo toàn văn PDF, 7 công bố bổ sung được xác minh qua siêu dữ liệu/tóm tắt học thuật và 1 bài nền tảng K-Means++ 2007) xoay quanh lộ trình mở rộng thuật toán **K-Means** và **K-Means++**, với trọng tâm kép vào **(1) Gom cụm Dữ liệu Luồng (Concept Drift & Số cụm $K$ biến thiên/chưa biết)** và **(2) Gom cụm Liên bang (Non-IID & Bảo mật Vi phân DP/LDP)**, đồng thời tích hợp **Kháng ngoại lệ (`k-means--`)**, **Khả năng diễn giải (`IMM`, `ExKMC`)**, **Công bằng thuật toán (`Fairlets`, `Fair Clustering`, `Clusterlets`)** và **Biểu diễn sâu (`DEC`, `IDEC`, `DECS`)**.
>
> **Quy ước minh bạch nguồn (Provenance Tagging):**
> - `[Full-PDF Verified]`: Đọc trực tiếp toàn văn PDF từ kho `E:\Thu nghiem\Tai lieu`. Mọi phương trình, định lý, cận sai số và số liệu bảng thực nghiệm đều đối chiếu trực tiếp từ bản in gốc.
> - `[Metadata & Abstract Verified via Web]`: Tài liệu nằm trong danh sách thiếu (`các tài liệu bị thiếu.txt`) hoặc bài nền kinh điển được xác minh tác giả, hội nghị/tạp chí, năm xuất bản, cơ chế lõi và độ phức tạp qua tra cứu học thuật trực tuyến; không bịa đặt số liệu bảng chi tiết khi chưa có toàn văn PDF.

---

## Tóm tắt Điều hành (Executive Summary)

**K-Means** và biến thể khởi tạo xác suất **K-Means++** (`Arthur & Vassilvitskii, SODA 2007`) đặt nền móng cho phân cụm dựa trên tâm cụm (centroid-based clustering) nhờ độ phức tạp tuyến tính theo số mẫu và khả năng đảm bảo cận kỳ vọng $O(\log k)$-cạnh tranh so với nghiệm tối ưu toàn cục tĩnh. Tuy nhiên, trong các hệ thống trí tuệ nhân tạo hiện đại (luồng cảm biến IoT liên tục, mạng bệnh viện/ngân hàng không chia sẻ dữ liệu thô, hệ thống cần giải thích quyết định và không phân biệt đối xử), K-Means++ vẫn vấp phải **7 rào cản cấu trúc** không thể khắc phục chỉ bằng khởi tạo tốt hơn:

1. **Giả định dữ liệu tĩnh nằm gọn trong RAM & đa lượt quét** $\rightarrow$ thất bại trước dữ liệu luồng vô hạn (Data Streams).
2. **Đóng băng số cụm $K$ biết trước & không chống chọi được Concept Drift** $\rightarrow$ thất bại khi cụm dịch chuyển, tách/nhập hoặc xuất hiện mới theo thời gian.
3. **Yêu cầu gom toàn bộ dữ liệu về một máy chủ tập trung** $\rightarrow$ vi phạm quy định riêng tư (GDPR/HIPAA) và đổ vỡ dưới phân phối **Non-IID** giữa các thiết bị.
4. **Nhạy cảm bình phương với điểm ngoại lệ (Breakdown Point $= 0$)** $\rightarrow$ một vài nhiễu cực xa đủ kéo lệch toàn bộ tâm cụm.
5. **Ranh giới Voronoi đa chiều mờ đục** $\rightarrow$ không sinh ra tập luật quyết định đơn biến dễ hiểu cho chuyên gia miền.
6. **Vô cảm với công bằng nhóm (Colorblindness)** $\rightarrow$ có thể dồn toàn bộ nhóm thiểu số vào một cụm hoặc tạo tỷ lệ đại diện lệch chuẩn.
7. **Khoảng cách Euclidean trên không gian đặc trưng thô tuyến tính** $\rightarrow$ suy giảm mạnh trên ảnh, chuỗi hoặc đa tạp phi tuyến.

Báo cáo trình bày theo lối **"Trực giác Tư duy $\rightarrow$ Hình thức hóa Toán học $\rightarrow$ Thuật toán & Độ phức tạp $\rightarrow$ Thực nghiệm Đối chứng $\rightarrow$ Giới hạn Mở"**, giúp người đọc nắm vững bản chất hình học trước khi đi sâu vào chứng minh, đồng thời **kiểm toán (audit)** và sửa triệt để 5 sai lệch học thuật/lập trình từng tồn tại trong bản mô phỏng HTML phác thảo trước đó.

---

## Danh mục Kiểm chứng Tài liệu Gốc (Provenance Registry)

### A. 17 Tài liệu Toàn văn (`[Full-PDF Verified]`)

| TT | Ký hiệu / Thuật toán | Tác giả & Nguồn xuất bản | Nhánh | Đóng góp Kỹ thuật Cốt lõi |
|---:|:---|:---|:---|:---|
| 1 | **CluStream** | Aggarwal, Han, Wang & Yu (`VLDB 2003`) | Streaming | Tách pha Online–Offline; Vector thống kê Micro-Cluster ($2d+3$); Khung thời gian kim tự tháp (Pyramidal Time Frame). |
| 2 | **DenStream** | Cao, Ester, Qian & Zhou (`SDM 2006`) | Streaming | Cửa sổ suy giảm $2^{-\lambda t}$; Tách `p-micro-cluster` và `o-micro-cluster` (`outlier-buffer`); Offline DBSCAN tự do hình dạng & $K$. |
| 3 | **StreamKM++** | Ackermann, Lammersen, Märtens, Raupach, Sohler & Swierkot (`ACM JEA 2012`) | Streaming | $(k, 6\epsilon)$-Coreset bằng **Coreset Tree** + **Merge-and-Reduce** ($\lceil \log_2(n/m)+2\rceil$ bucket). |
| 4 | **Temporal Silhouette (TS)** | Iglesias Vázquez & Zseby (`Machine Learning 2024`, online `11/2023`) | Streaming Eval | Bộ chỉ số nội tại `TS` đánh giá chất lượng gom cụm luồng dưới 4 kiểu Concept Drift & Temporal Outliers (197/200 khớp GT). |
| 5 | **River** | Montiel et al. (`JMLR 2021`) | Stream Infra | Thư viện Python cho học máy luồng (`learn_one`, `predict_one`, dict 1D), hợp nhất `creme` & `scikit-multiflow`. |
| 6 | **CapyMOA** | Gomes et al. (`arXiv:2502.07432v1, 2025`) | Stream Infra | API Python hiệu năng cao bọc engine Java `MOA` + `PyTorch`, hỗ trợ `DriftStream`, phân biệt *future-window* vs *current-window* eval. |
| 7 | **k-FED** | Dennis, Li & Smith (`ICML 2021`, PMLR 139) | Federated | Gom cụm liên bang **một lượt (one-shot)** tận dụng tính dị biệt Non-IID ($k' \le \sqrt{k}$) + Farthest-First Traversal; chịu lỗi rớt mạng. |
| 8 | **DP-FedC** | Li, Wang, Chi & Quek (`arXiv:2301.00955v3, 2023`) | Federated + DP | Thư giãn k-means thành **NMF mềm** ($H_i \ge 0$ + phạt thưa $\rho$); Lấy mẫu con **Privacy Amplification**; hội tụ $O(1/\sqrt{R})$ dưới Non-IID. |
| 9 | **Adaptive-Harmony (LDP-FL)** | Zhao, Yang, Zheng, Feng & Matwin (`Preprint 2022`) | LDP + Comm | Nhiễu hóa $\epsilon$-LDP chỉ truyền **1 bit / 1 tọa độ mỗi lớp** không chệch + Parameter Shuffling chống truy vết client (>40% nhanh hơn LDP-FL). |
| 10 | **Fairlets** | Chierichetti, Kumar, Lattanzi & Vassilvitskii (`NIPS 2017`) | Fairness | Tiền xử lý thành cụm nhỏ cân bằng tối thiểu (*fairlets*) bằng cặp ghép / Min-Cost Flow trước khi chạy $k$-center / $k$-median. |
| 11 | **Fair $(k,p)$-Clustering** | Bera, Chakrabarty, Flores & Negahbani (`NeurIPS 2019`) | Fairness | Mở rộng đa nhóm chồng lấn $(\alpha_i, \beta_i)$ và chuẩn $\ell_p$ (gồm $k$-means); giải LP + làm tròn lặp với cận xấp xỉ $(\rho+2)$ và sai số cộng tính $\le 4\Delta + 3$. |
| 12 | **Clusterlets** | Setzu & Guidotti (`arXiv:2505.06259v1, 2025`) | Fairness | Đảo quy trình Fairlets: gom cụm đơn sắc thuần nhất theo từng nhóm bảo vệ trước, rồi ghép qua Pinball/Centroid Matchers. |
| 13 | **IMM** | Dasgupta, Frost, Moshkovitz & Rashtchian (`ICML 2020`) | Explainable | Cây ngưỡng nhị phân $k$ lá cắt trực giao 1 biến tối thiểu hóa *mistakes*; bảo chứng $O(k)$ cho $k$-medians và $O(k^2)$ cho $k$-means. |
| 14 | **ExKMC** | Frost, Moshkovitz & Rashtchian (`arXiv:2006.02399v2, 2020`) | Explainable | Mở rộng cây IMM từ $k$ lên $k' > k$ lá theo tham lam cực tiểu **Surrogate Cost**; $2k\text{–}4k$ lá đạt sát 1–2% so với $k$-means tự do. |
| 15 | **DEC** | Xie, Girshick & Farhadi (`ICML 2016`) | Deep Emb. | Stacked Denoising Autoencoder + khớp phân phối Student-$t$ ($Q$) với phân phối đích sắc nét hóa ($P$) qua $\text{KL}(P\|Q)$; chọn $K$ qua đường cong $G$. |
| 16 | **IDEC** | Guo, Gao, Liu & Yin (`IJCAI 2017`) | Deep Emb. | Giữ lại bộ giải mã (Decoder) & mất mát tái tạo $L_r$ trong khi tinh chỉnh $L_c$ ($L = L_r + \gamma L_c, \gamma=0.1$) để tránh sụp đổ đa tạp cục bộ. |
| 17 | **DECS** | Cheng, Li, Wang & Qian (`IJCAI 2024`) | Deep Emb. | Loại bỏ hoàn toàn giả nhãn nhân tạo $P$; tối ưu theo **Độ ổn định Mẫu (Sample Stability)** $O(kn)$ với hàm xác định ngưỡng Otsu và chặn Lipschitz. |

### B. 7 Tài liệu Bổ sung & Bài Nền (`[Metadata & Abstract Verified via Web]`)

| TT | Tên công bố (kèm hiệu đính tên trong `các tài liệu bị thiếu.txt`) | Tác giả & Nguồn xác minh | Vai trò trong Khung Tổng hợp |
|---:|:---|:---|:---|
| 18 | **K-Means++**: *The Advantages of Careful Seeding* | David Arthur & Sergei Vassilvitskii (`ACM-SIAM SODA 2007`, pp. 1027–1035) | Cơ sở khởi tạo xác suất $D(x)^2$ đạt $O(\log k)$-cạnh tranh; điểm xuất phát chung của đề tài. |
| 19 | **SDOstreamclust**: *Stream Clustering Robust to Concept Drift* | Félix Iglesias, Simon Konzett, Tanja Zseby & Albert Bifet (`IJCNN 2025`, DOI `10.1109/IJCNN64981.2025.11227664`) | Gom cụm luồng dựa trên *Sparse Data Observers*, phi lồi, nhẹ, kháng nhiễu và tự thích ứng trôi khái niệm (khắc phục nhầm lẫn với bài #4). |
| 20 | **The ClusTree**: *Indexing micro-clusters for anytime stream mining* | Philipp Kranen, Ira Assent, Corinna Baldauf & Thomas Seidl (`KAIS 2010/2011`, 29(2):249–272) | Chỉ mục cây vi cụm phân cấp hỗ trợ gom cụm luồng **anytime** khi tốc độ luồng biến động đột ngột. |
| 21 | **Beyond Predefined Clusters**: *A Comprehensive Review of Clustering Methods for Unknown Numbers of Clusters* | Nazila Pourhaji Aghayengejeh, Mohammad Ali Balafar, Jafar Tanha & M. Alper Selver (`IEEE TKDE`, 38(7):4121–4138, 2026) | Phân loại toàn diện các chiến lược ước lượng/tự động tìm $K$: mật độ, Bayes phi tham số (DPMM), đồ thị/phổ, không gian con và học sâu. |
| 22 | **PPFC-GAN / GAN-FC**: *Privacy-preserved federated clustering with Non-IID data via GANs* | Jianzhe Zhao, Wenji Wang, Jiabao Wang, Song-Yang Zhang, Zhelin Fan & Stan Matwin (`J. Supercomputing`, 81(4), 2025; liên hệ dòng `PPFC-GAN` của Yan et al.) | Khắc phục Non-IID nặng bằng việc mỗi client huấn luyện GAN cục bộ, tải mẫu tổng hợp thay cho dữ liệu thô để máy chủ gom cụm sâu. |
| 23 | **Cross-device FL Time Series IoT**: *Cross-device privacy preservation time series clustering in IoT networks space with federated learning algorithm* | Suhail Ahmed Rajpar, Hong-Song Chen, Aliyu Ashiru (`Int. J. Machine Learning and Cybernetics`, 2026) | Gom cụm chuỗi thời gian trên mạng IoT đa thiết bị tài nguyên hạn chế mà không lộ dữ liệu cảm biến thô. |
| 24 | **Federated Clustering Survey**: *Federated Clustering: An Overview of Algorithm Evolution and Research Prospects* | Shifei Ding, Chao Li, Lili Guo & Qiang Yang (`IEEE TPAMI`, 48:12816–12835, 2026) | Tổng quan phân loại ngang/dọc & biểu diễn sâu; xác định các bài toán mở về Non-IID cực đoan, truyền thông và **gom cụm liên bang động**. |
| 25 | **k-means--**: *A Unified Approach to Clustering and Outlier Detection* *(gõ nhầm thành `k-mean++-` trong danh sách thiếu)* | Sanjay Chawla & Aristides Gionis (`SIAM SDM 2013`) | Thống nhất tối ưu $k$ tâm cụm và loại đồng thời $l$ điểm ngoại lệ xa nhất trong cùng hàm mục tiêu; mở rộng sang Bregman divergences. |

---

## Phần I: Nền tảng K-Means $\rightarrow$ K-Means++ và Giải phẫu 7 Giới hạn Cốt lõi

### 1.1 Trực giác hình học & Toán học của K-Means và K-Means++

Cho tập dữ liệu $X = \{x_1, \dots, x_n\} \subset \mathbb{R}^d$ và số cụm định trước $k \in \mathbb{N}^+$. Bài toán K-Means đi tìm tập tâm $C = \{c_1, \dots, c_k\} \subset \mathbb{R}^d$ cực tiểu hóa **Tổng bình phương sai số nội cụm (WCSS / Potential $\phi$)**:
$$\phi(X, C) = \sum_{x \in X} \min_{c \in C} \|x - c\|_2^2$$

**Vì sao Lloyd K-Means đơn giản nhưng hay thất bại?**  
Thuật toán Lloyd (1957/1982) xen kẽ hai bước: (1) gán mỗi điểm vào tâm gần nhất (chia không gian thành các **ô Voronoi**), và (2) dời mỗi tâm về trung bình cộng của ô đó. Dù mỗi bước đều làm $\phi$ giảm đơn điệu và chắc chắn hội tụ, hàm $\phi$ là **không lồi (non-convex)** và có rất nhiều **cực tiểu địa phương (local minima)**. Nếu khởi tạo ngẫu nhiên đồng đều ($1/n$) vô tình thả 2 tâm vào cùng 1 đám đông và bỏ trống 1 đám ở xa, thuật toán thường bị "kẹt chết" không thể tự nhảy sang cụm bị bỏ quên — sai số có thể tệ gấp $\Omega(n)$ hoặc tùy ý lần nghiệm tối ưu $\phi_{\text{OPT}}$.

**Cách K-Means++ khắc phục đúng bài toán Khởi tạo (`Arthur & Vassilvitskii, SODA 2007` `[Metadata & Abstract Verified via Web]`):**  
Thay vì rải $k$ tâm ngẫu nhiên cùng lúc, K-Means++ chọn tuần tự từng tâm:
1. Chọn tâm đầu tiên $c_1$ ngẫu nhiên đồng đều trong $X$.
2. Với mỗi điểm $x \in X$, tính bình phương khoảng cách tới tâm gần nhất hiện có: $D(x)^2 = \min_{c \in C_{\text{hiện tại}}} \|x - c\|_2^2$.
3. Chọn tâm kế tiếp $x' \in X$ với xác suất tỷ lệ với $D(x')^2$:
$$P(\text{chọn } x') = \frac{D(x')^2}{\sum_{x \in X} D(x)^2}$$
4. Lặp lại cho tới đủ $k$ tâm, sau đó mới chạy Lloyd.

*Ý nghĩa trực giác:* Bình phương khoảng cách $D(x)^2$ đóng vai trò như một **"trọng lực ngược"**: vùng nào càng xa mọi tâm đã chọn (tức vùng bị bỏ quên), bình phương khoảng cách càng phình to theo cấp số nhân, hút tâm mới tiếp theo rơi trúng vào đó. Về mặt lý thuyết, K-Means++ bảo chứng cận kỳ vọng:
$$\mathbb{E}[\phi_{\text{K-Means++}}] \le 8(\ln k + 2)\,\phi_{\text{OPT}}$$
tức là **$O(\log k)$-cạnh tranh** so với nghiệm toàn cục tốt nhất mà không cần chạy thử hàng nghìn lần.

### 1.2 Tại sao phải tiến hóa xa hơn K-Means++? (7 Khuyết điểm Cấu trúc)

Mặc dù giải quyết tốt bẫy cực tiểu địa phương ở pha khởi tạo, K-Means++ vẫn mang nguyên 7 giới hạn bản chất của mô hình K-Means tĩnh:

| Hạn chế | Nguyên nhân cốt lõi trong K-Means++ | Hệ quả thực tế | Hướng tiến hóa tương ứng |
|:---|:---|:---|:---|
| **1. Tĩnh & Tốn RAM** | Pha chọn $D^2$ và Lloyd phải quét lặp nhiều lượt qua toàn bộ $X$ ở $O(nkd \cdot I)$. | Không thể chạy khi dữ liệu đến liên tục vô tận ($n \to \infty$) trên thiết bị giới hạn bộ nhớ. | `CluStream`, `StreamKM++`, `ClusTree` |
| **2. Mù trước Concept Drift & Cố định $K$** | Giả sử phân phối dữ liệu cố định và biết trước đúng $k$. | Cụm cũ phai mờ vẫn kéo giữ tâm; cụm mới xuất hiện không được tách; không biết $K(t)$ đang tăng hay giảm. | `DenStream`, `Temporal Silhouette`, `SDOstreamclust`, `Beyond Predefined K` |
| **3. Tập trung hóa & Thất bại trước Non-IID** | Cần truy cập mọi vector $x_i$ tại một điểm xử lý trung tâm. | Bị cấm trong y tế/tài chính (GDPR, HIPAA); gộp trung bình ngây thơ bị vỡ cấu trúc khi các nút có phân phối lệch (**Non-IID**). | `k-FED`, `DP-FedC`, `Adaptive-Harmony`, `GAN-FC` |
| **4. Điểm gãy 0 trước Ngoại lệ** | Tâm cụm là trung bình cộng $\frac{1}{|C_j|}\sum x$; mất mát tăng theo bình phương $\|x-c\|^2$. | Chỉ 1 điểm nhiễu đặt đủ xa có thể kéo tâm cụm trôi ra khoảng không vô nghĩa. | `k-means--` (ngoại lệ toàn cục), `DenStream o-MC` |
| **5. Hộp đen Hình học** | Ranh giới quyết định là siêu phẳng Voronoi kết hợp cả $d$ chiều cùng lúc. | Chuyên gia miền không trả lời được *"Tại sao bệnh nhân này thuộc cụm Rủi ro cao?"*. | `IMM`, `ExKMC` (cây ngưỡng trục đơn) |
| **6. Thiếu Công bằng Nhóm** | Chỉ tối ưu khoảng cách không gian, bỏ qua thuộc tính nhạy cảm (giới tính, chủng tộc). | Dễ tạo ra cụm thuần một nhóm (balance = 0), gây bất bình đẳng phân bổ nguồn lực. | `Fairlets`, `Fair (k,p)-Clustering`, `Clusterlets` |
| **7. Giả định Euclidean Hình cầu** | Chỉ đo $\|x-c\|_2^2$ trong không gian thô, cụm mặc định là hình cầu kích thước tương đồng. | Thất bại trên dữ liệu phi tuyến, ảnh có cấu trúc đa tạp phức tạp. | `DEC`, `IDEC`, `DECS` |

---

## Phần II (Trọng tâm 1): Gom cụm Dữ liệu Luồng — Concept Drift & Số cụm $K$ Biến Thiên

Để hiểu sâu nhánh này mà không bị rối giữa hàng loạt thuật toán, hãy giữ **3 câu hỏi xuyên suốt** trong đầu:
1. **Cách nén dữ liệu:** Giữ lại thống kê gọn gì thay vì lưu vô hạn từng điểm? (*Micro-clusters*, *Coresets*, *Data Observers*).
2. **Cách quên quá khứ:** Làm sao vứt bỏ thông tin lỗi thời khi dữ liệu trôi khái niệm? (*Landmark*, *Pyramidal Window*, *Exponential Damping $2^{-\lambda t}$*).
3. **Cách quyết định cụm cuối & $K$:** Có cần biết trước $K$ không, và có phát hiện được cụm méo/phi lồi không?

### 2.1 CluStream (`Aggarwal, Han, Wang & Yu, VLDB 2003`) `[Full-PDF Verified]`

**Tư duy đột phá:** Tách bài toán thành **2 pha độc lập (Online–Offline)**:
- **Pha Online (tốc độ cao):** Không bao giờ đợi người dùng hỏi mới chạy $k$-means; liên tục duy trì $q$ **vi cụm (micro-clusters)** cực kỳ gọn nhẹ trong RAM ($q \gg k$, thực nghiệm cho thấy tỷ lệ $q/k \approx 10$ ổn định SSQ).
- **Pha Offline (theo yêu cầu người dùng):** Người dùng chọn bất kỳ cửa sổ thời gian quá khứ $[t_c - h, t_c]$ nào; hệ thống trừ hai ảnh chụp vi cụm để lấy thống kê thuần của riêng đoạn thời gian đó, rồi chạy *Weighted K-Means* trên $q$ vi cụm thay vì trên hàng triệu điểm gốc.

**Toán học của Vi cụm (Micro-Cluster Feature Tuple — CFT):**  
Một vi cụm chứa $n$ điểm $x_{i_1}, \dots, x_{i_n}$ tại các thời điểm $T_{i_1}, \dots, T_{i_n}$ được tóm tắt bằng đúng vector độ dài $2d + 3$:
$$\text{CFT} = \big(\overline{CF2^x},\ \overline{CF1^x},\ CF2^t,\ CF1^t,\ n\big)$$
trong đó $\overline{CF1^x}[p] = \sum_{j=1}^n x_{i_j}[p]$, $\overline{CF2^x}[p] = \sum_{j=1}^n (x_{i_j}[p])^2$, còn $CF1^t, CF2^t$ là tổng và tổng bình phương dấu thời gian.  
*Vì sao cực kỳ thông minh?* Vì tính chất **cộng tính (additivity)**:
- Khi hấp thụ 1 điểm mới $x$: chỉ việc cộng thẳng vào tổng!
- Tâm hình học chính là $\mu = \frac{\overline{CF1^x}}{n}$ và độ lệch chuẩn bán kính là $\text{RMSD} = \sqrt{\frac{\sum_{p=1}^d CF2^x[p]}{n} - \sum_{p=1}^d \left(\frac{CF1^x[p]}{n}\right)^2}$.
- Khi muốn xem dữ liệu chỉ riêng trong cửa sổ $[t_c - h, t_c]$: lấy $\text{CFT}(t_c) - \text{CFT}(t_c - h)$!

**Khung Thời gian Kim tự tháp (Pyramidal Time Frame):**  
Nếu lưu snapshot mỗi giây, ổ đĩa sẽ nổ tung; nếu lưu thưa quá, truy vấn cửa sổ gần sẽ mất độ chính xác. CluStream chia các snapshot thành bậc $l$ (gắn với $2^l$ hoặc $\alpha^l$ đơn vị thời gian): bậc càng nhỏ (gần hiện tại) giữ mật độ cao hơn, tối đa giữ $\alpha^l + 1$ snapshot mỗi bậc $\implies$ tổng số snapshot sau $T$ bước chỉ là $O\big((\alpha^l + 1)\log_\alpha(T)\big)$.  
Với $\alpha = 2, l = 1$: đảm bảo xấp xỉ mọi horizon $h$ với sai số $\le \big(1 + 1/\alpha^{l-1}\big)h = 2h$, chỉ tốn **~95 snapshot cho dữ liệu chạy liên tục 100 năm**; nâng lên $l=10$ giảm sai số còn **0.2%** với ~32,343 snapshot.

**Cơ chế hấp thụ & xử lý nhiễu (kèm số liệu gốc Table 2):**  
Khởi tạo $q$ vi cụm bằng $k$-means trên `InitNumber = 2000` điểm đầu. Điểm mới đến được thử hấp thụ nếu khoảng cách tới tâm gần nhất $\le t \cdot \text{RMSD}$ (với phân phối Gauss, $t=2$ bao phủ $>95\%$ điểm hợp lệ). Nếu vượt ranh giới: mở vi cụm mới bằng cách xóa vi cụm "chết" (có **relevance stamp** = phân vị thời gian thứ $m/(2n)$ theo giả định phân phối chuẩn $< \delta = 512$) hoặc gộp hai vi cụm gần nhất.
- **Bảng 2 gốc (p. 11) — Tỷ lệ điểm bị xếp ngoại lệ (Exception %) theo hệ số $t$:**

| Hệ số ranh giới $t$ | $t=1$ | $t=2$ | $t=4$ | $t=6$ | $t=8$ |
|:---|---:|---:|---:|---:|---:|
| **Network Intrusion (%)** | 14.85% | 1.62% | 0.176% | 0.0144% | 0.0085% |
| **Charitable Donation (%)** | 11.18% | 0.12% | 0.0074% | 0.0021% | 0.0021% |

*Điểm yếu cốt tử của CluStream:* Pha offline vẫn chạy *weighted $k$-means*, do đó **(1) vẫn phải biết trước $k$** và áp đặt cụm hình cầu; **(2) không có cách ly thực sự cho nhiễu**, nên nếu không đủ `InitNumber` hoặc nhiễu rơi vào giữa các cụm cũ hay tạo vi cụm ma, độ tinh khiết sụt thảm hại (tụt xuống ~42% tại 5% nhiễu trong thực nghiệm DenStream!).

---

### 2.2 DenStream (`Cao, Ester, Qian & Zhou, SDM 2006`) `[Full-PDF Verified]`

**Tư duy đột phá:** Giải quyết đồng thời 3 nhược điểm của CluStream: **(1) Tự động phát hiện số cụm $K(t)$ không cần biết trước**, **(2) Bắt cụm hình dạng bất kỳ (non-convex)**, và **(3) Cách ly triệt để nhiễu bằng bộ đệm ngoại lệ (outlier-buffer)**.

**Toán học Cửa sổ Suy giảm Hàm mũ (Damped Window):**  
Mỗi điểm dữ liệu sinh ra ở thời điểm $T_i$ có trọng số giảm dần theo thời gian hiện tại $t$:
$$f(t - T_i) = 2^{-\lambda (t - T_i)}, \quad (\lambda > 0)$$
Nếu tốc độ dòng dữ liệu là $v$ điểm/đơn vị thời gian, tổng trọng số toàn dòng hội tụ về hằng số hữu hạn $W = \frac{v}{1 - 2^{-\lambda}}$, giúp các cụm cũ tự "bay hơi" theo Concept Drift mà không cần lưu lịch sử vô hạn.

**Kiến trúc Hai Tầng Vi Cụm:**
1. **`p-micro-cluster` (Vi cụm Tiềm năng — Potential):** Lưu $\{CF1, CF2, w\}$ thỏa mãn đồng thời mật độ cao $w \ge \beta \mu$ và bán kính nén chặt $r \le \epsilon$. Chỉ các `p-MC` mới tham gia pha phân cụm cuối.
2. **`o-micro-cluster` (Vi cụm Ngoại lệ — Outlier Buffer):** Lưu $\{CF1, CF2, w, t_o\}$ (trong đó $t_o$ là thời điểm tạo) cho các vùng mật độ thấp $w < \beta \mu$. Điểm mới hoặc nhiễu đơn lẻ nằm đây: nếu đủ nhiều điểm cùng rơi vào, $w$ vượt $\beta\mu$ và `o-MC` **thăng hạng** lên `p-MC` (chính là cơ chế sinh cụm mới khi $K(t)$ tăng!). Ngược lại, nếu lâu không được nuôi, nó tự suy giảm và bị **xóa sổ**.

**Định lý Chặn Bộ nhớ Khắt khe (Lemma 4.1, 4.2, Theorem 4.1):**  
Để không phải quét toàn bộ bộ nhớ mỗi miligiây, DenStream chỉ kiểm tra cắt tỉa theo chu kỳ:
$$T_p = \left\lceil \frac{1}{\lambda} \log_2\left(\frac{\beta\mu}{\beta\mu - 1}\right) \right\rceil$$
Một `o-MC` sinh ra tại $t_o$ muốn sống sót tới thời điểm hiện tại $t_c$ bắt buộc phải có trọng số lớn hơn **chặn dưới lý thuyết**:
$$\xi(t_c, t_o) = \frac{2^{-\lambda(t_c - t_o + T_p)} - 1}{2^{-\lambda T_p} - 1}$$
Nếu $w < \xi(t_c, t_o)$, chứng minh toán học khẳng định `o-MC` đó *không thể nào* hồi sinh thành cụm hợp lệ trong tương lai nếu không có dòng mới đổ vào $\implies$ xóa an toàn! Nhờ đó tổng số `o-MC` được chặn trên ở mức $O\big(\frac{v}{\lambda}\log(\frac{\beta\mu}{\beta\mu-1})\log T\big)$.

**Pha Offline & Thực nghiệm Đối chứng (pp. 9–10):**  
Dùng biến thể DBSCAN nối các `p-MC` nếu khoảng cách tâm $\text{dist}(c_p, c_q) \le 2\epsilon$ (bảo toàn bán kính $r_p, r_q \le \epsilon$). Tham số chuẩn trong bài: `InitN = 1000, v = 1000, lambda = 0.25, eps = 16, mu = 10, beta = 0.2`.
- Không nhiễu (EDS): DenStream đạt **$>95\%$ purity** vs CluStream ~70%.
- **EDS với 1% nhiễu (`horizon=2, speed=2000`, Fig. 12, p. 10):** DenStream duy trì **~95–100% purity** suốt $t=10\dots50$, trong khi CluStream tụt về khoảng **~45–55%**.
- **EDS với 5% nhiễu (`horizon=10, speed=1000`, Fig. 13, p. 10):** Tại $t=20$, DenStream đạt **~96% purity** trong khi CluStream chỉ còn **~42%**.

---

### 2.3 StreamKM++ (`Ackermann et al., ACM JEA 2012`) `[Full-PDF Verified]` — Coreset vs Concept Drift

**Tư duy đột phá:** Thay vì heuristic vi cụm không có cận sai số toàn cục với hàm mục tiêu K-Means, StreamKM++ đưa K-Means++ lên luồng dữ liệu lớn thông qua **Coreset** — một tập con có trọng số kích thước nhỏ $m$ (thực nghiệm dùng $m = 200k$) sao cho chi phí K-Means trên coreset xấp xỉ chi phí trên toàn bộ $n$ điểm trong sai số $(1 + \epsilon)$.

Hai mảnh ghép thuật toán cốt lõi:
1. **Coreset Tree (Cây Tách Tham lam):** Rút mẫu K-Means++ truyền thống $m$ tâm từ $n$ điểm mất $\Theta(dnm)$ (quá chậm nếu $m=2000$). StreamKM++ dựng cây nhị phân tách nút lá có tổng bình phương khoảng cách (Sum of Squared Errors) lớn nhất theo xác suất $D^2$ nội bộ nút đó. Nếu cây cân bằng, chi phí dựng coreset giảm mạnh từ $\Theta(dnm)$ xuống còn $\Theta(dn \log m)$!
2. **Merge-and-Reduce trên $L$ Bucket:** Duy trì tối đa $L = \lceil \log_2(n/m) + 2 \rceil$ giỏ ($B_0, B_1, \dots, B_{L-1}$), mỗi giỏ chứa 0 hoặc $m$ điểm đại diện có trọng số. Khi giỏ $B_i$ đầy và giỏ kế có sẵn, gộp $2m$ điểm lại rồi rút gọn về $m$ điểm bằng Coreset Tree và đẩy lên bậc $B_{i+1}$. Chứng minh cho thấy kết quả cuối tạo thành **$(k, 6\epsilon)$-coreset** với bộ nhớ $O(dm \log(n/m))$. Pha cuối chạy K-Means++ 5 lần trên coreset nhỏ này để xuất nghiệm.

**Số liệu Thực nghiệm Gốc Đã Xác Minh (`Tables 3 & 4`, pp. 11–12, $k=20$, đối chiếu lỗi `HTML #1`):**

| Tập dữ liệu | Quy mô ($n \times d$) | Thời gian **StreamKM++** ($k=20$) | Thời gian **k-means++** ($k=20$) | Chi phí **StreamKM++ / k-means++** | Bảng tham chiếu gốc |
|:---|---:|---:|---:|---:|:---|
| **Spambase** | $4{,}601 \times 57$ | **7.04 s** ($\sigma=1.09$) | **8.22 s** ($\sigma=3.88$) | $2.27\times 10^7$ / $2.45\times 10^7$ | Table 3 (avg) & Table 2 (std) |
| **Intrusion** | $311{,}079 \times 34$ | **103.1 s** ($\sigma=3.22$) | **262.4 s** ($\sigma=98.11$) | $1.26\times 10^{12}$ / $1.55\times 10^{12}$ | Table 3 (avg) & Table 2 (std) |
| **Covertype** | $581{,}012 \times 54$ | **297 s** ($\sigma=6.93$) | **5,160 s** ($\sigma=1249.18$) | $2.06\times 10^{11}$ / $2.03\times 10^{11}$ | Table 4 (avg) & Table 7 (std) |
| **Tower** | $4{,}915{,}200 \times 3$ | **168 s** ($\sigma=0.58$) | **2,960 s** ($\sigma=1594.76$) | $6.24\times 10^8$ / $6.51\times 10^8$ | Table 4 (avg) & Table 7 (std) |

*(Ngoài ra tại $k=50$ trên Covertype, StreamKM++ chỉ mất **617s** so với **25,803s** của k-means++ — nhanh hơn **41.8 lần**; tại $k=100$ trên Tower, StreamKM++ mất **248s** vs StreamLS `8,946s` và k-means++ `17,161s`.)*

> **[Cảnh báo Đối chiếu Chéo — Nhược điểm Chí tử của StreamKM++]:**  
> Không nên nhầm tốc độ/chất lượng trên dữ liệu khổng lồ tĩnh (landmark window) của StreamKM++ với khả năng bám Concept Drift! Theo đối chiếu thực nghiệm trên 200 tập luồng có trôi khái niệm trong bài báo *Temporal Silhouette* (`Iglesias Vázquez & Zseby, Machine Learning 2024` `[Full-PDF Verified]`), **StreamKM++ tụt hạng nặng dưới Concept Drift**: do cây Merge-and-Reduce lưu trọng số tích lũy từ đầu mà không có hệ số quên hàm mũ, thuật toán bị mô tả là *"quên/gán lại tùy tiện và cắt lát các cụm theo thời gian"* (*"arbitrarily forget/reassign and slice clusters over time"*). Ngược lại, **DenStream** dẫn đầu toàn bảng về độ tương đồng AMI và **không đòi hỏi biết trước $K$**.

---

### 2.4 Bổ sung Tiến hóa Streaming: ClusTree, Temporal Silhouette, SDOstreamclust & Unknown $K$

- **The ClusTree (`Kranen, Assent, Baldauf & Seidl, KAIS 2010/2011` `[Metadata & Abstract Verified via Web]`):**  
  *Vấn đề thực tế:* Stream tốc độ không đều — lúc rảnh (10 điểm/giây), lúc lũ (100,000 điểm/giây). Nếu thuật toán đang chèn điểm xuống cây mà gói mới đã ập tới, CluStream/DenStream có nguy cơ rớt gói. ClusTree thiết kế cây chỉ mục phân cấp micro-cluster kiểu R-tree có cơ chế **anytime**: mỗi điểm đi xuống cây theo nhánh gần nhất; nếu hết ngân sách thời gian xử lý, dữ liệu được gửi tạm vào "hitchhiker" ở nút trung gian và tiếp tục chui xuống khi luồng rảnh lại, đồng thời áp dụng trọng số suy giảm theo thời gian.

- **Temporal Silhouette (`Iglesias Vázquez & Zseby, Machine Learning 2024` `[Full-PDF Verified]`):**  
  *Tại sao Silhouette tĩnh phản bội khi đánh giá luồng?* Silhouette truyền thống đo ở một lát cắt hoặc gom chung cả lịch sử mà quên tính **liên tục thời gian**. Nếu một cụm di chuyển chậm qua không gian (Incremental Drift), lát cắt tổng thể trông như một vệt dài méo mó khiến Silhouette tĩnh chấm điểm rất thấp dù thuật toán đang bám cụm hoàn hảo!  
  Tác giả định nghĩa chính xác **4 dạng Concept Drift**: *Sudden (Đột ngột)*, *Incremental (Tịnh tiến dần)*, *Gradual (Xen kẽ chuyển pha)*, *Reoccurring (Tái xuất)*; và phân biệt **Spatial Outliers** (lệch không gian) với **Temporal / Out-of-Phase Outliers** (điểm rơi vào vùng từng là cụm hợp lệ nhưng đã lỗi thời về thời gian!).  
  Bộ chỉ số nội tại **Temporal Silhouette ($TS$)** kết hợp 4 thành phần:
  1. $\alpha_t$: Khoảng cách tới tâm cụm trượt trong cửa sổ SMA ($w = 100$ điểm gần nhất).
  2. $\beta_t$: Khoảng cách tới cụm láng giềng gần nhất trong $k=1000$ điểm lân cận thời gian.
  3. $\gamma_A$: Độ bất thường chu kỳ đến điểm (Inter-Arrival Discrepancy qua ngưỡng $3\times \text{MAD}$).
  4. $\delta_A$: Độ nhảy vọt đột ngột của tâm cụm (Temporal Centroid Discrepancy qua ngưỡng $3\times \text{MAD}$).
  $$ts_t = \left(1 + \frac{\beta_t - \alpha_t}{\max(\beta_t, \alpha_t)}\right) \cdot \frac{1 - \delta_A}{1 + \varsigma \gamma_A} - 1$$
  Sau đó tổng hợp theo trung bình bình phương có dấu (signed quadratic mean). Trên **200 bộ dữ liệu luồng tổng hợp** (`nonst`, `mov`, `seq` có và không có nhiễu), **`TS` khớp đúng kết quả kiểm định chuẩn (Ground Truth) 197/200 lần**, vượt xa Silhouette tĩnh (`170/200`), Calinski-Harabasz (`136/200`), Davies-Bouldin (`84/200`) và iXB (`125/200`).

- **SDOstreamclust (`Iglesias, Konzett, Zseby & Bifet, IJCNN 2025` `[Metadata & Abstract Verified via Web]`):**  
  *Bước nhảy hậu-DenStream:* Thay vì dùng hình cầu bán kính $\epsilon$ hay vi cụm CF nhạy cảm với chỉnh sửa tham số (`eps`, `mu`, `beta`, `lambda`), SDOstreamclust dùng các điểm quan sát thưa (**Sparse Data Observers — SDO**) thích ứng trực tuyến để lập mô hình mật độ địa phương, giữ chi phí cực nhẹ, kháng nhiễu mạnh, nhận diện cụm phi lồi và bám sát Concept Drift mà ít phụ thuộc siêu tham số nhạy cảm. *(Lưu ý minh bạch: xác minh qua tóm tắt/siêu dữ liệu IJCNN 2025; tác giả Konzett & Bifet là của bài 2025 này, không phải đồng tác giả bài Temporal Silhouette ML 2024).*

- **Số cụm $K$ Chưa biết & Biến thiên (`Aghayengejeh et al., IEEE TKDE 2026` `[Metadata & Abstract Verified via Web]`):**  
  Tổng hợp 2 trục lớn để thoát khỏi việc đoán mù $K$: (a) **Phân loại cổ điển vs Học sâu**, và (b) **Chiến lược giải bài toán**:
  - *Dựa trên mật độ:* `DenStream`, `DBSCAN`/`HDBSCAN` — $K$ là kết quả tự nhiên của các vùng liên thông mật độ vượt ngưỡng.
  - *Bayes phi tham số (Non-parametric Bayesian):* Mô hình hỗn hợp Dirichlet Process (**DPMM** / *Chinese Restaurant Process*) & **DeepDPM** (`Ronen et al., CVPR 2022`, được đối chứng trong `DECS`) cho phép số cụm tăng/giảm bằng thao tác *Split/Merge* dựa trên xác suất hậu nghiệm.
  - *Đồ thị / Phổ:* Tìm khe trị riêng (*eigengap* trên ma trận Laplacian) hoặc *Affinity Propagation*.
  - *Tiêu chí chọn hậu kiểm & Khả năng tổng quát:* Elbow, Silhouette, BIC/AIC, hoặc chỉ số tổng quát hóa $G = L_{\text{train}} / L_{\text{val}}$ (trong bài `DEC`, chọn $K$ nơi tỷ lệ mất mát train/val đạt đỉnh ổn định trước khi overfit).

- **Hạ tầng Triển khai & Bẫy Đánh giá (`River` 2021 & `CapyMOA` 2025 `[Full-PDF Verified]`):**  
  `River` tối ưu cho lập trình luồng từng mẫu Python thuần (`dict 1D`, `learn_one`, `predict_one`), trong khi `CapyMOA` nối tốc độ Java `MOA` với `PyTorch`, cung cấp `DriftStream` (`AbruptDrift`, `GradualDrift`) và nhấn mạnh phân biệt sống còn giữa hai giao thức đánh giá: *future-window clustering evaluation* (`Cao et al., 2006`) vs *current-window temporal clustering evaluation* (`Iglesias Vázquez & Zseby, 2024`).

---

## Phần III (Trọng tâm 2): Gom cụm Liên bang (Federated Clustering) — Non-IID & Bảo mật Vi phân

Nếu Gom cụm Luồng giải quyết chiều **Thời gian & Khối lượng vô hạn**, thì Gom cụm Liên bang giải quyết chiều **Không gian Phân tán & Quyền riêng tư**. Điểm khó nhất trong tư duy thường đến từ câu hỏi: *"Ở học có giám sát (FedAvg), Non-IID làm lệch gradient nên hội tụ chậm; vậy ở gom cụm không có nhãn (unsupervised), Non-IID gây hậu quả cụ thể nào?"*

**Hai thảm họa khi chạy K-Means Liên bang ngây thơ (Naive Federated Averaging):**
1. **Lệch cấu trúc cụm (Cluster Imbalance / Skew):** Client A chỉ có bệnh nhân vùng núi (chủ yếu Cụm 1, 2), Client B ở ven biển (Cụm 3, 4). Nếu mỗi bên tự chạy $k=4$ K-Means cục bộ, Client A sẽ tự cắt Cụm 1 làm ba mảnh giả, dẫn tới tâm cục bộ sai lệch hoàn toàn.
2. **Mất đồng bộ chỉ số tâm (Centroid Alignment / Permutation Ambiguity):** Ngay cả khi có đúng 4 tâm, Cụm "số 1" trên Client A có thể chính là Cụm "số 3" trên Client B! Nếu Server cộng trung bình theo chỉ số $W_{\text{global}}[j] = \frac{1}{Z}\sum_z W_z[j]$, tâm sẽ sụp đổ về trung điểm hình học vô nghĩa ở giữa bản đồ!

Hai công bố trụ cột **k-FED (`ICML 2021`)** và **DP-FedC (`2023`)** giải bài toán này theo hai triết lý hoàn toàn khác nhau:

### 3.1 k-FED: Biến Non-IID thành Lợi thế One-Shot (`Dennis, Li & Smith, ICML 2021`) `[Full-PDF Verified]`

**Trực giác đột phá — "Heterogeneity for the Win":**  
Trong thực tế xuyên thiết bị (Cross-device IoT / bàn phím điện thoại), mỗi người dùng thường chỉ sinh dữ liệu cho **một phần nhỏ các cụm toàn cục** ($k^{(z)} \le k' \ll k$, giả sử $k' \le \sqrt{k}$). Thay vì ép Client $z$ tìm đủ $k$ tâm toàn cục (vốn gây chẻ cụm giả!), hãy để Client $z$ chỉ tìm đúng $k^{(z)}$ tâm cục bộ thực sự tồn tại ở máy nó!

**Quy trình 1 Vòng Giao tiếp duy nhất (One-Shot Algorithm):**
1. **Phía Client ($z = 1 \dots Z$):** Chạy thuật toán cục bộ (Awasthi & Sheffet SVD projection 10-approx + Lloyd) trên dữ liệu riêng để tìm $k^{(z)}$ tâm cục bộ $\Theta^{(z)} \subset \mathbb{R}^d$, tải lên Server gói tóm tắt kích thước cực nhỏ $O(d k^{(z)})$.
2. **Phía Server:** Gom tất cả các tâm cục bộ $\{\Theta^{(z)}\}_{z=1}^Z$ thành một tập điểm đại diện tổng hợp kích thước $\le Z k'$. Server không bao giờ cộng trung bình theo slot mù quáng, mà chạy **Farthest-First Traversal (duyệt điểm xa nhất tuần tự)** để nhặt ra đúng $k$ điểm đại diện cách đều nhau làm bộ khởi tạo $M$, rồi chạy **1 lượt Lloyd** trên chính tập tâm cục bộ này (chỉ tốn $O(Z k' k^2)$ phép tính!).

**Định lý Lý thuyết Cốt lõi (Theorem 3.1 & Corollary 1.1):**  
- Hai cụm gọi là *active* nếu có ít nhất một client chứa cả hai; ngược lại gọi là *inactive*.
- Để K-Means thông thường tách đúng cụm, mọi cặp cụm đòi hỏi khoảng cách tách biệt $\Omega(\sqrt{k})$. k-FED chứng minh: nhờ tính phân mảnh Non-IID ($k' \le \sqrt{k}$), **cặp cụm inactive chỉ cần độ tách biệt $\Omega(k^{1/4})$** (yếu hơn hẳn $\sqrt{k}$!), còn cặp active giữ điều kiện cục bộ $\Omega(\sqrt{m_0 k})$. Nghĩa là **dữ liệu càng Non-IID (mỗi client ít cụm chồng chéo), bài toán tách cụm gián tiếp trên Server lại càng dễ!**

**Ưu & Nhược điểm thực nghiệm:**
- *Ưu điểm cực mạnh:* Bất đồng bộ tự nhiên; chịu được client rơi mạng (stragglers) hoặc thiết bị mới gia nhập với độ phức tạp $O(k' k)$ mà không cần đồng bộ lại; trên MNIST xoay ($k'=2$, 100 thiết bị, Table 2) k-FED đạt **97.1% accuracy vs 95.6% của IFCA**, và giảm **35%** phương sai độ chính xác giữa các thiết bị trên FEMNIST.
- *Nhược điểm chí tử:* Bài báo xác nhận thẳng thắn (Footnote 1) rằng **k-FED chưa có cơ chế Differential Privacy (DP)** nguyên bản — nếu một client có ít dữ liệu, việc gửi thẳng tâm cục bộ $\Theta^{(z)}$ vẫn có thể làm lộ vị trí vùng mẫu nhạy cảm!

---

### 3.2 DP-FedC: Thư giãn NMF Mềm & Privacy Amplification (`Li, Wang, Chi & Quek, arXiv 2023`) `[Full-PDF Verified]`

Nếu k-FED đánh đổi khả năng bảo mật hình thức lấy tốc độ 1-shot, thì **DP-FedC** đi theo hướng ngược lại: thiết kế một giao thức lặp bảo đảm **$(\epsilon, \delta)$-Differential Privacy** nghiêm ngặt cấp mẫu (record-level / client-level) ngay cả dưới dữ liệu $\zeta$-Non-IID.

**Bước nhảy Toán học — Tại sao dùng NMF thay cho K-Means cứng?**  
Bài toán K-Means viết dưới dạng phân tích ma trận $\min_{W, H} \|X - W H\|_F^2$ với ma trận gán cụm nhị phân $H \in \{0,1\}^{k \times n}$ là NP-hard và rời rạc (không tính được gradient cho DP-SGD!). DP-FedC thư giãn $H_i \ge 0$ thành **xác suất/trọng số mềm liên tục** trên mỗi client $i$, nhưng gài thêm **hàm phạt ép thưa có thể vi phân** ($\rho > 0$):
$$F_i(W, H_i) = \|X_i - W H_i\|_F^2 + \frac{\rho}{2}\Big(\text{Tr}(H_i U H_i^\top) - \|H_i\|_F^2\Big) + \frac{\mu_h}{2}\|H_i\|_F^2 + \frac{\mu_w}{2}\|W\|_F^2$$
*(trong đó $U = \mathbf{1}\mathbf{1}^\top$ là ma trận toàn số 1).*  
*Trực giác tuyệt đẹp của công thức trên:* Hãy khai triển số hạng $\text{Tr}(H_i U H_i^\top) - \|H_i\|_F^2 = \sum_{j=1}^{n_i} \sum_{c \neq c'} (H_i)_{c,j}(H_i)_{c',j}$. Mỗi khi một điểm dữ liệu $j$ cố tình chia nửa trọng số cho hai cụm $c$ và $c'$, tích chéo khác $0$ sẽ bị phạt bởi $\rho$! Vì vậy cực tiểu hóa $F_i$ tự động **đẩy cột của $H_i$ về gần dạng one-hot (gán cụm rõ ràng)** trong khi toàn bộ hàm vẫn khả vi trơn để chạy tối ưu luân phiên!

**Cơ chế Hội tụ & Khuếch đại Bảo mật (Privacy Amplification):**  
Mỗi vòng giao tiếp $t = 1 \dots R$:
1. **Lấy mẫu Client (PCP sampling):** Server chọn ngẫu nhiên tập con $|S^t| = K$ client.
2. **Cập nhật $H_i$ tại Client:** Giải bài toán con lồi cho $H_i \ge 0$ bằng **$Q_1$ bước Projected Gradient Descent** (làm mới gán cụm mềm cục bộ mà $H_i$ *không bao giờ* gửi ra ngoài).
3. **Cập nhật $W_i$ giảm dần bước + Nhiễu DP:** Chạy **$Q_2^t = \lfloor \hat{Q}/t \rfloor + 1$** bước mini-batch SGD (batch size $b$) trên bản sao tâm cục bộ $W_i$ (việc giảm số bước địa phương $Q_2^t$ theo $1/t$ chặn hiện tượng client drift trên dữ liệu Non-IID!). Sau đó bơm nhiễu Gaussian với phương sai hiệu chuẩn:
$$\sigma_{i,t}^2 = \frac{32\, G^2\, (Q_2^t)^2\, q_{i,t}^2 \ln\big(1.25\, q_{i,t}/\delta\big)}{(\eta^t)^2 \epsilon^2}, \qquad q_{i,t} = \frac{Q_2^t b}{n_i}$$
4. **Khuếch đại & Cận Lý thuyết:** Nhờ lấy mẫu ngẫu nhiên xác suất $q$, nhiễu DP được khuếch đại từ $(\epsilon, \delta)$ xuống **$(\epsilon' = \min(2q\epsilon, \epsilon),\, \delta' = q\delta)$** (Theorem 1). Tổng tổn thất bảo mật qua $R$ vòng bị chặn ở $O\big(q\epsilon\sqrt{p R}, \delta\big)$ (Theorem 3), và hàm mục tiêu không lồi vẫn hội tụ ở tốc độ **$O(1/\sqrt{R})$** dù dữ liệu có độ dị biệt $\zeta$-Non-IID (Theorem 4).

**Thực nghiệm Đối chứng Gốc (`Table I`, p. 21; $K=30, Q_1=10, Q_2=5, \bar{\epsilon}=20$, IID):**

| Phương pháp | TCGA Accuracy (Không DP) | TCGA Accuracy (Có DP $\bar{\epsilon}=20$) | MNIST Accuracy (Không DP) | MNIST Accuracy (Có DP $\bar{\epsilon}=20$) |
|:---|---:|---:|---:|---:|
| **DK++** (Distributed K-Means++) | 65.4% | 50.1% | 42.6% | 26.8% |
| **DKM** | 38.7% | 31.0% | 43.3% | 26.1% |
| **FKM** (Federated K-Means) | 70.2% | 58.4% | 43.2% | 31.8% |
| **FZKM** | 72.8% | 66.9% | 47.1% | 36.4% |
| **DP-FedC (Đề xuất)** | **76.7%** | **72.2%** | **50.5%** | **43.1%** |

*(Cũng trong bản PDF gốc: dưới kịch bản Non-IID cực đoan, DP-FedC giữ khoảng cách vượt trội so với FKM/DK++ vốn tụt thảm hại do lỗi căn chỉnh chỉ số tâm.)*

---

### 3.3 Mở rộng Bảo mật Cục bộ (LDP), Sinh dữ liệu GAN & Hệ sinh thái Liên bang 2025–2026

- **Adaptive-Harmony $\epsilon$-LDP + Parameter Shuffling (`Zhao et al., 2022` `[Full-PDF Verified]`):**  
  *Giải quyết mô hình tin cậy khắt khe hơn:* Ở `DP-FedC`, client vẫn phải tin vào kênh cộng gộp trung tâm (hoặc ngưỡng phân mảnh ở mức $O(q\epsilon\sqrt{pR})$) khi gửi toàn bộ ma trận $W_i \in \mathbb{R}^{d \times k}$. Nếu bản thân Server bị thỏa hiệp từ đầu, cần **Local Differential Privacy ($\epsilon$-LDP)**. Điểm yếu của LDP truyền thống là phương sai nhiễu tỷ lệ với số chiều $d$. Adaptive-Harmony khắc phục bằng cách ước lượng khoảng động $[c - r, c + r]$ theo từng lớp/vòng, **chỉ rút ngẫu nhiên đúng 1 tọa độ $j \in [d]$ mỗi lớp** rồi nhiễu hóa nhị phân bất đối xứng $W^*[j] = c \pm d \cdot r \cdot \frac{e^\epsilon + 1}{e^\epsilon - 1}$ (các tọa độ khác đặt bằng $c$). Kết quả: băng thông giảm về **$O(1)$ bit/lớp**, ước lượng **không chệch (Lemma 3)** với sai số tiệm cận $O\big(\frac{\sqrt{d \log(d/\beta)}}{\epsilon \sqrt{n}}\big)$, kết hợp **tráo thời gian trễ ngẫu nhiên** $t_{\text{id}} \sim U(0, T)$ ngăn Server ghép dấu vết, giảm $>40\%$ thời gian thực thi trên MNIST/Fashion-MNIST. *(Ghi chú phạm vi: bài gốc thực nghiệm trên CNN FL có giám sát; việc chuyển sang gom cụm liên bang cần ràng buộc chuẩn biên của ma trận tâm $W$ theo miền $[c-r, c+r]$).*

- **PPFC-GAN / GAN-based Federated Clustering (`Zhao et al., J. Supercomputing, Feb 2025`, DOI `10.1007/s11227-025-07006-2`, liên hệ `Yan et al.` `[Metadata & Abstract Verified via Web]`):**  
  *Ý tưởng táo bạo giải Non-IID đa chiều:* Thay vì chật vật trao đổi tâm cụm hoặc gradient vốn dễ méo khi client có tập cụm lệch pha và dữ liệu phi tuyến, mỗi client huấn luyện **GAN cục bộ** trên dữ liệu riêng rồi tải lên **dữ liệu tổng hợp giả lập (synthetic data)**. Server gom tập mẫu giả lập này để chạy *Deep Clustering* tìm $k$ tâm toàn cục rồi trả tâm về. Đây là cầu nối tự nhiên giữa **Federated Clustering** và **Deep Embedding Clustering**.

- **Cross-Device IoT Time Series FL (`Rajpar et al., IJMLC 2026` `[Metadata & Abstract Verified via Web]`):** Áp dụng học liên bang bảo toàn riêng tư cho gom cụm chuỗi thời gian trên thiết bị IoT hạn chế tài nguyên, nén đặc trưng cục bộ để giảm tải truyền thông.

- **Khung Phân loại Toàn diện TPAMI 2026 (`Ding, Li, Guo & Yang, IEEE TPAMI 2026` `[Metadata & Abstract Verified via Web]`):** Tổng kết toàn bộ sự tiến hóa thuật toán gom cụm liên bang theo cách phân vùng dữ liệu (ngang/dọc) và tích hợp biểu diễn sâu, đồng thời nhấn mạnh **4 thách thức mở then chốt**: Non-IID cực đoan, nút cổ chai truyền thông, bảo chứng riêng tư định lượng chặt chẽ và **Gom cụm Liên bang Động/Luồng**.

---

## Phần IV: Các Trụ cột Mở rộng Bổ trợ (Outliers, Explainability, Fairness, Deep Embedding)

Để xây dựng một hệ thống phân cụm "đủ chuẩn triển khai thực tế và công bố học thuật cao", ngoài Stream & Federated, cần nắm vững 4 trụ cột còn lại từ bộ tài liệu:

### 4.1 Kháng ngoại lệ Đồng thời: `k-means--` (`Chawla & Gionis, SIAM SDM 2013` `[Metadata & Abstract Verified via Web]`)

*(Hiệu đính tên bài báo: trong tệp `các tài liệu bị thiếu.txt` ghi là `k-mean++-`, thực chất bài báo kinh điển là **`k-means--`**: "A Unified Approach to Clustering and Outlier Detection".)*

**Trực giác:** Một điểm ngoại lệ đứng cách cụm thật 100 đơn vị đóng góp $100^2 = 10{,}000$ vào hàm mất mát K-Means, ép tâm phải nhích lệch ra khỏi khối điểm thật để giảm bình phương khoảng cách. `k-means--` cho phép thuật toán quyền **từ chối gán cụm cho tối đa $l$ điểm tệ nhất** trong mỗi vòng lặp:
$$\min_{C:\,|C|=k,\ O \subset X:\,|O| \le l} \sum_{x \in X \setminus O} \min_{c \in C} \|x - c\|_2^2$$
**Thuật toán hai bước mỗi vòng:**
1. Tính khoảng cách từ mọi $x_i \in X$ tới tâm gần nhất $d(x_i, C)$.
2. **Sắp xếp giảm dần theo $d(x_i, C)$ và tạm loại bỏ đúng $l$ điểm xa nhất vào tập ngoại lệ $O$**; chỉ tính trung bình cập nhật tâm $c_j$ trên các điểm nội tại $X \setminus O$.

*Tính chất:* Bảo đảm hội tụ đơn điệu về cực tiểu địa phương, độ phức tạp $O(nkd + n\log n)$ mỗi vòng (hoặc $O(nkd)$ nếu dùng thuật toán chọn phần tử lớn thứ $l$), mở rộng tổng quát cho mọi **Bregman divergences**. **Giới hạn:** Cần biết trước cả số cụm $k$ lẫn số lượng ngoại lệ $l$ (hoặc dùng biến thể phạt $\lambda |O|$); đồng thời chưa hoạt động được trực tiếp trong luồng vô hạn hay liên bang bảo mật mà không làm lộ các điểm "xa nhất" (vì bản thân ngoại lệ thường mang danh tính cá nhân hiếm nhất — rủi ro bảo mật cực cao!).

---

### 4.2 Gom cụm Khả diễn giải (Explainable Clustering): `IMM` & `ExKMC` `[Full-PDF Verified]`

Vì sao không thể lấy bừa kết quả của K-Means++ làm nhãn giả rồi cho chạy cây quyết định **ID3 / CART** chuẩn? Hình 2b của bài **IMM (`Dasgupta, Frost, Moshkovitz & Rashtchian, ICML 2020`)** chỉ ra phản ví dụ: CART có thể bị một vài điểm xa đánh lừa chia cắt làm hàm chi phí phình to **không có chặn trên (unbounded cost ratio)**!

1. **IMM — Iterative Mistake Minimization (`ICML 2020`):**
   - Bắt đầu từ $k$ tâm tham chiếu tốt (như K-Means++).
   - Mục tiêu xây một **cây quyết định nhị phân đúng $k$ lá**, mỗi nút trong chỉ dùng **đúng 1 ngưỡng đơn biến** dạng $x_i \le \theta$.
   - Với mỗi lát cắt ứng viên $(i, \theta)$ tách được ít nhất 1 cặp tâm sang hai nhánh, mọi điểm $x$ mà tâm tham chiếu $c(x)$ nằm bên nhánh *trái* còn $x$ nằm nhánh *phải* (hoặc ngược lại) gọi là **mistake (sai lầm cắt)**.
   - IMM chọn $(i, \theta)$ **cực tiểu hóa tổng số mistakes**, vứt bỏ nhóm điểm mistakes khỏi bước đệ quy tiếp theo để giữ độ cân bằng chi phí, mất $O(k d n \log n)$.
   - **Bảo chứng lý thuyết:** Chi phí trên cây không vượt quá $(2H_k + 1) \cdot \text{OPT} = O(k)\cdot \text{OPT}$ cho $k$-medians và $(8 H_k k + 2) \cdot \text{OPT} = O(k^2)\cdot \text{OPT}$ cho $k$-means (cận dưới $\Omega(\log k)$ ngay cả với thuật toán tốt nhất). Với $k=2$, chi phí $k$-means bị chặn chặt $\le 4 \cdot \text{OPT}$.

2. **ExKMC — Expanding Explainable k-Means (`Frost, Moshkovitz & Rashtchian, 2020`):**
   - Giới hạn đúng $k$ lá đôi khi quá gắt nếu dữ liệu phân bố xoắn (Synthetic II chứng minh IMM bị chặn dưới $\Omega(\log k)$).
   - ExKMC nới lỏng cho phép cây sinh $k' > k$ lá (tức một cụm có thể là hợp của nhiều vùng chữ nhật nhỏ dễ đọc), dùng thuật toán tham lam chọn nhát cắt làm giảm mạnh nhất **Surrogate Cost** (sai số đo theo đúng bộ tâm tham chiếu $M$ ban đầu):
     $$\tilde{\text{cost}}(\hat{C}) = \sum_{j=1}^{k'} \min_{i \in [k]} \sum_{x \in \hat{C}^j} \|x - \mu^i\|_2^2$$
   - **Theorem 1:** Surrogate Cost đơn điệu không tăng khi chẻ thêm lá, luôn là cận trên của K-Means cost thật, và chi phí mỗi lần chẻ chỉ $O(d k n_v + d n_v \log n_v)$. Thực nghiệm cho thấy chỉ cần mở rộng lên **$2k \text{–} 4k$ lá là đạt sai số trong vòng 1–2% so với K-Means++ tự do trên 11/12 tập dữ liệu** (ngoại lệ duy nhất là pixel thô của CIFAR-10).

---

### 4.3 Gom cụm Công bằng (Fair Clustering): `Fairlets` $\rightarrow$ `Fair (k,p)` $\rightarrow$ `Clusterlets` `[Full-PDF Verified]`

Khi mỗi điểm mang thuộc tính nhạy cảm (như Red/Blue), K-Means++ thuần túy trên dữ liệu Bank/Census/Diabetes thường tạo ra các cụm có `balance = min(#RED/#BLUE, #BLUE/#RED) = 0` (toàn bộ 1 nhóm bị cô lập!). Ba công trình đánh dấu 3 thế hệ tiến hóa rõ rệt:

| Thế hệ | Công trình | Cơ chế cốt lõi | Hỗ trợ $k$-means & đa nhóm chồng lấn? | Cận lý thuyết / Thực nghiệm |
|:---|:---|:---|:---|:---|
| **Thế hệ 1 (Tiền xử lý)** | **Fairlets** (`Chierichetti et al., NIPS 2017`) | Gộp trước các điểm thành tiểu nhóm cân bằng nhỏ nhất (*$(b,r)$-fairlets*) bằng Cặp ghép hoàn hảo / Luồng chi phí cực tiểu (MCF), rồi mới gom tâm các fairlet. | Chỉ 2 màu rời rạc; chủ yếu $k$-center (3-approx / 4-approx) & $k$-median ($t'+1+\sqrt{3}+\epsilon$); **NP-hard khi $t'\ge 3$**. | Giải quyết balance = 0 nhưng đánh đổi chi phí khoảng cách cao nếu hai nhóm ở xa nhau. |
| **Thế hệ 2 (Hậu xử lý LP)** | **Fair $(k,p)$-Clustering** (`Bera et al., NeurIPS 2019`) | Thiết kế hộp đen 2 bước: chạy bất kỳ thuật toán $\rho$-xấp xỉ nào (`k-means++`) lấy tâm cố định $S$, rồi giải **Quy hoạch tuyến tính (LP) + Làm tròn lặp (Iterative Rounding)** cho bài toán gán điểm thỏa mãn ngưỡng trên/dưới $(\alpha_i, \beta_i)$. | **Có!** Chạy cho mọi chuẩn $\ell_p$ (gồm **$k$-means**, $p=2$) và **nhiều nhóm chồng lấn** ($\Delta$ nhóm/điểm). | Bảo chứng chi phí $(\rho + 2)$-xấp xỉ, vi phạm cân bằng cộng tính tối đa **$4\Delta + 3$** ($+3$ nếu rời rạc). Chi phí chỉ tăng **$\le 15\%$** ($k \le 10$), rẻ hơn `Fairlets` 2–8 lần! |
| **Thế hệ 3 (Đảo chiều Cấu trúc)** | **Clusterlets** (`Setzu & Guidotti, 2025`) | **Đảo ngược Fairlets:** Gom cụm K-Means *độc lập trên từng nhóm bảo vệ trước* để tạo các tiểu cụm đơn sắc cực kỳ gắn kết (*clusterlets*), sau đó ghép các clusterlet khác màu lại bằng *Pinball Matchers* (`D, G-D, B, G-B`) hoặc *Centroid Matcher (`C`)*. | Hỗ trợ gán mờ chồng lấn (với B/G-B) hoặc cứng cân bằng độ gắn kết $\omega$. | Trên 11 tập UCI/Kaggle, `G-B` và `C` đạt độ lệch công bằng cực thấp (**0.000–0.008**) nhưng giữ nguyên hình học nội cụm tốt hơn Fairlets. |

---

### 4.4 Gom cụm Biểu diễn Sâu (Deep Embedding Clustering): `DEC` $\rightarrow$ `IDEC` $\rightarrow$ `DECS` `[Full-PDF Verified]`

Vì sao K-Means++ thất bại trên ảnh MNIST thô (chỉ đạt ~53% độ chính xác phân cụm)? Vì khoảng cách Euclidean pixel-by-pixel không nắm bắt được bất biến tịnh tiến/xoay và cấu trúc đa tạp ngữ nghĩa!

1. **DEC (`Xie, Girshick & Farhadi, ICML 2016`):**  
   Dùng *Stacked Denoising Autoencoder* (`d-500-500-2000-10`) nén $X \to Z$, **vứt bỏ decoder**, chạy K-Means trong không gian ẩn $Z$, rồi cùng tinh chỉnh encoder + tâm cụm bằng cách tối thiểu hóa $\text{KL}(P \| Q)$, trong đó:
   $$q_{ij} = \frac{\big(1 + \|z_i - \mu_j\|^2 / \alpha\big)^{-\frac{\alpha+1}{2}}}{\sum_{j'} \big(1 + \|z_i - \mu_{j'}\|^2 / \alpha\big)^{-\frac{\alpha+1}{2}}}, \qquad p_{ij} = \frac{q_{ij}^2 / f_j}{\sum_{j'} q_{ij'}^2 / f_{j'}}, \quad f_j = \sum_i q_{ij}$$
   *Ý nghĩa:* Bình phương $q_{ij}^2$ và chia tần suất cụm $f_j$ vừa **"mài sắc" phân phối xác suất** (kéo điểm chắc chắn lại sát tâm hơn), vừa chống sụp đổ cụm nhỏ thành cụm khổng lồ. Đẩy MNIST từ **53.49% $\to$ 84.30% ACC** (Reuters: 53.29% $\to$ 75.63%).

2. **IDEC (`Guo, Gao, Liu & Yin, IJCAI 2017`):**  
   Phát hiện lỗ hổng lớn của DEC: *Khi vứt bỏ decoder, hàm KL thuần túy chỉ lo kéo điểm lại gần tâm khiến mạng nơ-ron bẻ gãy cấu trúc đa tạp cục bộ*, trộn lẫn chữ số gần giống nhau (như 4 và 9). IDEC **giữ lại toàn bộ Decoder** (dùng Autoencoder thông thường sạch thay cho Denoising) và tối ưu chung:
   $$L = L_r + \gamma L_c \quad (\text{khuyến nghị } \gamma = 0.1)$$
   giúp MNIST ACC/NMI cải thiện từ `86.55 / 83.72` lên **`88.06 / 86.72`** (USPS: `74.08` $\to$ `76.05`, Reuters-10k: `73.68` $\to$ `75.64`).

3. **DECS — Deep Embedding Clustering Driven by Sample Stability (`Cheng, Li, Wang & Qian, IJCAI 2024`):**  
   *Bước nhảy paradigm:* Tất cả `DEC`, `IDEC` hay contrastive learning đều phụ thuộc vào **giả nhãn / phân phối phụ trợ nhân tạo ($P$)**. DECS loại bỏ hoàn toàn $P$, mượn khái niệm **Độ ổn định Mẫu (Sample Stability)** từ cluster ensembles nhưng rút gọn chi phí tính từ $O(n^2)$ xuống **$O(kn)$**:
   - Dùng Autoencoder tích chập (4 tầng `32-64-128-256`, kernel `3x3`, stride `2`, giữ bước học biểu diễn bằng mất mát tái tạo $L_r$, rồi tinh chỉnh encoder + tâm bằng hàm mất mát ổn định $L_c$).
   - Tính xác suất liên kết $q_i$ qua Student-$t$ (Eq. 5), sau đó tự động tìm ngưỡng Otsu $t$ chia thành độ xác định (*determinacy*, Eq. 6):
     $$fq_i = \frac{Q_i \cdot \text{diag}(Q_i)}{t^2}\mathbf{1}(Q_{ij} < 0) + \frac{Q_i \cdot \text{diag}(Q_i)}{(1-t)^2}\mathbf{1}(Q_{ij} \ge 0), \qquad Q_i = q_i - t$$
     *(Nếu $q_{ij}$ xa ngưỡng mập mờ $t$ về phía $0$ hoặc $1$, $fq_{ij}$ tiến tới $1$ — xác định cao; nếu $q_{ij} \approx t$, $fq_{ij} \approx 0$ — bất định!)*
   - Độ ổn định của mẫu $x_i$ bằng **trung bình trừ hệ số $\lambda$ nhân phương sai** của $fq_i$ (Eq. 7), và hàm mục tiêu cực tiểu hóa bất ổn là $L_c = 1 - \frac{1}{n}\mathbf{1}\cdot \mathbf{sq}$ (Eq. 8).
   - Chứng minh hội tụ qua **hằng số Lipschitz** $\|\nabla L_c\| \le M = \frac{2(1+2\lambda)(\alpha+1)}{4nkt^2\alpha}\max \|z_i - m_j\|$ (Theorem 1).
   - **Thực nghiệm đỉnh cao (`Table 1`, p. 3859):** Trên `MNIST-full`, DECS đạt **ACC = 0.990, NMI = 0.973** (so với K-Means `0.532`, DEC `0.863`, IDEC `0.881*`, DeepDPM `0.980`); trên `USPS` đạt **ACC = 0.992, NMI = 0.976**; trên `Fashion-MNIST` đạt **NMI = 0.716** (cao nhất bảng).

---

## Phần V: Kiểm toán Khoa học Bản Mô phỏng Web Cũ (`HTML #1`)

Khi đối chiếu chéo mã nguồn bản phác thảo HTML mở rộng (`HTML #1`) với 17 toàn văn PDF và tài liệu xác minh, chúng tôi phát hiện **5 sai sót nghiêm trọng cần sửa triệt để trước khi dùng làm minh họa công bố học thuật**:

| # | Vị trí trong `HTML #1` | Lỗi đã phát hiện | Sự thật xác minh từ Tài liệu Gốc | Biện pháp Sửa trong Phiên bản Mới |
|---:|:---|:---|:---|:---|
| 1 | `bench-tab-speed` (Dòng 2663, 2725–2729) | Hiển thị `{Spambase: 1.09 vs 3.88, Intrusion: 3.22 vs 98.11, Covertype: 6.93 vs 1249.18, Tower: 0.58 vs 1594.76}` là "Thời gian chạy trung bình (s)" trích từ "Bảng 2 & 6". | Đó là **Độ lệch chuẩn (Standard Deviations)** trong **Table 2 & Table 7** của `StreamKM++` (2012)! Thời gian chạy trung bình thật ở **Table 3 & Table 4** ($k=20$) là: Spambase `7.04 vs 8.22`, Intrusion `103.1 vs 262.4`, Covertype `297 vs 5160`, Tower `168 vs 2960`. | Sửa lại biểu đồ đúng giá trị trung bình (Table 3 & 4) kèm hiển thị riêng sai số $\pm \sigma$ (Table 2 & 7) và thêm đối chứng chi phí / tốc độ trên $k=50, 100$. |
| 2 | `bench-tab-noise` & `sources-footer` (Dòng 2690, 1318) | Ghi CluStream tại 1% nhiễu đạt `68%`; gộp nhầm *"Iglesias Vázquez, Konzett, Zseby & Bifet (ML 2024, Temporal Silhouette)"*; đặt tên `GFC-DP` cho `Zhao et al. (2025)`. | `DenStream` Fig. 12 cho thấy purity CluStream ở 1% nhiễu chỉ khoảng **`45–55%`** (không phải 68%). *Temporal Silhouette* là của **Vázquez & Zseby (ML 2024)**; **Konzett & Bifet** là đồng tác giả của *SDOstreamclust (IJCNN 2025)*. Bài GAN là *Privacy-preserved federated clustering with Non-IID data via GANs* (`Zhao et al., J. Supercomputing 2025`). | Chuẩn hóa số liệu theo `Fig. 12 & 13` của DenStream, tách rạch ròi 2 công bố 2024 và 2025, chuẩn hóa danh mục trích dẫn kèm nhãn nguồn. |
| 3 | `initOutlierCentroids()` (Dòng 3363 vs 3389–3391) | Bình luận ghi *"Start both algorithms from the same K-means++ initialization"*, nhưng dòng 3389 **gian lận** khởi tạo `k-means--` quay quanh `outlierSim.trueCenters`! | Vi phạm công bằng thực nghiệm khoa học: `k-means--` thắng giả tạo nhờ biết trước tâm thật chứ không hẳn chỉ nhờ thuật toán loại $l$ điểm. | Cưỡng chế cả hai thuật toán dùng **cùng một tập tâm khởi tạo bất kỳ (`D²` hoặc ngẫu nhiên)**; cung cấp tùy chọn đa khởi tạo (multi-start) minh bạch. |
| 4 | Mô phỏng `DP-FedC` & Các nhánh thiếu (Dòng 3070, 3130) | Mô phỏng `DP-FedC` thực chất chạy Lloyd cứng + $\sigma = 0.045/\epsilon$; thiếu hoàn toàn mô phỏng tương tác cho **StreamKM++ Coreset Tree**, **Dynamic $K$**, **IMM/ExKMC**, **Fairlets/Clusterlets**, **DEC/IDEC**. | `DP-FedC` dùng tối ưu NMF mềm $H_i \ge 0$ với phạt thưa $\rho$, bước giảm dần $Q_2^t$ và cơ chế khuếch đại bảo mật qua lấy mẫu con $q$. | Lập trình lại DP-FedC bám sát tinh thần $H_i, W_i$ + công thức phương sai chuẩn; bổ sung module tương tác cho **Coreset Tree**, **Dynamic $K$**, **IMM/ExKMC** và **Fairlets/Clusterlets**. |
| 5 | Thẻ `<head>` (Dòng 10–16) | Nạp 4 CDN bên ngoài (`fonts.googleapis`, `katex`, `lucide`). | Mất mạng sẽ vỡ công thức LaTeX, mất biểu tượng SVG và font chữ khi thuyết trình hoặc chạy offline. | Loại bỏ hoàn toàn CDN; dùng công thức HTML/Unicode/SVG tinh gọn tích hợp nội bộ, CSS font stack hệ thống chất lượng cao (`100% self-contained`). |

---

## Phần VI: Ma trận Tổng hợp, Khoảng trống Nghiên cứu & Đề xuất Kiến trúc Mới

### 6.1 Ma trận So sánh Đa chiều (Tổng hợp 7 Nhánh Tiến hóa)

| Thuật toán / Nhánh | Hình dạng cụm | Cần biết trước $K$? | Dữ liệu Luồng & Drift? | Phân tán Non-IID? | Bảo chứng DP / LDP? | Kháng ngoại lệ? | Giải thích / Công bằng? |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **K-Means++** (`2007`) | Hình cầu | **Có** | Không (tĩnh, RAM) | Không | Không | Điểm gãy = 0 | Không |
| **CluStream** (`2003`) | Hình cầu (offline) | **Có** | Có (Pyramidal) | Không | Không | Yếu (~42% ở 5% nhiễu) | Không |
| **DenStream** (`2006`) | **Bất kỳ (DBSCAN)** | **Không ($K$ động)** | **Rất tốt ($2^{-\lambda t}$)** | Không | Không | **Rất tốt (`o-MC`)** | Không |
| **StreamKM++** (`2012`) | Hình cầu | **Có** | Kém dưới Drift (mạnh tĩnh lớn) | Không (có thể gộp song song) | Không | Không | Không |
| **SDOstreamclust** (`2025`) | **Bất kỳ** | **Không** | **Rất tốt** | Không | Không | **Tốt (SDO)** | Không |
| **k-FED** (`2021`) | Hình cầu | **Có** | Không | **Rất tốt (1-shot $k'\le \sqrt{k}$)** | Không | Trung bình | Không |
| **DP-FedC** (`2023`) | Hình cầu / NMF mềm | **Có** | Không | **Tốt ($Q_2^t$ giảm dần)** | **Có ($(\epsilon,\delta)$-DP + Amp.)** | Trung bình | Không |
| **PPFC-GAN / GAN-FC** (`2025`) | Phi tuyến sâu | **Có** (server) | Không | **Tốt (GAN sinh mẫu)** | Tổng hợp / DP tùy biến | Gián tiếp | Không |
| **k-means--** (`2013`) | Hình cầu | **Có** ($+ l$) | Không | Không | Không | **Chuyên biệt (loại $l$)** | Không |
| **IMM / ExKMC** (`2020`) | Hộp trục song song | **Có** ($k \to k'$) | Không | Không | Không | Kém ở IMM nếu không cẩn thận | **Giải thích toàn cục** |
| **Fair $(k,p)$ / Clusterlets** (`2019–2025`) | Hình cầu + Cân bằng | **Có** | Không | Không | Không | Không | **Công bằng đa nhóm** |
| **IDEC / DECS** (`2017–2024`) | **Đa tạp sâu** | **Có** (trừ DeepDPM) | Không | Không | Không | DECS giảm nhiễu mờ | Mạng nơ-ron (hộp đen) |

### 6.2 4 Khoảng trống Nghiên cứu Mở (Research Gaps) Có Khả năng Công bố Cao

Giao điểm của ma trận trên bộc lộ rõ vì sao chưa có thuật toán "chén thánh" và chỉ ra 4 hướng đề tài học thuật đắt giá nhất hiện nay:

1. **Gap 1 — Gom cụm Luồng Liên bang Bảo mật dưới Concept Drift với Số cụm $K$ Biến thiên (Privacy-Preserving Streaming Federated Clustering with Dynamic $K$):**  
   `DenStream` và `SDOstreamclust` tự động điều chỉnh $K(t)$ theo thời gian nhưng đòi hỏi dữ liệu tập trung; `k-FED` và `DP-FedC` chạy phân tán nhưng giả định phân phối *dừng* (stationary) và biết trước $K$ toàn cục cố định. Hiện tại chưa có khung chuẩn giải quyết việc một nút thiết bị xuất hiện cụm mới (Drift) trong khi các nút khác chưa thấy cụm đó, mà Server vẫn tổng hợp hợp nhất được $K(t)$ mới dưới ràng buộc bảo mật DP.
2. **Gap 2 — Kháng Ngoại lệ Toàn cục Bảo mật (`Federated k-means-- with DP`):**  
   Trong `k-means--`, muốn tìm $l$ điểm ngoại lệ xa nhất phải so sánh khoảng cách toàn cục — nhưng một điểm dữ liệu nằm lẻ loi nhất lại thường là bệnh nhân hiếm nhất hoặc giao dịch đặc thù nhất (dễ bị tấn công tái định danh nhất!). Việc kết hợp lọc `o-MC` cục bộ với ngưỡng cắt bảo mật vi phân mà không làm méo tâm toàn cục vẫn là bài toán mở.
3. **Gap 3 — Dung hòa Nghịch lý `One-Shot Non-IID` (`k-FED`) với `Differential Privacy` (`DP-FedC`):**  
   `k-FED` cần gửi tâm cụm rõ ràng để Farthest-First Traversal nhận đúng các cụm nhỏ rải rác ($k' \le \sqrt{k}$); nhưng khi bơm nhiễu Gaussian DP vào các tâm cục bộ nhỏ lẻ trên thiết bị ít mẫu (với $n_i$ nhỏ làm $q_{i,t}$ và phương sai $\sigma$ phình to), nhiễu sẽ nhấn chìm ranh giới cụm inactive $\Omega(k^{1/4})$. Chưa có định lý tách biệt *noise-to-signal* tối ưu cho chế độ one-shot DP.
4. **Gap 4 — Gom cụm Liên bang Luồng Khả diễn giải & Công bằng (`Explainable & Fair Federated Streams`):**  
   Cây quyết định `IMM/ExKMC` đòi hỏi duyệt toàn bộ dữ liệu để tính ngưỡng cắt tốt nhất; `Fair (k,p)` đòi hỏi giải LP toàn cục trên biến gán cụm. Đưa cơ chế đồng bộ ngưỡng cắt cây và chuẩn công bằng liên vùng vào mạng phân tán có trôi khái niệm là hướng đi mới chưa được khai phá sâu.

---

### 6.3 Đề xuất Khung Kiến trúc Khởi đầu cho Công trình Tiếp theo: **FedDenStream-DP**

Để biến tổng hợp này thành bước đệm cho một bài báo công bố được (target: *IEEE TKDE / Information Sciences / SDM / ECML-PKDD*), báo cáo đề xuất kiến trúc **FedDenStream-DP** kết hợp bốn cơ chế đã được kiểm chứng từng phần trong báo cáo:

1. **Tầng 1 — Tóm tắt Luồng Dị biệt tại Thiết bị (Client Local Damped Micro-Clustering):**  
   Mỗi client $z$ duy trì song song `p-MC` và `o-MC` với hệ số quên $2^{-\lambda t}$ (kế thừa từ `DenStream`), không cần giả định trước số cụm cục bộ $k^{(z)}$ và tự cô lập nhiễu địa phương trước khi truyền tin.
2. **Tầng 2 — Truyền Tóm tắt Bảo mật Cấp Nhóm (`Differentially Private Sketching`):**  
   Định kỳ theo chu kỳ kiểm tra hoặc phát hiện trôi khái niệm cục bộ, client chỉ tải lên các `p-MC` đủ điều kiện trọng số ($w_p \ge w_{\min}$ để chặn độ nhạy sensitivity bị thổi phồng bởi cụm 1 điểm!), cộng nhiễu Gaussian theo cơ chế chuẩn hóa cắt biên và khuếch đại bằng lấy mẫu client PCP (`DP-FedC` + `Adaptive-Harmony` range clipping).
3. **Tầng 3 — Hợp nhất Đồ thị Mật độ Toàn cục & Đọc Số cụm $K(t)$ Động (Server Density-Graph Merge):**  
   Server không chạy Lloyd cố định $K$, mà xây đồ thị nối hai `p-MC` nhiễu hóa từ các client khác nhau nếu $\text{dist}(\tilde{c}_a, \tilde{c}_b) \le 2\epsilon_{\text{eff}}(\sigma_{\text{DP}})$ (bán kính hiệu chỉnh theo độ lệch chuẩn nhiễu DP!), từ đó chiết xuất các thành phần liên thông làm cụm toàn cục với **số lượng $K(t)$ biến thiên tự động**.
4. **Tầng 4 — Hậu kiểm & Đánh giá Liên tục (Validation & Auditing):**  
   Đánh giá chất lượng trực tuyến trên tập `DriftStream` giả lập (`CapyMOA`/`River`) thông qua **Temporal Silhouette ($TS$)** thay cho Silhouette tĩnh; tùy chọn gắn thêm hậu kiểm cây ngưỡng `ExKMC` trên các tâm `p-MC` toàn cục để giải thích luật sinh cụm và kiểm soát công bằng nhóm qua trọng số khớp cụm.

**Lộ trình kiểm chứng khả thi đề xuất:**
- *Giai đoạn 1 (Chứng minh khái niệm):* Thực nghiệm trên benchmark dữ liệu luồng tổng hợp có Concept Drift (tương tự 200 tập `nonst`/`mov`/`seq` trong bài `Temporal Silhouette` 2024 + phân chia Non-IID `Dirichlet` như trong `DP-FedC` 2023).
- *Giai đoạn 2 (Phân tích lý thuyết):* Chứng minh chặn độ nhạy của tâm `p-MC` có trọng số tối thiểu $w \ge \beta\mu$ dưới phép bỏ 1 điểm dữ liệu ($\Delta_2 \le \frac{2R}{\beta\mu}$), mở khóa bài toán tính ngân sách bảo mật $(\epsilon, \delta)$-DP chặt hơn so với gửi tâm 1 điểm!
- *Giai đoạn 3 (So sánh chuẩn):* Đối chiếu trực tiếp với `DenStream` tập trung (cận trên oracle), `k-FED` (không DP/không luồng), `DP-FedC` (tĩnh/biết trước $K$), và `StreamKM++` theo thước đo kép: **AMI**, **Temporal Silhouette ($TS$)**, **Ngân sách $\epsilon$**, và **Chi phí truyền thông (bytes/round)**.

---

## Tài liệu Tham khảo Chính (Selected Bibliography)

1. Aggarwal, C. C., Han, J., Wang, J., & Yu, P. S. (2003). A framework for clustering evolving data streams. *VLDB*, 81–92. `[Full-PDF Verified]`
2. Cao, F., Ester, M., Qian, W., & Zhou, A. (2006). Density-based clustering over an evolving data stream with noise. *SIAM SDM*, 328–339. `[Full-PDF Verified]`
3. Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. *ACM-SIAM SODA*, 1027–1035. `[Metadata & Abstract Verified via Web]`
4. Kranen, P., Assent, I., Baldauf, C., & Seidl, T. (2011). The ClusTree: indexing micro-clusters for anytime stream mining. *Knowledge and Information Systems*, 29(2), 249–272. `[Metadata & Abstract Verified via Web]`
5. Ackermann, M. R., Lammersen, C., Märtens, M., Raupach, C., Sohler, C., & Swierkot, K. (2012). StreamKM++: A clustering algorithm for data streams. *ACM Journal of Experimental Algorithmics*, 17, 2–4. `[Full-PDF Verified]`
6. Chawla, S., & Gionis, A. (2013). k-means--: A unified approach to clustering and outlier detection. *SIAM SDM*, 189–197. `[Metadata & Abstract Verified via Web]`
7. Xie, J., Girshick, R., & Farhadi, A. (2016). Unsupervised deep embedding for clustering analysis. *ICML*, 478–487. `[Full-PDF Verified]`
8. Guo, X., Gao, L., Liu, X., & Yin, J. (2017). Improved deep embedded clustering with local structure preservation. *IJCAI*, 1753–1759. `[Full-PDF Verified]`
9. Chierichetti, F., Kumar, R., Lattanzi, S., & Vassilvitskii, S. (2017). Fair clustering through fairlets. *NeurIPS*, 30. `[Full-PDF Verified]`
10. Bera, S., Chakrabarty, D., Flores, N., & Negahbani, M. (2019). Fair algorithms for clustering. *NeurIPS*, 32. `[Full-PDF Verified]`
11. Dasgupta, S., Frost, N., Moshkovitz, M., & Rashtchian, C. (2020). Explainable k-means and k-medians clustering. *ICML*, 7055–7065. `[Full-PDF Verified]`
12. Frost, N., Moshkovitz, M., & Rashtchian, C. (2020). ExKMC: Expanding explainable k-means clustering. *arXiv:2006.02399v2*. `[Full-PDF Verified]`
13. Dennis, D. K., Li, T., & Smith, V. (2021). Heterogeneity for the win: One-shot federated clustering. *ICML (PMLR 139)*, 2611–2620. `[Full-PDF Verified]`
14. Montiel, J., et al. (2021). River: machine learning for streaming data in Python. *JMLR*, 22(110), 1–8. `[Full-PDF Verified]`
15. Zhao, J., Yang, M., Zheng, J., Feng, J., & Matwin, S. (2022). Efficiency-optimized data perturbation in local differential privacy for federated learning. *Research Square Preprint*. `[Full-PDF Verified]`
16. Li, Y., Wang, S., Chi, C.-Y., & Quek, T. Q. S. (2023). Differentially private federated clustering over Non-IID data. *arXiv:2301.00955v3*. `[Full-PDF Verified]`
17. Iglesias Vázquez, F., & Zseby, T. (2024). Temporal silhouette: validation of stream clustering robust to concept drift. *Machine Learning*, 113, 2067–2091. `[Full-PDF Verified]`
18. Cheng, Z., Li, F., Wang, J., & Qian, Y. (2024). Deep embedding clustering driven by sample stability. *IJCAI-24*, 3854–3862. `[Full-PDF Verified]`
19. Gomes, H. M., et al. (2025). CapyMOA: Efficient machine learning for data streams in Python. *arXiv:2502.07432v1*. `[Full-PDF Verified]`
20. Setzu, M., & Guidotti, R. (2025). Fair clustering with clusterlets. *arXiv:2505.06259v1*. `[Full-PDF Verified]`
21. Zhao, J., Wang, W., Wang, J., Zhang, S.-Y., Fan, Z., & Matwin, S. (2025). Privacy-preserved federated clustering with Non-IID data via GANs. *The Journal of Supercomputing*, 81(4). DOI: `10.1007/s11227-025-07006-2`. `[Metadata & Abstract Verified via Web]`
22. Iglesias, F., Konzett, S., Zseby, T., & Bifet, A. (2025). Stream clustering robust to concept drift. *IJCNN*. DOI: `10.1109/IJCNN64981.2025.11227664`. `[Metadata & Abstract Verified via Web]`
23. Rajpar, S. A., Chen, H.-S., & Ashiru, A. (2026). Cross-device privacy preservation time series clustering in IoT networks space with federated learning algorithm. *Int. J. Machine Learning and Cybernetics*. `[Metadata & Abstract Verified via Web]`
24. Ding, S., Li, C., Guo, L., & Yang, Q. (2026). Federated clustering: An overview of algorithm evolution and research prospects. *IEEE TPAMI*, 48, 12816–12835. `[Metadata & Abstract Verified via Web]`
25. Pourhaji Aghayengejeh, N., Balafar, M. A., Tanha, J., & Selver, M. A. (2026). Beyond predefined clusters: A comprehensive review of clustering methods for unknown numbers of clusters. *IEEE TKDE*, 38(7), 4121–4138. DOI: `10.1109/TKDE.2026.3680286`. `[Metadata & Abstract Verified via Web]`
