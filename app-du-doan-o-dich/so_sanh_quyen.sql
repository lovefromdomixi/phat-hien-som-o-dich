-- So sánh năm vai trò trong một bảng. Bấm Execute cả tệp, đừng bôi đen từng dòng. Tệp này chỉ đọc.
USE DuDoanODich;
SET NOCOUNT ON;
EXEC sp_set_session_context N'ma_khu', '67000';  -- cán bộ đang đóng vai thuộc Đài Nam
DECLARE @kq TABLE(stt int IDENTITY, vai_tro sysname, xem_gi nvarchar(60), ket_qua nvarchar(40));
DECLARE @vai sysname, @ten nvarchar(60), @sql nvarchar(400), @n int, @o nvarchar(40);
DECLARE c CURSOR LOCAL STATIC FOR
  SELECT v.ten, x.ten, x.cau
  FROM (VALUES (1, 'app_canbo'), (2, 'app_xem'), (3, 'app_quantri'), (4, 'mo_hinh'), (5, 'app_dangnhap')) v(tt, ten)
  CROSS JOIN (VALUES
    (1, N'1. Ca Đài Nam',            N'SELECT @n = COUNT(*) FROM an_danh.ca WHERE ma_khu = ''67000'''),
    (2, N'2. Ca Cao Hùng',           N'SELECT @n = COUNT(*) FROM an_danh.ca WHERE ma_khu = ''64000'''),
    (3, N'3. Danh tính bệnh nhân',   N'SELECT @n = COUNT(*) FROM danh_tinh.benh_nhan'),
    (4, N'4. Báo động',              N'SELECT @n = COUNT(*) FROM ket_qua.bao_dong'),
    (5, N'5. Số tổng theo tuần',     N'SELECT @n = COUNT(*) FROM ket_qua.tuan_cong_khai'),
    (6, N'6. Nhật ký',               N'SELECT @n = COUNT(*) FROM bao_mat.nhat_ky')) x(tt, ten, cau)
  ORDER BY v.tt, x.tt;
OPEN c;
FETCH NEXT FROM c INTO @vai, @ten, @sql;
WHILE @@FETCH_STATUS = 0
BEGIN
  SET @n = NULL;
  EXECUTE AS USER = @vai;
  BEGIN TRY
    EXEC sp_executesql @sql, N'@n int OUTPUT', @n OUTPUT;
    SET @o = CONCAT(@n, N' dòng');
  END TRY
  BEGIN CATCH
    SET @o = CASE WHEN ERROR_NUMBER() = 229 THEN N'BỊ CẤM' ELSE ERROR_MESSAGE() END;
  END CATCH;
  REVERT;
  INSERT @kq(vai_tro, xem_gi, ket_qua) VALUES(@vai, @ten, @o);
  FETCH NEXT FROM c INTO @vai, @ten, @sql;
END;
SELECT xem_gi, [app_canbo] AS can_bo_dai_nam, [app_xem] AS nguoi_xem, [app_quantri] AS quan_tri, [mo_hinh], [app_dangnhap] AS dang_nhap
FROM (SELECT vai_tro, xem_gi, ket_qua FROM @kq) k
PIVOT(MAX(ket_qua) FOR vai_tro IN ([app_canbo], [app_xem], [app_quantri], [mo_hinh], [app_dangnhap])) p
ORDER BY xem_gi;
