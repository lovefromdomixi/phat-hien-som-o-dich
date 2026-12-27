import numpy as np,time,pandas as pd
from joblib import Parallel,delayed
from sklearn.cluster import KMeans
B0,T0,T1,OB=40,41,100,60; W=7
def gen(seed,out):
    r=np.random.default_rng(seed);towns=r.random((8,2))*.8+.1;w=r.dirichlet(np.ones(8)*2);sd=r.uniform(.02,.06,8)
    def bg(n):
        u=r.random(n)<.3;z=r.choice(8,n,p=w);P=towns[z]+r.normal(size=(n,2))*sd[z][:,None];P[u]=r.random((u.sum(),2));return P
    loc=r.random(2)*.8+.1;S=[]
    for d in range(T1+1):
        P=bg(r.poisson(40))
        if out and d>=OB:
            m=r.poisson(min(2*1.12**(d-OB),25));P=np.r_[P,loc+r.normal(size=(m,2))*.015]
        S.append(P)
    return S,loc
def llr(c,e,N):
    c=np.asarray(c,float);e=np.minimum(e,N-1e-9);q=np.zeros_like(c);m=c>e
    cm=np.minimum(c[m],N-1e-9);q[m]=cm*np.log(cm/e[m])+(N-cm)*np.log((N-cm)/(N-e[m]));return q
from scipy.spatial import cKDTree as KT
def cnt(C,P,R):
    return P.query_ball_point(C,R,return_length=True)
def run(seed,out):
    S,loc=gen(seed,out);H=np.concatenate(S[:B0]);nb=len(H);HT=KT(H);res={};tm={}
    def put(m,d,s,c,t): res.setdefault(m,[]).append((d,s,np.hypot(*(c-loc)) if c is not None else np.nan));tm[m]=tm.get(m,0)+t
    mu=nb/B0
    for d in range(T0,T1+1):
        P=np.concatenate(S[d-W+1:d+1]);N=len(P)
        put('Đếm tổng số ca',d,(N-mu*W)/np.sqrt(mu*W),None,0)
        for k in(8,20):
            t=time.perf_counter();km=KMeans(k,n_init=3,random_state=seed%2**31).fit(P);c=np.bincount(km.labels_,minlength=k);b=np.bincount(km.predict(H),minlength=k)
            s=llr(c,(b+.5)/(nb+.5*k)*N,N);i=s.argmax();put(f'k-means++ chạy lại, k={k}',d,s[i],km.cluster_centers_[i],time.perf_counter()-t)
        t=time.perf_counter();best=(-1,None);PT=KT(P)
        for R in(.02,.04,.08,.15):
            s=llr(cnt(P,PT,R),(cnt(P,HT,R)+.5)/(nb+1)*N,N);i=s.argmax()
            if s[i]>best[0]:best=(s[i],P[i])
        put('Quét không gian (Kulldorff)',d,*best,time.perf_counter()-t)
    # DenStream-style decayed micro-clusters, one pass
    eps=.04;lam=1/4;C=np.zeros((0,2));w=np.zeros(0);C2=np.zeros((0,2));w2=np.zeros(0)
    for d in range(T1+1):
        t=time.perf_counter();w=w*2**-lam;k=w>.1;C,w=C[k],w[k]
        for p in S[d]:
            if len(w):
                q=((C-p)**2).sum(1);i=q.argmin()
                if q[i]<=eps*eps: w[i]+=1;C[i]+=(p-C[i])/w[i];continue
            C=np.r_[C,p[None]];w=np.r_[w,1.]
        if d>=T0:
            N=w.sum();s=llr(w,(cnt(C,HT,eps)+.5)/(nb+1)*N,N);i=s.argmax();put('Vi cụm suy giảm (kiểu DenStream)',d,s[i],C[i],time.perf_counter()-t)
        t=time.perf_counter();w2=w2*2**-lam;k=w2>.1;C2,w2=C2[k],w2[k]
        for p in S[d]:
            if len(w2):
                q=((C2-p)**2).sum(1);i=q.argmin()
                if q[i]<=.015**2: w2[i]+=1;C2[i]+=(p-C2[i])/w2[i];continue
            C2=np.r_[C2,p[None]];w2=np.r_[w2,1.]
        if d>=T0:
            N=w2.sum();best=(-1,None);D2=((C2[:,None]-C2[None])**2).sum(2)
            for R in(.02,.04,.08,.15):
                s=llr((D2<=R*R)@w2,(cnt(C2,HT,R)+.5)/(nb+1)*N,N);i=s.argmax()
                if s[i]>best[0]:best=(s[i],C2[i])
            put('Vi cụm + quét đa bán kính (đề xuất)',d,*best,time.perf_counter()-t)
    return res,tm
