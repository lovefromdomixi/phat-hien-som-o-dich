from simlib import *
n=200
Q=Parallel(4)(delayed(run)(10_000*(1+j)+i,bool(j)) for j in(0,1) for i in range(n));nul,alt=Q[:n],Q[n:]
import pickle;pickle.dump((nul,alt),open('sim.pkl','wb'))
rows=[]
for m in nul[0][0]:
    th=np.quantile([max(s for _,s,_ in r[m]) for r,_ in nul],.95)
    dl=[];near=[];early=0
    for r,_ in alt:
        if any(s>th for d,s,_ in r[m] if d<OB): early+=1;continue
        h=[(d-OB,z) for d,s,z in r[m] if d>=OB and s>th];dl.append(h[0][0] if h else 41);near.append(h[0][1]<.06 if h else False)
    dl=np.array(dl);rows.append((m,np.median(dl),np.quantile(dl,.25),np.quantile(dl,.75),(dl<=14).mean(),(dl<=40).mean(),np.mean(near),np.mean([t[m] for _,t in alt])/60*1000,early))
print(pd.DataFrame(rows,columns='pp delay q25 q75 det14 det40 dung_cho ms/ngay loai'.split()).round(3).to_string())
