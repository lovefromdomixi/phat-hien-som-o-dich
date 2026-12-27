from xem_dev import *
from joblib import Parallel,delayed
Y=list(range(2007,2015));cs2=[(nam(y),nam(y+1)) for y in Y]
def loyo(G):
    # chọn cắt trên các năm còn lại, chấm trên năm bỏ ra
    a=np.concatenate([G[c][np.isin(o[c]['A'][:,3],(3,4))] for c in CIT]);q=np.quantile(a,np.linspace(0,1,15));q[0]-=1;q[-1]+=1
    T={(t,c):[do(quy_tac(G,t,c),g) for g in cs2] for t in q for c in q if c>=t}
    F4=[do({c:o[c]['A'][:,3] for c in CIT},g)[0] for g in cs2];fx=[];xs=[];ch=[]
    for i in range(8):
        k=[j for j in range(8) if j!=i];m=sum(F4[j] for j in k);b=min((np.concatenate([v[j][1] for j in k]).mean(),u) for u,v in T.items() if sum(v[j][0] for j in k)<=m)[1]
        ch.append(b);fx.append(T[b][i][0]);xs.append(T[b][i][1])
    f=np.mean(fx);x=np.concatenate(xs)
    CDn={k:[do({c:o[c]['A'][:,3]+4-k for c in CIT},g) for g in cs2] for k in(2,3,4,5,6)};FAn={k:np.mean([z[0] for z in v]) for k,v in CDn.items()};TRn={k:np.concatenate([z[1] for z in v]) for k,v in CDn.items()}
    z=noi_suy(FAn,TRn,f)-x;p=np.cumsum([0]+[len(v) for v in xs]);r=np.random.default_rng(0);b=z[r.integers(len(z),size=(4000,len(z)))].mean(1)
    return f,x.mean(),z.mean(),np.quantile(b,[.025,.975]).round(2).tolist(),[(y,p[i+1]-p[i],round(float((TRn[4]-x)[p[i]:p[i+1]].mean()),2),round(fx[i]-FAn4[i],2)) for i,y in enumerate(Y) if p[i+1]>p[i]] if (FAn4:=[z[0] for z in CDn[4]]) else 0
f=lambda n:{c:o[c]['F'][:,TEN.index(n)] for c in CIT}
B={'dự báo w=0':{c:o[c]['g'] for c in CIT},'dự báo w=.5':{c:o[c]['g']-.5*np.log(o[c]['l0']+.01) for c in CIT},'dự báo w=1':{c:o[c]['g']-np.log(o[c]['l0']+.01) for c in CIT},'chỉ ca toàn thành phố 14 ngày':f('ca_tp_14'),'chỉ ca quanh 1 km':f('quanh_1km'),'lịch sử':f('lich_su'),'cùng kỳ':{c:v+1e-6*np.random.default_rng(0).random(len(v)) for c,v in f('cung_ky').items()}}
if __name__=='__main__':
    for n,r in zip(B,Parallel(4)(delayed(loyo)(G) for G in B.values())):print('%-32s báo nhầm %.2f trễ %.2f sớm hơn cùng mức %.2f %s\n     (năm, ổ, sớm hơn 4 ca, báo nhầm thêm)'%(n,*r[:4]),r[4])
