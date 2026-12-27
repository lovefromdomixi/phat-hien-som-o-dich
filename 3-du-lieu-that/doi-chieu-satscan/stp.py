# Chạy SaTScan (hoán vị không gian-thời gian, tiến cứu) mỗi ngày có ca mới, như một hệ thống giám sát hằng ngày
import numpy as np,pandas as pd,subprocess,os,sys,tempfile,shutil,time,pickle
from joblib import Parallel,delayed
SS=os.path.expanduser('~/work/satscan/satscan64_all');EP=pd.Timestamp('1998-01-01')
ds=lambda t:(EP+pd.Timedelta(int(t),'D')).strftime('%Y/%m/%d')
C={c:g.sort_values('drp') for c,g in pd.read_pickle('cases.pkl').groupby('city')}
def day(c,t,Rmax,T,mc=0,minc=2,B=365):
    g=C[c];v=g.drp.values;g=g.iloc[np.searchsorted(v,t-T-B+1):np.searchsorted(v,t+1)]
    if len(g)<minc:return np.zeros((0,8))
    q=g.groupby(['x','y','drp']).size().reset_index(name='n');L=q[['x','y']].drop_duplicates().reset_index(drop=True);L['id']=L.index;q=q.merge(L,on=['x','y'])
    if len(L)<2 or q.drp.nunique()<2:return np.zeros((0,8))
    d=tempfile.mkdtemp(dir='/dev/shm')
    open(d+'/c.cas','w').writelines(f'L{i} {n} {ds(u)}\n' for i,n,u in zip(q.id,q.n,q.drp))
    open(d+'/g.geo','w').writelines(f'L{i} {x:.2f} {y:.2f}\n' for i,x,y in zip(L.id,L.x,L.y))
    a=dict(CaseFile='c.cas',CoordinatesFile='g.geo',CoordinatesType=0,PrecisionCaseTimes=3,StartDate=ds(t-T-B+1),EndDate=ds(t),AnalysisType=4,ModelType=2,ScanAreas=1,TimeAggregationUnits=3,TimeAggregationLength=1,MaxTemporalSizeInterpretation=1,MaxTemporalSize=T,MinimumTemporalClusterSize=1,
      ResultsFile='r.txt',MostLikelyClusterEachCentroidASCII='y',MonteCarloReps=mc,MaxSpatialSizeInPopulationAtRisk=50,MinimumCasesInHighRateClusters=minc,OutputGoogleEarthKML='n',OutputShapefiles='n',OutputCartesianGraph='n',OutputTemporalGraphHTML='n',NumberParallelProcesses=1)
    if Rmax:a.update(UseDistanceFromCenterOption='y',MaxSpatialSizeInDistanceFromCenter=Rmax)
    env=dict(os.environ,OMP_NUM_THREADS='1');r=subprocess.run([SS]+[f'--{k}={x}' for k,x in a.items()],cwd=d,capture_output=True,text=True,env=env);o=[]
    try:
        for l in open(d+'/r.col.txt'):o.append(l.split())
    except FileNotFoundError:
        if '--dbg' in sys.argv:print(c,t,len(g),r.stdout[-700:],r.stderr[-700:])
        shutil.rmtree(d);return np.full((1,8),np.nan)
    shutil.rmtree(d);return o
def main(Rmax,T,mc,name):
    J=[(c,int(t)) for c in C for t in np.unique(C[c].drp.values) if (6241 if "--test" in sys.argv else 1461)<=t<=(6240 if "--dev" in sys.argv else 9861)];J.sort(key=lambda j:-np.sum((C[j[0]].drp.values<=j[1])&(C[j[0]].drp.values>j[1]-393)))
    t0=time.time();R=Parallel(4,batch_size=1)(delayed(day)(c,t,Rmax,T,mc) for c,t in J);pickle.dump(dict(zip(J,R)),open(name,'wb'));print(name,len(J),time.time()-t0)
if __name__=='__main__' and len(sys.argv)>4:main(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
