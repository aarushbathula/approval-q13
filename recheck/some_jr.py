# exhaustive small check: X subset W, W JR at P, voter i adds X  =>  W JR at P'
import itertools
def jr(p,w,n,m,k): return all(sum((b>>c&1) and not b&w for b in p)*k<n for c in range(m))
bad=tot=0
for n,m,k in((2,3,2),(3,3,2),(3,4,2),(3,4,3),(4,4,2),(4,3,1)):
    W=[w for w in range(1<<m) if bin(w).count('1')==k]
    for p in itertools.product(range(1<<m),repeat=n):
        for w in W:
            if not jr(p,w,n,m,k): continue
            x=w
            while x:
                for i in range(n):
                    q=p[:i]+(p[i]|x,)+p[i+1:]; tot+=1; bad+=not jr(q,w,n,m,k)
                x=(x-1)&w
print('checks',tot,'violations',bad)
