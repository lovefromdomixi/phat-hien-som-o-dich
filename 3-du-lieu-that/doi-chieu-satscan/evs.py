import gzip,pickle,sys,numpy as np,pandas as pd
sys.path.insert(0,'../ma')
import ev,det
from ev import *
from fin import M
cs=pd.read_pickle('cases.pkl')
def load(f,col=9):
    R=pickle.load((gzip.open if f.endswith('.gz') else open)(f,'rb'));o={};bad=0
    for (c,t),r in R.items():
        if isinstance(r,np.ndarray):
            if r.size and np.isnan(r.astype(float)).any():bad+=1
            continue
        o.setdefault(c,[]).extend((t,float(l[2]),float(l[3]),float(l[9]),float(l[4])) for l in r)
    print(f,'lỗi',bad,'ngày',len(R));return {c:np.array(sorted(v)) for c,v in o.items()}
rng=np.random.default_rng(0)
def boot(a,b):
    x=np.minimum(a,60)-np.minimum(b,60);i=rng.integers(len(x),size=(5000,len(x)));m=x[i].mean(1);return '%.1f [%.1f; %.1f]'%(x.mean(),*np.quantile(m,[.025,.975]))
def q(d,p):return np.quantile(np.where(np.isfinite(d),d,999),p,method='nearest')
def evalm(A,b=12,cal='dev',rule=False,lab='A',m=10,R=500.):
    Q=[prep(cs[cs.city==c],lab,m,A[c],R) for c in CIT];th=thr(Q,b,cal,rule);return dict(th=th,fdev=fa(Q,th,'dev')/26,ftest=fa(Q,th,'test')/20,dev=delay(Q,th,'dev'),test=delay(Q,th,'test'),Q=Q)
def show(n,o,ref={}):
    d=o['test'];print('%-34s thr %.2f FA %.1f/%.1f | dev rm %.2f | test med %3.0f [%.0f;%.0f] det %d/%d rm %.2f'%(n,o['th'],o['fdev'],o['ftest'],rm(o['dev']),q(d,.5),q(d,.25),q(d,.75),np.isfinite(d).sum(),len(d),rm(d)),' | '.join(k+' '+boot(d,r['test']) for k,r in ref.items()),flush=True)
