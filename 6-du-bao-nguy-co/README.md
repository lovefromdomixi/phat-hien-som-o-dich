# Dự báo nguy cơ và ngưỡng 3/4/5 ca

Phần này thử một ý: nơi nguy cơ cao thì báo động từ 3 ca, nơi nguy cơ thấp thì chờ đủ 5 ca, còn lại 4 ca. Đọc `Bao-cao-du-bao-nguy-co.docx` trước (6 trang): cách làm, kết quả ở Đài Loan, phần thử ở Việt Nam, app và hạn chế.

![Hai khung: độ trễ theo số lần báo nhầm của từng quy tắc, và mỗi quy tắc sớm hơn đếm cố định bao nhiêu ngày](dai-loan/hinh_nguong_345.png)

Ở cùng số lần báo nhầm, quy tắc 3/4/5 báo sớm hơn khoảng 1,6 ngày (khoảng tin cậy 95%: 0,2 đến 2,9). Bằng chứng còn mỏng, vì 298 trong 300 ổ dịch thuộc hai năm 2015 và 2023.

## Trong thư mục này

| Đường dẫn | Nội dung |
|---|---|
| `Bao-cao-du-bao-nguy-co.docx` | Báo cáo của cả phần 6 |
| `dai-loan/` | Quy tắc 3/4/5 trên ca thật ở Đài Nam và Cao Hùng: mã, kết quả, đề cương. Muốn hiểu mã, đọc `dai-loan/ma/README.md` |
| `viet-nam/` | Dự báo theo tháng cho 62 huyện cũ |
| `anh-app/` | Ba ảnh màn hình app |
| `kha-thi/` | Phép thử đầu tiên với quy tắc đếm cố định, chỉ trên 2002-2014 |
| `du-lieu-ca/`, `thoi-tiet/` | Ca ở Việt Nam; mẫu thời tiết và so sánh với trạm đo |
| `nguon-ca-benh.csv`, `nguon-thoi-tiet.csv` | Các nguồn dữ liệu đã xem |
| `nghien-cuu-gan-nhat.csv`, `nhat-ky-tim-tai-lieu.md` | Các nghiên cứu gần nhất và nhật ký tìm tài liệu |

## App

App chạy trên Windows với SQL Server. Tải ở mục [Releases](https://github.com/lovefromdomixi/phat-hien-som-o-dich/releases/latest), rồi làm theo `HUONG-DAN.md` trong gói.

| Ảnh | Nội dung |
|---|---|
| `anh-app/can-bo-dai-nam.png` | Màn hình cán bộ Đài Nam, ngày 25/07/2023 |
| `anh-app/nhap-5-ca-gia-lap.png` | Sau khi nhập 5 ca giả lập, app chạy lại và hiện một vòng báo động |
| `anh-app/nguoi-xem.png` | Màn hình người xem: chỉ có số ca theo tuần, từ 1 đến 4 ca ghi "<5" |

Ba ảnh chụp khi chạy app với một database thay thế, trên máy không tải được bản đồ nền đường phố. Ảnh không chứng minh phần mã hóa và phân quyền của SQL Server.
