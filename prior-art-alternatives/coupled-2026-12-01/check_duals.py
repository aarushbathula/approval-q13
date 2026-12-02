"""Replay the universal necessary inequalities without importing the producer.

If lambda, winner+/-, eta are the saved row multipliers, the coefficient
of a type's count is lambda_t - sum_{loser c in type t} eta_c.
All coefficients of the nonnegative primal variables must be nonnegative.
"""
from fractions import Fraction as Q
from pathlib import Path
import json

total = 0
for line in Path('dual-meta.jsonl').read_text().splitlines():
    meta = json.loads(line)
    if 'name' not in meta: continue
    ballots, m = meta['types'], meta['m']
    rays = json.loads(Path(meta['name'] + '_rays.json').read_text())
    for ray in rays:
        w = ray['w']
        y = list(map(Q, ray['y']))
        assert min(y) >= 0
        lam = y[:len(ballots)]
        pos, neg, eta = {}, {}, {}
        j = len(ballots)
        for c in range(m):
            if w & (1 << c):
                pos[c], neg[c] = y[j:j+2]; j += 2
            else: eta[c] = y[j]; j += 1
        assert j == len(y)
        qcoef = sum(neg.values()) - sum(pos.values()) - sum(eta.values())
        assert qcoef >= 0
        rhs = []
        for t, a in enumerate(ballots):
            h = lam[t] - sum(z for c, z in eta.items() if a & (1 << c))
            rhs.append(h)
            for c in pos:
                if a & (1 << c): assert h + pos[c] - neg[c] >= 0
        scale = max(abs(x) for x in rhs)
        assert scale > 0
        assert list(map(Q, ray['h'])) == [x / scale for x in rhs]
        total += 1
    print(json.dumps({'name': meta['name'], 'universal_rays_verified': len(rays)}))
print(json.dumps({'total_universal_rays_verified': total}))
