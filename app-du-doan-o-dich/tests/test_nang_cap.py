# App đã cài bản cũ (chỉ có ca từ 2007, mô hình học từ 2007) thì nâng cấp phải giữ mật khẩu và ca đã nhập.
import datetime,secrets,subprocess,sys
import pyodbc,pytest
import cai_dat,chay,nang_cap_1998
from conftest import CSDL,TT,_khoa_thu,os
from csdl import noi
D=datetime.date;CS=CSDL+'_cu';T2=TT+'cu_'

@pytest.fixture(scope='module')
def cu(quan_tri,tmp_path_factory):
    cai_dat.go_bo(quan_tri,CS,T2);so=os.environ.get('KHO_KHOA_THU')
    c=dict(may_chu=os.environ.get('MAY_CHU_THU','localhost'),csdl=CS,tien_to=T2,driver='ODBC Driver 18 for SQL Server',tin_chung_chi=True,mat_khau={x:cai_dat.mat_khau() for x in cai_dat.LOGIN},khoa_phien=secrets.token_hex(32),kho_khoa_thu=so)
    goc=cai_dat.ca_dai_loan;cai_dat.ca_dai_loan=lambda:[x for x in goc() if x[2]>=D(2007,1,1)]
    try:cai_dat.cai(quan_tri,c,_khoa_thu if so else cai_dat.khoa_windows,tde=False)
    finally:cai_dat.ca_dai_loan=goc
    q=pyodbc.connect(os.environ['SQL_THU'],autocommit=True);q.execute(f'USE [{CS}]')
    b=noi('app_canbo','67000',True,c);ma=b.execute("INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) OUTPUT inserted.ma_ca VALUES('67000','2023-06-01','2023-06-02',100,100,'nhap')").fetchval()
    u=b.cursor();u.setinputsizes([None,(pyodbc.SQL_WVARCHAR,100,0)]);u.execute("INSERT danh_tinh.benh_nhan(ma_ca,ma_khu,ho_ten) VALUES(?,'67000',?)",ma,'Nguyễn Văn Mẫu');b.commit()
    m=noi('mo_hinh',cau_hinh=c);pb=m.execute("INSERT ket_qua.mo_hinh(nam,hoc_tu,hoc_den,so_ca_hoc,he_so) OUTPUT inserted.phien_ban VALUES(2023,'2007-01-01','2022-12-31',1,'{}')").fetchval()
    for n in('2023-08-01','2023-08-02','2023-08-05'):m.execute("INSERT ket_qua.lan_chay(ma_khu,ngay,phien_ban,ca_moi) VALUES('67000',?,?,0)",n,pb)
    m.commit();yield dict(c=c,q=q,ma=ma);cai_dat.go_bo(quan_tri,CS,T2)

def test_sai_thu_muc_thi_khong_xui_cai_lai(tmp_path):
    r=subprocess.run([sys.executable,nang_cap_1998.__file__],capture_output=True,text=True,encoding='utf-8',env={**os.environ,'CAU_HINH':str(tmp_path/'cau_hinh.json')})
    assert r.returncode and 'đúng thư mục đã cài app' in r.stderr and 'Hãy chạy: python cai_dat.py' not in r.stderr

def test_chua_nang_cap_thi_khong_hoc_nham(cu):
    m=noi('mo_hinh',cau_hinh=cu['c'])
    with pytest.raises(chay.LoiChay,match='nang_cap_1998'):chay.chay(m,D(2023,8,1),D(2023,8,1),('67000',))
    assert m.execute('SELECT COUNT(*) FROM ket_qua.mo_hinh').fetchval()==1

def test_loi_giua_chung_thi_tra_ve_nhu_cu(cu,monkeypatch):
    dem=lambda:noi('mo_hinh',cau_hinh=cu['c']).execute('SELECT COUNT(*) FROM an_danh.ca').fetchval();n=dem();goc=cai_dat.ca_dai_loan
    monkeypatch.setattr(cai_dat,'ca_dai_loan',lambda:[*goc()[:5],('99999',D(2000,1,1),D(2000,1,2),0.,0.)])
    with pytest.raises(pyodbc.Error):nang_cap_1998.them_ca_cu(cu['q'])
    assert dem()==n and cu['q'].execute('SELECT is_enabled FROM sys.security_policies').fetchval()

def test_nang_cap_giu_mat_khau_va_ca_da_nhap(cu):
    q,c=cu['q'],cu['c'];tk=lambda:[tuple(r) for r in q.execute('SELECT * FROM bao_mat.nguoi_dung ORDER BY ten')];a=tk();assert len(a)==4
    assert nang_cap_1998.them_ca_cu(q)==6749;m=noi('mo_hinh',cau_hinh=c);assert nang_cap_1998.chay_lai(m)==3
    assert tk()==a and q.execute('SELECT is_enabled FROM sys.security_policies').fetchval()
    b=noi('app_canbo','67000',True,c);assert b.execute('SELECT ho_ten FROM danh_tinh.benh_nhan WHERE ma_ca=?',cu['ma']).fetchval()=='Nguyễn Văn Mẫu'
    assert b.execute("SELECT COUNT(*) FROM an_danh.ca WHERE ma_khu='64000'").fetchval()==0
    r=m.execute('SELECT l.ngay,m.hoc_tu,l.ca_moi FROM ket_qua.lan_chay l JOIN ket_qua.mo_hinh m ON m.phien_ban=l.phien_ban ORDER BY l.ngay').fetchall()
    assert [x.ngay for x in r]==[D(2023,8,1),D(2023,8,2),D(2023,8,5)] and all(x.hoc_tu==D(1998,1,1) and x.ca_moi>0 for x in r)

def test_chay_lan_hai_khong_them_gi(cu):
    assert nang_cap_1998.them_ca_cu(cu['q'])==0 and nang_cap_1998.chay_lai(noi('mo_hinh',cau_hinh=cu['c']))==0
