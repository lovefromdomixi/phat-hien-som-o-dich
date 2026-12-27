# Chọn thiết lập CHỈ trên 2002-2014, kiểu cuốn chiếu: dự báo năm y bằng mô hình học trước năm y (y = 2007..2014).
import pickle,numpy as np,time
from joblib import Parallel,delayed
from nguy_co import *
if __name__=='__main__':
    uv=ung_vien(SPLIT);w=thoi_tiet();NAM=range(2007,2015);M=[nam(y) for y in NAM]
    S=Parallel(4)(delayed(mau)(uv[c][0],w[c],m) for m in M for c in CIT);H=[khop(S[2*i:2*i+2]) for i in range(len(M))]
    o={}
    for c in CIT:
        d,A=uv[c];A=A[A[:,0]>=M[0]];o[c]=dict(d=d,A=A,g=du_bao(d,w[c],A,M,H),l0=muc_nen(d,A),F=dac_trung(d,w[c],A))
    pickle.dump(dict(o=o,H=H),open(GOC/'ma'/'dev.pkl','wb'))
    print('hệ số năm 2014');[print(' %-10s %6.2f'%x) for x in zip(TEN,H[-1][2])]
    print('số điểm có ổ mới mỗi năm học',[int(S[2*i][1].sum()+S[2*i+1][1].sum()) for i in range(len(M))])
