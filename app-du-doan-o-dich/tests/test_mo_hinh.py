import datetime,hashlib,json,sys
from pathlib import Path
import numpy as np,pytest
import chay
from csdl import noi
GOC=Path(__file__).resolve().parent.parent
D=datetime.date

def test_ma_da_khoa_khong_bi_sua():
    k=GOC/'mo_hinh'/'khoa';b=json.loads((k/'thiet_lap_khoa.json').read_text(encoding='utf-8'))['ma_bam']
    for f in('nguy_co.py','det.py','ev.py','prep.py','du_lieu.py'):assert hashlib.sha256((k/f).read_bytes()).hexdigest()[:16]==b['ma/'+f],f

@pytest.fixture(scope='module')
def da_chay(cau_hinh):
    cn=noi('mo_hinh');chay.chay(cn,D(2023,5,15),D(2023,9,15),('67000',));return cn

def test_trung_ban_phat_lai_da_kiem_tra(da_chay):
    """Kết quả qua database phải trùng từng vòng, từng ô với bản phát lại Đài Nam 2023 chạy thẳng từ tệp gốc."""
    g=json.loads((GOC/'tests'/'dai_nam_2023.json').read_text(encoding='utf-8'));r=lambda v:int(round(v/10)*10);n0=D(2023,5,15)
    bd=sorted([(x.ngay-n0).days,r(x.x_m),r(x.y_m),x.so_ca,x.nguong] for x in da_chay.execute("SELECT ngay,x_m,y_m,so_ca,nguong FROM ket_qua.bao_dong WHERE ma_khu='67000'"))
    assert len(bd)==7583 and bd==sorted(g['bao_dong'])
    muc={((x.ngay-n0).days,x.ox,x.oy):x.muc for x in da_chay.execute("SELECT ngay,ox,oy,muc FROM ket_qua.nguy_co WHERE ma_khu='67000'")}
    dem=[sum(1 for v in muc.values() if v==m) for m in(0,1,2)];assert dem==g['so_o_theo_muc']
    assert sum(x[0] for x in da_chay.execute("SELECT ca_moi FROM ket_qua.lan_chay WHERE ma_khu='67000'"))==7082

def test_mo_hinh_hoc_tu_1998_trung_ban_da_khoa(da_chay):
    r=da_chay.execute('SELECT hoc_tu,hoc_den,so_ca_hoc,he_so FROM ket_qua.mo_hinh WHERE nam=2023').fetchone();g=json.loads((GOC/'tests'/'dai_nam_2023.json').read_text(encoding='utf-8'))
    assert (r.hoc_tu,r.hoc_den)==(D(1998,1,1),D(2022,12,31)) and np.allclose(json.loads(r.he_so)['he_so'],g['he_so_2023'],atol=1e-5)

def test_nam_qua_som_thi_dung(da_chay):
    with pytest.raises(chay.LoiChay,match='2007'):chay.chay(da_chay,D(2006,12,1),D(2006,12,1),('67000',))

def test_tuan_cong_khai_dung_va_da_che(da_chay):
    o=noi('app_xem').execute("SELECT * FROM ket_qua.tuan_cong_khai WHERE den_ngay='2023-08-20'").fetchall()
    d=da_chay.execute("SELECT FLOOR(x_m/5000) i,FLOOR(y_m/5000) j,COUNT(*) n FROM an_danh.ca WHERE ma_khu='67000' AND ngay_thong_bao BETWEEN '2023-08-14' AND '2023-08-20' GROUP BY FLOOR(x_m/5000),FLOOR(y_m/5000)").fetchall()
    assert {(x.ox,x.oy):x.so_ca for x in o}=={(int(x.i),int(x.j)):x.n if x.n>=5 else None for x in d}
    assert all((x.so_ca is None)==(x.muc is None) for x in o) and any(x.so_ca is None for x in o)

def test_khong_nhin_truoc_tuong_lai(da_chay):
    """Xóa mọi ca và thời tiết về sau thì kết quả một ngày không đổi."""
    ca,w=chay.doc(da_chay);t=chay.so_ngay('2023-08-10');_,h=chay.lay_mo_hinh(da_chay,ca,w,2023);d=ca['67000']
    a=chay.tinh(d,w['67000'],h,t,t);b=chay.tinh(d[d.drp<=t],w['67000'][:t-9],h,t,t);assert a==b and a[0]

def test_thieu_thoi_tiet_hoac_tuong_lai_thi_dung_va_khong_luu_mo_hinh(da_chay,monkeypatch):
    dem=lambda:da_chay.execute('SELECT COUNT(*) FROM ket_qua.mo_hinh').fetchval();n=dem();mai=D.today()+datetime.timedelta(days=1)
    with pytest.raises(chay.LoiChay,match='tương lai'):chay.chay(da_chay,mai,mai,('67000',))
    goc=chay.doc;monkeypatch.setattr(chay,'doc',lambda cn:(lambda ca,w:(ca,{c:v[:chay.so_ngay('2024-01-10')] for c,v in w.items()}))(*goc(cn)))
    with pytest.raises(chay.LoiChay,match='Thời tiết'):chay.chay(da_chay,D(2024,2,1),D(2024,2,1),('67000',))
    assert dem()==n

def test_nguoi_xem_khong_thay_ca_thu(da_chay):
    ca,_=chay.doc(da_chay);d=ca['67000'].copy();t=chay.so_ngay('2023-08-20');a=chay.tuan(d,[],t);d.loc[d.drp==t,'hoc']=False
    assert sum(x[2] or 0 for x in chay.tuan(d,[],t))<sum(x[2] or 0 for x in a)

def test_chay_lai_khong_nhan_doi_va_dung_lai_mo_hinh(da_chay):
    dem=lambda:da_chay.execute("SELECT (SELECT COUNT(*) FROM ket_qua.bao_dong),(SELECT COUNT(*) FROM ket_qua.nguy_co),(SELECT COUNT(*) FROM ket_qua.mo_hinh)").fetchone()
    a=tuple(dem());chay.chay(da_chay,D(2023,8,1),D(2023,8,1),('67000',));assert tuple(dem())==a

def test_ca_thu_khong_dung_de_hoc(cau_hinh,da_chay):
    he=lambda:json.loads(da_chay.execute('SELECT TOP 1 he_so FROM ket_qua.mo_hinh WHERE nam=2023 ORDER BY phien_ban DESC').fetchval())
    a=he();c=noi('app_canbo','67000');c.execute("INSERT an_danh.ca(ma_khu,ngay_khoi_phat,ngay_thong_bao,x_m,y_m,nguon) VALUES('67000','2022-06-01','2022-06-03',0,0,'thu')");c.commit()
    try:
        ca,w=chay.doc(da_chay);assert (~ca['67000'].hoc).sum()==1;chay.lay_mo_hinh(da_chay,ca,w,2023,hoc_lai=True);assert he()==a
    finally:c.execute('EXEC an_danh.xoa_ca_thu');c.commit()
