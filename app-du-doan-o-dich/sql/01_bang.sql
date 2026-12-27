-- Bốn khu dữ liệu và các bảng. cai_dat.py chạy tệp này trong database mới tạo.
CREATE SCHEMA danh_tinh;
GO
CREATE SCHEMA an_danh;
GO
CREATE SCHEMA ket_qua;
GO
CREATE SCHEMA bao_mat;
GO
CREATE TABLE ket_qua.khu(
  ma_khu varchar(10) NOT NULL PRIMARY KEY,
  ten nvarchar(50) NOT NULL);
INSERT ket_qua.khu VALUES('67000',N'Đài Nam'),('64000',N'Cao Hùng');
GO
-- nguon: dai_loan = dữ liệu công khai; nhap = cán bộ nhập; thu = ca thử, xóa được trong app và không dùng để học
CREATE TABLE an_danh.ca(
  ma_ca int IDENTITY PRIMARY KEY,
  ma_khu varchar(10) NOT NULL REFERENCES ket_qua.khu,
  ngay_khoi_phat date NOT NULL,
  ngay_thong_bao date NOT NULL,
  x_m float NOT NULL,
  y_m float NOT NULL,
  nguon varchar(10) NOT NULL CHECK(nguon IN('dai_loan','nhap','thu')),
  UNIQUE(ma_ca,ma_khu),
  CHECK(ngay_thong_bao>=ngay_khoi_phat));
CREATE INDEX ca_theo_ngay ON an_danh.ca(ma_khu,ngay_thong_bao);
CREATE TABLE an_danh.thoi_tiet(
  ma_khu varchar(10) NOT NULL REFERENCES ket_qua.khu,
  ngay date NOT NULL,
  nhiet float NULL,
  mua float NULL,
  PRIMARY KEY(ma_khu,ngay));
GO
CREATE TABLE ket_qua.mo_hinh(
  phien_ban int IDENTITY PRIMARY KEY,
  nam int NOT NULL,
  hoc_tu date NOT NULL,
  hoc_den date NOT NULL,
  so_ca_hoc int NOT NULL,
  he_so nvarchar(max) NOT NULL,
  tao_luc datetime2(0) NOT NULL DEFAULT sysdatetime());
CREATE TABLE ket_qua.lan_chay(
  ma_khu varchar(10) NOT NULL REFERENCES ket_qua.khu,
  ngay date NOT NULL,
  phien_ban int NOT NULL REFERENCES ket_qua.mo_hinh,
  ca_moi int NOT NULL,
  chay_luc datetime2(0) NOT NULL DEFAULT sysdatetime(),
  PRIMARY KEY(ma_khu,ngay));
-- Các vòng 150 m có báo động
CREATE TABLE ket_qua.bao_dong(
  ma_khu varchar(10) NOT NULL,
  ngay date NOT NULL,
  x_m float NOT NULL,
  y_m float NOT NULL,
  so_ca int NOT NULL,
  nguong tinyint NOT NULL,
  PRIMARY KEY(ma_khu,ngay,x_m,y_m),
  CHECK(so_ca>=nguong));
-- Mức nguy cơ từng ô 1 km: 0 thấp, 1 vừa, 2 cao
CREATE TABLE ket_qua.nguy_co(
  ma_khu varchar(10) NOT NULL,
  ngay date NOT NULL,
  ox smallint NOT NULL,
  oy smallint NOT NULL,
  muc tinyint NOT NULL,
  PRIMARY KEY(ma_khu,ngay,ox,oy));
-- Bảng duy nhất người xem đọc được. so_ca NULL nghĩa là từ 1 đến 4 ca, đã che; khi đó muc cũng NULL.
CREATE TABLE ket_qua.tuan_cong_khai(
  ma_khu varchar(10) NOT NULL REFERENCES ket_qua.khu,
  den_ngay date NOT NULL,
  ox smallint NOT NULL,
  oy smallint NOT NULL,
  so_ca int NULL CHECK(so_ca>=5),
  muc tinyint NULL,
  PRIMARY KEY(ma_khu,den_ngay,ox,oy));
CREATE TABLE ket_qua.tuan_da_chay(
  ma_khu varchar(10) NOT NULL REFERENCES ket_qua.khu,
  den_ngay date NOT NULL,
  PRIMARY KEY(ma_khu,den_ngay));
GO
CREATE TABLE bao_mat.nguoi_dung(
  ten varchar(40) NOT NULL PRIMARY KEY,
  mat_khau_bam varchar(255) NOT NULL,
  vai_tro varchar(10) NOT NULL CHECK(vai_tro IN('canbo','xem','quantri')),
  ma_khu varchar(10) NULL REFERENCES ket_qua.khu,
  khoa bit NOT NULL DEFAULT 0,
  sai_lien_tiep int NOT NULL DEFAULT 0,
  tam_khoa_den datetime2(0) NULL,
  CHECK((vai_tro='canbo' AND ma_khu IS NOT NULL) OR (vai_tro<>'canbo' AND ma_khu IS NULL)));
CREATE TABLE bao_mat.nhat_ky(
  id bigint IDENTITY PRIMARY KEY,
  luc datetime2(0) NOT NULL DEFAULT sysdatetime(),
  ten varchar(40) NOT NULL,
  hanh_dong nvarchar(40) NOT NULL,
  ma_ca int NULL,
  chi_tiet nvarchar(200) NULL);
GO
