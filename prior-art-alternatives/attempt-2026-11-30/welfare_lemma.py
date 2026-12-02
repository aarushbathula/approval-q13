"""Target the stronger proposed lemma: maximizing welfare among priceable
committees yields a PO committee. This is a bounded falsification attempt.

For each selected non-PO W, impose W's priceability primal, and for every PO V
require either a known exact priceability-rejection ray or strictly less welfare
than W. A candidate is accepted only by full exact all-committee analysis.
"""
import json
import time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from exact import committees, matrix, analyze

start = time.monotonic()
attempts = 0
for line in Path('synthesis.jsonl').read_text().splitlines():
    meta = json.loads(line)
    if 'name' not in meta: continue
    ts, m, k, name = meta['types'], meta['m'], meta['k'], meta['name']
    L = len(ts)
    ws = committees(m, k)
    po = meta['po']
    nonpo = [w for w in ws if w not in po]
    rays = json.loads(Path(name + '_rays.json').read_text())
    for w in nonpo[:2]:
        if attempts >= 12 or time.monotonic() - start > 40: break
        attempts += 1
        A, _, B, edges, _ = matrix(ts, [1]*L, m, w)
        cuts = []
        for v in po:
            uv = [bin(a & v).count('1') - bin(a & w).count('1') for a in ts]
            scale = max(abs(z) for z in uv)
            cuts.append((v, [F(z, scale) for z in uv]))
            cuts += [(v, list(map(F, r['h']))) for r in rays if r['w'] == v]
        P = len(A[0])
        D = L + P + 1 + len(cuts)
        delta = L + P
        lower_bounds = np.r_[np.ones(L), np.zeros(P+1+len(cuts))]
        upper_bounds = np.r_[np.full(L,100), np.full(P,300), 1, np.ones(len(cuts))]
        rows, lower, upper = [], [], []
        row = np.zeros(D); row[:L] = 1
        rows.append(row); lower.append(0); upper.append(300)
        for ar, br in zip(A, B):
            row = np.zeros(D); row[:L] = [-z for z in br]; row[L:L+P] = ar
            rows.append(row); lower.append(-np.inf); upper.append(0)
        for j, (v, h) in enumerate(cuts):
            row = np.zeros(D); row[:L] = list(map(float,h)); row[delta]=1; row[delta+1+j]=301
            rows.append(row); lower.append(-np.inf); upper.append(301)
        for v in po:
            row = np.zeros(D)
            for j, (u,h) in enumerate(cuts):
                if u==v: row[delta+1+j]=1
            rows.append(row); lower.append(1); upper.append(np.inf)
        obj=np.zeros(D);obj[delta]=-1
        result=milp(obj,integrality=np.r_[np.ones(L),np.zeros(P+1),np.ones(len(cuts))],
                    bounds=Bounds(lower_bounds,upper_bounds),
                    constraints=LinearConstraint(np.array(rows),lower,upper),
                    options={'time_limit':2.0,'mip_rel_gap':0.0})
        record={'skeleton':name,'nonpo_w':w,'status':int(result.status),'message':result.message}
        if result.x is not None:
            counts=[round(x) for x in result.x[:L]]
            record.update(counts=counts,float_margin=float(result.x[delta]))
            if result.x[delta] > 1e-7:
                z=analyze(name+'_welfare',ts,counts,m,k)
                # All statuses below have exact rational certificates.
                scored=[(sum(n*u for n,u in zip(counts,r['utilities'])),not r['dominators'])
                        for r in z['committees'] if r['kind']=='price']
                best=max(s for s,po_flag in scored)
                record['exact_all_welfare_maximizers_nonpo']=not any(po_flag and s==best for s,po_flag in scored)
                Path(name+'_welfare_candidate.json').write_text(json.dumps(z,indent=2))
                if record['exact_all_welfare_maximizers_nonpo']:
                    print(json.dumps(record),flush=True);raise SystemExit
        print(json.dumps(record),flush=True)
    if attempts>=12 or time.monotonic()-start>40:break
print(json.dumps({'attempts':attempts,'seconds':time.monotonic()-start,'lemma_counterexample_found':False}),flush=True)
