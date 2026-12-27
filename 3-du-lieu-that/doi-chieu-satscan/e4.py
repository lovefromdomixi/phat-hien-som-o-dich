# Kết quả cuối: SaTScan 300 m / 14 ngày (thiết lập tốt nhất trên 2002-2014), so với các phương pháp của bài
from evs import *
O=pickle.load(open('own.pkl','rb'));N={'k-means++ n/3':('km',-3,28,365),'quét tự cài':('scan',2,28,365),'đề xuất':('px',75,28,365,2),'đếm cục bộ':('rule',0,14,0)}
a,b=load('satscan_300m_14ngay_dev.pkl.gz'),load('satscan_300m_14ngay_test.pkl.gz');A={c:np.r_[a[c][a[c][:,0]<=6240],b[c][b[c][:,0]>6240]] for c in CIT}
for cal in('dev','test'):
    r={n:evalm({c:O[(k,c)] for c in CIT},12,cal,k[0]=='rule') for n,k in N.items()}
    for n in r:show(n+' '+cal,r[n])
    show('SaTScan 300/14 '+cal,evalm(A,12,cal),r)
