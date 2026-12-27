import sys,os,tempfile,numpy as np,pandas as pd
sys.path.insert(0,os.path.expanduser('~/work/real'));from ver import own,sat
from joblib import Parallel,delayed
def syn(s):
    r=np.random.default_rng(s);n=300;X,Y=r.uniform(0,3000,(2,n));P=r.integers(1,30,n).astype(float);W=r.poisson(P*r.choice([.02,.05,.2])).astype(float);c=r.integers(n);W[np.hypot(X-X[c],Y-Y[c])<200]+=1
    return cmp(X,Y,W,P,'syn',s)
def cmp(X,Y,W,P,k,s):
    d=tempfile.mkdtemp();a=own(X,Y,W,P,300);l=sat(X,Y,W,P,300,d)[0].split('\n')[0].split()
    return k,s,len(X),W.sum(),a[0],float(l[9]) if len(l)>9 else 0.,a[3],float(l[4]) if len(l)>4 else 0
def real(c,t):
    d=pd.read_pickle(os.path.expanduser('~/work/real/cases.pkl'));d=d[d.city==c];w=d[(d.drp>t-28)&(d.drp<=t)];h=d[(d.drp<=t-28)&(d.drp>t-28-365)]
    a=pd.concat([w.assign(W=1,H=0),h.assign(W=0,H=1)]).groupby(['x','y'])[['W','H']].sum().reset_index()
    return cmp(a.x.values,a.y.values,a.W.values.astype(float),a.H.values+.01,'real-'+c,t)
d=pd.read_pickle(os.path.expanduser('~/work/real/cases.pkl'));r=np.random.default_rng(0);J=[]
for c in('67000','64000'):
    v=d[(d.city==c)].drp.values;v=np.sort(v);u=np.unique(v[(v>=1461)&(v<=9861)]);n=np.searchsorted(v,u,'right')-np.searchsorted(v,u-27);b=n>=5;m=np.searchsorted(v,u,'right')-np.searchsorted(v,u-392)
    J+=[(c,int(t)) for t in r.choice(u[b&(m<3000)],40,replace=False)]
R=Parallel(4)([delayed(syn)(s) for s in range(100)]+[delayed(real)(*j) for j in J])
o=pd.DataFrame(R,columns='k s n W own sat rown rsat'.split());o['d']=(o.own-o.sat).abs();print(o.groupby('k').agg(n=('d','size'),maxdiff=('d','max'),med=('own','median'),mx=('own','max')));print(o.sort_values('d').tail(8).to_string());o.to_csv('ver2.csv',index=False)
