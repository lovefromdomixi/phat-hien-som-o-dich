# Các con số dùng để trả lời góp ý phản biện A1, B1, B2. Chạy sau bo_sung.py.
from bo_sung import *
cs=doc_ca();KQ=pickle.load(open('bo_sung.pkl','rb'));o=pickle.load(open('cand_bs.pkl','rb'));o={k:v for k,v in o.items()}
print('A1. Ca đã thông báo trong 14 ngày nhưng khởi phát từ 14 ngày trước trở lên, 2015-2024')
for c,g in cs.groupby('city'):
    v,s=g.drp.values,g.don.values;a=b=0;r=[]
    for t in range(SPLIT,D1+1):
        k=(v<=t)&(v>t-14)
        if k.any():x=(s[k]<=t-14);a+=k.sum();b+=x.sum();r.append(x.mean())
    print(' ',c,'gộp %.1f%%, trung bình theo ngày %.1f%%'%(b/a*100,np.mean(r)*100))
print('B1. Chùm lớn')
T=pd.concat([truth(cs[cs.city==c],'A',10).assign(tp=c) for c in CIT]);T=T[(T.s>=SPLIT)&(T.s<=D1)];n=T.n.values;big=n>=1000
print(T.sort_values('n',ascending=False).assign(keo_dai=T.e-T.s).head(5));print('  5 chùm lớn nhất: %d/%d ca (%.1f%%)'%(np.sort(n)[-5:].sum(),n.sum(),np.sort(n)[-5:].sum()/n.sum()*100))
for nm in list(M)+[TEN[RP]]:
    g=M.get(nm,RP);z=KQ['chính',nm][12,'dev'];tot=kh=nho=0
    for c,A in zip(CIT,o[g,()]):
        A=A[(A[:,3]>z['th'])&(A[:,0]>=SPLIT)];d=cs[cs.city==c];q1=prep(d,'A',10,A);e=q1['g'].index[q1['g'].n.values<1000];tot+=len(A);kh+=len(A)-len(q1['F']);nho+=len(A)-len(prep(d[d.A.isin(e)],'A',10,A)['F'])
    x=np.minimum(z['test'],60);print('  %-40s chỉ khớp chùm từ 1000 ca: %.0f%% số báo động; trễ TB %.1f, bỏ 5 chùm lớn %.1f, theo trọng số ca %.1f'%(nm,(kh-nho)/tot*100,x.mean(),x[~big].mean(),(x*n).sum()/n.sum()))
print('B2. Số ca nền trong 365 ngày trước cửa sổ 28 ngày, 2015-2024')
for c,g in cs.groupby('city'):
    v=np.sort(g.drp.values);d=np.arange(SPLIT,D1+1);ix=lambda t:np.searchsorted(v,t);nb=ix(d-27)-ix(d-27-365);moi=ix(d+1)>ix(d)
    print(' ',c,'mọi ngày: nb=0 %d/%d (%.1f%%); ngày có ca mới: nb=0 %d/%d (%.1f%%)'%((nb==0).sum(),len(d),(nb==0).mean()*100,(nb[moi]==0).sum(),moi.sum(),(nb[moi]==0).mean()*100))
