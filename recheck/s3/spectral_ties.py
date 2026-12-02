import sys,numpy as np
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','s3'));sys.dont_write_bytecode=True
from core import *
complete=np.array([[(b>>j)&1 for j in range(7)] for b in range(1,128)],dtype=np.int8)
near=np.vstack((np.repeat(complete,2,axis=0),complete[[0]]))
for k,v in spectral_scores(near).items(): print(k,np.array(v),'gaps',np.sort(np.diff(np.sort(v)))[:5])
def tolerr(s,truth,tol=1e-9):
    d=s[np.array(truth)];t=tol*np.ptp(s);x=sum(.5 if abs(d[i]-d[j])<=t else float(d[i]>d[j]) for i in range(7) for j in range(i+1,7));return min(x,21-x)
g=np.random.default_rng(5);ch={k:0 for k in('CA','PCAcov','PCAcor')};ref={k:tolerr(v,range(7)) for k,v in spectral_scores(near).items()}
for _ in range(100):
    p=g.permutation(7);inv=np.argsort(p)
    for k,v in spectral_scores(near[:,p]).items(): ch[k]+=abs(tolerr(v,inv)-ref[k])>1e-8
print('label changes with tolerance ties',ch)
# part 2 with tolerance instead of exact equality
r=np.random.default_rng(424242);A=geometry(7)
for n in(100,1000):
    for sd in(0,.6,1.2,2):
        for sl in(10,6):
            E={k:[0,0] for k in ch}
            for _ in range(200):
                X=gen_m1(r,n,sd,sl)
                for k,v in spectral_scores(X).items(): E[k][0]+=error_scores(v,range(7))/200;E[k][1]+=tolerr(v,range(7))/200
            if any(abs(a-b)>1e-9 for a,b in E.values()): print('differs',n,sd,sl,E)
print('part2 tolerance check done')
