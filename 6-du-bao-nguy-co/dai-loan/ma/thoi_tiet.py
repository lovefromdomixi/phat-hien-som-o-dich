# Tải nhiệt độ và mưa ERA5 theo giờ (bản sao Open-Meteo trên AWS, CC BY 4.0), gộp theo ngày giờ Đài Loan.
import sys,fsspec,numpy as np,pandas as pd
from omfiles import OmFileReader
from concurrent.futures import ThreadPoolExecutor
TP={'67000':(23.0,120.2),'64000':(22.63,120.35)}
BIEN={'nhiet':'temperature_2m','mua':'precipitation'}
def lay(a):
    b,y=a;r=OmFileReader.from_fsspec(fsspec.filesystem('s3',anon=True,client_kwargs={'region_name':'us-west-2'}),f'openmeteo/data/copernicus_era5/{BIEN[b]}/{y}.om')
    n=r.shape[2];t0=pd.Timestamp(f'{y[5:]}-01-01') if y[0]=='y' else pd.Timestamp('1970-01-01')+pd.Timedelta(hours=n*int(y[6:]))
    o={}
    for c,(la,lo) in TP.items():
        i,j=round((la+90)/.25),round((lo+180)/.25);o[c]=np.asarray(r[i:i+1,j:j+1,:]).ravel()
    return b,pd.DataFrame(o,index=pd.date_range(t0,periods=n,freq='h'))
if __name__=='__main__':
    fs=fsspec.filesystem('s3',anon=True,client_kwargs={'region_name':'us-west-2'});J=[]
    for b,v in BIEN.items():
        co={p.split('/')[-1][:-3] for p in fs.ls(f'openmeteo/data/copernicus_era5/{v}')}
        J+=[(b,f'year_{y}') for y in range(1998,2025) if f'year_{y}' in co]
        J+=[(b,k) for k in co if k[0]=='c' and (pd.Timestamp('1970-01-01')+pd.Timedelta(hours=504*int(k[6:]))).year in range(2021,2026)]
    with ThreadPoolExecutor(12) as e:R=list(e.map(lay,J))
    o=[]
    for b in BIEN:
        d=pd.concat([x for k,x in R if k==b]).sort_index();d=d[~d.index.duplicated()].loc['1998':'2024-12-31 15:00'];d.index=d.index+pd.Timedelta(hours=8)
        g=d.resample('D');k=(g.mean() if b=='nhiet' else g.sum(min_count=20))
        o.append(k.stack().rename(b))
    k=pd.concat(o,axis=1).rename_axis(['ngay','ma_thanh_pho']).reset_index();k.to_csv(sys.argv[1],index=False,float_format='%.3f')
    print(k.groupby('ma_thanh_pho').agg(['count','mean','min','max']).T.to_string())
