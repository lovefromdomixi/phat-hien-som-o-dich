import numpy as np,pandas as pd,pickle
from numba import njit
from scipy.spatial import cKDTree as KT
from joblib import Parallel,delayed
from det import CFG,D0,D1
from du_lieu import doc_ca
SPLIT=6209 # 2015-01-01
CIT=('67000','64000');NY={'dev':26,'test':20}
def truth(cases,lab,m):
    g=cases.groupby(lab).agg(n=('x','size'),s=('don','min'),e=('don','max'));return g[g.n>=m]
def prep(cases,lab,m,A,R=500.):
    """Với mỗi ứng viên: danh sách (ổ dịch, độ trễ) khớp, và cờ không khớp ổ nào."""
    g=truth(cases,lab,m);c=cases[cases[lab].isin(g.index)];idx={k:i for i,k in enumerate(g.index)}
    oi=c[lab].map(idx).values;s=g.s.values;e=g.e.values;on=c.don.values
    P,inv=np.unique(np.c_[c.x,c.y],axis=0,return_inverse=True);inv=inv.ravel()
    # mỗi (vị trí, ổ): ngày khởi phát sớm nhất
    L=pd.DataFrame({'p':inv,'o':oi,'on':on}).groupby(['p','o']).on.min().reset_index().values
    st=np.searchsorted(L[:,0],np.arange(len(P)+1))
    t=KT(P);hit=[];fa=np.ones(len(A),bool)
    for a in range(0,len(A),200000):
        q=t.query_ball_point(A[a:a+200000,1:3],R+1e-6);n=np.fromiter(map(len,q),int,len(q));i=np.repeat(np.arange(len(q)),n)+a
        p=np.fromiter((z for w in q for z in w),int,n.sum());k=st[p+1]-st[p];ii=np.repeat(i,k)
        o0=np.repeat(st[p]-np.r_[0,np.cumsum(k)[:-1]] if len(k) else st[p],k)+np.arange(k.sum());o=L[o0,1];d=A[ii,0]
        ok=(L[o0,2]<=d)&(d<=e[o]+31);ii,o=ii[ok],o[ok];fa[ii]=False
        hit.append(np.unique(np.c_[ii,o],axis=0))
    h=np.concatenate(hit) if hit else np.zeros((0,2),int)
    return dict(g=g,hs=A[h[:,0],3],hd=A[h[:,0],0]-s[h[:,1]],ho=h[:,1],F=A[fa])
@njit(cache=True)
def nfa(F,th,d0,d1):
    ex=np.zeros(200000);ey=np.zeros(200000);ed=np.zeros(200000);n=0;lo=0;tot=0
    for i in range(len(F)):
        if F[i,3]<=th or F[i,0]<d0 or F[i,0]>=d1:continue
        while lo<n and ed[lo]<F[i,0]-14 :lo+=1
        ok=False
        for j in range(lo,n):
            if ed[j]>=F[i,0]-14 and (ex[j]-F[i,1])**2+(ey[j]-F[i,2])**2<=250000:ed[j]=F[i,0];ok=True;break
        if not ok:ex[n]=F[i,1];ey[n]=F[i,2];ed[n]=F[i,0];n+=1;tot+=1
    return tot
SP={'dev':(D0,SPLIT),'test':(SPLIT,D1+1)}
def fa(Q,th,sp):return sum(nfa(q['F'],th,*SP[sp]) for q in Q)
def thr(Q,b,sp='dev',rule=False):
    T=b*NY[sp];lo,hi=1.5,400.
    if rule:
        for k in range(1,200):
            if fa(Q,k+.5,sp)<=T:return k+.5
    for _ in range(22):
        m=(lo+hi)/2
        if fa(Q,m,sp)>T:lo=m
        else:hi=m
    return hi
def delay(Q,th,sp):
    r=[]
    for q in Q:
        d=np.full(len(q['g']),np.inf);k=q['hs']>th;np.minimum.at(d,q['ho'][k],q['hd'][k]);s=q['g'].s.values;r.append(d[(s>=SP[sp][0])&(s<SP[sp][1])])
    return np.concatenate(r)
C=None
def job(cfg,lab='A',m=10,R=500.,bs=(6,12,24,52)):
    cs=doc_ca();cand=pickle.load(open('cand.pkl','rb'))
    Q=[prep(cs[cs.city==c],lab,m,cand[(c,cfg)][0],R) for c in CIT];o={}
    for b in bs:
        for cal in('dev','test'):
            th=thr(Q,b,cal,cfg[0]=='rule');o[b,cal]=dict(th=th,fdev=fa(Q,th,'dev')/26,ftest=fa(Q,th,'test')/20,dev=delay(Q,th,'dev'),test=delay(Q,th,'test'))
    return cfg,o
def rm(d,c=60):return np.minimum(d,c).mean()
if __name__=='__main__':
    # Chọn tham số: chỉ in kết quả năm chỉnh. Cần chạy "python det.py --luoi" trước.
    R=dict(Parallel(4)(delayed(job)(g) for g in dict.fromkeys(CFG)))
    for g in R:
        o=R[g][12,'dev'];d=o['dev'];print(g,'thr %.1f FAdev %.1f rmean %.1f med %.0f det %.2f'%(o['th'],o['fdev'],rm(d),np.median(d),np.isfinite(d).mean()))
