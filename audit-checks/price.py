import itertools,random,sys,time
import numpy as np
from scipy.optimize import linprog
def priceable(cols,n,W):
    idx={};
    for c in W:
        for i in range(n):
            if cols[c]>>i&1: idx[i,c]=len(idx)
    V=len(idx)+1; Aeq=[];A=[];b=[]
    for c in W:
        r=np.zeros(V)
        for i in range(n):
            if (i,c) in idx: r[idx[i,c]]=1
        Aeq.append(r)
    sp=[np.zeros(V) for _ in range(n)]
    for (i,c),j in idx.items(): sp[i][j]=1
    for i in range(n):
        r=sp[i].copy(); r[-1]=-1; A.append(r); b.append(0)
    for c in range(len(cols)):
        if c not in W:
            r=np.zeros(V)
            for i in range(n):
                if cols[c]>>i&1: r[-1]+=1; r-=sp[i]
            A.append(r); b.append(1)
    return linprog(np.zeros(V),A_ub=np.array(A),b_ub=b,A_eq=np.array(Aeq),b_eq=np.ones(len(Aeq)),method='highs').status==0
def ok(cols,n,k):
    Ws=list(itertools.combinations(range(len(cols)),k))
    U={W:tuple(sum(cols[c]>>i&1 for c in W) for i in range(n)) for W in Ws}
    vals=set(U.values())
    def po(u): return not any(v!=u and all(a>=b for a,b in zip(v,u)) for v in vals)
    for W in sorted(Ws,key=lambda W:-sum(1/(j) for x in U[W] for j in range(1,x+1))):
        if po(U[W]) and priceable(cols,n,W): return True
    return False
t=time.time();cnt=0;bad=[]
for cols in itertools.combinations_with_replacement(range(1,16),5):
    cnt+=1
    if not ok(cols,4,2): bad.append(cols)
print('exhaustive n=4,m=5,k=2 profiles',cnt,'no PO+priceable:',len(bad),bad[:2],round(time.time()-t));sys.stdout.flush()
rng=random.Random(5)
for n,m,k in [(5,6,3),(6,6,3),(6,7,3),(7,7,4)]:
    t=time.time();c=0;bd=[]
    while time.time()-t<60:
        p=rng.choice([.2,.3,.4,.5])
        cols=tuple(max(1,sum((rng.random()<p)<<i for i in range(n))) for _ in range(m)); c+=1
        if not ok(cols,n,k): bd.append(cols)
    print('random',n,m,k,'profiles',c,'failures',len(bd),bd[:2]);sys.stdout.flush()
