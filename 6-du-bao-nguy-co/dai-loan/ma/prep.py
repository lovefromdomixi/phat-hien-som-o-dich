# Đọc bản sao dữ liệu CDC Đài Loan (kiang/dengue, commit 6ca7d3d9), lọc ca nội địa, gắn nhãn chùm ca.
import pandas as pd,numpy as np,glob,sys
from scipy.spatial import cKDTree as KT
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
CITY={'67000':'Đài Nam','64000':'Cao Hùng'}
def load(root):
    o=[]
    for c in CITY:
        for f in sorted(glob.glob(f'{root}/*/{c}.csv')):
            d=pd.read_csv(f,dtype=str,encoding='utf-8-sig',keep_default_na=False);d['city']=c;o.append(d)
    d=pd.concat(o,ignore_index=True)
    d['on']=pd.to_datetime(d['發病日'],errors='coerce');d['rp']=pd.to_datetime(d['通報日'],errors='coerce')
    d['lon']=pd.to_numeric(d['最小統計區中心點X'],errors='coerce');d['lat']=pd.to_numeric(d['最小統計區中心點Y'],errors='coerce')
    n0=len(d);d=d[d['是否境外移入']=='否'];n1=len(d);d['bad']=d.lon.isna()|d.lat.isna()|d.on.isna()|d.rp.isna()|(d.rp<d.on)
    return d,n0,n1
def xy(d):
    return np.c_[(d.lon-120.3)*111320*np.cos(np.radians(22.85)),(d.lat-22.85)*110750]
def link(P,day,R=150,T=14):
    A=KT(P).query_pairs(R+1e-6,output_type='ndarray');A=A[np.abs(day[A[:,0]]-day[A[:,1]])<=T]
    return connected_components(coo_matrix((np.ones(len(A)),(A[:,0],A[:,1])),(len(P),)*2),directed=False)[1]
def village(v,day,gap=31):
    o=np.lexsort((day,v));nw=np.r_[True,(v[o][1:]!=v[o][:-1])|(np.diff(day[o])>gap)];l=np.empty(len(v),int);l[o]=np.cumsum(nw)-1;return l
if __name__=='__main__':
    d,n0,n1=load(sys.argv[1]);print('tổng',n0,'nội địa',n1,'loại',d.bad.sum(),d[d.bad].groupby(['city',d.on.dt.year]).size().to_dict())
    d=d[~d.bad].reset_index(drop=True);p=xy(d);d['x'],d['y']=p[:,0],p[:,1]
    ep=pd.Timestamp('1998-01-01');d['don']=(d.on-ep).dt.days;d['drp']=(d.rp-ep).dt.days
    for c in CITY:
        i=(d.city==c).values;d.loc[i,'A']=link(p[i],d.don[i].values);d.loc[i,'B']=village(pd.factorize((d['居住鄉鎮']+d['居住村里'])[i])[0],d.don[i].values)
    d=d[['city','x','y','don','drp','A','B']].copy();d.to_pickle('cases.pkl')
    for l in 'AB':
        g=d.groupby(['city',l]).agg(n=('x','size'),s=('don','min'),e=('don','max'),w=('x','std')).reset_index();g['yr']=(ep+pd.to_timedelta(g.s,'D')).dt.year
        for m in(5,10,20):print(l,m,g[g.n>=m].groupby(['city','yr']).size().to_dict())
        print(g.sort_values('n').tail(6).to_string())
    dd=d.groupby(['city','drp']).size();print('đỉnh/ngày',dd.groupby('city').max())
