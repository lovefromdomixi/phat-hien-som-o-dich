-- TDE: mã hóa tệp database và bản sao lưu. Không có trên bản Express.
USE master;
IF NOT EXISTS(SELECT 1 FROM sys.symmetric_keys WHERE name='##MS_DatabaseMasterKey##')
  CREATE MASTER KEY ENCRYPTION BY PASSWORD='{mk_khoa_chu}';
CREATE CERTIFICATE [{csdl}_tde] WITH SUBJECT='TDE {csdl}',EXPIRY_DATE='20461231';
BACKUP CERTIFICATE [{csdl}_tde] TO FILE='{chung_chi}.cer' WITH PRIVATE KEY(FILE='{chung_chi}.pvk',ENCRYPTION BY PASSWORD='{mk_chung_chi}');
GO
USE [{csdl}];
CREATE DATABASE ENCRYPTION KEY WITH ALGORITHM=AES_256 ENCRYPTION BY SERVER CERTIFICATE [{csdl}_tde];
ALTER DATABASE [{csdl}] SET ENCRYPTION ON;
GO
