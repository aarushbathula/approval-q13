"""Independent exact replay: standard library only; no producer or LP imports.

Reconstructs each inequality from its economic meaning in a separate layout.
Checks every committee's complete dominance list, and either payments or Farkas.
"""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import sys


def check(path):
    data = json.loads(Path(path).read_text())
    m, k = data['m'], data['k']
    ballots, counts = data['types'], list(map(Q, data['counts']))
    assert len(set(ballots)) == len(ballots) and all(n > 0 for n in counts)
    assert all(any(a & (1 << c) for a in ballots) for c in range(m))
    ws = {sum(1 << j for j in group) for group in combinations(range(m), k)}
    assert len(data['committees']) == len(ws)
    assert {row['w'] for row in data['committees']} == ws
    po_price = []
    for row in data['committees']:
        w = row['w']
        def utility(v): return [sum(bool(a & (1 << c)) for c in range(m) if v & (1 << c)) for a in ballots]
        u = utility(w)
        dom = sorted(v for v in ws if all(a >= b for a, b in zip(utility(v), u)) and utility(v) != u)
        assert row['utilities'] == u and sorted(row['dominators']) == dom
        es = [(i, c) for i, a in enumerate(ballots) for c in range(m) if a & w & (1 << c)]
        if row['kind'] == 'price':
            x = list(map(Q, row['x']))
            assert len(x) == 1 + len(es) and x[0] > 0 and all(t >= 0 for t in x)
            price = x[0]
            spent = [sum(x[j + 1] for j, (i, c) in enumerate(es) if i == t) for t in range(len(ballots))]
            assert all(s <= n for s, n in zip(spent, counts))
            for c in range(m):
                if w & (1 << c):
                    assert sum(x[j + 1] for j, (i, d) in enumerate(es) if d == c) == price
                else:
                    assert sum(n - s for a, n, s in zip(ballots, counts, spent) if a & (1 << c)) <= price
            if not dom: po_price.append(w)
        else:
            assert row['kind'] == 'infeasible'
            # Combine: each type's spend<=count; winner receipts=q in
            # both directions; loser supporters' reserves<=q.
            constraints = []
            for t, n in enumerate(counts):
                constraints.append(([Q(0)] + [Q(i == t) for i, c in es], n))
            for c in range(m):
                if w & (1 << c):
                    r = [Q(-1)] + [Q(d == c) for i, d in es]
                    constraints.extend([(r, Q(0)), ([-v for v in r], Q(0))])
                else:
                    r = [Q(-1)] + [-Q(bool(ballots[i] & (1 << c))) for i, d in es]
                    rhs = -sum(n for n, a in zip(counts, ballots) if a & (1 << c))
                    constraints.append((r, rhs))
            multipliers = list(map(Q, row['y']))
            assert len(multipliers) == len(constraints) and all(v >= 0 for v in multipliers)
            combined = [sum(t * r[j] for t, (r, rhs) in zip(multipliers, constraints)) for j in range(1 + len(es))]
            bound = sum(t * rhs for t, (r, rhs) in zip(multipliers, constraints))
            assert min(combined) >= 0 and bound < 0
    print(json.dumps({'file': str(path), 'committees_certified': len(ws), 'po_priceable': sorted(po_price)}))


if __name__ == '__main__':
    for path in sys.argv[1:]: check(path)
