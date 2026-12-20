"""Independent direct SMT-LIB encoding, no sel/f and no Encoding A imports."""
from itertools import combinations

def write_b(m,k,defn,path):
    committees=[set(c) for c in combinations(range(m),k)]
    ballots=[set(c for c in range(m) if d>>c&1) for d in range(2**m)]
    def AND(xs): return xs[0] if len(xs)==1 else ('(and '+ ' '.join(xs)+')' if xs else 'true')
    def OR(xs): return xs[0] if len(xs)==1 else ('(or '+ ' '.join(xs)+')' if xs else 'false')
    def SUM(xs): return xs[0] if len(xs)==1 else ('(+ '+ ' '.join(xs)+')' if xs else '0')
    def bad(w,b=None,t=None):
        cond=[]
        for c in set(range(m))-w:
            terms=['q'+str(i) for i,d in enumerate(ballots) if c in d and d.isdisjoint(w)]
            delta=0 if b is None else int(c in t and t.isdisjoint(w))-int(c in b and b.isdisjoint(w))
            if delta: terms.append('(- 1)' if delta < 0 else '1')
            cond.append('(>= (* '+str(k)+' '+SUM(terms)+') total)')
        return OR(cond)
    lines=['(set-logic QF_LIA)']
    for d in range(2**m): lines+=['(declare-const q'+str(d)+' Int)','(assert (>= q'+str(d)+' 0))']
    lines+=['(define-fun total () Int '+SUM(['q'+str(d) for d in range(2**m)])+')','(assert (>= total 1))']
    excluded=[[] for _ in committees]
    event=0
    for bi,b in enumerate(ballots):
        for size in range(1,len(b)+1):
            for yy in combinations(sorted(b),size):
                y=set(yy); t=b-y
                vnames=[]
                for j,w in enumerate(committees):
                    name=f'v{event}_{j}'; vnames.append(name)
                    lines.append('(define-fun '+name+' () Bool '+bad(w,b,t)+')')
                force_y=AND(['(>= q'+str(bi)+' 1)']+[vnames[j] for j,w in enumerate(committees) if not y<=w])
                name='e'+str(event); lines.append('(define-fun '+name+' () Bool '+force_y+')')
                for j,w in enumerate(committees):
                    if not y<=w: excluded[j].append(name)
                    if defn=='book':
                        for c in b-y-w:
                            excluded[j].append(AND([name]+[vnames[h] for h,u in enumerate(committees) if c not in u]))
                event+=1
    for j,w in enumerate(committees): lines.append('(assert '+OR([bad(w)]+excluded[j])+')')
    lines.append('(check-sat)'); path.write_text('\n'.join(lines)+'\n')
