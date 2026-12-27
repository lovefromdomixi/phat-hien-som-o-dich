import pandas as pd
d=pd.read_csv('../ca_da_xu_ly.csv.gz',dtype={'ma_thanh_pho':str})
ep=pd.Timestamp('1998-01-01');o=pd.DataFrame({'city':d.ma_thanh_pho,'x':d.x_m,'y':d.y_m,'don':(pd.to_datetime(d.ngay_khoi_phat)-ep).dt.days,'drp':(pd.to_datetime(d.ngay_thong_bao)-ep).dt.days,'A':d.chum_150m_14ngay,'B':d.dot_phuong_xa})
o.to_pickle('cases.pkl');print(o.groupby('city').size(),o.head(2))
for c,g in o.groupby('city'):
    v=g[(g.drp>=1461)&(g.drp<=9861)];print(c,'days with cases',v.drp.nunique(),'locations',len(g[['x','y']].drop_duplicates()))
