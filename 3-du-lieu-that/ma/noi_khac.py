# Kiểm tra trên các huyện, thành phố chưa dùng tới (mọi nơi trừ Đài Nam và Cao Hùng). Ngưỡng giữ nguyên từ năm chỉnh của hai thành phố kia.
# "khop": chỉnh ngưỡng ngay trên dữ liệu này để mọi cách có cùng tổng số báo nhầm như cách đếm cục bộ; chỉ để đối chiếu.
from bo_sung import *
from du_lieu import GOC,doc_ca as doc
cs=doc('ca_noi_khac.csv.gz');CC=sorted(cs.city.unique());KQ=pickle.load(open('bo_sung.pkl','rb'))
G=[(n,g,{},KQ['chính',n][12,'dev']['th']) for n,g in M.items()]+[(TEN[RP],RP,{},KQ['chính',TEN[RP]][12,'dev']['th'])]
G+=[(f'{n}, nền trước {h}',M[n],dict(ho=h),KQ[f'mức nền kết thúc trước {h} ngày',n][12,'dev']['th']) for n,h in(('Đề xuất (vi cụm + quét)',28),('Đề xuất (vi cụm + quét)',42),('Quét Kulldorff',42),('k-means++ (k=n/3)',42))]
def viec_nk(i,m,dich):
    n,g,kw,th=G[i];Q=[];co=0
    for c in CC:
        d=cs[cs.city==c];A=run(c,g,cases=d,**kw)[0];t=truth(d,'A',m);t=t[(t.s>=D0)&(t.s<=D1)];co+=len(t)
        if len(A):Q.append(prep(d,'A',m,A) if len(truth(d,'A',m)) else dict(g=t,hs=np.zeros(0),hd=np.zeros(0),ho=np.zeros(0,int),F=A))
        else:Q.append(dict(g=t,hs=np.zeros(0),hd=np.zeros(0),ho=np.zeros(0,int),F=np.zeros((0,5))))
    f=lambda x:sum(nfa(q['F'],x,D0,D1+1) for q in Q);r={}
    def tre(x):
        o=[]
        for q in Q:
            dl=np.full(len(q['g']),np.inf);k=q['hs']>x;np.minimum.at(dl,q['ho'][k],q['hd'][k]);s=q['g'].s.values;o.append(dl[(s>=D0)&(s<=D1)])
        return np.concatenate(o)
    if g[0] in('rule','rulerp'):tk=next(k+.5 for k in range(1,99) if f(k+.5)<=dich)
    else:
        lo,tk=1.5,400.
        for _ in range(22):
            x=(lo+tk)/2
            if f(x)>dich:lo=x
            else:tk=x
    return {'giu':(th,f(th),tre(th)),'khop':(tk,f(tk),tre(tk))}
if __name__=='__main__':
    r=[]
    for m,dich in((10,36),(5,8)):
        R=Parallel(4)(delayed(viec_nk)(i,m,dich) for i in range(len(G)));X={G[i][0]:x for i,x in enumerate(R)}
        for kieu in('giu','khop'):
            for n,x in X.items():
                th,f,d=x[kieu];w=dict(o_tu=m,nguong_kieu=kieu,phuong_phap=n,nguong=round(th,2),tong_bao_nham=f,so_o_dich=len(d),phat_hien=int(np.isfinite(d).sum()),tre_q25=q(d,.25),tre_trung_vi=q(d,.5),tre_q75=q(d,.75),tre_tb_cat60=round(rm(d),2))
                for kk,k in(('kn3','k-means++ (k=n/3)'),('quet','Quét Kulldorff'),('dem','Đếm cục bộ')):w[f'hieu_{kk}'],w[f'hieu_{kk}_lo'],w[f'hieu_{kk}_hi']=hieu(d,X[k][kieu][2])
                r.append(w)
    r=pd.DataFrame(r);r.to_csv(GOC/'ket_qua_noi_khac.csv',index=False,encoding='utf-8-sig');print(r.to_string())
