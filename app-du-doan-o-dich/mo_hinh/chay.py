# Đọc ca ẩn danh trong SQL Server, dự báo nguy cơ, đếm ca trong vòng 150 m và ghi báo động trở lại database.
#   python mo_hinh/chay.py                                   hôm nay và các đêm bị lỡ trong 31 ngày (dùng cho lịch mỗi đêm)
#   python mo_hinh/chay.py --ngay 2023-06-10 --khu 67000     một ngày, một khu
#   python mo_hinh/chay.py --tu 2023-05-15 --den 2023-09-15  chạy lại cả một mùa dịch
# Chạy lại một ngày thì ghi đè kết quả của ngày đó. Mã trong khoa/ là mô hình đã khóa, không sửa.
import argparse,datetime,json,sys
from pathlib import Path
import numpy as np,pandas as pd
O_DAY=Path(__file__).resolve().parent
sys.path[:0]=[str(O_DAY.parent),str(O_DAY/'khoa')]
from csdl import noi
import nguy_co as nc
from det import run

BAT_DAU=nc.nam(1998)      # học từ ca thông báo từ 1998-01-01, đúng như mô hình đã đo
NAM_DAU=2007              # năm đầu tiên dự đoán được; các năm trước chỉ dùng để học
KHU=nc.CIT
L=json.loads((O_DAY/'khoa'/'thiet_lap_khoa.json').read_text(encoding='utf-8'))
so_ngay=lambda d:(pd.Timestamp(d)-nc.EP).days
ngay=lambda t:(nc.EP+pd.Timedelta(days=int(t))).date()

class LoiChay(Exception):
    """Lỗi có câu giải thích sẵn cho người dùng."""

def doc(cn):
    """Ca và thời tiết của từng khu, đúng dạng mà mã đã khóa cần. Cột hoc: có dùng để học hay không (ca thử thì không)."""
    d=pd.DataFrame.from_records([tuple(r) for r in cn.execute('SELECT ma_khu,x_m,y_m,ngay_khoi_phat,ngay_thong_bao,nguon FROM an_danh.ca WHERE ngay_thong_bao>=? ORDER BY ma_ca',ngay(BAT_DAU))],columns=['city','x','y','don','drp','nguon'])
    for k in('don','drp'):d[k]=(pd.to_datetime(d[k])-nc.EP).dt.days
    if not (d.nguon.eq('dai_loan')&(d.drp<nc.nam(2007))).any():raise LoiChay('Database chưa có ca 1998-2006. Hãy đóng app rồi chạy: .venv\\Scripts\\python nang_cap_1998.py')
    d['hoc']=d.nguon!='thu';d=d.drop(columns='nguon').sort_values('drp',kind='stable')
    w={}
    for c in KHU:
        r=cn.execute('SELECT ngay,nhiet,mua FROM an_danh.thoi_tiet WHERE ma_khu=? ORDER BY ngay',c).fetchall()
        if [so_ngay(x.ngay) for x in(r[0],r[-1])]!=[0,len(r)-1]:raise LoiChay('Bảng thời tiết bị thiếu ngày')
        w[c]=np.array([[np.nan if x.nhiet is None else x.nhiet,np.nan if x.mua is None else x.mua] for x in r],float)
    return {c:d[d.city==c] for c in KHU},w

def lay_mo_hinh(cn,ca,w,nam,hoc_lai=False):
    """Mô hình của một năm, học từ ca thông báo trước ngày 1/1 năm đó. Đã học rồi thì đọc lại từ database."""
    r=None if hoc_lai else cn.execute('SELECT TOP 1 phien_ban,he_so FROM ket_qua.mo_hinh WHERE nam=? AND hoc_tu=? ORDER BY phien_ban DESC',nam,ngay(BAT_DAU)).fetchone()
    if r:
        h=json.loads(r.he_so);return r.phien_ban,(np.array(h['tb']),np.array(h['dlc']),np.array(h['he_so']),np.array(h['chan']))
    moc=nc.nam(nam)
    if nam<NAM_DAU:raise LoiChay(f'Năm {nam} quá sớm: app chỉ dự đoán từ năm {NAM_DAU}')
    print(f'Học mô hình cho năm {nam}');h=nc.khop([nc.mau(ca[c][ca[c].hoc],w[c],moc) for c in KHU]);n=sum(int(((ca[c].drp<moc)&ca[c].hoc).sum()) for c in KHU)
    j=json.dumps(dict(ten=nc.TEN,tb=h[0].tolist(),dlc=h[1].tolist(),he_so=h[2].tolist(),chan=np.atleast_1d(h[3]).tolist()))
    pb=cn.execute('INSERT ket_qua.mo_hinh(nam,hoc_tu,hoc_den,so_ca_hoc,he_so) OUTPUT inserted.phien_ban VALUES(?,?,?,?,?)',nam,ngay(BAT_DAU),ngay(moc-1),n,j).fetchval()
    cn.commit();return pb,h

def nguong(h,d,w,P):
    return nc.nguong(nc.cham(h,nc.dac_trung(d,w,P))-L['w']*np.log(nc.muc_nen(d,P)+.01),L['thap'],L['cao'])

def tinh(d,w,h,a,b):
    """Báo động và mức nguy cơ từng ngày trong [a,b]. Mỗi ngày chỉ dùng ca đã thông báo tới ngày đó và thời tiết tới 10 ngày trước."""
    d=d[d.drp<=b];A=run(None,('rule',0,14,0),cases=d,d0=a,d1=b)[0]
    ng=nguong(h,d,w,A) if len(A) else np.zeros(0)
    bd=[(int(t),x,y,int(n),int(g)) for (t,x,y,n),g in zip(A[:,:4],ng) if n>=g]
    o=pd.DataFrame({'i':np.floor(d.x/1000).astype(int),'j':np.floor(d.y/1000).astype(int),'t':d.drp}).groupby(['i','j']).t.min().reset_index()
    T=np.arange(a,b+1);P=np.c_[np.repeat(T,len(o)),np.tile(np.c_[o.i*1000+500,o.j*1000+500],(len(T),1))].astype(float)
    m=5-nguong(h,d,w,P);co=np.tile(o.t.values,len(T))<=P[:,0]  # ngưỡng 5,4,3 thành mức 0,1,2
    nguy=[(int(t),int(i),int(j),int(v)) for t,i,j,v,k in zip(P[:,0],np.tile(o.i,len(T)),np.tile(o.j,len(T)),m,co) if k]
    return bd,nguy

def tuan(d,nguy,t):
    """Số ca tuần kết thúc ở Chủ nhật t theo ô 5 km cho người xem. Từ 1 đến 4 ca thì che cả số ca lẫn mức nguy cơ. Không tính ca thử."""
    e=d[(d.drp>t-7)&(d.drp<=t)&d.hoc];n=pd.Series(1,index=e.index).groupby([np.floor(e.x/5000).astype(int),np.floor(e.y/5000).astype(int)]).size()
    m={}
    for s,i,j,v in nguy:
        if s==t:k=(i//5,j//5);m[k]=max(m.get(k,0),v)
    return [(int(i),int(j),int(v) if v>=5 else None,m.get((i,j)) if v>=5 else None) for (i,j),v in n.items()]

def ghi(cn,c,pb,a,b,d,bd,nguy):
    cu=cn.cursor();N,M=ngay(a),ngay(b)
    for t in('bao_dong','nguy_co','lan_chay'):cu.execute(f'DELETE ket_qua.{t} WHERE ma_khu=? AND ngay BETWEEN ? AND ?',c,N,M)
    for t in('tuan_cong_khai','tuan_da_chay'):cu.execute(f'DELETE ket_qua.{t} WHERE ma_khu=? AND den_ngay BETWEEN ? AND ?',c,N,M)
    cu.fast_executemany=True
    def them(s,r):
        if r:cu.executemany(s,r)
    moi=np.bincount(d.drp[(d.drp>=a)&(d.drp<=b)]-a,minlength=b-a+1)
    them('INSERT ket_qua.lan_chay(ma_khu,ngay,phien_ban,ca_moi) VALUES(?,?,?,?)',[(c,ngay(t),pb[ngay(t).year],int(moi[t-a])) for t in range(a,b+1)])
    them('INSERT ket_qua.bao_dong(ma_khu,ngay,x_m,y_m,so_ca,nguong) VALUES(?,?,?,?,?,?)',[(c,ngay(t),float(x),float(y),n,g) for t,x,y,n,g in bd])
    them('INSERT ket_qua.nguy_co(ma_khu,ngay,ox,oy,muc) VALUES(?,?,?,?,?)',[(c,ngay(t),i,j,v) for t,i,j,v in nguy])
    cn_=[t for t in range(a,b+1) if ngay(t).weekday()==6]
    them('INSERT ket_qua.tuan_da_chay(ma_khu,den_ngay) VALUES(?,?)',[(c,ngay(t)) for t in cn_])
    cu.fast_executemany=False  # cột có NULL lẫn số
    them('INSERT ket_qua.tuan_cong_khai(ma_khu,den_ngay,ox,oy,so_ca,muc) VALUES(?,?,?,?,?,?)',[(c,ngay(t),*r) for t in cn_ for r in tuan(d,nguy,t)])
    cn.commit()

def chay(cn,tu,den,khu=KHU,hoc_lai=False):
    """Chạy từng khu, từng năm. Trả về số báo động của mỗi khu."""
    if den>datetime.date.today():raise LoiChay('Không chạy được cho ngày ở tương lai')
    ca,w=doc(cn);a,b=so_ngay(tu),so_ngay(den);kq={}
    co=min(len(w[c]) for c in khu)  # kiểm tra trước khi học, để không lưu mô hình học dở
    if co<b-nc.TRE_TT+1:raise LoiChay(f'Thời tiết mới có đến {ngay(co-1)}, cần đến {ngay(b-nc.TRE_TT)}. Hãy chạy: python cap_nhat_thoi_tiet.py')
    for c in khu:
        bd,nguy,pb=[],[],{}
        for y in range(ngay(a).year,ngay(b).year+1):
            u,v=max(a,nc.nam(y)),min(b,nc.nam(y+1)-1)
            pb[y],h=lay_mo_hinh(cn,ca,w,y,hoc_lai and c==khu[0]);p,q=tinh(ca[c],w[c],h,u,v);bd+=p;nguy+=q
        ghi(cn,c,pb,a,b,ca[c],bd,nguy);kq[c]=len(bd)
    return kq

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ngay');p.add_argument('--tu');p.add_argument('--den');p.add_argument('--khu',choices=KHU);p.add_argument('--hoc-lai',action='store_true');p=p.parse_args()
    d=datetime.date.fromisoformat;tu,den=(d(p.tu),d(p.den)) if p.tu and p.den else (d(p.ngay),)*2 if p.ngay else (None,None)
    cn=noi('mo_hinh')
    if den is None:
        den=tu=datetime.date.today();cuoi=cn.execute('SELECT MIN(m) FROM (SELECT MAX(ngay) m FROM ket_qua.lan_chay GROUP BY ma_khu) t').fetchval()
        if cuoi and (den-cuoi).days<=31:tu=min(den,cuoi+datetime.timedelta(days=1))  # chạy bù các đêm máy tắt
    if den<tu:raise SystemExit('--den phải từ --tu trở đi')
    try:k=chay(cn,tu,den,(p.khu,) if p.khu else KHU,p.hoc_lai)
    except LoiChay as e:raise SystemExit(str(e))
    print(f'Đã chạy {tu} đến {den}. Số vòng báo động (cộng theo ngày):',k)
