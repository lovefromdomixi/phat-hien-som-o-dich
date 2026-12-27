from exp import *
import exp
CO={'Bệnh tim (Cleveland)':[1,1,1,1,7.27,5.2,15.5,102.9,87.3,87.3,87.3,100.9,102.9],'Tiểu đường (Pima)':[1,17.61,1,1,22.78,1,1,1]}
def gainc(X,C,c,used,lam):
    d=D(X,C);tot=d.sum(0).min();best=(0,)
    if len(X)<10:return best
    for f in range(X.shape[1]):
        o=np.argsort(X[:,f],kind='stable');v=X[o,f];cs=np.cumsum(d[o],0);T=cs[-1]
        q=cs[:-1].min(1)+(T-cs[:-1]).min(1);q[v[:-1]==v[1:]]=np.inf;i=q.argmin()
        g=(tot-q[i])/(1+lam*(0 if f in used else c[f]))
        if tot-q[i]>1e-9 and g>best[0]:best=(g,f,v[i])
    return best
def grow(X,C,K,c,lam):
    def leaf(Z,u):
        n=Nd();n.f=None;n.X=Z;n.u=u;n.l=D(Z,C).sum(0).argmin();n.g=gainc(Z,C,c,u,lam);return n
    r=leaf(X,frozenset())
    while len(leaves(r))<K:
        q=max(leaves(r),key=lambda q:q.g[0])
        if q.g[0]<=0:break
        _,q.f,q.t=q.g;L=q.X[:,q.f]<=q.t;u=q.u|{q.f};q.L=leaf(q.X[L],u);q.R=leaf(q.X[~L],u)
    return r
def cost(n,X,c):
    out=np.zeros(len(X))
    def go(n,idx,F):
        if n.f is None: out[idx]=sum(c[f] for f in F);return
        L=X[idx,n.f]<=n.t;go(n.L,idx[L],F|{n.f});go(n.R,idx[~L],F|{n.f})
    go(n,np.arange(len(X)),frozenset());return out.mean()
def f(nm,X,y,rep,fo,tr,te):
    c=np.array(CO[nm]);yt=y[tr];lo,hi=np.percentile(X[tr],[25,75],axis=0);i=hi-lo;i[i==0]=1
    # clip only columns with >10 distinct values so binary variables survive
    cont=np.array([len(np.unique(X[tr,j]))>10 for j in range(X.shape[1])])
    cl=lambda Z:np.where(cont,np.clip(Z,lo-1.5*i,hi+1.5*i),Z)
    s=StandardScaler().fit(cl(X[tr]));A,B=s.transform(cl(X[tr])),s.transform(cl(X[te]));cc=c/c.mean();o=[]
    def rec(k,m,a,b,co):
        mp=np.array([yt[a==j].mean()>yt.mean() if (a==j).any() else 0 for j in range(k)]).astype(int);o.append((nm,k,m,BA(y[te],mp[b]),co))
    for k in(2,3):
        km=KMeans(k,n_init=10,random_state=rep*10+fo).fit(A);C=km.cluster_centers_;rec(k,'k-means++',km.labels_,km.predict(B),c.sum())
        for lam in(0,.5,2,10,50):
            r=grow(A,C,2*k,cc,lam);rec(k,f'tree lam={lam}',route(r,A)[0],route(r,B)[0],cost(r,B,c))
        t=DecisionTreeClassifier(max_leaf_nodes=2*k,class_weight='balanced',random_state=0).fit(A,yt)
        p=t.decision_path(B);ft=t.tree_.feature;co=np.mean([sum(c[j] for j in {ft[q] for q in p[z].indices if ft[q]>=0}) for z in range(len(B))])
        o.append((nm,k,'CART có nhãn',BA(y[te],t.predict(B)),co))
    return o
J=[(nm,X,y,rep,fo,tr,te) for nm,(X,y) in load().items() if nm in CO for rep in range(10) for fo,(tr,te) in enumerate(StratifiedKFold(5,shuffle=True,random_state=rep).split(X,y))]
R=Parallel(4)(delayed(f)(*j) for j in J)
d=pd.DataFrame([a for b in R for a in b],columns='data k m BA cost'.split())
print(d.groupby(['data','k','m'],sort=False)[['BA','cost']].agg(['mean','std']).round(3).to_string())
