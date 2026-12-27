import pickle,sys
from nguy_co import *
R=pickle.load(open(GOC/'ma'/'dev.pkl','rb'));o=R['o'];GD=(nam(2007),SPLIT);KH={c:khung(o[c]['d'],o[c]['A']) for c in CIT}
def do(diem,gd=GD):return do_luong([gan_diem(KH[c],diem[c]) for c in CIT],3.5,gd)
CD={k:do({c:o[c]['A'][:,3]+4-k for c in CIT}) for k in(2,3,4,5,6)}
FA={k:v[0] for k,v in CD.items()};TR={k:v[1] for k,v in CD.items()}
def quy_tac(G,t,c):return {k:doi_diem(o[k]['A'],nguong(G[k],t,c))[:,3] for k in CIT}
def tom(ten,diem):
    f,x=do(diem);y=noi_suy(FA,TR,f);r=np.random.default_rng(0);z=(y-x);b=z[r.integers(len(z),size=(4000,len(z)))].mean(1)
    print('%-34s báo nhầm %5.2f  trễ tb %5.2f  sớm hơn cùng mức %5.2f [%5.2f; %5.2f]'%(ten,f,x.mean(),z.mean(),*np.quantile(b,[.025,.975])));return z
def toi_uu(G):
    a=np.concatenate([G[c][np.isin(o[c]['A'][:,3],(3,4))] for c in CIT]);q=np.quantile(a,np.linspace(0,1,21));q[0]-=1;q[-1]+=1
    return chon_cat(q,q,lambda t,c:do(quy_tac(G,t,c)),FA[4])
if __name__=='__main__':
    print({k:(round(FA[k],2),round(TR[k].mean(),2)) for k in FA},len(TR[4]))
    B={}
    for w in(0,.5,1.):B['dự báo - %.1f log nền'%w]={c:o[c]['g']-w*np.log(o[c]['l0']+.01) for c in CIT}
    B['cùng kỳ năm trước']={c:o[c]['F'][:,TEN.index('cung_ky')]+1e-6*np.random.default_rng(0).random(len(o[c]['A'])) for c in CIT}
    B['ngẫu nhiên']={c:np.random.default_rng(5).random(len(o[c]['A'])) for c in CIT}
    B['ngược: -(dự báo)']={c:-o[c]['g'] for c in CIT};B['ngược: -(nền)']={c:-o[c]['l0'] for c in CIT}
    for n,G in B.items():
        t=toi_uu(G);tom(n,quy_tac(G,t[0],t[1]));ng=np.concatenate([nguong(G[c],t[0],t[1])[o[c]['A'][:,3]>=3] for c in CIT]);print('     tỷ lệ 3/4/5:',[round(float((ng==k).mean()),2) for k in(3,4,5)])
