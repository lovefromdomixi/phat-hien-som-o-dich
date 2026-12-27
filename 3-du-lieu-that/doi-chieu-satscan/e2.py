from evs import *
import sys
O=pickle.load(open('own.pkl','rb'));r={}
N={'k-means++ n/3':('km',-3,28,365),'quét tự cài':('scan',2,28,365),'đề xuất':('px',75,28,365,2),'đếm cục bộ':('rule',0,14,0)}
for n,k in N.items():
    r[n]=evalm({c:O[(k,c)] for c in CIT},rule=k[0]=='rule')
for f in sys.argv[1:]:
    A=load(f)
    for b,cal in((12,'dev'),(12,'test'),(6,'dev'),(24,'dev')):
        ref=r if (b,cal)==(12,'dev') else {n:evalm({c:O[(k,c)] for c in CIT},b,cal,k[0]=='rule') for n,k in N.items()}
        if f==sys.argv[1]:
            for n in ref:show(f'{n} b{b} {cal}',ref[n])
        show(f'SaTScan {f} b{b} {cal}',evalm(A,b,cal),ref)
