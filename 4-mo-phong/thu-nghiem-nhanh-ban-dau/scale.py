from simlib import *
import sys
r=np.random.default_rng(0);towns=r.random((8,2))*.8+.1
def bg(n):
    u=r.random(n)<.3;P=towns[r.integers(8,size=n)]+r.normal(size=(n,2))*.04;P[u]=r.random((u.sum(),2));return P
for rate in(40,400,4000):
    H=bg(rate*40);HT=KT(H);nb=len(H);S=[bg(rate) for _ in range(12)];P=np.concatenate(S[-7:]);N=len(P)
    t=time.perf_counter();KMeans(20,n_init=3,random_state=0).fit(P);km=time.perf_counter()-t
    t=time.perf_counter();PT=KT(P)
    for R in(.02,.04,.08,.15): llr(cnt(P,PT,R),(cnt(P,HT,R)+.5)/(nb+1)*N,N)
    sc=time.perf_counter()-t;o=[]
    for eps,radii in((.04,None),(.015,(.02,.04,.08,.15))):
        C=np.zeros((0,2));w=np.zeros(0);T=[]
        for d in range(12):
            t=time.perf_counter();w=w*2**-.25;k=w>.1;C,w=C[k],w[k]
            for p in S[d]:
                if len(w):
                    q=((C-p)**2).sum(1);i=q.argmin()
                    if q[i]<=eps*eps:w[i]+=1;C[i]+=(p-C[i])/w[i];continue
                C=np.r_[C,p[None]];w=np.r_[w,1.]
            NN=w.sum()
            if radii is None: llr(w,(cnt(C,HT,eps)+.5)/(nb+1)*NN,NN)
            else:
                D2=((C[:,None]-C[None])**2).sum(2)
                for R in radii: llr((D2<=R*R)@w,(cnt(C,HT,R)+.5)/(nb+1)*NN,NN)
            T.append(time.perf_counter()-t)
        o.append((round(np.median(T[-4:])*1000,1),len(w)))
    print(rate,'window pts',N,'kmeans20 ms',round(km*1000,1),'scan ms',round(sc*1000,1),'micro',o[0],'micro+scan',o[1],flush=True)
