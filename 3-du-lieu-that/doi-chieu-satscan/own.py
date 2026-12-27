import sys;sys.path.insert(0,'../ma')
from det import *;import pickle
from fin import M
from joblib import Parallel,delayed
J=[(c,M[n]) for n in M for c in('67000','64000')]
R=Parallel(2)(delayed(run)(*j) for j in J);pickle.dump({(j[1],j[0]):r[0] for j,r in zip(J,R)},open('own.pkl','wb'));print('ok')
