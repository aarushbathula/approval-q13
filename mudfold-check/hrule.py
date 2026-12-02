import numpy as np, itertools, random, sys, time
EPS=1e-9
_ax={}
def axes(m):
    if m not in _ax:
        A=np.array([p for p in itertools.permutations(range(m)) if p[0]<p[-1]]); T=list(itertools.combinations(range(m),3))
        _ax[m]=(A,A[:,[t[0] for t in T]],A[:,[t[1] for t in T]],A[:,[t[2] for t in T]])
    return _ax[m]
def OE(X,w=None):
    w=np.ones(len(X)) if w is None else w; n=w.sum()
    Y=1-X; O=np.einsum('i,ih,il,ik->hlk',w,X,Y,X); p=(w[:,None]*X).sum(0)/n
    return O,n*np.einsum('h,l,k->hlk',p,1-p,p)
def costs(X):
    m=X.shape[1]; A,a,b,c=axes(m); O,E=OE(X)
    o=O[a,b,c].sum(1); e=E[a,b,c].sum(1)
    # ratio O/E (=1-H). E=0 => O=0 => treat as 0
    return o, np.where(e>EPS,o/np.maximum(e,EPS),0.0)
def best(c): return set(np.where(c<=c.min()+1e-7)[0])
def key(m): 
    return {tuple(p):i for i,p in enumerate(axes(m)[0])}
def canon(p): 
    p=tuple(p); return p if p[0]<p[-1] else p[::-1]
def is_int(row,ax):
    idx=[i for i,c in enumerate(ax) if row[c]]; return not idx or idx[-1]-idx[0]+1==len(idx)
def rp(rng,n,m,q): 
    X=(rng.random((n,m))<q).astype(int); X=X[X.sum(1)>0]; return X
def which(c,f): return best(c[0] if f=='FT' else c[1])
if __name__=='__main__':
    rng=np.random.default_rng(7)
    # sanity: O-cost equals direct FT definition; H against direct triple sum
    bad=0
    for _ in range(50):
        X=rp(rng,6,5,.5)
        if len(X)==0: continue
        o,_=costs(X)
        for i,ax in enumerate(axes(5)[0]):
            d=sum(1 for r in X for x,y,z in itertools.combinations(ax,3) if r[x] and r[z] and not r[y])
            bad+=abs(d-o[i])>1e-9
    print('FT vs MUDFOLD observed-error mismatches',bad)
    N=4000
    for f in ('FT','H'):
        v=dict(linear=0,reinf=0,stab=0,ballmono=0,clear=0,veto=0,cloneprox=0,cloneres=0); ntest=dict.fromkeys(v,0); ex={}
        t=time.time()
        for it in range(N):
            m=5; X=rp(rng,rng.integers(2,7),m,rng.choice([.35,.5,.65]))
            if len(X)<2: continue
            A=axes(m)[0]; B=which(costs(X),f)
            con=[i for i in range(len(A)) if all(is_int(r,A[i]) for r in X)]
            if con:
                ntest['linear']+=1; v['linear']+= set(con)!=B
            X2=rp(rng,3,m,.5)
            if len(X2):
                B2=which(costs(X2),f)
                if B&B2: ntest['reinf']+=1; v['reinf']+= which(costs(np.vstack([X,X2])),f)!=(B&B2)
            Z=rp(rng,1,m,.5)
            if len(Z): ntest['stab']+=1; v['stab']+= not(B&which(costs(np.vstack([X,Z])),f))
            i=next(iter(B)); r=next((j for j in range(len(X)) if not is_int(X[j],A[i])),None)
            if r is not None:
                Y=X.copy(); idx=[q for q in range(m) if X[r][A[i][q]]]
                for q in range(idx[0],idx[-1]+1): Y[r][A[i][q]]=1
                ntest['ballmono']+=1; v['ballmono']+= i not in which(costs(Y),f)
            W=X.copy(); W[:,m-1]=0; W=W[W.sum(1)>0]
            if len(W)>1:
                ntest['clear']+=1
                for j in which(costs(W),f):
                    ax=list(A[j]);q=ax.index(m-1)
                    if any(any(r[c] for c in ax[:q]) and any(r[c] for c in ax[q+1:]) for r in W): v['clear']+=1; ex.setdefault('clear',(W.tolist(),ax)); break
            cnt=rng.integers(0,4,m); V=np.array([[int(c!=j) for c in range(m)] for j in range(m) for _ in range(cnt[j])])
            if len(V)>1:
                ntest['veto']+=1; s=V.sum(0)
                if any(s[A[j][m//2]]<s.max() for j in which(costs(V),f)): v['veto']+=1; ex.setdefault('veto',cnt.tolist())
            # clones: duplicate column 0 of a 4-candidate profile
            P=rp(rng,rng.integers(2,7),4,.5)
            if len(P)>1:
                Q=np.hstack([P,P[:,[0]]]); bq=which(costs(Q),f); bp=which(costs(P),f); A4=axes(4)[0]
                ntest['cloneprox']+=1; ntest['cloneres']+=1
                def far(ax):
                    ax=list(ax);i1,i2=sorted((ax.index(0),ax.index(4)))
                    return any(not all(r[c]==0 for r in Q for _ in [0] if False) and any(r[0] and not r[c] for r in Q) for c in ax[i1+1:i2])
                if any(far(A[j]) for j in bq): v['cloneprox']+=1; ex.setdefault('cloneprox',P.tolist())
                red={canon([c for c in A[j] if c!=4]) for j in bq}; base={tuple(A4[j]) for j in bp}
                if red!=base: v['cloneres']+=1
        print(f,'violations/tests',{k:f'{v[k]}/{ntest[k]}' for k in v},round(time.time()-t)); 
        for k in ex: print('   ex',k,ex[k])
