-- Thủ tục cho đăng nhập, quản lý tài khoản, nhật ký và xóa ca thử.
CREATE PROCEDURE bao_mat.tra_nguoi_dung @ten varchar(40) AS
SELECT ten,mat_khau_bam,vai_tro,ma_khu,khoa,CAST(CASE WHEN tam_khoa_den>sysdatetime() THEN 1 ELSE 0 END AS bit) tam_khoa
FROM bao_mat.nguoi_dung WHERE ten=@ten;
GO
-- Sai 5 lần liên tiếp thì khóa tạm 10 phút.
CREATE PROCEDURE bao_mat.ghi_dang_nhap @ten varchar(40),@dung bit AS
BEGIN
  SET NOCOUNT ON;
  IF @dung=1 UPDATE bao_mat.nguoi_dung SET sai_lien_tiep=0,tam_khoa_den=NULL WHERE ten=@ten;
  ELSE UPDATE bao_mat.nguoi_dung SET
    sai_lien_tiep=CASE WHEN sai_lien_tiep>=4 THEN 0 ELSE sai_lien_tiep+1 END,
    tam_khoa_den=CASE WHEN sai_lien_tiep>=4 THEN dateadd(minute,10,sysdatetime()) ELSE tam_khoa_den END WHERE ten=@ten;
  INSERT bao_mat.nhat_ky(ten,hanh_dong) VALUES(@ten,CASE WHEN @dung=1 THEN N'Đăng nhập' ELSE N'Đăng nhập sai' END);
END
GO
CREATE PROCEDURE bao_mat.ghi_nhat_ky @ten varchar(40),@hanh_dong nvarchar(40),@ma_ca int=NULL,@chi_tiet nvarchar(200)=NULL AS
INSERT bao_mat.nhat_ky(ten,hanh_dong,ma_ca,chi_tiet) VALUES(@ten,@hanh_dong,@ma_ca,@chi_tiet);
GO
CREATE VIEW bao_mat.ds_nguoi_dung AS
SELECT ten,vai_tro,ma_khu,khoa,tam_khoa_den FROM bao_mat.nguoi_dung;
GO
CREATE PROCEDURE bao_mat.them_nguoi_dung @ten varchar(40),@bam varchar(255),@vai_tro varchar(10),@ma_khu varchar(10)=NULL AS
INSERT bao_mat.nguoi_dung(ten,mat_khau_bam,vai_tro,ma_khu) VALUES(@ten,@bam,@vai_tro,@ma_khu);
GO
CREATE PROCEDURE bao_mat.dat_mat_khau @ten varchar(40),@bam varchar(255) AS
UPDATE bao_mat.nguoi_dung SET mat_khau_bam=@bam,sai_lien_tiep=0,tam_khoa_den=NULL WHERE ten=@ten;
GO
CREATE PROCEDURE bao_mat.dat_khoa @ten varchar(40),@khoa bit AS
UPDATE bao_mat.nguoi_dung SET khoa=@khoa WHERE ten=@ten;
GO
-- Chỉ xóa ca đánh dấu "thu"; lọc theo dòng vẫn áp dụng nên cán bộ chỉ xóa được ca thử của khu mình.
CREATE PROCEDURE an_danh.xoa_ca_thu AS
BEGIN
  SET NOCOUNT ON;
  DELETE an_danh.ca WHERE nguon='thu';
  SELECT @@ROWCOUNT;
END
GO
-- Xóa một ca do người nhập (nhập nhầm). Không xóa được ca từ dữ liệu Đài Loan.
CREATE PROCEDURE an_danh.xoa_ca_nhap @ma_ca int AS
BEGIN
  SET NOCOUNT ON;
  DELETE an_danh.ca WHERE ma_ca=@ma_ca AND nguon<>'dai_loan';
  SELECT @@ROWCOUNT;
END
GO
