import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from hrule import *
rng=np.random.default_rng(3); m=7; A=axes(m)[0]
pos=np.argsort(A,1); pairs=list(itertools.combinations(range(m),2))
true=np.arange(m)
def kt(i):
    p=pos[i]; d=sum(p[a]>p[b] for a,b in pairs); return min(d,len(pairs)-d)
KT=np.array([kt(i) for i in range(len(A))])
def vd(X):
    c=np.zeros(len(A)); 
    for r in X:
        R=r[A]; f=R.argmax(1); l=m-1-R[:,::-1].argmax(1); c+= (l-f+1)!=r.sum()
    return c
def bc(X):
    c=np.zeros(len(A))
    for r in X:
        R=r[A]; f=R.argmax(1); l=m-1-R[:,::-1].argmax(1); c+= (l-f+1)-r.sum()
    return c
def gen(model,n):
    pc=np.sort(rng.random(m)); v=rng.random(n)
    if model.startswith('euclid'):
        r=rng.uniform(.1,.35,n); X=(abs(v[:,None]-pc)<=r[:,None]).astype(int); e=float(model.split('_')[1]); X^=(rng.random(X.shape)<e).astype(int)
    elif model=='logit': X=(rng.random((n,m))<1/(1+np.exp(12*(abs(v[:,None]-pc)-.2)))).astype(int)
    elif model=='valence':
        val=rng.normal(0,1.2,m); X=(rng.random((n,m))<1/(1+np.exp(10*(abs(v[:,None]-pc)-.25)-val))).astype(int)
    return X[X.sum(1)>0]
for model in ('euclid_0.02','euclid_0.1','euclid_0.2','logit','valence'):
    R={k:[] for k in('VD','BC','FT','H')}
    for _ in range(150):
        X=gen(model,100); o,h=costs(X)
        for k,c in (('VD',vd(X)),('BC',bc(X)),('FT',o),('H',h)): R[k].append(KT[list(best(c))].mean())
    print(model,{k:(round(float(np.mean(x)),2),'+-%.2f'%(np.std(x)/len(x)**.5)) for k,x in R.items()},'FT==H share',round(float(np.mean(np.array(R['FT'])==np.array(R['H']))),2),'paired H-FT %.2f+-%.2f'%((np.array(R['H'])-np.array(R['FT'])).mean(),(np.array(R['H'])-np.array(R['FT'])).std()/150**.5),flush=True)
