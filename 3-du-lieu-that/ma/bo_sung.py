# Phân tích bổ sung, làm SAU khi đã xem kết quả năm kiểm tra (theo góp ý phản biện). Chạy sau det.py và fin.py.
from fin import *
from det import run,BOSUNG
import sys
TEN={**{v:k for k,v in M.items()},('rulerp',0,14,0):'Đếm cục bộ, cửa sổ theo ngày thông báo',('kme',-3,28,365):'k-means++ (k=n/3), kỳ vọng cục bộ',('kmz',-3,28,365,2):'Quét tại tâm k-means++ (k=n/3)'}
R31=31
def prep_gan(cases,lab,m,A,R=500.):
    """Như ev.prep nhưng chỉ khớp khi ổ dịch có ca trong bán kính R khởi phát trong 31 ngày gần nhất."""
    g=truth(cases,lab,m);c=cases[cases[lab].isin(g.index)];idx={k:i for i,k in enumerate(g.index)}
    oi=c[lab].map(idx).values;s=g.s.values;P,inv=np.unique(np.c_[c.x,c.y],axis=0,return_inverse=True);inv=inv.ravel()
    G,gi=np.unique(np.c_[inv,oi],axis=0,return_inverse=True);key=np.sort(gi.ravel()*100000+c.don.values);st=np.searchsorted(G[:,0],np.arange(len(P)+1));t=KT(P);hit=[];fa=np.ones(len(A),bool)
    for a in range(0,len(A),200000):
        q=t.query_ball_point(A[a:a+200000,1:3],R+1e-6);n=np.fromiter(map(len,q),int,len(q));i=np.repeat(np.arange(len(q)),n)+a
        p=np.fromiter((z for w in q for z in w),int,n.sum());k=st[p+1]-st[p];ii=np.repeat(i,k)
        gg=np.repeat(st[p]-np.r_[0,np.cumsum(k)[:-1]],k)+np.arange(k.sum());d=A[ii,0].astype(int)
        ok=np.searchsorted(key,gg*100000+d,'right')>np.searchsorted(key,gg*100000+d-R31,'left');ii,o=ii[ok],G[gg[ok],1];fa[ii]=False;hit.append(np.unique(np.c_[ii,o],axis=0))
    h=np.concatenate(hit);return dict(g=g,hs=A[h[:,0],3],hd=A[h[:,0],0]-s[h[:,1]],ho=h[:,1],hi=h[:,0],F=A[fa])
def danh_gia(cand,rule,f=prep,lab='A',m=10,R=500.,bs=(12,)):
    cs=doc_ca();Q=[f(cs[cs.city==c],lab,m,A,R) for c,A in zip(CIT,cand)];o={}
    for b in bs:
        for cal in('dev','test'):
            th=thr(Q,b,cal,rule);o[b,cal]=dict(th=th,fdev=fa(Q,th,'dev')/26,ftest=fa(Q,th,'test')/20,dev=delay(Q,th,'dev'),test=delay(Q,th,'test'))
    return o
# (tên kịch bản, cấu hình, tham số run, hàm khớp, nhãn, cỡ, bán kính)
C6=list(M.values());RP=('rulerp',0,14,0)
S=[('chính',g,{},prep,'A',10,500.) for g in C6+BOSUNG]
S+=[(v,g,{},prep,*V[v]) for v in V if v!='chính' for g in[RP]]
S+=[('không khử trùng theo bán kính',g,dict(khu_trung=False),prep,'A',10,500.) for g in C6+[RP]]
S+=[(f'mức nền kết thúc trước {h} ngày',g,dict(ho=h),prep,'A',10,500.) for h in(28,42,56) for g in C6 if g[2]==28]
S+=[(f'đếm O theo từng ca, nền trước {h} ngày',g,dict(ho=h,chinh_xac=True),prep,'A',10,500.) for h in(28,56) for g in C6 if g[0]=='px']
S+=[(f'đếm E theo khối vi cụm, nền trước {h} ngày',g,dict(ho=h,gop_nen=True),prep,'A',10,500.) for h in(28,56) for g in C6 if g[0]=='px']
S+=[('khớp ca trong 31 ngày',g,{},prep_gan,'A',10,500.) for g in C6+[RP]]
def ung_vien(g,kw):return (g,tuple(kw.items())),[run(c,g,**kw)[0] for c in CIT]
def viec(s,cand):return danh_gia(cand,s[1][0] in('rule','rulerp'),*s[3:],bs=(6,12,24) if s[0]=='chính' else (12,))
q=lambda d,p:np.quantile(np.where(np.isfinite(d),d,np.inf),p,method='nearest')
def hieu(a,b):
    x=np.minimum(a,60)-np.minimum(b,60);m=x[np.random.default_rng(0).integers(len(x),size=(5000,len(x)))].mean(1);return [round(v,2) for v in (x.mean(),*np.quantile(m,[.025,.975]))]
if __name__=='__main__':
    ky=list({(g,tuple(k.items())):(g,k) for _,g,k,*_ in S}.values());t=time.time()
    ky.sort(key=lambda z:z[0][0] not in('km','kme','kmz'))
    CA=dict(Parallel(4)(delayed(ung_vien)(g,k) for g,k in ky));print('ứng viên',round(time.time()-t),'giây',flush=True)
    O=Parallel(4)(delayed(viec)(s,CA[s[1],tuple(s[2].items())]) for s in S);KQ={(s[0],TEN[s[1]]):o for s,o in zip(S,O)}
    F=pickle.load(open('fin.pkl','rb'))
    for v in V:
        if v!='chính':
            for n in M:KQ[v,n]={k:F[n,v][k] for k in((12,'dev'),(12,'test'))}
    pickle.dump(KQ,open('bo_sung.pkl','wb'));pickle.dump(CA,open('cand_bs.pkl','wb'));r=[]
    for (v,n),o in KQ.items():
        for (b,cal),z in o.items():
            d=z['test'];w=dict(kich_ban=v,muc_bao_nham=b,nguong_chinh_tren=cal,phuong_phap=n,nguong=round(z['th'],2),bao_nham_nam_chinh=round(z['fdev'],2),bao_nham_nam_kiem_tra=round(z['ftest'],2),so_o_dich=len(d),phat_hien=int(np.isfinite(d).sum()),tre_q25=q(d,.25),tre_trung_vi=q(d,.5),tre_q75=q(d,.75),tre_tb_cat60=round(rm(d),2),tre_tb_cat60_nam_chinh=round(rm(z['dev']),2) if 'dev' in z else None)
            for kk,k in(('kn3','k-means++ (k=n/3)'),('quet','Quét Kulldorff'),('dem','Đếm cục bộ'),('dexuat_goc','Đề xuất (vi cụm + quét)')):
                goc=kk=='dexuat_goc' and ('nền' in v)   # so với bản đã khóa
                y=KQ['chính',k] if goc else KQ.get((v,k)) or KQ.get((f'mức nền kết thúc trước {v.split()[-2]} ngày',k)) or KQ['chính',k]
                w[f'hieu_{kk}'],w[f'hieu_{kk}_lo'],w[f'hieu_{kk}_hi']=hieu(d,y[b,cal]['test'])
            r.append(w)
    from du_lieu import GOC
    r=pd.DataFrame(r);r.to_csv(GOC/'ket_qua_bo_sung.csv',index=False,encoding='utf-8-sig');print(r.to_string())
    print(round(time.time()-t),'giây')
