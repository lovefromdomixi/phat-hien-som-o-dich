# Dự báo nguy cơ có ổ dịch mới, rồi chỉnh ngưỡng đếm 3/4/5 ca (150 m, 14 ngày) theo nguy cơ.
# Ngày là số nguyên tính từ 1998-01-01. Ca chỉ được dùng từ ngày thông báo; thời tiết chỉ đến ngày t-10.
import json,hashlib,numpy as np,pandas as pd
from pathlib import Path
from numba import njit
from sklearn.linear_model import LogisticRegression
from det import run,D0
from ev import prep,fa,delay,nfa,CIT,SPLIT
from prep import link
from du_lieu import doc_ca,GOC,EP
TEN=['sin','cos','ca_tp_14','xu_huong','quanh_1km','quanh_3km','cung_ky','lich_su','nhiet_1','nhiet_2','nhiet_3','mua_1','mua_2','mua_3']
TRE_TT=10;O=500.;DEV=(D0,SPLIT)
nam=lambda y:(pd.Timestamp(f'{y}-01-01')-EP).days
@njit(cache=True)
def _dem(P,X,Y,rp,K):
    # K: các dòng (r trong, r ngoài, từ, đến): đếm ca có r_trong<khoảng cách<=r_ngoài, thông báo trong (t-từ, t-đến]
    o=np.zeros((len(P),len(K)))
    for i in range(len(P)):
        t=P[i,0]
        for k in range(len(K)):
            a=np.searchsorted(rp,t-K[k,2],side='right');b=np.searchsorted(rp,t-K[k,3],side='right');lo=(K[k,0]+1e-6)**2 if K[k,0]>0 else -1.;hi=(K[k,1]+1e-6)**2
            for j in range(a,b):
                q=(X[j]-P[i,1])**2+(Y[j]-P[i,2])**2
                if q>lo and q<=hi:o[i,k]+=1
    return o
def _mang(d):
    if not d.drp.is_monotonic_increasing:d=d.sort_values('drp',kind='stable')
    return d.x.values.astype(float),d.y.values.astype(float),d.drp.values.astype(float)
def dac_trung(d,w,P):
    """P: các dòng (ngày t, x, y). d: ca của một thành phố. w: mảng [ngày, (nhiệt, mưa)]."""
    P=np.asarray(P,float)[:,:3];X,Y,rp=_mang(d);t=P[:,0]
    c=_dem(P,X,Y,rp,np.array([[150,1000,28,0],[1000,3000,28,0],[0,500,380,351],[0,500,99999,380.]]))
    n=lambda a,b:np.searchsorted(rp,t-b,side='right')-np.searchsorted(rp,t-a,side='right')
    c14,c28=n(14,0),n(28,14);s=np.vstack([np.zeros(2),np.cumsum(np.nan_to_num(w),0)]);ti=t.astype(int)
    tb=[(s[ti-TRE_TT+1-30*k]-s[ti-TRE_TT+1-30*(k+1)])/30 for k in range(3)]
    g=2*np.pi*(t%365.25)/365.25
    return np.c_[np.sin(g),np.cos(g),np.log1p(c14),np.log((c14+1)/(c28+1)),np.log1p(c),*[u[:,0] for u in tb],*[np.log1p(u[:,1]) for u in tb]]
def muc_nen(d,P):
    """Số ca bình thường trong một vòng 150 m, 14 ngày: từ ca trong 500 m, 365 ngày, kết thúc 28 ngày trước."""
    return _dem(np.asarray(P,float)[:,:3],*_mang(d),np.array([[0,500,393,28.]]))[:,0]*.09*14/365
def o_dich(d,m=10):
    """(ngày bắt đầu, x, y của ca đầu tiên) của các chùm từ m ca."""
    l=link(np.c_[d.x,d.y],d.don.values);e=d.assign(l=l).sort_values('don',kind='stable');g=e.groupby('l').agg(n=('x','size'),s=('don','first'),x=('x','first'),y=('y','first'))
    return g[g.n>=m][['s','x','y']].values.astype(float)
def nhan(o,P):
    """Có ổ dịch mới bắt đầu trong (t, t+14], ca đầu cách điểm không quá 500 m."""
    P=np.asarray(P,float);r=np.zeros(len(P),bool)
    for s,x,y in o:r|=(s>P[:,0])&(s<=P[:,0]+14)&((P[:,1]-x)**2+(P[:,2]-y)**2<=O**2+1e-3)
    return r
def mau(d,w,moc,n_am=40000,seed=0):
    """Mẫu học chỉ từ ca thông báo trước ngày moc; các điểm học dừng 45 ngày trước moc để nhãn đã rõ."""
    d=d[d.drp<moc].sort_values('drp',kind='stable');o=o_dich(d);T=np.arange(400,moc-45)
    G=np.unique(np.floor(np.c_[d.x,d.y]/O),axis=0)*O+O/2;D=[]
    for s,x,y in o:
        g=G[(G[:,0]-x)**2+(G[:,1]-y)**2<=O**2];h=np.arange(max(400,s-14),min(s,moc-45));D.append(np.c_[np.repeat(h,len(g)),np.tile(g,(len(h),1))])
    D=np.unique(np.concatenate(D),axis=0) if D else np.zeros((0,3))
    r=np.random.default_rng(seed);A=np.c_[r.choice(T,n_am),G[r.integers(len(G),size=n_am)]];A=A[~nhan(o,A)]
    return dac_trung(d,w,np.r_[D,A]),np.r_[np.ones(len(D)),np.zeros(len(A))],len(A)/max(len(G)*len(T)-len(D),1)
def khop(M):
    X=np.concatenate([m[0] for m in M]);y=np.concatenate([m[1] for m in M]);mu,sd=X.mean(0),X.std(0)+1e-9
    h=LogisticRegression(C=1.,max_iter=2000).fit((X-mu)/sd,y);return mu,sd,h.coef_[0],h.intercept_+np.log(np.mean([m[2] for m in M]))
def hoc(d,w,moc):return khop([mau(d,w,moc)])
def cham(h,F):return (F-h[0])/h[1]@h[2]+h[3][0]
def du_bao(d,w,A,moc,mo_hinh=None):
    """Log tỷ lệ cược có ổ dịch mới cho từng dòng của A; mỗi giai đoạn dùng mô hình học trước giai đoạn đó."""
    r=np.full(len(A),np.nan)
    for i,m in enumerate(moc):
        k=(A[:,0]>=m)&(A[:,0]<(moc[i+1] if i+1<len(moc) else 1e9))
        if k.any():r[k]=cham(mo_hinh[i] if mo_hinh else hoc(d,w,m),dac_trung(d,w,A[k]))
    return r
def nguong(g,thap,cao):return np.where(g>=cao,3,np.where(g<thap,5,4))
def doi_diem(A,ng):
    B=A.copy();B[:,3]+=4-ng;return B
def noi_suy(fa_cd,tre_cd,f):
    """Độ trễ từng ổ của đếm cố định ở mức báo nhầm f, nội suy giữa hai ngưỡng nguyên."""
    k=sorted(fa_cd)
    for a,b in zip(k[:-1],k[1:]):
        if fa_cd[b]<fa_cd[a] and fa_cd[b]<=f<=fa_cd[a]:u=(fa_cd[a]-f)/(fa_cd[a]-fa_cd[b]);return tre_cd[a]*(1-u)+tre_cd[b]*u
    raise ValueError('mức báo nhầm nằm ngoài bảng ngưỡng')
def do_luong(Q,th,gd):
    """(báo nhầm mỗi thành phố mỗi năm, độ trễ từng ổ cắt ở 60 ngày) trong giai đoạn gd."""
    f=sum(nfa(q['F'],th,*gd) for q in Q)/len(Q)/((gd[1]-gd[0])/365.25);r=[]
    for q in Q:
        t=np.full(len(q['g']),np.inf);k=q['hs']>th;np.minimum.at(t,q['ho'][k],q['hd'][k]);s=q['g'].s.values;r.append(t[(s>=gd[0])&(s<gd[1])])
    return f,np.minimum(np.concatenate(r),60)
def ung_vien(den):
    """Các vòng 150 m có từ 2 ca, từ 2002 đến trước ngày den, chỉ dùng ca thông báo trước den."""
    cs=doc_ca();return {c:(lambda d:(d,run(c,('rule',0,14,0),cases=d,d1=den-1)[0]))(cs[(cs.city==c)&(cs.drp<den)].sort_values('drp',kind='stable')) for c in CIT}
def quy_tac_dev():return [prep(d,'A',10,A) for d,A in ung_vien(SPLIT).values()]
def thoi_tiet():
    k=pd.read_csv(GOC/'thoi_tiet_dai_loan.csv',dtype={'ma_thanh_pho':str},parse_dates=['ngay']);return {c:k[k.ma_thanh_pho==c].sort_values('ngay')[['nhiet','mua']].values for c in CIT}
def bam(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
def thiet_lap_khoa(p,goc=GOC):
    """Đọc thiết lập đã khóa; dừng nếu chưa khóa hoặc mã, dữ liệu đã đổi sau khi khóa."""
    if not Path(p).exists():raise RuntimeError('Chưa khóa thiết lập: không được chạy năm kiểm tra')
    L=json.loads(Path(p).read_text());sai=[f for f,h in L['ma_bam'].items() if bam(Path(goc)/f)!=h]
    if sai:raise RuntimeError(f'Tệp đã đổi sau khi khóa: {sai}')
    return L
def khung(d,A,m=10):
    """Khớp báo động với ổ dịch một lần; sau đó gan_diem thay điểm mà không phải khớp lại."""
    B=A.copy();B[:,3]=np.arange(len(A));return prep(d,'A',m,B)
def gan_diem(q,s):
    F=q['F'].copy();F[:,3]=s[F[:,3].astype(int)];return dict(q,hs=s[q['hs'].astype(int)],F=F)
def chon_cat(thap,cao,do,toi_da):
    """Cặp cắt (thấp, cao) có độ trễ trung bình nhỏ nhất mà báo nhầm không vượt toi_da."""
    b=None
    for t in thap:
        for c in cao:
            if c<t:continue
            f,x=do(t,c)
            if f<=toi_da and (b is None or x.mean()<b[3]):b=(t,c,f,x.mean())
    return b
def dem_cung_ky(d,A):
    """Số ca trong 150 m quanh tâm, thông báo trong 14 ngày cùng kỳ năm trước."""
    return _dem(A[:,:3].astype(float),*_mang(d),np.array([[0,150,379,365.]]))[:,0]
def chi_thoi_diem(A,g):
    """Thay điểm của mỗi vòng bằng trung bình của cả thành phố trong ngày: biết khi nào, không biết nơi nào."""
    return pd.Series(g).groupby(A[:,0]).transform('mean').values
def chia_ngau_nhien(A,ty_le,r):
    """Ngưỡng 3/4/5 ngẫu nhiên, giữ nguyên trong mỗi ô 500 m và mỗi 28 ngày."""
    _,i=np.unique(np.c_[np.floor(A[:,0]/28),np.floor(A[:,1:3]/O)],axis=0,return_inverse=True);i=i.ravel();return r.choice([3,4,5],size=i.max()+1,p=ty_le)[i]
