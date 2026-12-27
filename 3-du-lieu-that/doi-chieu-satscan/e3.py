from evs import *
import sys
for f in sys.argv[1:]:
    A=load(f)
    if f.startswith('stp'):A={c:v[v[:,0]<=6240] for c,v in A.items()}
    Q=[prep(cs[cs.city==c],'A',10,A[c],500.) for c in CIT];th=thr(Q,12);d=delay(Q,th,'dev');print(f,'thr %.2f FA %.1f rm %.2f med %.0f det %d/%d'%(th,fa(Q,th,'dev')/26,rm(d),q(d,.5),np.isfinite(d).sum(),len(d)),flush=True)
