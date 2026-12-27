# Cấy ổ dịch giả lập (biết chắc ngày bắt đầu) vào nền ca thật của năm kiểm tra.
from fin import *
from det import run
cs=doc_ca();lag=(cs.drp-cs.don).values;F=pickle.load(open('fin.pkl','rb'))
TH={n:F[n,'chính'][12,'dev']['th'] for n in M};H=45
def tao(i,season):
    """Tạo một ổ dịch cấy: thành phố, ngày bắt đầu, vị trí, dòng ca khi không cấy và khi có cấy."""
    r=np.random.default_rng(1000*season+i);c=CIT[i%2];d=cs[cs.city==c]
    # mùa vắng: ngày có <3 ca/ngày trung bình 14 ngày trước; mùa dịch: >=3 ca/ngày
    days=np.arange(SPLIT,D1-60);v=d.drp.values;v=np.sort(v);rate=(np.searchsorted(v,days)-np.searchsorted(v,days-14))/14
    ok=days[(rate>=3) if season else (rate<3)];t0=int(r.choice(ok))
    U=np.unique(np.c_[d.x,d.y],axis=0);loc=U[r.integers(len(U))];q=[]
    for k in range(H+1):
        for _ in range(r.poisson(min(1.1**k*.5,8))+(k==0)):
            p=loc+r.normal(size=2)*100;j=((U-p)**2).sum(1).argmin();q.append((c,*U[j],t0+k,t0+k+int(r.choice(lag)),-1,-1))
    bg=d[(d.drp>t0-520)&(d.drp<=t0+H)];z=pd.concat([bg,pd.DataFrame(q,columns=cs.columns)],ignore_index=True);z=z[z.drp<=t0+H];return c,t0,loc,bg,z
def one(i,season):
    c,t0,loc,bg,z=tao(i,season);o={}
    for n in M:
        res=[]
        for w in(bg,z):
            A,_=run(c,M[n],cases=w,d0=t0,d1=t0+H);k=(A[:,3]>TH[n])&(np.hypot(A[:,1]-loc[0],A[:,2]-loc[1])<=500);res.append(A[k,0].min()-t0 if k.any() else np.inf)
        o[n]=res
    return season,o
if __name__=='__main__':
    import sys;S=int(sys.argv[1]);R=Parallel(2,verbose=5)(delayed(one)(i,S) for i in range(150));pickle.dump(R,open(f'inj{S}.pkl','wb'))
    from pathlib import Path
    if Path('inj0.pkl').exists() and Path('inj1.pkl').exists():
        from du_lieu import GOC
        r=[('mua_dich' if s else 'mua_vang',i,n,b,a) for s in(0,1) for i,(_,o) in enumerate(pickle.load(open(f'inj{s}.pkl','rb'))) for n,(a,b) in o.items()]
        pd.DataFrame(r,columns='mua o_dich phuong_phap do_tre bao_dong_khi_khong_cay'.split()).to_csv(GOC/'ket_qua_cay.csv',index=False,encoding='utf-8-sig')
    for s in(S,):
        print('mùa dịch' if s else 'mùa vắng')
        for n in M:
            a=np.array([o[n] for q,o in R if q==s]);k=a[:,1]
            print('%-26s med %4.1f [%4.1f;%4.1f] det %3d/150 rm45 %.1f | báo tại chỗ khi KHÔNG cấy %d'%(n,*np.quantile(np.minimum(k,99),[.5,.25,.75]),np.isfinite(k).sum(),np.minimum(k,45).mean(),np.isfinite(a[:,0]).sum()))
