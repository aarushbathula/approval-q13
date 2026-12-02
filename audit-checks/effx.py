# candidate 5: hill-climb for n=3,k=3 instance with no EFFX allocation; integers
import itertools,random,time
import numpy as np
n,k=3,3; M=9
al=[]
for a in itertools.combinations(range(M),3):
    rest=[x for x in range(M) if x not in a]
    for b in itertools.combinations(rest,3):
        al.append((a,b,tuple(x for x in rest if x not in b)))
al=np.array(al) # A x 3 x 3
def count(v): # number of EFFX allocations
    ok=np.ones(len(al),bool)
    for i in range(3):
        vi=v[i][al]; s=vi.sum(2)
        for j in range(3):
            if i==j: continue
            env=s[:,i]<s[:,j]
            d=vi[:,j,None,:]-vi[:,i,:,None] # gain b-a
            gap=(s[:,j]-s[:,i])[:,None,None]
            viol=((d>0)&(2*d<gap)).any((1,2))
            ok&=~(env&viol)
    return int(ok.sum())
rng=np.random.default_rng(0); t=time.time(); best=10**9; ev=0
while time.time()-t<240:
    hi=int(rng.choice([6,20,100,1000])); v=rng.integers(0,hi,(3,9)); 
    if rng.random()<.5: v=np.floor(hi*rng.random((3,9))**rng.integers(2,6)).astype(int)
    if rng.random()<.5: v=np.sort(v,1)
    c=count(v); ev+=1
    for _ in range(150):
        w=v.copy(); w[rng.integers(3),rng.integers(9)]=int(rng.integers(0,hi)); cw=count(w); ev+=1
        if cw<=c: v,c=w,cw
        if c==0: break
    if c<best: best=c; print('min #EFFX',best,v.tolist(),flush=True)
    if best==0: break
print('EFFX n=3,k=3 evaluations',ev,'min EFFX allocations',best)
