"""Bounded adversarial weight synthesis, not uniform profile sampling.

For each fixed positive ballot support, Pareto committees are fixed. Each exact
Farkas ray supplies a homogeneous necessary inequality h.counts >= 0 for one
committee's priceability. A MILP tries to violate at least one such inequality
for EVERY Pareto committee at once, using positive integer multiplicities.
Infeasible MILPs with a finite ray pool prove nothing about the full question.
"""
import json
import time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint
from exact import committees, matrix, rational, farkas, analyze


def skeletons():
    yield 'BGP', [3, 5, 8], 4, 2
    yield 'trap', [5, 13, 9, 6, 10], 4, 2
    for r in [2, 3]:
        grid = [(1 << i) | (1 << (r+j)) for i in range(r) for j in range(r)]
        for overlap in [0, 1, 2]:
            ts = grid[:]
            if overlap: ts.append(grid[0] | (1 << (r+1)))
            if overlap == 2: ts.append(grid[-1] | (1 << r))
            yield 'grid%d_overlap%d' % (r, overlap), ts, 2*r, r
    base = [9, 17, 33, 10, 18, 34, 12, 20, 36, 25]
    for k in [3, 4]:
        yield 'grid_anchor_k%d' % k, base + [64], 7, k
    # Common-candidate fork gadgets, linked through overlapping electorates.
    yield 'linked_forks', [3, 5, 8, 24, 40, 64, 17, 9], 7, 3
    yield 'linked_forks_k4', [3, 5, 8, 24, 40, 64, 17, 9], 7, 4
    for m, k in [(6, 3), (7, 3), (8, 4)]:
        edges = [(1 << i) | (1 << ((i+1) % m)) for i in range(m)]
        yield 'cycle%d' % m, edges, m, k
        yield 'cycle%d_chords' % m, edges + [7, 28, (1 << (m-1)) | 3], m, k


def run(name, types, m, k):
    start = time.monotonic()
    types = list(dict.fromkeys(types))
    L = len(types)
    ws = committees(m, k)
    U = {w: [bin(a & w).count('1') for a in types] for w in ws}
    po = [w for w in ws if not any(U[v] != U[w] and all(a >= b for a, b in zip(U[v], U[w])) for v in ws)]
    pools = {w: {} for w in po}
    calls = 0
    # Probe near vertices and at two-heavy-type directions. These weights target
    # underfunded winners / large reserve coalitions, not a uniform distribution.
    probes = [[1] * L]
    probes += [[100 if i == t else 1 for i in range(L)] for t in range(L)]
    probes += [[50 if i in (s, t) else 1 for i in range(L)] for s in range(L) for t in range(s+1, L)]
    for counts in probes:
        for w in po:
            A, b, B, _, _ = matrix(types, counts, m, w)
            af, bf = np.array(A, dtype=float), np.array(b, dtype=float)
            p = linprog(np.zeros(len(A[0])), A_ub=af, b_ub=bf, method='highs')
            calls += 1
            if p.success: continue
            d = linprog(np.ones(len(A)), A_ub=np.vstack([-af.T, bf]),
                        b_ub=np.r_[np.zeros(len(A[0])), -1], method='highs')
            assert d.success
            y = rational(d.x)
            if not farkas(A, b, y):
                # Discovery misses are explicitly counted; never called proofs.
                continue
            h = [sum(yy * B[i][t] for i, yy in enumerate(y)) for t in range(L)]
            scale = max(abs(z) for z in h)
            h = tuple(z / scale for z in h)
            pools[w][h] = list(map(str, y))
    missing = [w for w in po if not pools[w]]
    record = {'name': name, 'types': types, 'm': m, 'k': k, 'po': po,
              'probe_count': len(probes), 'primal_lp_calls': calls,
              'rays_per_po': {w: len(v) for w, v in pools.items()},
              'po_without_rejection_ray': missing}
    # Save exact rays and the multiplier that establishes each one universally.
    Path(name + '_rays.json').write_text(json.dumps([
        {'w': w, 'h': list(map(str, h)), 'y': y} for w in po for h, y in pools[w].items()
    ], indent=2))
    if missing:
        record['result'] = 'insufficient_ray_pool'
    else:
        rays = [(w, h) for w in po for h in pools[w]]
        D = L + 1 + len(rays)  # counts, common violation margin, selectors
        lo = np.r_[np.ones(L), 0, np.zeros(len(rays))]
        hi = np.r_[np.full(L, 100), 1, np.ones(len(rays))]
        rows, lower, upper = [], [], []
        # counts sum <= 300; no row's |h.counts| exceeds 300.
        row = np.zeros(D); row[:L] = 1
        rows.append(row); lower.append(0); upper.append(300)
        for j, (w, h) in enumerate(rays):
            # h.counts <= -delta + M(1-selector)
            row = np.zeros(D); row[:L] = list(map(float, h)); row[L] = 1
            row[L+1+j] = 301
            rows.append(row); lower.append(-np.inf); upper.append(301)
        for w in po:
            row = np.zeros(D)
            for j, (v, h) in enumerate(rays):
                if v == w: row[L+1+j] = 1
            rows.append(row); lower.append(1); upper.append(np.inf)
        objective = np.zeros(D); objective[L] = -1
        result = milp(objective, integrality=np.r_[np.ones(L), 0, np.ones(len(rays))],
                      bounds=Bounds(lo, hi), constraints=LinearConstraint(np.array(rows), lower, upper),
                      options={'time_limit': 3.0, 'mip_rel_gap': 0.0})
        record.update(milp_status=int(result.status), milp_message=result.message,
                      milp_variables=D, milp_constraints=len(rows))
        if result.x is not None:
            counts = [round(z) for z in result.x[:L]]
            exact_margins = {w: min(sum(a*b for a,b in zip(h,counts)) for h in pools[w]) for w in po}
            record.update(candidate_counts=counts, float_margin=float(result.x[L]),
                          exact_worst_margin=str(max(exact_margins.values())))
            if all(v < 0 for v in exact_margins.values()):
                data = analyze(name, types, counts, m, k)
                assert not any(not z['dominators'] and z['kind']=='price' for z in data['committees'])
                Path(name + '_COUNTEREXAMPLE.json').write_text(json.dumps(data, indent=2))
                record['result'] = 'EXACT_COUNTEREXAMPLE'
            else:
                record['result'] = 'no_joint_exact_rejection'
        else: record['result'] = 'no_milp_incumbent'
    record['seconds'] = time.monotonic() - start
    print(json.dumps(record), flush=True)
    return record


if __name__ == '__main__':
    start = time.monotonic()
    for args in skeletons():
        result = run(*args)
        if result['result'] == 'EXACT_COUNTEREXAMPLE': break
    print(json.dumps({'total_seconds': time.monotonic()-start}), flush=True)
