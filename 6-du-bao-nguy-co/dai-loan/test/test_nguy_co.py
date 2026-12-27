import numpy as np,pandas as pd,pytest
import nguy_co as nc
from det import run
from du_lieu import doc_ca,EP

def ca_gia(n=400,seed=0,ngay=1200):
    r=np.random.default_rng(seed);on=np.sort(r.integers(0,ngay,n))
    d=pd.DataFrame({'city':'67000','x':r.uniform(0,3000,n),'y':r.uniform(0,3000,n),'don':on,'drp':on+r.integers(0,9,n)})
    k=n//8;d.loc[:k,'x']=1500+r.normal(0,60,k+1);d.loc[:k,'y']=1500+r.normal(0,60,k+1);d.loc[:k,'don']=r.integers(500,540,k+1);d.loc[:k,'drp']=d.don[:k+1]+3
    return d.sort_values('drp',kind='stable').reset_index(drop=True)
def tt_gia(seed=1,ngay=1500):
    r=np.random.default_rng(seed);return np.c_[r.normal(25,3,ngay),r.exponential(5,ngay)]

# --- quy tắc đếm ---
def chay_dem(ds):
    d=pd.DataFrame(ds,columns=['x','y','don','drp']).assign(city='67000')
    return run('67000',('rule',0,14,0),cases=d,d0=2000,d1=2060)[0]
def test_dem_du_4_ca_trong_150m_va_14_ngay():
    A=chay_dem([(0,0,2000,2001),(150,0,2005,2006),(0,150,2008,2009),(0,0,2013,2013)])
    assert A[A[:,0]==2013][:,3].max()==4
def test_dem_khong_tinh_ca_xa_hon_150m():
    A=chay_dem([(0,0,2000,2001),(151,0,2005,2006),(0,150,2008,2009),(0,0,2013,2013)])
    assert A[A[:,0]==2013][:,3].max()==3
def test_dem_khong_tinh_ca_cu_hon_14_ngay():
    A=chay_dem([(0,0,2000,2001),(0,0,2005,2006),(0,0,2008,2009),(0,0,2014,2014)])
    assert A[A[:,0]==2014][:,3].max()==3
def test_ca_chua_thong_bao_thi_chua_dem():
    A=chay_dem([(0,0,2000,2001),(0,0,2001,2002),(0,0,2002,2030)])
    assert A[A[:,0]<2030][:,3].max()==2

# --- đặc trưng ---
def test_dac_trung_khong_doi_khi_tuong_lai_doi():
    d,w=ca_gia(),tt_gia();t=700;P=np.array([[t,1500,1500],[t,200,2500.]])
    a=nc.dac_trung(d,w,P);b0=nc.muc_nen(d,P)
    e=d.copy();k=e.drp>t;e.loc[k,['x','y']]=1500.;them=pd.DataFrame({'city':'67000','x':1500.,'y':1500.,'don':t-3,'drp':np.arange(t+1,t+200)})
    e=pd.concat([e,them]).sort_values('drp',kind='stable').reset_index(drop=True)
    v=w.copy();v[t-9:]=999
    assert np.array_equal(a,nc.dac_trung(e,v,P)) and np.array_equal(b0,nc.muc_nen(e,P))
def test_dac_trung_co_dung_thoi_tiet_10_ngay_truoc():
    d,w=ca_gia(),tt_gia();P=np.array([[700,1500,1500.]]);v=w.copy();v[690]=99
    assert not np.array_equal(nc.dac_trung(d,w,P),nc.dac_trung(d,v,P))
def test_vung_xung_quanh_bo_ca_trong_150m():
    d=pd.DataFrame({'x':[0.,150.,151.,900.],'y':0.,'don':690,'drp':695});P=np.array([[700,0.,0.]])
    f=nc.dac_trung(d,tt_gia(),P)[0]
    assert f[nc.TEN.index('quanh_1km')]==pytest.approx(np.log1p(2))
def test_cung_ky_nam_truoc():
    d=pd.DataFrame({'x':[0.,0.,0.],'y':0.,'don':330,'drp':[700-365-14,700-365+14,700-365+15]});P=np.array([[700,0.,0.]])
    assert nc.dac_trung(d,tt_gia(),P)[0][nc.TEN.index('cung_ky')]==pytest.approx(np.log1p(2))

# --- nhãn và học ---
def test_nhan_la_o_dich_bat_dau_trong_14_ngay_toi():
    o=np.array([[100,0.,0.]]);P=np.array([[85,0,0],[86,0,0],[99,500,0],[99,501,0],[100,0,0.]])
    assert nc.nhan(o,P).tolist()==[False,True,True,False,False]
def test_hoc_khong_doi_khi_du_lieu_sau_moc_doi():
    d,w=ca_gia(),tt_gia();m=800;a=nc.hoc(d,w,m)
    e=d.copy();e.loc[e.drp>=m,['x','y']]=7.;v=w.copy();v[m:]=-50
    b=nc.hoc(e,v,m);assert all(np.array_equal(x,y) for x,y in zip(a,b))
def test_du_bao_tung_nam_chi_dung_mo_hinh_nam_truoc():
    d,w=ca_gia(ngay=1400),tt_gia(ngay=1700);A=np.array([[800,1500,1500,3,150.],[1100,1500,1500,3,150.]])
    a=nc.du_bao(d,w,A,[730,1095]);e=d.copy();e.loc[e.drp>=1095,'x']+=900
    b=nc.du_bao(e,w,A,[730,1095]);assert a[0]==b[0]

# --- ngưỡng ---
def test_nguong_3_4_5():
    assert nc.nguong(np.array([-1.,0,1]),-.5,.5).tolist()==[5,4,3]
def test_moi_noi_binh_thuong_thi_trung_quy_tac_4_ca():
    A=np.array([[1,0,0,3,150.],[1,0,0,4,150]]);assert (nc.doi_diem(A,np.full(2,4))[:,3]>3.5).tolist()==[False,True]
def test_doi_diem_ha_va_nang_nguong():
    A=np.array([[1,0,0,3,150.],[1,0,0,4,150]]);assert (nc.doi_diem(A,np.array([3,5]))[:,3]>3.5).tolist()==[True,False]
def test_noi_suy_cung_muc_bao_nham():
    fa={3:10.,4:4.,5:2.};tre={3:np.array([1.,5]),4:np.array([3.,9]),5:np.array([7.,9])}
    assert nc.noi_suy(fa,tre,7.).tolist()==[2.,7.] and nc.noi_suy(fa,tre,4.).tolist()==[3.,9.]

# --- ra lại số cũ và khóa năm kiểm tra ---
@pytest.mark.parametrize('k,n,tb',[(3,12.73,9.15),(4,5.15,12.91),(5,2.35,18.42)])
def test_ra_lai_so_cu_nam_chinh(k,n,tb):
    Q=nc.quy_tac_dev();f,t=nc.do_luong(Q,k-.5,nc.DEV)
    assert f==pytest.approx(n,abs=.01) and round(t.mean(),2)==pytest.approx(tb,abs=.011) and len(t)==254
def test_chua_khoa_thi_khong_chay_nam_kiem_tra(tmp_path):
    with pytest.raises(RuntimeError):nc.thiet_lap_khoa(tmp_path/'khong_co.json')
def test_gan_diem_giong_tinh_lai_tu_dau():
    d=ca_gia();A=run('67000',('rule',0,14,0),cases=d.assign(A=nc.link(np.c_[d.x,d.y],d.don.values)),d0=400,d1=700)[0];d=d.assign(A=nc.link(np.c_[d.x,d.y],d.don.values))
    ng=np.random.default_rng(0).integers(3,6,len(A));gd=(400,700)
    a=nc.do_luong([nc.prep(d,'A',10,nc.doi_diem(A,ng))],3.5,gd);b=nc.do_luong([nc.gan_diem(nc.khung(d,A),nc.doi_diem(A,ng)[:,3])],3.5,gd)
    assert a[0]==b[0] and np.array_equal(a[1],b[1])
def test_chon_nguong_khong_vuot_muc_bao_nham():
    tre=lambda t,c:(t+c,np.array([10.-t-c]));r=nc.chon_cat([1,2,3],[1,2,3],lambda t,c:tre(t,c),4);assert r[2]<=4 and r[0]+r[1]==4
import kiem_tra as kt,json
def test_dot_bao_nham_khop_ma_cu():
    r=np.random.default_rng(0);F=np.c_[np.sort(r.integers(0,300,800)),r.uniform(0,3000,(800,2)),r.integers(2,7,800),np.full(800,150.)]
    for th in(2.5,3.5,4.5):assert len(kt.dot_bao_nham(F,th,50,250))==nc.nfa(F,th,50,250)
def test_chi_thoi_diem_bo_het_khac_biet_theo_noi():
    A=np.array([[1,0,0,3,150.],[1,9,9,3,150],[2,0,0,3,150]]);assert nc.chi_thoi_diem(A,np.array([1.,3,5])).tolist()==[2,2,5]
def test_khoi_cho_dung_uoc_luong_goc():
    # 2 khối; báo nhầm và tổng trễ theo khối cho đếm cố định 3,4,5 và quy tắc mới
    fa={3:np.array([6.,4]),4:np.array([2.,2]),5:np.array([1.,1])};tr={3:np.array([4.,6]),4:np.array([8.,10]),5:np.array([12.,14])}
    u,_=kt.som_hon_khoi(fa,tr,np.array([4.,3]),np.array([5.,6]),np.array([2.,2]),n=50)
    assert u==pytest.approx(3.5-11/4)
def test_khoa_sai_ma_bam_thi_dung(tmp_path):
    f=tmp_path/'a.py';f.write_text('1');p=tmp_path/'k.json';p.write_text(json.dumps(dict(ma_bam={str(f):nc.bam(f)})))
    nc.thiet_lap_khoa(p,goc=tmp_path);f.write_text('2')
    with pytest.raises(RuntimeError):nc.thiet_lap_khoa(p,goc=tmp_path)
def test_chia_ngau_nhien_ben_theo_o_va_28_ngay():
    A=np.array([[0,10,10,3,150.],[27,400,400,3,150],[28,10,10,3,150],[0,600,10,3,150]]);v=np.array([nc.chia_ngau_nhien(A,[.4,.3,.3],np.random.default_rng(i)) for i in range(200)])
    assert (v[:,0]==v[:,1]).all() and (v[:,0]!=v[:,2]).any() and (v[:,0]!=v[:,3]).any() and abs((v==3).mean()-.4)<.06
