"""Bounded candidate-identification couplings of two five-type traps.

Discovery statuses are floating heuristics only. Retained instances are fully
enumerated and rationally certified with the existing producer, then replayed
by the independent checker. No random profiles or larger brute-force domains.
"""
import itertools
import json
from pathlib import Path
import sys
import time
import numpy as np
from scipy.optimize import linprog

OLD = Path(__file__).resolve().parents[1] / 'attempt-2026-11-30'
sys.path.insert(0, str(OLD))
from exact import committees, matrix, analyze
from check_certificates import check

LOCAL = [5, 13, 9, 6, 10]


def mapped(a, mapping):
    return sum(1 << mapping[c] for c in range(4) if a >> c & 1)


def models():
    yield 'disjoint', (4, 5, 6, 7)
    for x in range(4):
        for y in range(4):
            nxt = iter(range(4, 7))
            mp = tuple(x if j == y else next(nxt) for j in range(4))
            yield 'share_%s_%s' % ('abcd'[x], 'abcd'[y]), mp
    for name, glues in [
        ('cycle_a_d', {0:3, 3:0}), ('cycle_b_d', {1:3, 3:1}),
        ('cycle_c_d', {2:3, 3:2}), ('shared_rows', {0:0, 1:1}),
        ('shared_a_d', {0:0, 3:3}), ('crossed_rows', {0:1, 1:0}),
    ]:
        nxt = iter(range(4, 6))
        yield name, tuple(glues[j] if j in glues else next(nxt) for j in range(4))


def profile(mapping, pars):
    # pars=(s1,t1,s2,t2), each block has counts s,s,t,s,t+2s.
    raw = [mapped(a, tuple(range(4))) for a in LOCAL] + [mapped(a, mapping) for a in LOCAL]
    P = []
    for block in range(2):
        for a, b in [(1,0),(1,0),(0,1),(1,0),(2,1)]:
            row = [0]*4; row[2*block] = a; row[2*block+1] = b
            P.append(row)
    ts = sorted(set(raw))
    transform = [[sum(P[j][q] for j, a in enumerate(raw) if a == t) for q in range(4)] for t in ts]
    counts = [sum(a*b for a,b in zip(row, pars)) for row in transform]
    return ts, counts, transform


def setup(mapping, k):
    ts, _, transform = profile(mapping, (1,4,1,4))
    m = max(mapping)+1
    ws = committees(m,k)
    U = {w: tuple(bin(a&w).count('1') for a in ts) for w in ws}
    dom = {w:[v for v in ws if U[v] != U[w] and all(a>=b for a,b in zip(U[v],U[w]))] for w in ws}
    po = [w for w in ws if not dom[w]]
    systems = {}
    for w in po:
        A, _, B, _, _ = matrix(ts, [1]*len(ts), m, w)
        systems[w] = (np.array(A,dtype=float), np.array(B,dtype=float))
    escapes = {mapped(u,tuple(range(4))) | mapped(v,mapping) for u in [9,10] for v in [9,10]}
    escapes = sorted(w for w in escapes if bin(w).count('1')==k)
    return ts,m,ws,U,dom,po,systems,transform,escapes


def retain(record, prefix='retained'):
    path=Path(prefix+'_'+record['model']+'_k'+str(record['k'])+'.json')
    z=analyze(path.stem,record['types'],record['counts'],record['m'],record['k'])
    z['construction']={key:record[key] for key in ['mapping','parameters','model']}
    path.write_text(json.dumps(z,indent=2))
    check(path)
    both=[r['w'] for r in z['committees'] if not r['dominators'] and r['kind']=='price']
    print(json.dumps({'retained':str(path),'n':sum(z['counts']),'m':z['m'],'k':z['k'],
                      'committees':len(z['committees']),'both':both}),flush=True)
    return both


def main():
    start=time.monotonic(); records=[]; calls=0
    # Scale and asymmetry changes keep both local pieces within the proved family.
    pars_list=[(1,4,1,4),(1,4,2,8),(1,4,1,12),(1,12,1,4)]
    for name, mapping in models():
        for k in [3,4]:
            ts,m,ws,U,dom,po,systems,transform,escapes=setup(mapping,k)
            for pars in pars_list:
                _,counts,_=profile(mapping,pars)
                both=[]
                for w in po:
                    A,B=systems[w]
                    r=linprog(np.zeros(A.shape[1]),A_ub=A,b_ub=B@counts,method='highs')
                    calls+=1
                    if r.success:both.append(w)
                    elif r.status != 2:raise RuntimeError(r.message)
                record={'model':name,'mapping':mapping,'parameters':pars,'types':ts,'counts':counts,
                        'm':m,'k':k,'po_count':len(po),'float_both':both,'mapped_old_escapes':escapes,
                        'surviving_old_escapes':[w for w in escapes if w in both]}
                records.append(record)
                with Path('discovery.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
                if not both:
                    if not retain(record,'candidate'):
                        print(json.dumps({'EXACT_COUNTEREXAMPLE':record}),flush=True);return
            if time.monotonic()-start>90:break
        if time.monotonic()-start>90:break
    # Retain baseline plus a diverse handful of the strongest actual couplings.
    selected=[records[1]]
    ranked=sorted([r for r in records if r['model']!='disjoint'],
                  key=lambda r:(len(r['float_both']),len(r['surviving_old_escapes']),r['po_count']))
    used=set()
    for r in ranked:
        if r['model'] in used:continue
        selected.append(r);used.add(r['model'])
        if len(selected)==5:break
    # Include a literal two-way popular/row cycle if absent.
    cyc=next(r for r in records if r['model']=='cycle_a_d' and r['k']==4)
    if not any(r['model']=='cycle_a_d' and r['k']==4 for r in selected):selected.append(cyc)
    for record in selected:retain(record)
    print(json.dumps({'profiles':len(records),'lp_calls':calls,'seconds':time.monotonic()-start,
                      'minimum_float_joint':min(len(r['float_both']) for r in records),
                      'support_sizes':sorted(set(r['m'] for r in records))}),flush=True)


if __name__=='__main__':main()
