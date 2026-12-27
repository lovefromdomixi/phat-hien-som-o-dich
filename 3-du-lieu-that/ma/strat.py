from fin import *
cs=doc_ca();F=pickle.load(open('fin.pkl','rb'))
s=np.concatenate([(lambda g:np.c_[g.s.values,np.full(len(g),int(c))][(g.s>=SPLIT)&(g.s<=D1)])(truth(cs[cs.city==c],'A',10)) for c in CIT])
yr=(pd.Timestamp('1998-01-01')+pd.to_timedelta(s[:,0],'D')).year
for y in(2015,2023):
    for c in CIT:
        k=(yr==y)&(s[:,1]==int(c));print(y,c,k.sum(),{n:(float(np.median(np.minimum(F[n,'chính'][12,'dev']['test'][k],999))),int(np.isfinite(F[n,'chính'][12,'dev']['test'][k]).sum()),round(rm(F[n,'chính'][12,'dev']['test'][k]),1)) for n in M})
print('khác',{y:int(((yr==y)).sum()) for y in set(yr)})
from det import run
for c in CIT:
    for n in M:
        _,t=run(c,M[n],d0=6400,d1=6520);b=t[np.argsort(-t[:,2])[:20]];print('tốc độ',c,n,'ms/ngày lúc đỉnh',round(np.median(b[:,1])*1000,2),'cửa sổ',int(np.median(b[:,2])))
