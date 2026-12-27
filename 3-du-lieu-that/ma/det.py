# Chạy các phương pháp theo ngày trên dòng ca thật; lưu mọi vùng ứng viên (ngày, vị trí, điểm).
import numpy as np,pandas as pd,sys,time
from numba import njit
from joblib import Parallel,delayed
from du_lieu import doc_ca
RAD=np.array([150.,300.,600.,1200.]);D0,D1=1461,9861  # 2002-01-01 .. 2024-12-31
@njit(cache=True)
def llr(c,e,N):
    if e>N-1e-9:e=N-1e-9
    if c<=e:return 0.
    if c>N-1e-9:c=N-1e-9
    return c*np.log(c/e)+(N-c)*np.log((N-c)/(N-e))
@njit(cache=True)
def zone(cx,cy,X,Y,W,H,N,nb,rad):
    # điểm cao nhất qua các bán kính quanh từng tâm; W trọng số hiện tại, H số ca nền
    n=len(cx);S=np.zeros(n);R=np.zeros(n);m=len(rad);r2=(rad+1e-6)**2
    for i in range(n):
        c=np.zeros(m);h=np.zeros(m)
        for j in range(len(X)):
            q=(X[j]-cx[i])**2+(Y[j]-cy[i])**2
            if q<=r2[-1]:
                for k in range(m):
                    if q<=r2[k]:c[k]+=W[j];h[k]+=H[j]
        for k in range(m):
            s=llr(c[k],(h[k]+.5)/(nb+1)*N,N)
            if s>S[i]:S[i]=s;R[i]=rad[k]
    return S,R
@njit(cache=True)
def nms(x,y,S,R,lo):
    o=np.argsort(-S);keep=[]
    for i in o:
        if S[i]<=lo:break
        ok=True
        for j in keep:
            if (x[i]-x[j])**2+(y[i]-y[j])**2<=R[j]**2+1:ok=False;break
        if ok:keep.append(i)
    return np.array([k for k in keep],dtype=np.int64)
@njit(cache=True)
def km(X,Y,W,k,seed):
    np.random.seed(seed);n=len(X);bc=np.inf;BX=np.zeros(k);BY=np.zeros(k);tot=W.sum()
    for _ in range(3):
        cx=np.zeros(k);cy=np.zeros(k);D=np.full(n,np.inf)
        for a in range(k):
            p=W*D if a else W.copy();v=np.random.random()*p.sum();i=0
            while i<n-1:
                v-=p[i]
                if v<=0:break
                i+=1
            cx[a]=X[i];cy[a]=Y[i]
            for j in range(n):D[j]=min(D[j],(X[j]-cx[a])**2+(Y[j]-cy[a])**2)
        for it in range(30):
            sx=np.zeros(k);sy=np.zeros(k);sw=np.zeros(k);cost=0.
            for j in range(n):
                b=np.inf;bi=0
                for a in range(k):
                    q=(X[j]-cx[a])**2+(Y[j]-cy[a])**2
                    if q<b:b=q;bi=a
                sx[bi]+=X[j]*W[j];sy[bi]+=Y[j]*W[j];sw[bi]+=W[j];cost+=b*W[j]
            mv=0.
            for a in range(k):
                if sw[a]>0:
                    u=sx[a]/sw[a];v=sy[a]/sw[a];mv+=abs(u-cx[a])+abs(v-cy[a]);cx[a]=u;cy[a]=v
            if mv<1:break
        if cost<bc:bc=cost;BX=cx;BY=cy
    return BX,BY
@njit(cache=True)
def assign(cx,cy,X,Y,W):
    o=np.zeros(len(cx))
    for j in range(len(X)):
        if W[j]==0:continue
        b=np.inf;bi=0
        for a in range(len(cx)):
            q=(X[j]-cx[a])**2+(Y[j]-cy[a])**2
            if q<b:b=q;bi=a
        o[bi]+=W[j]
    return o
@njit(cache=True)
def trong(cx,cy,x,y,X,Y,H):
    # số ca nền trong bán kính của cụm: khoảng cách xa nhất từ tâm tới ca của cụm, tối thiểu 150 m
    k=len(cx);r=np.full(k,150.**2);o=np.zeros(k)
    for j in range(len(x)):
        b=np.inf;bi=0
        for a in range(k):
            q=(x[j]-cx[a])**2+(y[j]-cy[a])**2
            if q<b:b=q;bi=a
        r[bi]=max(r[bi],b)
    for j in range(len(X)):
        if H[j]==0:continue
        for a in range(k):
            if (X[j]-cx[a])**2+(Y[j]-cy[a])**2<=r[a]+1e-3:o[a]+=H[j]
    return o
@njit(cache=True)
def gop(cx,cy,X,Y,H,eps):
    v=np.zeros(len(cx));r=H.copy()
    for j in range(len(X)):
        b=np.inf;bi=0
        for a in range(len(cx)):
            q=(X[j]-cx[a])**2+(Y[j]-cy[a])**2
            if q<b:b=q;bi=a
        if b<=eps*eps:v[bi]+=H[j];r[j]=0
    return v,r
@njit(cache=True)
def absorb(MX,MY,MW,n,px,py,eps,dec):
    m=0
    for i in range(n):
        w=MW[i]*dec
        if w>.1:MX[m]=MX[i];MY[m]=MY[i];MW[m]=w;m+=1
    n=m
    for p in range(len(px)):
        b=np.inf;bi=-1
        for i in range(n):
            q=(MX[i]-px[p])**2+(MY[i]-py[p])**2
            if q<b:b=q;bi=i
        if b<=eps*eps:MW[bi]+=1;MX[bi]+=(px[p]-MX[bi])/MW[bi];MY[bi]+=(py[p]-MY[bi])/MW[bi]
        else:MX[n]=px[p];MY[n]=py[p];MW[n]=1.;n+=1
    return n
CFG=[('km',k,T,h) for k in(8,20,-5,-15) for T in(7,14,28) for h in(365,0)]+[('scan',0,T,h) for T in(7,14,28) for h in(365,0)]\
   +[('mc',e,hl,h) for e in(150,300,600) for hl in(4,7,14) for h in(365,0)]+[('px',e,hl,h) for e in(75,150) for hl in(4,7,14) for h in(365,0)]+[('rule',0,14,0)]
EXT=[('km',k,56,365) for k in(8,20,-5,-15)]+[('km',-3,T,365) for T in(14,28,56)]+[('scan',r,T,365) for r in(1,2) for T in(7,14,28,56)]+[('scan',0,56,365)]+[('mc',e,28,365) for e in(150,300,600)]+[('px',e,28,365) for e in(75,150)]+[('px',e,hl,365,r) for e in(75,150) for hl in(7,14,28) for r in(1,2)]
CFG=CFG+EXT
KHOA=[('km',20,7,365),('km',-3,28,365),('mc',300,28,365),('px',75,28,365,2),('scan',2,28,365),('rule',0,14,0)] # tham số đã khóa trên 2002-2014
# Phân tích bổ sung, thêm sau khi đã xem kết quả năm kiểm tra:
#   rulerp: đếm cục bộ nhưng cửa sổ 14 ngày tính theo ngày thông báo
#   kme: k-means++ k=n/3, giữ số ca của cụm, kỳ vọng chỉ đếm ca nền trong bán kính của cụm (tối thiểu 150 m)
#   kmz: quét 150 và 300 m tại tâm k-means++ k=n/3
BOSUNG=[('rulerp',0,14,0),('kme',-3,28,365),('kmz',-3,28,365,2)]
def run(city,cfg,cases=None,d0=D0,d1=D1,lo=1.5,khu_trung=True,ho=None,chinh_xac=False,gop_nen=False):
    """Vùng ứng viên (ngày, x, y, điểm, bán kính) của một cấu hình ở một thành phố, và thời gian tính mỗi ngày.
    khu_trung=False: chỉ bỏ tâm trùng nhau. ho: mức nền kết thúc trước hôm nay bao nhiêu ngày (mặc định T với km/scan, 2*T với mc/px).
    chinh_xac: với px, đếm O theo từng ca thay vì theo khối vi cụm. gop_nen: với px, đếm cả E theo khối vi cụm."""
    d=cases if cases is not None else doc_ca().query('city==@city')
    d=d.sort_values('drp',kind='stable');U,inv=np.unique(np.c_[d.x.values,d.y.values],axis=0,return_inverse=True);inv=inv.ravel();X,Y=U[:,0].copy(),U[:,1].copy()
    rp=d.drp.values;on=d.don.values;px,py=d.x.values,d.y.values
    ix=lambda t:np.searchsorted(rp,t)
    cnt=lambda a,b:np.bincount(inv[ix(a):ix(b)],minlength=len(U)).astype(float)
    m,a,T,h=cfg[:4];rs=RAD[:cfg[4]] if len(cfg)>4 else RAD[:a] if m=='scan' and a else RAD;out=[];tm=[];n=0;MX,MY,MW=np.zeros(9999),np.zeros(9999),np.zeros(9999)
    for t in range(d0-120,d1+1):
        tt=time.perf_counter()
        if m in('mc','px'):
            i,j=ix(t),ix(t+1);n=absorb(MX,MY,MW,n,px[i:j],py[i:j],float(a),2**(-1/T))
            if t<d0 or n==0 or (i==j):continue
            g=ho or T*2;H=cnt(t-g+1-h if h else -9999,t-g+1);nb=H.sum();N=MW[:n].sum();x,y,w=MX[:n].copy(),MY[:n].copy(),MW[:n].copy()
            k=H>0
            if m=='mc':
                hh,_=zc(x,y,X[k],Y[k],H[k],float(a));S=np.array([llr(w[q],(hh[q]+.5)/(nb+1)*N,N) for q in range(n)]);R=np.full(n,float(a))
            else:
                if chinh_xac:                      # O đếm từng ca đã giảm trọng số tại đúng vị trí, thay vì cả khối vi cụm
                    v=(rp<=t)&(rp>t-8*T);W=np.bincount(inv[v],weights=2.**(-(t-rp[v])/T),minlength=len(U));k=(W>0)|(H>0)
                    S,R=zone(x,y,X[k],Y[k],W[k],H[k],W.sum(),nb,rs)
                elif gop_nen:                      # E cũng đếm theo khối: mỗi ca nền gộp về vi cụm gần nhất nếu cách không quá a mét
                    Hv,Hr=gop(x,y,X[k],Y[k],H[k],float(a));u=Hr>0;S,R=zone(x,y,np.r_[x,X[k][u]],np.r_[y,Y[k][u]],np.r_[w,np.zeros(u.sum())],np.r_[Hv,Hr[u]],N,nb,rs)
                else:S,R=zone(x,y,np.r_[x,X[k]],np.r_[y,Y[k]],np.r_[w,np.zeros(k.sum())],np.r_[np.zeros(n),H[k]],N,nb,rs)
        else:
            if t<d0 or ix(t)==ix(t+1):continue   # không có ca mới thì không có báo động mới
            W=cnt(t-T+1,t+1);N=W.sum();a0=W>0;x,y=X[a0],Y[a0]
            if m in('rule','rulerp'):
                s=(rp<=t)&((on if m=='rule' else rp)>t-14);W=np.bincount(inv[s],minlength=len(U)).astype(float);a0=W>0;x,y=X[a0],Y[a0]
                S,_=zc(x,y,x,y,W[a0],150.);R=np.full(len(x),150.)
            else:
                g=ho or T;H=cnt(t-g+1-h if h else -9999,t-g+1);nb=H.sum();k=a0|(H>0)
                if m=='scan':S,R=zone(x,y,X[k],Y[k],W[k],H[k],N,nb,rs)
                else:
                    K=a if a>0 else max(2,int(round(N/-a)));K=min(K,len(x));cx,cy=km(x,y,W[a0],K,t)
                    if m=='kmz':S,R=zone(cx,cy,X[k],Y[k],W[k],H[k],N,nb,rs);x,y=cx,cy
                    else:
                      c=assign(cx,cy,x,y,W[a0])
                      if m=='kme':b=trong(cx,cy,x,y,X,Y,H);den=nb+1
                      else:b=assign(cx,cy,X,Y,H);den=nb+.5*K
                      S=np.array([llr(c[q],(b[q]+.5)/den*N,N) for q in range(K)]);x,y=cx,cy;R=np.zeros(K)
        if not khu_trung:R=np.zeros(len(R))
        kp=nms(x,y,S,R,lo);tm.append((t,time.perf_counter()-tt,N if m not in('rule','rulerp') else W.sum()))
        if len(kp):out.append(np.c_[np.full(len(kp),t),x[kp],y[kp],S[kp],R[kp]])
    A=np.concatenate(out) if out else np.zeros((0,5))
    return (A,np.array(tm))
@njit(cache=True)
def zc(cx,cy,X,Y,W,r):
    o=np.zeros(len(cx));z=(r+1e-6)**2
    for i in range(len(cx)):
        for j in range(len(X)):
            if (X[j]-cx[i])**2+(Y[j]-cy[i])**2<=z:o[i]+=W[j]
    return o,0
if __name__=='__main__':
    # python det.py: sáu cấu hình đã khóa (khoảng 1 phút). python det.py --luoi: thêm toàn bộ lưới tham số (hơn 10 phút).
    import pickle
    G=list(dict.fromkeys(KHOA+(CFG if '--luoi' in sys.argv else [])))
    run('67000',KHOA[0],d1=D0+400);t=time.time();J=[(c,g) for g in G for c in('67000','64000')]
    R=Parallel(4,verbose=1)(delayed(run)(*j) for j in J);pickle.dump(dict(zip(J,R)),open('cand.pkl','wb'));print(len(J),'lượt,',round(time.time()-t),'giây')
