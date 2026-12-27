from fin import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
# Kiểu và màu dùng chung với ve_hinh.py của mô phỏng: mỗi cách một màu trong mọi hình.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9c9c9c','axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.7,'axes.axisbelow':True,'text.color':'#222','xtick.color':'#555','ytick.color':'#555','axes.labelcolor':'#222'})
from du_lieu import GOC
F=pickle.load(open('fin.pkl','rb'));O=str(GOC)+'/'
C=dict(zip(M,['#257de0','#8fc1f5','#f47230','#6a4ce2','#ec4647','#3d3d3d']));MK=dict(zip(M,'oPsDvX'))
NM={'vi':['k-means++, k = 20','k-means++, k = n/3','Chỉ vi cụm','Vi cụm + quét (đề xuất)','Quét không gian đầy đủ','Đếm cục bộ'],'en':['k-means++, k = 20','k-means++, k = n/3','Micro-clusters only','Micro-clusters + scan (proposed)','Full spatial scan','Local count']}
def luu(f,n):
    f.savefig(O+n+'.png',dpi=300,bbox_inches='tight');f.savefig(O+n+'.pdf',bbox_inches='tight');plt.close(f)
def nhan(end,cach):
    """Dàn nhãn theo chiều dọc để không chồng nhau, giữ gần cuối đường nhất có thể."""
    end.sort();y=[e[0] for e in end]
    for _ in range(500):
        for i in range(len(y)-1):
            h=cach-(y[i+1]-y[i])
            if h>1e-3:y[i]-=h/2;y[i+1]+=h/2
    return y
for lg in('vi','en'):
    nm=dict(zip(M,NM[lg]));vi=lg=='vi';so=lambda v:str(v).replace('.',',') if vi else str(v)
    f,a=plt.subplots(figsize=(5.6,3.9));t=np.arange(61);end=[]
    for n in M:
        d=F[n,'chính'][12,'dev']['test'];y=[(d<=k).mean()*100 for k in t];a.plot(t,y,color=C[n],lw=2,marker=MK[n],markevery=10,ms=6,mec='white',mew=.8,clip_on=False);end.append((y[-1],n))
    l_=nhan(end,7)
    for (y,n),l in zip(end,l_):
        a.plot([61.2,64],[y,l],color='#9c9c9c',lw=.7,clip_on=False);a.text(64.6,l,nm[n],va='center')
    a.set(xlim=(0,60),ylim=(0,102),xlabel='Số ngày kể từ ca đầu tiên của ổ dịch' if vi else 'Days since the first case of the outbreak',ylabel='Ổ dịch đã phát hiện (%)' if vi else 'Outbreaks detected (%)');a.grid(axis='x',visible=False)
    luu(f,f'hinh1_phat_hien_theo_ngay_{lg}')
    lab=['Chính (từ 10 ca, 500 m)','Từ 5 ca','Từ 20 ca','Khớp trong 250 m','Khớp trong 1000 m','Nhãn theo phường/xã'] if vi else ['Main (10+ cases, 500 m)','5+ cases','20+ cases','Match within 250 m','Match within 1000 m','Village-based label']
    S=['Đề xuất (vi cụm + quét)','Quét Kulldorff','Đếm cục bộ'];rng=np.random.default_rng(0)
    f,a=plt.subplots(figsize=(5.6,3.9))
    for i,v in enumerate(V):
        r=np.minimum(F['k-means++ (k=n/3)',v][12,'dev']['test'],60)
        for j_,n in enumerate(S):
            x=np.minimum(F[n,v][12,'dev']['test'],60)-r;b=x[rng.integers(len(x),size=(4000,len(x)))].mean(1);lo,hi=np.quantile(b,[.025,.975]);y=-i-(j_-1)*.22
            a.plot([lo,hi],[y,y],color=C[n],lw=2);a.plot(x.mean(),y,MK[n],color=C[n],ms=6,mec='white',mew=.8,label=nm[n] if i==0 else None)
    a.axvline(0,color='#9c9c9c',lw=1);a.set_yticks([-i for i in range(6)],lab);a.tick_params(axis='y',length=0);a.grid(axis='y',visible=False)
    a.set_xlabel('Chênh lệch độ trễ trung bình so với k-means++, k = n/3\n(ngày; âm là sớm hơn)' if vi else 'Difference in mean delay vs k-means++, k = n/3\n(days; negative is earlier)')
    a.xaxis.set_major_formatter(lambda v,_:so('%g'%v).replace('-','\u2212'));a.set_xticks(range(-15,5,5))
    h,l=a.get_legend_handles_labels();f.legend(h,l,frameon=False,loc='upper center',bbox_to_anchor=(.45,-.05),ncol=3,columnspacing=1.2,handletextpad=.3);luu(f,f'hinh2_do_ben_{lg}')
rows=[]
q=lambda d,p:np.quantile(np.where(np.isfinite(d),d,np.inf),p,method='nearest')
rng=np.random.default_rng(0)
for v in V:
    for b,cal in F[next(iter(M)),v]:
        if b==52:continue
        for n in M:
            o=F[n,v][b,cal];d=o['test'];r=dict(dinh_nghia=v,muc_bao_nham=b,nguong_chinh_tren=cal,phuong_phap=n,nguong=round(o['th'],2),bao_nham_nam_chinh=round(o['fdev'],2),bao_nham_nam_kiem_tra=round(o['ftest'],2),so_o_dich=len(d),phat_hien=int(np.isfinite(d).sum()),tre_q25=q(d,.25),tre_trung_vi=q(d,.5),tre_q75=q(d,.75),tre_tb_cat60=round(rm(d),2))
            for kk,k in(('k20','k-means++ (k=20)'),('kn3','k-means++ (k=n/3)')):
                x=np.minimum(d,60)-np.minimum(F[k,v][b,cal]['test'],60);m=x[rng.integers(len(x),size=(5000,len(x)))].mean(1);r[f'hieu_{kk}']=round(x.mean(),2);r[f'hieu_{kk}_lo'],r[f'hieu_{kk}_hi']=np.quantile(m,[.025,.975]).round(2)
            rows.append(r)
pd.DataFrame(rows).to_csv(O+'ket_qua.csv',index=False,encoding='utf-8-sig')
