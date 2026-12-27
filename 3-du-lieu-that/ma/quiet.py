# Báo nhầm tách theo mùa vắng / mùa dịch ở năm kiểm tra
from fin import *
cs=doc_ca();F=pickle.load(open('fin.pkl','rb'));c1=pickle.load(open('cand.pkl','rb'))
for n in M:
    th=F[n,'chính'][12,'dev']['th'];z=[0,0];D=[0,0]
    for c in CIT:
        d=cs[cs.city==c];v=np.sort(d.drp.values);Q=prep(d,'A',10,c1[c,M[n]][0])['F'];days=np.arange(SPLIT,D1+1);r=(np.searchsorted(v,days)-np.searchsorted(v,days-14))/14
        for s in(0,1):
            ok=set(days[(r>=3)==bool(s)]);D[s]+=len(ok);z[s]+=nfa(Q[np.fromiter((q in ok for q in Q[:,0]),bool,len(Q))],th,SPLIT,D1+1)
    print(n,'báo nhầm/30 ngày: mùa vắng %.2f, mùa dịch %.2f'%(z[0]/D[0]*30,z[1]/D[1]*30),z,D)
