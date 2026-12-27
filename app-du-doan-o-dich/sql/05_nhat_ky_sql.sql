-- SQL Server Audit: ai đọc hay sửa bảng danh tính, ai đổi chính sách lọc hoặc cấu trúc bảng.
USE master;
CREATE SERVER AUDIT [{csdl}_audit] TO FILE(FILEPATH=N'{thu_muc_nhat_ky}',MAXSIZE=50 MB,MAX_ROLLOVER_FILES=10);
ALTER SERVER AUDIT [{csdl}_audit] WITH(STATE=ON);
GO
USE [{csdl}];
CREATE DATABASE AUDIT SPECIFICATION theo_doi FOR SERVER AUDIT [{csdl}_audit]
  ADD(SELECT,INSERT,UPDATE,DELETE ON SCHEMA::danh_tinh BY public),
  ADD(SCHEMA_OBJECT_CHANGE_GROUP)
  WITH(STATE=ON);
GO
