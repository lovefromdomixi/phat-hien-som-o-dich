# App dự đoán ổ dịch: cài đặt và trình bày

App chạy trên một máy Windows 10 hoặc 11 (64-bit, chip Intel/AMD). Dữ liệu là ca sốt xuất huyết của Đài Nam và Cao Hùng từ 1998. App dự đoán được từ năm 2007, các năm trước chỉ dùng để học.

## 1. Cài phần mềm cần có

1. **SQL Server 2025 Standard Developer** (miễn phí, chỉ để học và thử): https://www.microsoft.com/en-us/sql-server/sql-server-downloads
   Chọn kiểu cài **Custom**. Ở bước *Database Engine Configuration*, chọn **Mixed Mode**, đặt mật khẩu `sa`, rồi bấm **Add Current User**.
   Bản Express cũng dùng được, nhưng không có lớp mã hóa cả tệp (TDE).
2. **ODBC Driver 18 for SQL Server** (x64): https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
3. **Python 3.12** (64-bit): https://www.python.org/downloads/windows/
4. Nên có **SQL Server Management Studio (SSMS)** để cho thầy cô xem database.

Đã lỡ cài kiểu Basic? Trong SSMS: chuột phải vào tên máy chủ > Properties > Security > chọn *SQL Server and Windows Authentication mode*, rồi khởi động lại dịch vụ SQL Server.

## 2. Cài app

Mở **Command Prompt** (không dùng PowerShell 7) trong thư mục này. Dùng đúng tài khoản Windows mà bạn sẽ chạy app về sau, vì khóa giải mã nằm trong tài khoản đó.

    py -3.12 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python cai_dat.py
    .venv\Scripts\python mo_hinh\chay.py --tu 2023-05-15 --den 2023-09-15

- `cai_dat.py` in ra bốn tài khoản web cùng mật khẩu, **chỉ một lần**. Hãy chép lại ngay.
- Nếu SQL Server có tên instance (hay gặp ở bản Express), thêm `--may-chu .\SQLEXPRESS`.
- Lệnh cuối chạy mô hình cho mùa dịch 2023. Lần đầu lâu hơn các lần sau.

### Đã cài bản cũ (học từ 2007) thì nâng cấp

Đóng app, chép đè các tệp mới vào **đúng thư mục đã cài**, rồi chạy lệnh dưới đây. Đừng xóa `cau_hinh.json`: tệp này không có trên GitHub, mất nó là mất đường vào database.

    .venv\Scripts\python nang_cap_1998.py

Lệnh này thêm ca 1998-2006 và tính lại các ngày đã chạy, mất khoảng một phút. Tài khoản, mật khẩu, ca đã nhập và nhật ký giữ nguyên. Lỡ tắt giữa chừng thì chạy lại lệnh đó. Dòng cảnh báo `FutureWarning` của sklearn là vô hại.

## 3. Mở app

Bấm đúp `mo_app.bat`, hoặc chạy `.venv\Scripts\python web\app.py` rồi mở http://127.0.0.1:8000. Đóng cửa sổ đen là tắt app. Bản đồ nền cần có mạng; không có mạng thì ô nguy cơ, ca và báo động vẫn hiện.

| Tài khoản | Xem được gì |
|---|---|
| `canbo_dainam`, `canbo_caohung` | Bản đồ, báo động, nhập ca và danh tính của khu mình |
| `nguoixem` | Số ca theo tuần trong ô 5 km, số 1 đến 4 ghi là "<5" |
| `quantri` | Tài khoản, nhật ký, bảng danh tính ở dạng mã hóa |

## 4. Trình bày trong 5 phút

1. Vào `canbo_dainam`, bấm **Phát lại** để xem mùa dịch 2023 lan ra.
2. Chọn ngày **06/06/2023**, bấm **Xem**: chưa có báo động.
3. Vào **Nhập ca**, nhập tệp `mau\ca_gia_lap_dai_nam.csv` (5 ca giả lập, để nguyên dấu chọn "Ca thử"). App chạy lại mô hình (chờ khoảng 20 giây hoặc hơn) rồi hiện một báo động ở ngày 06/06.
4. Vào **Ca đã nhập**, bấm **Mở danh tính** của một ca: cán bộ đọc được tên.
5. Vào `quantri` ở cửa sổ ẩn danh: cùng bảng đó chỉ là chuỗi mã hóa, và nhật ký ghi lại ai vừa mở.
6. Vào `nguoixem`: chỉ có số tổng hợp.
7. Trở lại `canbo_dainam` > **Ca đã nhập** > **Xóa hết ca thử** để trả dữ liệu về như cũ.

## 5. Những điều cần nói đúng

- Mã hóa bảo vệ tệp database, bản sao lưu và mọi tài khoản SQL không có khóa. Trong demo, khóa nằm cùng máy, nên người dùng được tài khoản Windows này vẫn giải mã được. Quản trị web cũng có thể đặt lại mật khẩu của cán bộ rồi đăng nhập thay họ; việc đó được ghi vào nhật ký. Dùng thật phải tách khóa sang máy khác và chia người giữ quyền.
- Mô hình báo sớm hơn cách luôn chờ một số ca cố định khoảng 1,6 ngày, khi hai cách có cùng số lần báo nhầm (khoảng tin cậy 95%: 0,2 đến 2,9; dữ liệu 2015-2024). App dùng đúng mô hình này: học từ 1998 và học lại vào ngày 1/1 mỗi năm. Kết quả chủ yếu dựa vào hai đợt dịch lớn 2015 và 2023, nên hãy nói "khoảng 1,6 ngày trên dữ liệu Đài Loan", đừng hứa như vậy cho nơi khác.
- Trong mùa dịch 2023 ở Đài Nam, hơn 99% lượt báo động dùng ngưỡng 3 ca. Đừng nói app chỉ được chắc chắn nơi sắp có ổ dịch.
- "Vòng báo động" đếm theo từng ngày và có thể chồng nhau, không phải số ổ dịch.
- Dữ liệu ca dừng ở tháng 11/2025. App không tự lấy ca mới.
- Bản đồ nền tải từ OpenStreetMap, nên máy chủ của họ biết vùng bản đồ đang xem, nhưng không nhận dữ liệu ca.

## 6. Chạy mỗi đêm (không bắt buộc)

Trong Task Scheduler, tạo một tác vụ hằng ngày chạy `chay_dem.bat` bằng chính tài khoản Windows đã cài app. Kết quả ghi vào `nhat_ky_dem.txt`. Máy tắt vài đêm thì lần chạy sau tự chạy bù, tối đa 31 ngày.

## 7. Khi có trục trặc

- **Quên mật khẩu web:** `.venv\Scripts\python cai_dat.py --dat-mat-khau quantri`
- **Báo thiếu thời tiết:** `.venv\Scripts\python cap_nhat_thoi_tiet.py` (cần mạng)
- **Cài lại từ đầu:** `.venv\Scripts\python cai_dat.py --go-bo`. Lệnh này xóa hẳn database của app và có hỏi lại trước khi xóa.
- **Giữ kín** `cau_hinh.json`: tệp chứa mọi mật khẩu kết nối. `.gitignore` chặn tệp này khi dùng lệnh git, nhưng nếu kéo thả tệp lên trang GitHub thì phải tự bỏ nó ra.
- **Đổi máy hoặc cài lại Windows** sẽ mất khóa danh tính. Muốn giữ thì mở `certmgr.msc` > Personal > Certificates, xuất chứng chỉ "DuDoanODich Always Encrypted" kèm khóa riêng (tệp .pfx).

## 8. Chạy kiểm tra

    .venv\Scripts\python -m pip install pytest
    set SQL_THU=DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;Trusted_Connection=yes;TrustServerCertificate=yes;
    .venv\Scripts\python -m pytest tests

Bộ kiểm tra dùng hai database riêng, `DuDoanODich_Test` và `DuDoanODich_Test_cu`, không đụng tới dữ liệu của app. Cái đầu còn lại sau khi chạy, xóa trong SSMS được.

## Nguồn

- Ca bệnh: 衛生福利部疾病管制署 [2025] 登革熱1998年起每日確定病例統計 (https://data.gov.tw/dataset/179294), lấy qua github.com/kiang/dengue. 此開放資料依政府資料開放授權條款 (Open Government Data License) 進行公眾釋出，使用者於遵守本條款各項規定之前提下，得利用之。 https://data.gov.tw/license . Đã lọc ca lây trong nước và đổi tọa độ sang mét. CDC Đài Loan không bảo trợ app này. Bản sao này chưa được đối chiếu từng dòng với tệp gốc.
- Thời tiết: ERA5 (Copernicus) qua Open-Meteo, CC BY 4.0.
- Leaflet (BSD-2), phông Hanken Grotesk (OFL), bản đồ nền © OpenStreetMap.
