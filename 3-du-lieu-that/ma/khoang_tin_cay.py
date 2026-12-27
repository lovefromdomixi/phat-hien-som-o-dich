# Khoảng tin cậy khi lấy mẫu lại cả cụm thành phố và năm, vì các ổ trong cùng một đợt dịch không độc lập. Thăm dò, thêm ngày 27/12/2026.
from fin import *
from du_lieu import GOC,EP
if __name__=='__main__':
    F=pickle.load(open('fin.pkl','rb'));cs=doc_ca();rng=np.random.default_rng(0);L=[]
    for c in CIT:
        s=truth(cs[cs.city==c],'A',10).s.values;s=s[(s>=SPLIT)&(s<D1+1)];L+=[f'{c}-{y}' for y in (EP+pd.to_timedelta(s,'D')).year]
    u,ten=pd.factorize(np.array(L));k=len(ten);n=np.bincount(u);i=rng.integers(k,size=(20000,k));K=list(M);r=[]
    for a in K:
        for b in K[:K.index(a)]:
            x=np.minimum(F[a,'chính'][12,'dev']['test'],60)-np.minimum(F[b,'chính'][12,'dev']['test'],60);t=np.bincount(u,x)
            r.append((a,b,x.mean(),*np.quantile(t[i].sum(1)/n[i].sum(1),[.025,.975]),k))
    pd.DataFrame(r,columns=['phuong_phap','tru_di','hieu_ngay','ktc_thap','ktc_cao','so_cum']).round(2).to_csv(GOC/'ket_qua_khoang_tin_cay_theo_nam.csv',index=False,encoding='utf-8-sig')
