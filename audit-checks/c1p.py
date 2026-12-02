from itertools import permutations,combinations
import random
def consec(order,rows):
    pos={c:i for i,c in enumerate(order)}
    for r in rows:
        p=[pos[c] for c in r]
        if p and max(p)-min(p)+1!=len(p): return False
    return True
def c1p(rows,cols):
    rows=list({frozenset(r)&frozenset(cols) for r in rows}); rows=[r for r in rows if len(r)>1]
    cols=list(cols)
    # incremental DFS placement: prune when a started, unfinished row is broken
    def rec(pl,left):
        if not left: return True
        S=set(pl)
        for c in list(left):
            ok=True
            for r in rows:
                k=len(r&S)
                if 0<k<len(r):
                    if pl[-1] not in r: return False
                    if c not in r: ok=False;break
            if ok and rec(pl+[c],left-{c}): return True
        return False
    return rec([],frozenset(cols))
def mincol(rows,cols):
    for d in range(len(cols)+1):
        for D in combinations(cols,d):
            if c1p(rows,[c for c in cols if c not in D]): return d
def minrow(rows,cols):
    for d in range(len(rows)+1):
        for D in combinations(range(len(rows)),d):
            if c1p([r for i,r in enumerate(rows) if i not in D],cols): return d
# validate c1p against brute permutations
rng=random.Random(1);bad=0
for _ in range(1500):
    n=rng.randint(3,6);rows=[frozenset(c for c in range(n) if rng.random()<.5) for _ in range(rng.randint(1,5))]
    if c1p(rows,range(n))!=any(consec(p,rows) for p in permutations(range(n))): bad+=1
print('c1p mismatches vs brute force:',bad,'/1500')
# Tucker families (rows as column sets)
def MI(k):  n=k+2; return [{i,(i+1)%n} for i in range(n)],n
def MII(k): # path on k+2 cols + two long rows meeting in an extra col
    n=k+3; rows=[{i,i+1} for i in range(k+1)]; rows+=[set(range(0,k+1))|{n-1}, set(range(1,k+2))|{n-1}]; return rows,n
def MIII(k):
    n=k+3; rows=[{i,i+1} for i in range(k+1)]; rows+=[set(range(1,k+1))|{n-1}]; return rows,n
for nm,F in (('M_I',MI),('M_II',MII),('M_III',MIII)):
    for k in range(1,8):
        rows,n=F(k); print(nm,'k',k,'cols',n,'C1P',c1p(rows,range(n)),'every 1-col deletion C1P',all(c1p(rows,[c for c in range(n) if c!=x]) for x in range(n)),'every 1-row deletion C1P',all(c1p(rows[:i]+rows[i+1:],range(n)) for i in range(len(rows))))
print('star r, hub c: (t_a,t_v)',[(r,mincol([{0,i} for i in range(1,r+1)],list(range(r+1))),minrow([{0,i} for i in range(1,r+1)],range(r+1))) for r in range(3,8)])
def pr(m):
    n=3*m; return [{i,i+1} for i in range(n-1)]+[set(range(0,n,3))],n
print('path + one bad row: (cols,t_a,t_v)',[(pr(m)[1],mincol(pr(m)[0],list(range(pr(m)[1]))),minrow(pr(m)[0],range(pr(m)[1]))) for m in range(2,5)])
# survey Example 3
ex=[{1,2},{2,3},{3,4},{1,3},{1,4}]
print('Survey Ex3: del a1 SP?',c1p(ex,[2,3,4]),' del v4,v5 SP?',c1p(ex[:3],[1,2,3,4]),'t_a',mincol(ex,[1,2,3,4]),'t_v',minrow(ex,[1,2,3,4]))
# OPVD <-> COS-C: single-clique layers. order-preserving iff exists RE-order s.t. each layer (clique R + isolated) has interval rep with RE in that order
def layer_ok(order,R):
    # existence of left endpoints: interval rep with right endpoints 1..n; edge(u,w),u<w iff left(w)<=pos(u). choose left(w) integer in 1..pos(w)
    pos={v:i+1 for i,v in enumerate(order)}
    for w in order:
        nb=[pos[u] for u in order if pos[u]<pos[w] and u in R and w in R]
        non=[pos[u] for u in order if pos[u]<pos[w] and not(u in R and w in R)]
        if nb and non and max(non)>min(nb): return False
    return True
bad=0;tot=0
for _ in range(1500):
    n=rng.randint(3,6);rows=[frozenset(c for c in range(n) if rng.random()<.5) for _ in range(rng.randint(1,5))]
    op=any(all(layer_ok(p,R) for R in rows) for p in permutations(range(n)))
    # vertex deletion in layers = column deletion
    tot+=1;bad+= op!=c1p(rows,range(n))
print('OPVD/C1P equivalence mismatches',bad,'/',tot)
