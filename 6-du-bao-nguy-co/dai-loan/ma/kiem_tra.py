# Chấm một giai đoạn với thiết lập đã khóa.
#   python kiem_tra.py --thu    chạy thử trên 2007-2014
#   python kiem_tra.py --that   năm kiểm tra 2015-2024; chỉ chạy được một lần
import sys,datetime,numpy as np,pandas as pd
from numba import njit
from joblib import Parallel,delayed
from nguy_co import *
from det import D1
from ev import thr
KM={'k-means++ (k=20)':('km',20,7,365),'k-means++ (k=số ca/3)':('km',-3,28,365)};MOI='Quy tắc mới 3/4/5';THOI='Chỉ biết khi nào, không biết nơi nào'
@njit(cache=True)
def dot_bao_nham(F,th,d0,d1):
    """Ngày bắt đầu của từng đợt báo nhầm; gộp giống ev.nfa (500 m, 14 ngày)."""
    ex=np.zeros(200000);ey=np.zeros(200000);ed=np.zeros(200000);s=np.zeros(200000);n=0
    for i in range(len(F)):
        if F[i,3]<=th or F[i,0]<d0 or F[i,0]>=d1:continue
        ok=False
        for j in range(n):
            if ed[j]>=F[i,0]-14 and (ex[j]-F[i,1])**2+(ey[j]-F[i,2])**2<=250000:ed[j]=F[i,0];ok=True;break
        if not ok:ex[n]=F[i,1];ey[n]=F[i,2];ed[n]=F[i,0];s[n]=F[i,0];n+=1
    return s[:n].copy()
def khoi(Q,gd,buoc):
    """Đếm theo khối thành phố x (năm hoặc tháng): số đợt báo nhầm, tổng độ trễ, số ổ."""
    ng=EP+pd.to_timedelta(np.arange(*gd),'D');ma=np.unique(ng.year*(1 if buoc=='nam' else 100)+(0 if buoc=='nam' else ng.month),return_inverse=True)[1];m=ma.max()+1;f=[];t=[];n=[]
    for q in Q:
        f.append(np.bincount(ma[dot_bao_nham(q['F'],3.5,*gd).astype(int)-gd[0]],minlength=m))
        x=np.full(len(q['g']),np.inf);k=q['hs']>3.5;np.minimum.at(x,q['ho'][k],q['hd'][k]);s=q['g'].s.values;v=(s>=gd[0])&(s<gd[1]);b=ma[s[v]-gd[0]]
        t.append(np.bincount(b,weights=np.minimum(x[v],60),minlength=m));n.append(np.bincount(b,minlength=m))
    return np.concatenate(f).astype(float),np.concatenate(t),np.concatenate(n).astype(float)
def _som(fa,tr,f,t,n):
    k=sorted(fa)
    for a,b in zip(k[:-1],k[1:]):
        if fa[b]<fa[a] and fa[b]<=f<=fa[a]:u=(fa[a]-f)/(fa[a]-fa[b]);return (tr[a]*(1-u)+tr[b]*u-t)/n
    return np.nan
def som_hon_khoi(FA,TR,f,t,n_o,n=4000,seed=0):
    """Số ngày sớm hơn đếm cố định ở cùng mức báo nhầm; bốc lại cả khối, gồm cả báo nhầm lẫn độ trễ."""
    r=np.random.default_rng(seed);I=np.r_[[np.arange(len(f))],r.integers(len(f),size=(n,len(f)))];S=lambda v:v[I].sum(1);a={k:S(v) for k,v in FA.items()};b={k:S(v) for k,v in TR.items()};x,y,z=S(f),S(t),S(n_o)
    o=np.array([_som({k:v[i] for k,v in a.items()},{k:v[i] for k,v in b.items()},x[i],y[i],z[i]) if z[i]>0 else np.nan for i in range(n+1)]);return o[0],o[1:]
def chay(L,NAM,den,lan=100):
    gd=(nam(NAM[0]),min(nam(NAM[-1]+1),den));M=[nam(y) for y in NAM];uv=ung_vien(den);w=thoi_tiet()
    S=Parallel(4)(delayed(mau)(uv[c][0],w[c],m) for m in M for c in CIT);H=[khop(S[2*i:2*i+2]) for i in range(len(M))]
    d={c:uv[c][0] for c in CIT};A={c:uv[c][1][uv[c][1][:,0]>=gd[0]] for c in CIT};K={c:khung(d[c],A[c]) for c in CIT};n={c:A[c][:,3] for c in CIT}
    g={c:du_bao(d[c],w[c],A[c],M,H)-L['w']*np.log(muc_nen(d[c],A[c])+.01) for c in CIT};ng={c:nguong(g[c],L['thap'],L['cao']) for c in CIT}
    ty=np.bincount(np.concatenate([ng[c][n[c]>=3] for c in CIT]).astype(int),minlength=6)[3:]/sum((n[c]>=3).sum() for c in CIT)
    D={f'Đếm cố định {k} ca':{c:n[c]+4-k for c in CIT} for k in(2,3,4,5,6)}
    D[MOI]={c:n[c]+4-ng[c] for c in CIT}
    D[THOI]={c:n[c]+4-nguong(chi_thoi_diem(A[c],g[c]),L['tg_thap'],L['tg_cao']) for c in CIT}
    D['Ngược chiều 5/4/3']={c:n[c]+4-(8-ng[c]) for c in CIT}
    D['Vượt cùng kỳ năm trước']={c:n[c]-dem_cung_ky(d[c],A[c])+4-L['vuot_cung_ky'] for c in CIT}
    Q={t:[gan_diem(K[c],s[c]) for c in CIT] for t,s in D.items()};vong={t:sum(int(((s[c]>3.5)&(A[c][:,0]>=gd[0])&(A[c][:,0]<gd[1])).sum()) for c in CIT) for t,s in D.items()}
    R=Parallel(4)(delayed(run)(c,cf,cases=d[c],d1=den-1) for cf in KM.values() for c in CIT)
    for i,t in enumerate(KM):
        q=[prep(d[c],'A',10,R[2*i+j][0]) for j,c in enumerate(CIT)];h=thr(q,5.15,'dev');Q[t]=[dict(z,hs=np.where(z['hs']>h,4.,0.),F=np.c_[z['F'][:,:3],np.where(z['F'][:,3]>h,4.,0.),z['F'][:,4]]) for z in q]
    kq=[]
    def cham_diem(gt,q,ngau_nhien):
        nm=(q[1]-q[0])/365.25*2;B={b:{t:khoi(v,q,b) for t,v in Q.items()} for b in('nam','thang')};cd={k:f'Đếm cố định {k} ca' for k in(2,3,4,5,6)};boc={}
        for t in Q:
            f,s,no=B['nam'][t];x=do_luong(Q[t],3.5,q)[1];r=dict(phuong_phap=t,giai_doan=gt,o_dich=int(no.sum()),bao_nham=f.sum()/nm,tre_tb=x.mean(),tre_trung_vi=float(np.median(x)),bat_duoc=int((x<60).sum()),vong_bao_dong_moi_nam=vong.get(t,np.nan)/nm if gt=='cả giai đoạn' else np.nan)
            for b in B:
                u,z=som_hon_khoi({k:B[b][v][0] for k,v in cd.items()},{k:B[b][v][1] for k,v in cd.items()},*B[b][t]);r['som_hon_cung_muc']=u;boc[t,b]=(u,z)
                if len(B[b][t][0])>2 and np.isfinite(z).any():r[f'lo_{b}'],r[f'hi_{b}']=np.nanquantile(z,[.025,.975])
            kq.append(r)
        e=dict(phuong_phap='Phần nhờ biết NƠI (mới trừ chỉ-khi-nào)',giai_doan=gt,som_hon_cung_muc=boc[MOI,'nam'][0]-boc[THOI,'nam'][0])
        for b in B:
            z=boc[MOI,b][1]-boc[THOI,b][1]
            if len(B[b][MOI][0])>2 and np.isfinite(z).any():e[f'lo_{b}'],e[f'hi_{b}']=np.nanquantile(z,[.025,.975])
        kq.append(e)
        if ngau_nhien:
            rs=[]
            for i in range(lan):
                rg=np.random.default_rng(i);v=[khoi([gan_diem(K[c],n[c]+4-chia_ngau_nhien(A[c],ty,rg)) for c in CIT],q,'nam')][0];fa={k:B['nam'][t][0].sum() for k,t in cd.items()};tr={k:B['nam'][t][1].sum() for k,t in cd.items()};rs.append((v[0].sum()/nm,v[1].sum()/v[2].sum(),_som(fa,tr,v[0].sum(),v[1].sum(),v[2].sum())))
            rs=np.array(rs);kq.append(dict(phuong_phap='Chia ngẫu nhiên, cùng tỷ lệ',giai_doan=gt,bao_nham=rs[:,0].mean(),tre_tb=rs[:,1].mean(),som_hon_cung_muc=np.nanmean(rs[:,2]),hoan_vi_lo=np.nanquantile(rs[:,2],.025),hoan_vi_hi=np.nanquantile(rs[:,2],.975)))
    cham_diem('cả giai đoạn',gd,True)
    for y in NAM:
        q=(nam(y),min(nam(y+1),den))
        if sum(((z['g'].s>=q[0])&(z['g'].s<q[1])).sum() for z in Q[MOI])>=10:cham_diem(str(y),q,False)
    print('tỷ lệ ngưỡng 3/4/5 ở vòng có từ 3 ca:',ty.round(3));return pd.DataFrame(kq),H
if __name__=='__main__':
    if sys.argv[1:] not in(['--thu'],['--that']):raise SystemExit('Cần --thu hoặc --that')
    THAT=sys.argv[1]=='--that';L=thiet_lap_khoa(GOC/'thiet_lap_khoa.json')
    if THAT:
        try:open(GOC/'DA_CHAY_NAM_KIEM_TRA.txt','x').write(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')+'\n')
        except FileExistsError:raise SystemExit('Năm kiểm tra đã chạy rồi; không chạy lại')
    Y=range(2015,2025) if THAT else range(2007,2015);k,H=chay(L,Y,D1+1 if THAT else SPLIT);ten='kiem_tra_2015_2024' if THAT else 'chay_thu_2007_2014'
    k.round(3).to_csv(GOC/f'ket_qua_{ten}.csv',index=False,encoding='utf-8-sig');pd.DataFrame([h[2] for h in H],columns=TEN,index=Y).round(3).to_csv(GOC/f'he_so_{ten}.csv',encoding='utf-8-sig')
    pd.set_option('display.width',250);print(k.round(2).to_string())
