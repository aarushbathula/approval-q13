import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from hrule import *
rng=np.random.default_rng(20261130); m=7; A=axes(m)[0]; pos=np.argsort(A,1); P=list(itertools.combinations(range(m),2))
KT=np.array([(lambda d:min(d,len(P)-d))(sum(p[a]>p[b] for a,b in P)) for p in pos])
def run(n,sd,k,r,reps=200):
    D=[];F=[];H=[]
    for _ in range(reps):
        pc=np.sort(rng.random(m)); v=rng.random(n); val=rng.normal(0,sd,m)
        X=(rng.random((n,m))<1/(1+np.exp(k*(abs(v[:,None]-pc)-r)-val))).astype(int); X=X[X.sum(1)>0]
        o,h=costs(X); F.append(KT[list(best(o))].mean()); H.append(KT[list(best(h))].mean())
    d=np.array(H)-np.array(F); return np.mean(F),np.mean(H),d.mean(),d.std()/reps**.5
print('fresh seed; KT error, lower better; diff=H-FT')
for n in (100,1000):
    for sd in (0,.6,1.2,2):
        for k,r in ((10,.25),(6,.25)):
            a,b,d,s=run(n,sd,k,r); print(f'n={n} valence_sd={sd} slope={k}: FT {a:.2f} H {b:.2f} diff {d:+.2f} +- {s:.2f}',flush=True)
