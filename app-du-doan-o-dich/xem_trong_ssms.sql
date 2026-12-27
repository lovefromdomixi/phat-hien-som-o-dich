-- Mở trong SSMS rồi bấm Execute. Tệp này chỉ đọc, không sửa dữ liệu.
USE DuDoanODich;
-- 1. Mã hóa cả tệp: 3 là đã mã hóa xong
SELECT DB_NAME(database_id) AS ten, encryption_state FROM sys.dm_database_encryption_keys WHERE database_id = DB_ID();
-- 2. Cột nào được mã hóa riêng
SELECT OBJECT_NAME(object_id) AS bang, name AS cot, encryption_type_desc FROM sys.columns WHERE encryption_type IS NOT NULL;
-- 3. Vai trò nào được làm gì, trên bảng hay khu nào
SELECT USER_NAME(grantee_principal_id) AS vai_tro, state_desc AS cho_hay_cam, permission_name AS quyen,
       CASE class WHEN 3 THEN N'cả khu ' + SCHEMA_NAME(major_id)
                  ELSE OBJECT_SCHEMA_NAME(major_id) + '.' + OBJECT_NAME(major_id) END AS tren
FROM sys.database_permissions
WHERE class IN (1, 3) AND USER_NAME(grantee_principal_id) IN ('app_dangnhap','app_canbo','app_xem','app_quantri','mo_hinh')
ORDER BY vai_tro, tren;
-- 4. Lọc theo khu: 1 là đang bật
SELECT name, is_enabled FROM sys.security_policies;
GO
-- 5. Đóng vai cán bộ Đài Nam: chỉ thấy ca của Đài Nam (67000)
EXEC sp_set_session_context N'ma_khu', '67000';
EXECUTE AS USER = 'app_canbo';
SELECT TOP 10 * FROM an_danh.ca ORDER BY ma_ca DESC;
REVERT;
GO
-- 6. Đóng vai quản trị: tên, điện thoại, địa chỉ chỉ hiện dạng mã 0x... (bảng trống nếu chưa nhập ca nào)
EXECUTE AS USER = 'app_quantri';
SELECT * FROM danh_tinh.benh_nhan;
REVERT;
GO
-- 7. Đóng vai người xem: câu này PHẢI báo lỗi "permission was denied"
EXECUTE AS USER = 'app_xem';
SELECT * FROM danh_tinh.benh_nhan;
GO
REVERT;
