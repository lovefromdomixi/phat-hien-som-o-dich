# Đọc ca_da_xu_ly.csv.gz (nằm ở thư mục cha) thành bảng mà các tệp khác dùng.
import pandas as pd
from pathlib import Path
GOC=Path(__file__).resolve().parent.parent
EP=pd.Timestamp('1998-01-01')
def doc_ca(tep='ca_da_xu_ly.csv.gz'):
    d=pd.read_csv(GOC/tep,dtype={'ma_thanh_pho':str},parse_dates=['ngay_khoi_phat','ngay_thong_bao'],float_precision='round_trip')
    return pd.DataFrame({'city':d.ma_thanh_pho,'x':d.x_m,'y':d.y_m,'don':(d.ngay_khoi_phat-EP).dt.days,'drp':(d.ngay_thong_bao-EP).dt.days,'A':d.chum_150m_14ngay,'B':d.dot_phuong_xa})
