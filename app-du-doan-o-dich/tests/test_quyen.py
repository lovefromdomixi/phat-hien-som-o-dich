# Từng ô của bảng phân quyền trong bản thiết kế, thử bằng đúng login mà app dùng.
import os
import pyodbc,pytest
from csdl import noi
CAM='permission was denied'

def cam(cn,s,*a):
    with pytest.raises(pyodbc.Error,match=CAM):cn.execute(s,*a).fetchall()

@pytest.fixture(scope='module')
def ca(cau_hinh):
    """Một ca thử có danh tính ở mỗi khu."""
    o={}
    for k,ten in(('67000','Nguyễn Văn Mẫu'),('64000','Trần Thị Thử')):
        cn=noi('app_canbo',k,giai_ma=True);o[k]=them(cn,k,ten);cn.commit()
    yield o
    for k in o:cn=noi('app_canbo',k);cn.execute('EXEC an_danh.xoa_ca_thu');cn.commit()

def them(cn,k,ten,ghi_khu=None):
    m=cn.execute("INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) OUTPUT inserted.ma_ca VALUES(?,'2023-06-01','2023-06-03',0,0,'thu')",ghi_khu or k).fetchval()
    cu=cn.cursor();cu.setinputsizes([None,None,(pyodbc.SQL_WVARCHAR,100,0),(pyodbc.SQL_WVARCHAR,20,0),(pyodbc.SQL_WVARCHAR,200,0)])
    cu.execute('INSERT danh_tinh.benh_nhan(ma_ca,ma_khu,ho_ten,dien_thoai,dia_chi) VALUES(?,?,?,?,?)',m,k,ten,'555 0101',None);return m

def test_can_bo_doc_duoc_danh_tinh_khu_minh(ca):
    d=noi('app_canbo','67000',giai_ma=True).execute('SELECT ma_ca,ho_ten FROM danh_tinh.benh_nhan').fetchall()
    assert [tuple(x) for x in d]==[(ca['67000'],'Nguyễn Văn Mẫu')]

def test_can_bo_chi_thay_ca_khu_minh(cau_hinh):
    assert [x[0] for x in noi('app_canbo','67000').execute('SELECT DISTINCT ma_khu FROM an_danh.ca')]==['67000']

def test_can_bo_khong_ghi_duoc_sang_khu_khac(cau_hinh):
    with pytest.raises(pyodbc.Error,match='block predicate'):them(noi('app_canbo','67000',giai_ma=True),'67000','X',ghi_khu='64000')

def test_khong_gan_danh_tinh_vao_ca_khu_khac(ca):
    cn=noi('app_canbo','67000');cn2=noi('app_canbo','64000',giai_ma=True)
    m=cn.execute("INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) OUTPUT inserted.ma_ca VALUES('67000','2023-06-01','2023-06-03',0,0,'thu')").fetchval();cn.commit()
    with pytest.raises(pyodbc.IntegrityError):cn2.execute('INSERT danh_tinh.benh_nhan(ma_ca,ma_khu) VALUES(?,?)',m,'64000')

def test_thieu_khu_thi_khong_thay_gi(ca):
    cn=noi('app_canbo')
    assert cn.execute('SELECT COUNT(*) FROM an_danh.ca').fetchval()==0
    assert cn.execute('SELECT COUNT(*) FROM danh_tinh.benh_nhan').fetchval()==0

def test_khong_doi_duoc_khu_trong_phien(cau_hinh):
    cn=noi('app_canbo','67000')
    with pytest.raises(pyodbc.Error):cn.execute("EXEC sp_set_session_context N'ma_khu','64000'")

def test_quan_tri_chi_thay_chuoi_ma_hoa(ca):
    d=noi('app_quantri').execute('SELECT ho_ten FROM danh_tinh.benh_nhan').fetchall()
    assert len(d)==2 and all(isinstance(x[0],bytes) and x[0][0]==1 for x in d)
    assert not any('Mẫu'.encode('utf-16-le') in x[0] for x in d)

def test_sa_khong_co_khoa_chi_thay_chuoi_ma_hoa(ca,quan_tri,cau_hinh):
    s=f"[{cau_hinh['csdl']}]"
    quan_tri.execute(f'USE {s}');quan_tri.execute('ALTER SECURITY POLICY bao_mat.loc_theo_khu WITH(STATE=OFF)')
    try:d=quan_tri.execute('SELECT ho_ten FROM danh_tinh.benh_nhan').fetchall()
    finally:quan_tri.execute('ALTER SECURITY POLICY bao_mat.loc_theo_khu WITH(STATE=ON)')
    assert d and all(isinstance(x[0],bytes) for x in d)

def test_quan_tri_khong_doc_ca_va_mat_khau(cau_hinh):
    cn=noi('app_quantri');cam(cn,'SELECT * FROM an_danh.ca');cam(cn,'SELECT * FROM bao_mat.nguoi_dung')
    assert 'mat_khau_bam' not in [c[0] for c in cn.execute('SELECT * FROM bao_mat.ds_nguoi_dung').description]

def test_nguoi_xem_chi_doc_bang_cong_khai(cau_hinh):
    cn=noi('app_xem');cn.execute('SELECT * FROM ket_qua.tuan_cong_khai').fetchall()
    for b in('danh_tinh.benh_nhan','an_danh.ca','ket_qua.bao_dong','ket_qua.nguy_co','ket_qua.lan_chay','bao_mat.nguoi_dung','bao_mat.nhat_ky'):cam(cn,f'SELECT * FROM {b}')

def test_bang_cong_khai_khong_nhan_so_nho(cau_hinh):
    with pytest.raises(pyodbc.IntegrityError):noi('mo_hinh').execute("INSERT ket_qua.tuan_cong_khai VALUES('67000','2023-06-04',0,0,3,1)")

def test_mo_hinh_bi_chan_khoi_danh_tinh(cau_hinh):
    cn=noi('mo_hinh');cam(cn,'SELECT * FROM danh_tinh.benh_nhan');cam(cn,'SELECT * FROM bao_mat.nhat_ky')
    assert cn.execute('SELECT COUNT(DISTINCT ma_khu) FROM an_danh.ca').fetchval()==2

def test_dang_nhap_chi_goi_duoc_thu_tuc(cau_hinh):
    cn=noi('app_dangnhap');assert cn.execute('EXEC bao_mat.tra_nguoi_dung ?','quantri').fetchone().vai_tro=='quantri'
    for b in('bao_mat.nguoi_dung','an_danh.ca','ket_qua.tuan_cong_khai'):cam(cn,f'SELECT * FROM {b}')

def test_xoa_ca_thu_chi_o_khu_minh_va_khong_dung_ca_goc(ca):
    a=noi('app_canbo','67000');n=a.execute("SELECT COUNT(*) FROM an_danh.ca WHERE nguon='dai_loan'").fetchval()
    goc=a.execute("SELECT TOP 1 ma_ca FROM an_danh.ca WHERE nguon='dai_loan'").fetchval()
    assert a.execute('EXEC an_danh.xoa_ca_nhap ?',goc).fetchval()==0
    assert a.execute('EXEC an_danh.xoa_ca_nhap ?',ca['64000']).fetchval()==0
    assert a.execute('EXEC an_danh.xoa_ca_thu').fetchval()>=1
    assert a.execute("SELECT COUNT(*) FROM an_danh.ca WHERE nguon='dai_loan'").fetchval()==n
    a.rollback()
    cam(a,'DELETE an_danh.ca')

def test_tep_da_ma_hoa_va_audit_ghi_lai(ca,quan_tri,cau_hinh):
    import time
    db=cau_hinh['csdl']
    for _ in range(40):
        s=quan_tri.execute('SELECT encryption_state FROM sys.dm_database_encryption_keys WHERE database_id=DB_ID(?)',db).fetchval()
        if s==3:break
        time.sleep(.5)
    assert s==3
    # nối mới: SQL Server không ghi lại thay đổi do chính phiên vừa xóa rồi tạo lại database cùng tên
    moi=pyodbc.connect(os.environ['SQL_THU'],autocommit=True);moi.execute(f'USE [{db}]');moi.execute('ALTER SECURITY POLICY bao_mat.loc_theo_khu WITH(STATE=ON)')
    tep=quan_tri.execute("SELECT log_file_path+log_file_name FROM sys.server_file_audits WHERE name=?",db+'_audit').fetchval()
    for _ in range(40):  # nhật ký ghi xuống tệp chậm hơn khoảng một giây; chỉ đọc tệp của lần cài này
        d={tuple(x) for x in quan_tri.execute("SELECT DISTINCT RTRIM(action_id),server_principal_name,object_name FROM sys.fn_get_audit_file(?,default,default)",tep.rsplit('.',1)[0]+'*')}
        if ('SL',cau_hinh['tien_to']+'app_canbo','benh_nhan') in d and any(x[2]=='loc_theo_khu' for x in d):break
        time.sleep(.25)
    else:raise AssertionError(d)

def test_can_bo_khong_doc_ket_qua_khu_khac_va_khong_gia_nhan_dai_loan(cau_hinh):
    m=noi('mo_hinh');p=m.execute("INSERT ket_qua.mo_hinh(nam,hoc_tu,hoc_den,so_ca_hoc,he_so) OUTPUT inserted.phien_ban VALUES(1999,'1999-01-01','1999-01-01',0,'{}')").fetchval()
    for k in('67000','64000'):
        m.execute("INSERT ket_qua.lan_chay(ma_khu,ngay,phien_ban,ca_moi) VALUES(?,'1999-01-01',?,0)",k,p);m.execute("INSERT ket_qua.bao_dong VALUES(?,'1999-01-01',0,0,5,4)",k);m.execute("INSERT ket_qua.nguy_co VALUES(?,'1999-01-01',0,0,1)",k)
    m.commit();cn=noi('app_canbo','67000')
    try:
        for b in('lan_chay','bao_dong','nguy_co'):assert [x[0] for x in cn.execute(f"SELECT DISTINCT ma_khu FROM ket_qua.{b} WHERE ngay='1999-01-01'")]==['67000'],b
        with pytest.raises(pyodbc.Error,match='block predicate'):cn.execute("INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) VALUES('67000','2023-06-01','2023-06-03',0,0,'dai_loan')")
    finally:
        cn.close()
        for b in('lan_chay','bao_dong','nguy_co'):m.execute(f"DELETE ket_qua.{b} WHERE ngay='1999-01-01'")
        m.execute('DELETE ket_qua.mo_hinh WHERE phien_ban=?',p);m.commit()
