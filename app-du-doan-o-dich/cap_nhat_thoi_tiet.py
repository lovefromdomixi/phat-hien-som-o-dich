# Tải thêm nhiệt độ và mưa theo ngày (ERA5 qua Open-Meteo trên AWS, CC BY 4.0) rồi ghi vào database.
# Cùng nguồn, cùng ô lưới và cùng cách gộp ngày như lúc nghiên cứu. ERA5 chậm hơn hiện tại khoảng 5 ngày.
import datetime
from concurrent.futures import ThreadPoolExecutor
import fsspec,numpy as np,pandas as pd
from omfiles import OmFileReader
from csdl import noi

DIEM={'67000':(23.0,120.2),'64000':(22.63,120.35)}
BIEN={'nhiet':'temperature_2m','mua':'precipitation'}
GOC='openmeteo/data/copernicus_era5/'
GIO=504  # mỗi tệp chunk chứa 504 giờ

def _tep(viec):
    bien,k=viec
    r=OmFileReader.from_fsspec(fsspec.filesystem('s3',anon=True,client_kwargs={'region_name':'us-west-2'}),f'{GOC}{BIEN[bien]}/chunk_{k}.om')
    o={c:np.asarray(r[round((la+90)/.25):round((la+90)/.25)+1,round((lo+180)/.25):round((lo+180)/.25)+1,:]).ravel() for c,(la,lo) in DIEM.items()}
    return bien,pd.DataFrame(o,index=pd.date_range(pd.Timestamp('1970-01-01')+pd.Timedelta(hours=GIO*k),periods=r.shape[2],freq='h'))

def tai(tu_ngay):
    """Bảng ngay, ma_khu, nhiet, mua từ tu_ngay tới ngày cuối cùng đủ 24 giờ."""
    k0=int((pd.Timestamp(tu_ngay)-pd.Timestamp('1970-01-01')).total_seconds()//3600-8)//GIO
    k1=int(datetime.datetime.now(datetime.timezone.utc).timestamp()//3600)//GIO
    fs=fsspec.filesystem('s3',anon=True,client_kwargs={'region_name':'us-west-2'})
    viec=[]
    for b,v in BIEN.items():
        co={p.split('/')[-1] for p in fs.ls(GOC+v)}
        viec+=[(b,k) for k in range(k0,k1+1) if f'chunk_{k}.om' in co]
    with ThreadPoolExecutor(8) as e:R=list(e.map(_tep,viec))
    cot=[]
    for b in BIEN:
        d=pd.concat([x for v,x in R if v==b]).sort_index();d=d[~d.index.duplicated()];d.index=d.index+pd.Timedelta(hours=8)
        g=d.resample('D')
        k=g.mean().where(g.count()==24) if b=='nhiet' else g.sum(min_count=20)
        cot.append(k.stack().rename(b))
    k=pd.concat(cot,axis=1).rename_axis(['ngay','ma_khu']).reset_index().dropna(subset=['nhiet'])
    return k[k.ngay>=pd.Timestamp(tu_ngay)].sort_values(['ngay','ma_khu']).reset_index(drop=True)

def ghi(cn,k):
    o=lambda v:None if pd.isna(v) else float(v)
    cu=cn.cursor();cu.fast_executemany=True
    cu.executemany('INSERT an_danh.thoi_tiet(ma_khu,ngay,nhiet,mua) VALUES(?,?,?,?)',[(r.ma_khu,r.ngay.date(),o(r.nhiet),o(r.mua)) for r in k.itertuples()])
    cn.commit()

if __name__=='__main__':
    cn=noi('mo_hinh')
    cuoi=cn.execute('SELECT MIN(m) FROM (SELECT MAX(ngay) m FROM an_danh.thoi_tiet GROUP BY ma_khu) t').fetchval()
    k=tai(cuoi+datetime.timedelta(days=1))
    if len(k):ghi(cn,k)
    print(f'Thêm {len(k)//2} ngày, thời tiết đã có đến {k.ngay.max().date() if len(k) else cuoi}')
