from ev import *
import time
M={'k-means++ (k=20)':('km',20,7,365),'k-means++ (k=n/3)':('km',-3,28,365),'Vi cụm có quên':('mc',300,28,365),'Đề xuất (vi cụm + quét)':('px',75,28,365,2),'Quét Kulldorff':('scan',2,28,365),'Đếm cục bộ':('rule',0,14,0)}
V={'chính':('A',10,500.),'m5':('A',5,500.),'m20':('A',20,500.),'R250':('A',10,250.),'R1000':('A',10,1000.),'nhãn phường':('B',10,500.)}
def j(n,v):return n,v,job(M[n],*V[v])[1]
if __name__=='__main__':
    R={(n,v):o for n,v,o in Parallel(4)(delayed(j)(n,v) for v in V for n in M)};pickle.dump(R,open('fin.pkl','wb'))
    rng=np.random.default_rng(0)
    def boot(a,b):
        x=np.minimum(a,60)-np.minimum(b,60);i=rng.integers(len(x),size=(5000,len(x)));m=x[i].mean(1);return '%.1f [%.1f; %.1f]'%(x.mean(),*np.quantile(m,[.025,.975]))
    q=lambda d,p:np.quantile(np.where(np.isfinite(d),d,999),p,method='nearest')
    for v in V:
        for b,cal in ([(b,c) for b in(6,12,24,52) for c in('dev','test')] if v=='chính' else [(12,'dev'),(12,'test')]):
            print('\n##',v,b,cal)
            for n in M:
                o=R[n,v][b,cal];d=o['test'];print('%-26s thr%6.1f FA %5.1f/%5.1f n%4d med%4.0f [%3.0f;%3.0f] det %4d rm %5.1f  vs k20 %s  vs kn3 %s'%(n,o['th'],o['fdev'],o['ftest'],len(d),q(d,.5),q(d,.25),q(d,.75),np.isfinite(d).sum(),rm(d),boot(d,R['k-means++ (k=20)',v][b,cal]['test']),boot(d,R['k-means++ (k=n/3)',v][b,cal]['test'])))
