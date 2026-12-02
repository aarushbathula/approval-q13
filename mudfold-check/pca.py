import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from hrule import *
rng=np.random.default_rng(424242); m=7; A=axes(m)[0]; pos=np.argsort(A,1); P=list(itertools.combinations(range(m),2))
KT=np.array([(lambda d:min(d,len(P)-d))(sum(p[a]>p[b] for a,b in P)) for p in pos])
def kto(s):
    d=sum((s[a]-s[b])>0 for a,b in P); return min(d,len(P)-d)
def pc1(M): w,V=np.linalg.eigh(M); return V[:,-1]
def safe(f):
    try: return f()
    except Exception: return np.arange(m)*0.
def methods(X):
    o,h=costs(X); C=np.cov(X.T); sd=np.sqrt(np.maximum(np.diag(C),1e-9)); R=C/np.outer(sd,sd)
    Y=X[:, :].astype(float); ca=None
    r=Y.sum(1,keepdims=True); c=np.maximum(Y.sum(0,keepdims=True),1e-9); N=Y.sum(); Z=(Y/N-r*c/N**2)/np.sqrt(r*c/N**2)
    U,S,Vt=np.linalg.svd(Z,full_matrices=False); ca=Vt[0]/np.sqrt(c[0]/N)
    return dict(FT=KT[list(best(o))].mean(),H=KT[list(best(h))].mean(),PCAcov=kto(pc1(C)),PCAcor=kto(pc1(R)),CorrAn=kto(ca))
def gen(n,sd,k,r):
    pc=np.sort(rng.random(m)); v=rng.random(n); val=rng.normal(0,sd,m)
    X=(rng.random((n,m))<1/(1+np.exp(k*(abs(v[:,None]-pc)-r)-val))).astype(int); return X[X.sum(1)>0]
for n in (100,1000):
  for sd in (0,.6,1.2,2):
    for k,r in ((10,.25),(6,.25)):
      L=[methods(gen(n,sd,k,r)) for _ in range(200)]
      d=np.array([x['H']-x['PCAcor'] for x in L]); e=np.array([x['H']-x['CorrAn'] for x in L])
      print(f'n={n} sd={sd} slope={k}',{q:round(float(np.mean([x[q] for x in L])),2) for q in L[0]},f'H-PCAcor {d.mean():+.2f}+-{d.std()/200**.5:.2f}',f'H-CA {e.mean():+.2f}+-{e.std()/200**.5:.2f}',flush=True)
