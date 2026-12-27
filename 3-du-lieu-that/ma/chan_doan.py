# Vì sao k-means++ chậm khi ổ dịch mới xuất hiện trong mùa vắng: chạy lại các ổ dịch cấy và tách từng phần của điểm số.
from inj import *
from bo_sung import TEN,RP
import det
def chi_tiet(w,t,loc):
    """Ngày t: O và E của cụm k-means++ gần ổ cấy nhất, và của vòng tròn 300 m quanh ổ cấy."""
    d=w.sort_values('drp',kind='stable');U,inv=np.unique(np.c_[d.x.values,d.y.values],axis=0,return_inverse=True);inv=inv.ravel();X,Y=U[:,0].copy(),U[:,1].copy();rp=d.drp.values
    ix=lambda t:np.searchsorted(rp,t);cnt=lambda a,b:np.bincount(inv[ix(a):ix(b)],minlength=len(U)).astype(float)
    W=cnt(t-27,t+1);H=cnt(t-27-365,t-27);N,nb=W.sum(),H.sum();a=W>0
    if N==0:return None
    K=min(max(2,int(round(N/3))),a.sum());cx,cy=det.km(X[a],Y[a],W[a],K,t);c=det.assign(cx,cy,X[a],Y[a],W[a]);b=det.assign(cx,cy,X,Y,H);j=np.hypot(cx-loc[0],cy-loc[1]).argmin()
    r=np.hypot(X-loc[0],Y-loc[1])<=300
    return dict(N=N,nb=nb,K=K,O_cum=c[j],nen_cum=b[j],E_cum=(b[j]+.5)/(nb+.5*K)*N,O_tron=W[r].sum(),nen_tron=H[r].sum(),E_tron=(H[r].sum()+.5)/(nb+1)*N,S_cum=det.llr(c[j],(b[j]+.5)/(nb+.5*K)*N,N),S_tron=det.llr(W[r].sum(),(H[r].sum()+.5)/(nb+1)*N,N))

BS=pickle.load(open('bo_sung.pkl','rb'))
def ng(v,n):return BS[v,n][12,'dev']['th']
PX=M['Đề xuất (vi cụm + quét)']
W={n:(g,{},TH[n]) for n,g in M.items()}
W[TEN[RP]]=(RP,{},ng('chính',TEN[RP]))
for g in det.BOSUNG[1:]:W[TEN[g]]=(g,{},ng('chính',TEN[g]))
for h in(28,42):W[f'Đề xuất, nền kết thúc trước {h} ngày']=(PX,dict(ho=h),ng(f'mức nền kết thúc trước {h} ngày','Đề xuất (vi cụm + quét)'))
def mot(i,season,ten):
    c,t0,loc,bg,z=tao(i,season);r=[]
    for n in ten:
        g,kw,th=W[n];v=[]
        for w in(bg,z):
            A,_=run(c,g,cases=w,d0=t0,d1=t0+H,**kw);k=(A[:,3]>th)&(np.hypot(A[:,1]-loc[0],A[:,2]-loc[1])<=500);v.append(A[k,0].min()-t0 if k.any() else np.inf)
        r.append(dict(mua='mua_dich' if season else 'mua_vang',o_dich=i,phuong_phap=n,do_tre=v[1],bao_dong_khi_khong_cay=v[0]))
    x=[]
    if not season:
        dm=next(q['do_tre'] for q in r if q['phuong_phap']=='Đếm cục bộ')
        e=chi_tiet(z,int(t0+dm),loc);x=[dict(o_dich=i,ngay=dm,**e)]
    return r,x
if __name__=='__main__':
    import sys
    from du_lieu import GOC
    bo=[TEN[RP]]+[n for n in W if n.startswith('Đề xuất, nền')]
    J=[(i,0,list(W)) for i in range(150)]+[(i,1,bo) for i in range(150)]
    R=Parallel(4)(delayed(mot)(*j) for j in J);a=pd.DataFrame([q for r,_ in R for q in r]);b=pd.DataFrame([q for _,x in R for q in x])
    a.to_csv(GOC/'ket_qua_cay_bo_sung.csv',index=False,encoding='utf-8-sig');b.to_csv(GOC/'chan_doan_mua_vang.csv',index=False,encoding='utf-8-sig')
    print(a.assign(d=a.do_tre.clip(upper=45)).groupby(['mua','phuong_phap']).d.agg(['median','mean']).round(2));print(b.describe().T.to_string())
