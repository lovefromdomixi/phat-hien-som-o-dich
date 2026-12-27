-- Người dùng SQL và quyền. Login đã được cai_dat.py tạo trước, mỗi vai trò một login.
CREATE USER app_dangnhap FOR LOGIN [{tien_to}app_dangnhap];
CREATE USER app_canbo FOR LOGIN [{tien_to}app_canbo];
CREATE USER app_xem FOR LOGIN [{tien_to}app_xem];
CREATE USER app_quantri FOR LOGIN [{tien_to}app_quantri];
CREATE USER mo_hinh FOR LOGIN [{tien_to}mo_hinh];
GO
GRANT EXECUTE ON bao_mat.tra_nguoi_dung TO app_dangnhap;
GRANT EXECUTE ON bao_mat.ghi_dang_nhap TO app_dangnhap;

GRANT SELECT,INSERT,UPDATE ON SCHEMA::danh_tinh TO app_canbo;
GRANT SELECT,INSERT ON an_danh.ca TO app_canbo;
GRANT EXECUTE ON an_danh.xoa_ca_thu TO app_canbo;
GRANT EXECUTE ON an_danh.xoa_ca_nhap TO app_canbo;
GRANT SELECT ON SCHEMA::ket_qua TO app_canbo;
GRANT EXECUTE ON bao_mat.ghi_nhat_ky TO app_canbo;

GRANT SELECT ON ket_qua.khu TO app_xem;
GRANT SELECT ON ket_qua.tuan_cong_khai TO app_xem;
GRANT SELECT ON ket_qua.tuan_da_chay TO app_xem;

GRANT SELECT ON SCHEMA::danh_tinh TO app_quantri;
GRANT SELECT ON SCHEMA::ket_qua TO app_quantri;
GRANT SELECT ON bao_mat.ds_nguoi_dung TO app_quantri;
GRANT SELECT ON bao_mat.nhat_ky TO app_quantri;
GRANT EXECUTE ON bao_mat.them_nguoi_dung TO app_quantri;
GRANT EXECUTE ON bao_mat.dat_mat_khau TO app_quantri;
GRANT EXECUTE ON bao_mat.dat_khoa TO app_quantri;
GRANT EXECUTE ON bao_mat.ghi_nhat_ky TO app_quantri;

GRANT SELECT ON SCHEMA::an_danh TO mo_hinh;
GRANT INSERT ON an_danh.thoi_tiet TO mo_hinh;
GRANT SELECT,INSERT,DELETE ON SCHEMA::ket_qua TO mo_hinh;
DENY SELECT,INSERT,UPDATE,DELETE ON SCHEMA::danh_tinh TO mo_hinh;
-- Cần để driver biết cột nào mã hóa và khóa nằm ở đâu; không làm lộ khóa.
GRANT VIEW ANY COLUMN MASTER KEY DEFINITION TO app_canbo,app_quantri;
GRANT VIEW ANY COLUMN ENCRYPTION KEY DEFINITION TO app_canbo,app_quantri;
GO
-- Lọc theo dòng. Cán bộ chỉ thấy khu ghi trong phiên; phiên chưa ghi khu thì không thấy dòng nào.
CREATE FUNCTION bao_mat.loc_ca(@ma_khu varchar(10)) RETURNS TABLE WITH SCHEMABINDING AS RETURN
SELECT 1 ok WHERE USER_NAME()=N'mo_hinh'
  OR (USER_NAME()=N'app_canbo' AND @ma_khu=CAST(SESSION_CONTEXT(N'ma_khu') AS varchar(10)));
GO
-- Ca do cán bộ thêm không được mang nhãn dữ liệu Đài Loan, vì nhãn đó không xóa được trong app.
CREATE FUNCTION bao_mat.loc_them_ca(@ma_khu varchar(10),@nguon varchar(10)) RETURNS TABLE WITH SCHEMABINDING AS RETURN
SELECT 1 ok WHERE USER_NAME()=N'app_canbo' AND @nguon<>'dai_loan' AND @ma_khu=CAST(SESSION_CONTEXT(N'ma_khu') AS varchar(10));
GO
CREATE FUNCTION bao_mat.loc_ket_qua(@ma_khu varchar(10)) RETURNS TABLE WITH SCHEMABINDING AS RETURN
SELECT 1 ok WHERE USER_NAME() IN(N'mo_hinh',N'app_quantri')
  OR (USER_NAME()=N'app_canbo' AND @ma_khu=CAST(SESSION_CONTEXT(N'ma_khu') AS varchar(10)));
GO
CREATE FUNCTION bao_mat.loc_danh_tinh(@ma_khu varchar(10)) RETURNS TABLE WITH SCHEMABINDING AS RETURN
SELECT 1 ok WHERE USER_NAME()=N'app_quantri'
  OR (USER_NAME()=N'app_canbo' AND @ma_khu=CAST(SESSION_CONTEXT(N'ma_khu') AS varchar(10)));
GO
CREATE SECURITY POLICY bao_mat.loc_theo_khu
  ADD FILTER PREDICATE bao_mat.loc_ca(ma_khu) ON an_danh.ca,
  ADD BLOCK PREDICATE bao_mat.loc_them_ca(ma_khu,nguon) ON an_danh.ca AFTER INSERT,
  ADD BLOCK PREDICATE bao_mat.loc_ca(ma_khu) ON an_danh.ca BEFORE DELETE,
  ADD FILTER PREDICATE bao_mat.loc_ket_qua(ma_khu) ON ket_qua.lan_chay,
  ADD FILTER PREDICATE bao_mat.loc_ket_qua(ma_khu) ON ket_qua.bao_dong,
  ADD FILTER PREDICATE bao_mat.loc_ket_qua(ma_khu) ON ket_qua.nguy_co,
  ADD FILTER PREDICATE bao_mat.loc_danh_tinh(ma_khu) ON danh_tinh.benh_nhan,
  ADD BLOCK PREDICATE bao_mat.loc_danh_tinh(ma_khu) ON danh_tinh.benh_nhan
  WITH(STATE=ON);
GO
