import itertools
# own brute-force fixpoint written from the definition, sets of committees, explicit X
def run(n,m,k,good,book):
    B=range(1<<m);W=[w for w in B if bin(w).count('1')==k];X=[x for x in B if 0<bin(x).count('1')<=k]
    R={p:{w for w in W if good(p,w)} for p in itertools.product(B,repeat=n)}
    d=0;ch=True
    while ch:
        ch=False
        for p in R:
            for i in range(n):
                for x in X:
                    if not book and p[i]&x: continue
                    q=p[:i]+(p[i]|x,)+p[i+1:]
                    if q==p: continue
                    for w in list(R[p]):
                        if w&x==x and not any(v&x==x for v in R[q]): R[p].discard(w);d+=1;ch=True
                    if all(w&x==x for w in R[p]):
                        for v in list(R[q]):
                            if v&x!=x: R[q].discard(v);d+=1;ch=True
    return d,sum(not v for v in R.values())
def rep(n,m,k,ejr):
    def g(p,w):
        for s in range(1,n+1):
            for S in itertools.combinations(p,s):
                c=(1<<m)-1
                for a in S:c&=a
                for l in range(1,(k if ejr else 1)+1):
                    if s*k>=l*n and bin(c).count('1')>=l and all(bin(a&w).count('1')<l for a in S): return False
        return True
    return g
for d in((2,3,2),(3,3,2),(4,3,2),(3,4,2),(3,4,3)):
    print(d,[(('EJR'if e else'JR'),('book'if b else'2019'),run(*d,rep(*d,e),b)) for e in(0,1) for b in(0,1)],flush=True)
W=[w for w in range(16) if bin(w).count('1')==2]
for e in(0,1):
    print('mutant good',e,[run(3,4,2,(lambda p,w:(lambda t:w==W[t%2] or(not e and w==W[2]))(sum(bin(a).count('1')for a in p))),b) for b in(0,1)])
