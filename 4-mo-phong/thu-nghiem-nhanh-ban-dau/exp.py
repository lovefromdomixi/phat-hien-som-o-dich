import numpy as np,pandas as pd,time,warnings,sys
from joblib import Parallel,delayed
from sklearn.datasets import load_breast_cancer
from sklearn.cluster import KMeans
from sklearn.mixture import GaussianMixture
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import balanced_accuracy_score as BA, adjusted_rand_score as ARI
warnings.filterwarnings('ignore')
def D(X,C): return ((X[:,None]-C[None])**2).sum(2)
def trimmed(X,k,frac,seed,starts=10):
    n=len(X);m=n-int(frac*n);best=None
    for s in range(starts):
        r=np.random.default_rng(seed*100+s)
        C=X[r.choice(n,k,replace=False)]
        for _ in range(100):
            d=D(X,C);keep=np.argsort(d.min(1))[:m];l=d.argmin(1)
            N=np.array([X[keep][l[keep]==j].mean(0) if (l[keep]==j).any() else X[r.integers(n)] for j in range(k)])
            if np.allclose(N,C):break
            C=N
        c=np.sort(D(X,C).min(1))[:m].sum()
        if best is None or c<best[0]:best=(c,C)
    C=best[1];keep=np.argsort(D(X,C).min(1))[:m]
    return C,keep
class Nd: pass
def split_mist(X,y,C,ids):
    best=(1e18,)
    for f in range(X.shape[1]):
        lo,hi=C[ids,f].min(),C[ids,f].max()
        if lo==hi: continue
        v=np.unique(np.r_[X[:,f],C[ids,f]]);v=v[(v>=lo)&(v<hi)]
        for t in v:
            m=((X[:,f]<=t)!=(C[y,f]<=t)).sum()
            if m<best[0]:best=(m,f,t)
    return best
def imm(X,C):
    def b(X,y,ids):
        n=Nd();n.X=X;n.f=None
        if len(ids)==1:n.l=ids[0];return n
        m,f,t=split_mist(X,y,C,ids);n.f,n.t=f,t
        L=X[:,f]<=t;ok=L==(C[y,f]<=t)
        # tree keeps all points reaching the node for later expansion
        a=np.array([i for i in ids if C[i,f]<=t]);c=np.array([i for i in ids if C[i,f]>t])
        n.L=b(X[L&ok],y[L&ok],a);n.R=b(X[~L&ok],y[~L&ok],c);return n
    return b(X,D(X,C).argmin(1),np.arange(len(C)))
def leaves(n): return [n] if n.f is None else leaves(n.L)+leaves(n.R)
def route(n,X):
    out=np.zeros(len(X),int);nf=np.zeros(len(X))
    def go(n,idx,F):
        if n.f is None: out[idx]=n.l;nf[idx]=len(F);return
        L=X[idx,n.f]<=n.t;go(n.L,idx[L],F|{n.f});go(n.R,idx[~L],F|{n.f})
    go(n,np.arange(len(X)),frozenset());return out,nf
def fill(n,X):
    n.X=X
    if n.f is not None:
        L=X[:,n.f]<=n.t;fill(n.L,X[L]);fill(n.R,X[~L])
def gain(X,C):
    d=D(X,C);tot=d.sum(0).min();best=(0,)
    if len(X)<2:return best
    for f in range(X.shape[1]):
        o=np.argsort(X[:,f],kind='stable');v=X[o,f];cs=np.cumsum(d[o],0);T=cs[-1]
        c=cs[:-1].min(1)+(T-cs[:-1]).min(1);c[v[:-1]==v[1:]]=np.inf
        i=c.argmin()
        if tot-c[i]>best[0]+1e-9:best=(tot-c[i],f,v[i])
    return best
def expand(root,X,C,K):
    fill(root,X)
    for q in leaves(root):
        q.g=gain(q.X,C)
        if len(q.X):q.l=D(q.X,C).sum(0).argmin()
    while len(leaves(root))<K:
        q=max(leaves(root),key=lambda q:q.g[0])
        if q.g[0]<=0:break
        _,q.f,q.t=q.g;L=q.X[:,q.f]<=q.t
        for nm,Z in(('L',q.X[L]),('R',q.X[~L])):
            c=Nd();c.f=None;c.X=Z;c.l=D(Z,C).sum(0).argmin();c.g=gain(Z,C);setattr(q,nm,c)
    return root
def load():
    b=load_breast_cancer();out={'Ung thư vú (WDBC)':(b.data,1-b.target)}
    h=pd.read_csv('/tmp/data/Heart-UCI-Dataset.csv',encoding='utf-8-sig');out['Bệnh tim (Cleveland)']=(h.iloc[:,:-1].values.astype(float),h.target.values)
    p=pd.read_csv('/tmp/data/pima.csv',header=None).values.astype(float);X=p[:,:-1];
    for c in(1,2,3,4,5):
        z=X[:,c]==0;X[z,c]=np.median(X[~z,c])
    out['Tiểu đường (Pima)']=(X,p[:,-1].astype(int));return out
def corrupt(X,frac,r):
    X=X.copy();n=len(X);i=r.choice(n,int(frac*n),replace=False);sd=X.std(0)
    f=r.integers(X.shape[1],size=len(i));X[i,f]+=r.choice([10,20,30],len(i))*sd[f];return X
def one(name,X,y,rep,fold,tr,te,eps,k):
    r=np.random.default_rng(1000*rep+fold)
    Xt=corrupt(X[tr],eps,r);s=StandardScaler().fit(Xt);A=s.transform(Xt);B=s.transform(X[te]);yt=y[tr]
    rows=[]
    def rec(m,ltr,lte,nf,t,fl=np.nan):
        mp=np.array([yt[ltr==j].mean()>yt.mean() if (ltr==j).any() else 0 for j in range(max(ltr.max(),lte.max())+1)]).astype(int)
        rows.append((name,eps,k,m,BA(y[te],mp[lte]),ARI(y[te],lte),np.mean(nf),t))
    d=X.shape[1];sd=rep*10+fold
    t0=time.perf_counter();km=KMeans(k,n_init=10,random_state=sd).fit(A);tk=time.perf_counter()-t0;C=km.cluster_centers_
    rec('k-means++',km.labels_,km.predict(B),d,tk)
    t0=time.perf_counter();rt=imm(A,C);t=time.perf_counter()-t0
    a,_=route(rt,A);b,nf=route(rt,B);rec('IMM (k lá)',a,b,nf,tk+t)
    rt=expand(rt,A,C,2*k);a,_=route(rt,A);b,nf=route(rt,B);rec('ExKMC (2k lá)',a,b,nf,time.perf_counter()-t0+tk)
    t0=time.perf_counter();C2,keep=trimmed(A,k,.1,sd);t2=time.perf_counter()-t0
    rec('k-means cắt tỉa 10%',D(A,C2).argmin(1),D(B,C2).argmin(1),d,t2)
    rt=imm(A[keep],C2);a,_=route(rt,A);b,nf=route(rt,B);rec('Cắt tỉa + IMM (k lá)',a,b,nf,time.perf_counter()-t0)
    rt=expand(rt,A[keep],C2,2*k);a,_=route(rt,A);b,nf=route(rt,B);rec('Cắt tỉa + ExKMC (2k lá)',a,b,nf,time.perf_counter()-t0)
    t0=time.perf_counter();g=GaussianMixture(k,n_init=3,reg_covar=1e-3,random_state=sd).fit(A);rec('GMM',g.predict(A),g.predict(B),d,time.perf_counter()-t0)
    for m,c in(('Có nhãn: hồi quy logistic',LogisticRegression(max_iter=2000,class_weight='balanced')),('Có nhãn: cây quyết định',DecisionTreeClassifier(max_leaf_nodes=2*k,class_weight='balanced',random_state=0))):
        t0=time.perf_counter();c.fit(A,yt);rows.append((name,eps,k,m,BA(y[te],c.predict(B)),np.nan,np.nan if 'cây' in m else d,time.perf_counter()-t0))
    return rows
if __name__=='__main__':
    J=[]
    for nm,(X,y) in load().items():
        print(nm,X.shape,np.bincount(y))
        for rep in range(10):
            for fo,(tr,te) in enumerate(StratifiedKFold(5,shuffle=True,random_state=rep).split(X,y)):
                for e in(0,.02,.05,.1):
                    for k in(2,4):J.append((nm,X,y,rep,fo,tr,te,e,k))
    R=Parallel(4)(delayed(one)(*j) for j in J)
    df=pd.DataFrame([r for q in R for r in q],columns='data eps k method BA ARI nfeat time'.split());df.to_csv('res.csv',index=False)
