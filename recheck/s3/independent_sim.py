# independent simulation (own code, own seeds), FT/VD/MF/BC/MS/H/CA, tolerance ties
import itertools,numpy as np
m=7;axs=[a for a in itertools.permutations(range(m)) if a[0]<a[-1]]
def cost(b,ax):
    s=[b>>c&1 for c in ax];on=[i for i,x in enumerate(s) if x]
    if not on: return (0,)*5
    hole=[i for i in range(on[0],on[-1]+1) if not s[i]]
    L=lambda z:sum(i<z for i in on);Rr=lambda z:sum(i>z for i in on)
    mf=min(sum(i<x or i>y for i in on)+sum(1 for z in range(x,y+1) if not s[z]) for x in on for y in on if x<=y)
    return (int(bool(hole)),mf,len(hole),sum(min(L(z),Rr(z)) for z in hole),sum(L(z)*Rr(z) for z in hole))
T=np.array([[cost(b,a) for a in axs] for b in range(128)]) # 128 x axes x 5
def kt(pos):
    d=sum(pos[i]>pos[j] for i,j in itertools.combinations(range(m),2));return min(d,21-d)
ERR=np.array([kt(np.argsort(a)) for a in axs])
tri=np.array([[ (a[i],a[j],a[k]) for i,j,k in itertools.combinations(range(m),3)] for a in axs])
def ca(X):
    Y=X[:,X.sum(0)>0].astype(float);P=Y/Y.sum();r=P.sum(1);c=P.sum(0)
    Sx=(P-np.outer(r,c))/np.sqrt(np.outer(r,c));V=np.linalg.svd(Sx,full_matrices=False)[2][0]/np.sqrt(c)
    s=np.full(m,(V*c).sum()/c.sum());s[X.sum(0)>0]=V;return s
def ktt(s):
    tol=1e-9*np.ptp(s);d=sum(0.5 if abs(s[i]-s[j])<=tol else float(s[i]>s[j]) for i,j in itertools.combinations(range(m),2));return min(d,21-d)
def logis(g,n,sd,k,r):
    pc=np.sort(g.random(m));v=g.random(n);u=g.normal(0,sd,m)
    X=(g.random((n,m))<1/(1+np.exp(k*(abs(v[:,None]-pc)-r)-u))).astype(int);return X[X.sum(1)>0]
def euc(g,n,e):
    pc=np.sort(g.random(m));v=g.random(n);rad=g.uniform(.1,.35,n)
    X=(abs(v[:,None]-pc)<=rad[:,None]).astype(int);X^=(g.random(X.shape)<e).astype(int);return X[X.sum(1)>0]
g=np.random.default_rng(777)
for nm,f in (('email moderate n1000 sd1.2 k10',lambda:logis(g,1000,1.2,10,.25)),('email none n1000 sd0 k10',lambda:logis(g,1000,0,10,.25)),('euclid .02 n100',lambda:euc(g,100,.02)),('euclid .1 n100',lambda:euc(g,100,.1)),('euclid .1 n1000 (not in Codex run)',lambda:euc(g,1000,.1)),('euclid .02 n1000 (not in Codex run)',lambda:euc(g,1000,.02))):
    out=[]
    for _ in range(500):
        X=f();cnt=np.bincount(X@(1<<np.arange(m)),minlength=128);C=np.tensordot(cnt,T,(0,0))
        p=X.mean(0);e=(len(X)*p[tri[:,:,0]]*(1-p[tri[:,:,1]])*p[tri[:,:,2]]).sum(1);H=np.where(e>1e-12,C[:,4]/np.maximum(e,1e-12),0)
        out.append([ERR[C[:,j]==C[:,j].min()].mean() for j in range(5)]+[ERR[H<=H.min()+1e-9].mean(),ktt(ca(X))])
    o=np.array(out);d=o[:,6]-o[:,4];print(nm,dict(zip(('VD','MF','BC','MS','FT','H','CA'),o.mean(0).round(2))),'CA-FT %.2f +- %.2f'%(d.mean(),d.std(ddof=1)/500**.5),flush=True)
