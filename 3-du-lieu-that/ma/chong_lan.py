# Kiểm tra chồng lấn giữa số đếm hiện tại O (trọng số giảm dần, nửa đời 28 ngày) và mức nền H của phương pháp đề xuất.
# Phân tích bổ sung, làm sau khi đã xem kết quả năm kiểm tra. Không cần chạy det.py hay fin.py trước. Ghi ../ket_qua_chong_lan.csv.
from bo_sung import *
from det import absorb,zone,nms
from du_lieu import GOC
HL,EPS,NEN=28,75.,365;G=(28,42,56);PX=('px',75,28,365,2);KM=('km',-3,28,365);QU=('scan',2,28,365);DEM=('rule',0,14,0);RS=np.array([150.,300.]);BAN=('gốc','bỏ chồng lấn','trừ khỏi nền')
@njit(cache=True)
def nap(MX,MY,MW,ID,n,moi,px,py,eps,dec):
    """Như det.absorb nhưng nhớ số hiệu vi cụm: trả về vi cụm mà từng ca mới được gộp vào."""
    m=0;v=np.zeros(len(px),np.int64)
    for i in range(n):
        w=MW[i]*dec
        if w>.1:MX[m]=MX[i];MY[m]=MY[i];MW[m]=w;ID[m]=ID[i];m+=1
    n=m
    for p in range(len(px)):
        b=np.inf;bi=-1
        for i in range(n):
            q=(MX[i]-px[p])**2+(MY[i]-py[p])**2
            if q<b:b=q;bi=i
        if b<=eps*eps:MW[bi]+=1;MX[bi]+=(px[p]-MX[bi])/MW[bi];MY[bi]+=(py[p]-MY[bi])/MW[bi]
        else:MX[n]=px[p];MY[n]=py[p];MW[n]=1.;ID[n]=moi;bi=n;moi+=1;n+=1
        v[p]=ID[bi]
    return n,moi,v
def chay(city,cs=None):
    """Một lượt qua dòng ca. Trả về ứng viên của ba bản với từng g: bản gốc; bản bỏ chồng lấn (O, N chỉ đếm ca có tuổi < g);
    bản giữ nguyên O nhưng trừ khỏi nền phần trọng số ca đó còn giữ trong O (cách gỡ thứ hai, không cắt đuôi trí nhớ). Kèm theo: tỷ lệ chồng lấn theo ngày, và sai số lớn nhất khi cộng lại trọng số từng ca so với trọng số vi cụm."""
    d=(doc_ca() if cs is None else cs).query('city==@city').sort_values('drp',kind='stable');rp=d.drp.values;px,py=d.x.values,d.y.values
    U,inv=np.unique(np.c_[px,py],axis=0,return_inverse=True);inv=inv.ravel();X,Y=U[:,0].copy(),U[:,1].copy();ix=lambda t:np.searchsorted(rp,t)
    MX,MY,MW=np.zeros(9999),np.zeros(9999),np.zeros(9999);ID=np.zeros(9999,np.int64);cum=np.zeros(len(rp),np.int64);n=moi=0;A={(k,g):[] for k in BAN for g in G};P=[];sai=0.
    for t in range(D0-120,D1+1):
        i,j=ix(t),ix(t+1);n,moi,cum[i:j]=nap(MX,MY,MW,ID,n,moi,px[i:j],py[i:j],EPS,2**(-1/HL))
        if t<D0 or i==j:continue
        i0=ix(D0-120);w1=2.**((rp[i0:j]-t)/HL);x,y,w=MX[:n].copy(),MY[:n].copy(),MW[:n].copy();N=w.sum()
        tre=lambda g:np.bincount(cum[i0:j],weights=np.where(rp[i0:j]>t-g,w1,0),minlength=moi)[ID[:n]]   # trọng số các ca có tuổi < g trong từng vi cụm còn sống
        sai=max(sai,np.abs(tre(10**6)-w).max());r=[t,N,1-tre(94).sum()/N]
        for g in G:
            H=np.bincount(inv[ix(t-g+1-NEN):ix(t-g+1)],minlength=len(U)).astype(float);k=H>0;wt=tre(g);a,b=ix(t-g+1-NEN),ix(t-g+1);con=np.isin(cum[a:b],ID[:n])
            H2=np.bincount(inv[a:b],weights=1-con*2.**((rp[a:b]-t)/HL),minlength=len(U));r.append(1-wt.sum()/N)
            for ten,o,h in zip(BAN,(w,wt,w),(H,H,H2)):
                S,R=zone(x,y,np.r_[x,X[k]],np.r_[y,Y[k]],np.r_[o,np.zeros(k.sum())],np.r_[np.zeros(n),h[k]],o.sum(),h.sum(),RS);q=nms(x,y,S,R,1.5)
                if not len(q):continue
                z=(x[q,None]-x)**2+(y[q,None]-y)**2<=(R[q,None]+1e-6)**2                                # vi cụm trong vòng thắng
                A[ten,g].append(np.c_[np.full(len(q),t),x[q],y[q],S[q],R[q],1-(z@wt)/(z@w),np.full(len(q),1-wt.sum()/N)])
        P.append(r)
    return {k:np.concatenate(v) for k,v in A.items()},np.array(P),sai
def luc_bao(cand,th):
    """Tỷ lệ chồng lấn trong vòng thắng và toàn thành phố, tại báo động đúng đầu tiên của từng ổ dịch năm kiểm tra (vòng điểm cao nhất ngày đó)."""
    cs=doc_ca();r=[]
    for c,A in zip(CIT,cand):
        q=prep(cs[cs.city==c],'A',10,A);s=q['g'].s.values;k=q['hs']>th;h=pd.DataFrame({'o':q['ho'][k],'tre':q['hd'][k],'S':q['hs'][k]});h['ngay']=h.tre+s[h.o]
        h=h[(s[h.o]>=SPLIT)].sort_values(['o','tre','S'],ascending=[True,True,False]).drop_duplicates('o')
        u=pd.DataFrame(A[:,[0,3,5,6]],columns=['ngay','S','vong','tp']).drop_duplicates(['ngay','S']);r.append(h.merge(u,on=['ngay','S']))
    return pd.concat(r)
def tom(v,N=None):
    v=np.maximum(v,0);a,b,c=np.quantile(v,[.25,.5,.75]);return dict(trung_vi=round(b,4),q25=round(a,4),q75=round(c,4),tb=round(np.mean(v),4),tb_theo_N=round((v*N).sum()/N.sum(),4) if N is not None else None,so_luong=len(v))
def viec2(k,cand):
    if k[0]=='đếm cục bộ':return k,danh_gia(cand,True)
    return k,danh_gia([a[:,:5] for a in cand],False)
if __name__=='__main__':
    t0=time.time();T3=dict(Parallel(3)(delayed(lambda c:(c,chay(c)))(c) for c in CIT));print('đề xuất',round(time.time()-t0),'giây; sai số cộng lại trọng số',[T3[c][2] for c in CIT],flush=True)
    J=[(m,g,cfg) for m,cfg in(('k-means++ (k=n/3)',KM),('quét đầy đủ',QU)) for g in G]+[('đếm cục bộ',0,DEM)]+[('đề xuất qua det.run',g,PX) for g in G]
    B=Parallel(3)(delayed(run)(c,cfg,ho=g or None) for _,g,cfg in J for c in CIT);CA={(m,g):[B[2*i][0],B[2*i+1][0]] for i,(m,g,_) in enumerate(J)}
    for g in G:
        for b in BAN:CA['đề xuất '+b,g]=[T3[c][0][b,g] for c in CIT]
        a=CA.pop(('đề xuất qua det.run',g));print('g',g,'ứng viên bản gốc trùng det.run:',all(np.array_equal(u,v[:,:5]) for u,v in zip(a,CA['đề xuất gốc',g])))
    print('ứng viên',round(time.time()-t0),'giây',flush=True);KQ=dict(Parallel(3)(delayed(viec2)(k,v) for k,v in CA.items()));r=[]
    # 1. tỷ lệ chồng lấn
    for i,g in enumerate(('>93',)+G):
        ten='ca hơn 93 ngày tuổi' if i==0 else 'ca vừa trong O vừa trong nền'
        for sp in('dev','test'):
            Z={c:(lambda P:P[(P[:,0]>=SP[sp][0])&(P[:,0]<SP[sp][1])])(T3[c][1]) for c in CIT};Z['gộp']=np.concatenate(list(Z.values()))
            for c,P in Z.items():r.append(dict(phan='tỷ lệ trọng số',noi_dung=ten,g=g,noi=c,nam='2002-2014' if sp=='dev' else '2015-2024',**tom(P[:,2+i],P[:,1])))
    for g in G:
        h=luc_bao(CA['đề xuất gốc',g],KQ['đề xuất gốc',g][12,'dev']['th'])
        for a,b in(('vong','trong vòng thắng'),('tp','toàn thành phố')):r.append(dict(phan='tỷ lệ trọng số',noi_dung='lúc báo đúng đầu tiên, '+b,g=g,noi='gộp',nam='2015-2024',**tom(h[a].values)))
    # 2. độ trễ
    for (m,g),o in KQ.items():
        for cal in('dev','test'):
            z=o[12,cal];d=z['test'];w=dict(phan='độ trễ',noi_dung=m,g=g,nguong_chinh_tren=cal,nguong=round(z['th'],2),bao_nham_nam_chinh=round(z['fdev'],2),bao_nham_nam_kiem_tra=round(z['ftest'],2),so_o_dich=len(d),phat_hien=int(np.isfinite(d).sum()),tre_q25=q(d,.25),tre_trung_vi=q(d,.5),tre_q75=q(d,.75),tre_tb_cat60=round(rm(d),2),tre_tb_cat60_nam_chinh=round(rm(z['dev']),2))
            for kk,k in(('kn3','k-means++ (k=n/3)'),('quet','quét đầy đủ'),('dem','đếm cục bộ'),('goc','đề xuất gốc')):
                y=KQ['đếm cục bộ',0] if kk=='dem' else KQ.get((k,g))
                if y:w[f'hieu_{kk}'],w[f'hieu_{kk}_lo'],w[f'hieu_{kk}_hi']=hieu(d,y[12,cal]['test'])
            r.append(w)
    r=pd.DataFrame(r);r.to_csv(GOC/'ket_qua_chong_lan.csv',index=False,encoding='utf-8-sig')
    for p,z in r.groupby('phan',sort=False):print(z.dropna(axis=1,how='all').to_string(index=False))
    print(round(time.time()-t0),'giây')
