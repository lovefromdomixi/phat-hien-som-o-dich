# Phân tích thêm, làm SAU khi đã xem kết quả năm kiểm tra (thăm dò). Không đổi thiết lập đã khóa.
from kiem_tra import *
import xem_dev as xd
def bo_bien(ten):
    """Bỏ một nhóm biến: học lại, chọn lại điểm cắt trên 2007-2014, rồi chấm 2015-2024."""
    ix=[i for i,t in enumerate(TEN) if not any(t.startswith(b) for b in ten)]
    kh=lambda M:khop([(m[0][:,ix],m[1],m[2]) for m in M]);ra=[]
    for NAM,uv in((range(2007,2015),UV0),(range(2015,2025),UV1)):
        M=[nam(y) for y in NAM];H=[kh([MAU[m,c] for c in CIT]) for m in M];G={}
        for c in CIT:
            d,A=uv[c];A=A[A[:,0]>=M[0]];F=dac_trung(d,W[c],A)[:,ix];g=np.empty(len(A))
            for i,m in enumerate(M):
                k=(A[:,0]>=m)&(A[:,0]<nam(NAM[i]+1));g[k]=cham(H[i],F[k])
            G[c]=g-.5*np.log(muc_nen(d,A)+.01)
        ra.append(G)
    t=xd.toi_uu(ra[0]);return {c:n[c]+4-nguong(ra[1][c],t[0],t[1]) for c in CIT}
def dot_tat_ca(s,gd):
    """Mọi đợt báo động, kể cả đợt gần ổ dịch đã biết."""
    return sum(len(dot_bao_nham(np.c_[A[c][:,:3],s[c],A[c][:,4]],3.5,*gd)) for c in CIT)
if __name__=='__main__':
    L=thiet_lap_khoa(GOC/'thiet_lap_khoa.json');UV0=ung_vien(SPLIT);UV1=ung_vien(D1+1);W=thoi_tiet();GD=(SPLIT,D1+1)
    ks=[(nam(y),c) for y in range(2007,2025) for c in CIT];MAU=dict(zip(ks,Parallel(4)(delayed(mau)((UV0 if m<SPLIT else UV1)[c][0],W[c],m) for m,c in ks)))
    A={c:UV1[c][1][UV1[c][1][:,0]>=SPLIT] for c in CIT};n={c:A[c][:,3] for c in CIT};K={c:khung(UV1[c][0],A[c]) for c in CIT}
    D={f'{k} ca':{c:n[c]+4-k for c in CIT} for k in(2,3,4,5,6)}
    D['mới (đủ biến)']=bo_bien([]);D['bỏ thời tiết']=bo_bien(['nhiet','mua']);D['bỏ lịch sử, cùng kỳ']=bo_bien(['lich_su','cung_ky']);D['bỏ ca gần đây']=bo_bien(['ca_tp','xu_huong','quanh'])
    Q={t:[gan_diem(K[c],s[c]) for c in CIT] for t,s in D.items()};B={t:khoi(q,GD,'nam') for t,q in Q.items()};cd={k:f'{k} ca' for k in(2,3,4,5,6)}
    kq=[]
    td={t:dict(dot=dot_tat_ca(s,GD),vong=sum(int((v>3.5).sum()) for v in s.values())) for t,s in D.items()}
    for t in D:
        f,x,o=B[t];r=dict(quy_tac=t,bao_nham=f.sum()/20,tre=x.sum()/o.sum());u,z=som_hon_khoi({k:B[v][0] for k,v in cd.items()},{k:B[v][1] for k,v in cd.items()},f,x,o);r['cung_bao_nham'],r['lo'],r['hi']=u,*np.nanquantile(z,[.025,.975])
        for m in('dot','vong'):r[m+'_moi_nam']=td[t][m]/20;r['cung_'+m]=_s if (_s:=__import__('kiem_tra')._som({k:td[v][m] for k,v in cd.items()},{k:B[v][1].sum() for k,v in cd.items()},td[t][m],x.sum(),o.sum())) is not None else np.nan
        kq.append(r)
    k=pd.DataFrame(kq).round(2);k.to_csv(GOC/'ket_qua_bo_sung_tham_do.csv',index=False,encoding='utf-8-sig');pd.set_option('display.width',250);print(k.to_string())
    for i,c in enumerate(('Đài Nam','Cao Hùng')):
        for y in(2015,2023):
            j=i*10+y-2015;fa={k:B[v][0][j] for k,v in cd.items()};tr={k:B[v][1][j] for k,v in cd.items()};f,x,o=[v[j] for v in B['mới (đủ biến)']];print(c,y,'ổ',int(o),'báo nhầm mới',f,'4 ca',fa[4],'trễ mới %.1f 4 ca %.1f'%(x/o,tr[4]/o),'cùng mức',round(float(__import__('kiem_tra')._som(fa,tr,f,x,o)),2))
