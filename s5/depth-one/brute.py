"""Independent labelled-voter enumeration; no imports from the SMT encoding."""
from itertools import combinations

def evaluate(ballots,m,k,defn,mutant=None):
    cs=[frozenset(c) for c in combinations(range(m),k)]
    voters=[frozenset(c for c in range(m) if b>>c&1) for b in ballots]
    def jr(vs):
        good=[]
        for w in cs:
            ok=True
            for c in set(range(m))-w:
                s=sum(c in d and not (d&w) for d in vs)
                if (k*s>len(vs) if mutant=='strict' else k*s>=len(vs)):
                    ok=False; break
            if ok: good.append(w)
        return good
    current=jr(voters); required=set()
    for i,b in enumerate(voters):
        for size in range(1,len(b)+1):
            for yy in combinations(sorted(b),size):
                y=set(yy); vs=voters[:]; vs[i]=b-y
                prev=jr(voters if mutant=='use-x' else vs)
                assert prev
                common=set.intersection(*(set(w) for w in prev))
                if y<=common:
                    required.update(y)
                    if defn=='book' and mutant!='drop-f': required.update(b&common)
    if mutant=='drop-disjuncts': required=set()
    mask=lambda w:sum(1<<c for c in w)
    return [mask(w) for w in current],[mask(w) for w in current if required<=w]
