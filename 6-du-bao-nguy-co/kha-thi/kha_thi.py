# CHỈ năm chỉnh 2002-2014: ngưỡng đếm cố định -> báo nhầm, độ trễ
import sys;import numpy as np,pandas as pd,pickle
from det import run;from ev import prep,fa,delay,CIT,SPLIT
from du_lieu import doc_ca,EP
cs=doc_ca();cs=cs[cs.drp<SPLIT] # cắt hết dữ liệu từ 2015
Q=[]
for c in CIT:
    d=cs[cs.city==c];A=run(c,('rule',0,14,0),cases=d,d1=SPLIT-1)[0];Q.append(prep(d,'A',10,A))
D={}
for k in(2,3,4,5,6):
    x=delay(Q,k-.5,'dev');D[k]=x;f=fa(Q,k-.5,'dev')/26
    print(k,'bao nham/tp/nam %.1f'%f,'o',len(x),'bat',np.isfinite(x).sum(),'trung vi',np.quantile(np.where(np.isfinite(x),x,999),[.25,.5,.75],method='nearest'),'tb60 %.2f'%np.minimum(x,60).mean())
for a,b in((3,4),(4,5),(2,4)):
    g=np.minimum(D[b],60)-np.minimum(D[a],60);print(a,'so',b,'som hon tb %.2f'%g.mean(),'trung vi',np.median(g),'bang 0: %.2f'%(g==0).mean())
s=np.concatenate([q['g'].s.values for q in Q]);s=s[s<SPLIT];y=(EP+pd.to_timedelta(s,'D')).year
print(pd.Series(y).value_counts().sort_index().to_dict())
print(cs.groupby((EP+pd.to_timedelta(cs.don,'D')).dt.year).size().to_dict())
for k in(2,3,4,5):
    # báo nhầm theo năm
    r=[]
    from ev import nfa
    for yy in range(2002,2015):
        a,b=[(pd.Timestamp(f'{z}-01-01')-EP).days for z in(yy,yy+1)];r.append(sum(nfa(q['F'],k-.5,a,b) for q in Q))
    print('nam',k,r)
