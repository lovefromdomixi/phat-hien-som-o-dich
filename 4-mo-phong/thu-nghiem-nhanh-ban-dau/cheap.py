from costlib import *
def h(nm,X,y,rep,fo,tr,te):
    c=np.array(CO[nm]);S=c<=(1 if 'tim' in nm else 1);s=StandardScaler().fit(X[tr][:,S]);A,B=s.transform(X[tr][:,S]),s.transform(X[te][:,S]);o=[]
    o.append((nm,'LR nhãn, chỉ XN rẻ',BA(y[te],LogisticRegression(class_weight='balanced').fit(A,y[tr]).predict(B)),c[S].sum()))
    km=KMeans(2,n_init=10,random_state=rep*10+fo).fit(A);mp=np.array([y[tr][km.labels_==j].mean()>y[tr].mean() for j in(0,1)]).astype(int)
    o.append((nm,'k-means chỉ XN rẻ',BA(y[te],mp[km.predict(B)]),c[S].sum()))
    # which features the cost-aware tree uses
    i=np.percentile(X[tr],[25,75],axis=0);w=i[1]-i[0];w[w==0]=1;cont=np.array([len(np.unique(X[tr,j]))>10 for j in range(X.shape[1])])
    cl=lambda Z:np.where(cont,np.clip(Z,i[0]-1.5*w,i[1]+1.5*w),Z);s=StandardScaler().fit(cl(X[tr]));Q=s.transform(cl(X[tr]))
    r=grow(Q,KMeans(2,n_init=10,random_state=rep*10+fo).fit(Q).cluster_centers_,4,c/c.mean(),2)
    fs=set()
    def g(n):
        if n.f is not None:fs.add(n.f);g(n.L);g(n.R)
    g(r);return o,(nm,tuple(sorted(map(int,fs))))
R=[h(nm,X,y,rep,fo,tr,te) for nm,(X,y) in load().items() if nm in CO for rep in range(10) for fo,(tr,te) in enumerate(StratifiedKFold(5,shuffle=True,random_state=rep).split(X,y))]
print(pd.DataFrame([a for b,_ in R for a in b],columns='d m BA c'.split()).groupby(['d','m']).agg(['mean','std']).round(3))
from collections import Counter;print(Counter(u for _,u in R).most_common(8))
