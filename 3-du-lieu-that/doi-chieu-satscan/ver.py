# So điểm LLR của công thức tự cài với SaTScan: quét thuần không gian, mô hình Poisson, mọi bán kính <= Rmax, tâm = mọi vị trí
import numpy as np,subprocess,os,sys,tempfile,re
SS=os.environ.get('SATSCAN','satscan64') # đường dẫn tới SaTScan
def llr(c,e,N):
    if c<=e:return 0.
    return c*np.log(c/e)+((N-c)*np.log((N-c)/(N-e)) if c<N else 0.)
def own(X,Y,W,P,Rmax):
    N=W.sum();T=P.sum();best=(0,)
    for i in range(len(X)):
        q=np.hypot(X-X[i],Y-Y[i]);o=np.argsort(q,kind='stable');q=q[o];c=np.cumsum(W[o]);p=np.cumsum(P[o])
        last=np.r_[q[1:]>q[:-1]+1e-9,True]&(q<=Rmax)&(p<=.5*T+1e-9)
        for k in np.where(last)[0]:
            s=llr(c[k],p[k]/T*N,N)
            if s>best[0]:best=(s,X[i],Y[i],q[k],c[k])
    return best
def sat(X,Y,W,P,Rmax,d):
    open(d+'/c.cas','w').writelines(f'L{i} {int(w)}\n' for i,w in enumerate(W) if w>0)
    open(d+'/p.pop','w').writelines(f'L{i} 2000 {p:.6f}\n' for i,p in enumerate(P))
    open(d+'/g.geo','w').writelines(f'L{i} {a:.4f} {b:.4f}\n' for i,(a,b) in enumerate(zip(X,Y)))
    a=dict(CaseFile='c.cas',PopulationFile='p.pop',CoordinatesFile='g.geo',CoordinatesType=0,PrecisionCaseTimes=0,StartDate='2000/1/1',EndDate='2000/12/31',AnalysisType=1,ModelType=0,ScanAreas=1,TimeAggregationUnits=0,ResultsFile='r.txt',MostLikelyClusterEachCentroidASCII='y',MonteCarloReps=0,UseDistanceFromCenterOption='y',MaxSpatialSizeInDistanceFromCenter=Rmax,MaxSpatialSizeInPopulationAtRisk=50,MinimumCasesInHighRateClusters=2,OutputGoogleEarthKML='n',OutputShapefiles='n',OutputCartesianGraph='n')
    r=subprocess.run([SS]+[f'--{k}={v}' for k,v in a.items()],cwd=d,capture_output=True,text=True)
    if not os.path.exists(d+'/r.col.txt'):print(r.stdout[-1500:],r.stderr[-1500:]);sys.exit()
    return open(d+'/r.col.txt').read(),open(d+'/r.txt').read()
if __name__=='__main__':
    d=tempfile.mkdtemp();r=np.random.default_rng(1);n=300;X,Y=r.uniform(0,3000,(2,n));P=r.integers(1,30,n).astype(float);W=r.poisson(P*.05).astype(float);W[np.hypot(X-1500,Y-1500)<200]+=1
    print(own(X,Y,W,P,300));c,t=sat(X,Y,W,P,300,d);print(c[:900]);print(t[:2500]);print(os.listdir(d))
