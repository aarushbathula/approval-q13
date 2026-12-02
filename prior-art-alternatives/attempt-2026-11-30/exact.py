"""Certificate producer. Floating LPs propose witnesses; Fraction checks decide.

Uses original Peters--Skowron unit voter budgets and common winner price q.
Identical ballots are aggregated: payments are totals for the ballot type.
All matrices are integral before the choice of multiplicities.
"""
from fractions import Fraction as F
from itertools import combinations
import json
import numpy as np
from scipy.optimize import linprog


def committees(m, k):
    return [sum(1 << c for c in cc) for cc in combinations(range(m), k)]


def matrix(types, counts, m, w):
    edges = [(t, c) for t, a in enumerate(types) for c in range(m)
             if (a & w) >> c & 1]
    d = len(edges) + 1  # coordinate zero is q
    A, B, labels = [], [], []
    def add(row, rhs, label):
        A.append(row); B.append(rhs); labels.append(label)
    for t in range(len(types)):
        row = [0] * d
        for e, (s, c) in enumerate(edges, 1):
            if s == t: row[e] = 1
        rhs = [int(s == t) for s in range(len(types))]
        add(row, rhs, ['budget', t])
    for c in range(m):
        if w >> c & 1:
            row = [-1] + [int(j == c) for t, j in edges]
            add(row, [0] * len(types), ['winner+', c])
            add([-x for x in row], [0] * len(types), ['winner-', c])
        else:
            row = [-1] + [-int(types[t] >> c & 1) for t, j in edges]
            rhs = [-int(a >> c & 1) for a in types]
            add(row, rhs, ['loser', c])
    b = [sum(F(z) * v for z, v in zip(row, counts)) for row in B]
    return A, b, B, edges, labels


def rational(v):
    return [F(float(z)).limit_denominator(10**8) for z in v]


def feasible(A, b, x):
    return all(z >= 0 for z in x) and all(
        sum(a * z for a, z in zip(row, x)) <= rhs for row, rhs in zip(A, b))


def farkas(A, b, y):
    return all(z >= 0 for z in y) and all(
        sum(y[i] * A[i][j] for i in range(len(A))) >= 0
        for j in range(len(A[0]))) and sum(z * rhs for z, rhs in zip(y, b)) < 0


def solve(types, counts, m, w):
    A, b, B, edges, labels = matrix(types, counts, m, w)
    af, bf = np.array(A, dtype=float), np.array(b, dtype=float)
    result = linprog(np.zeros(len(A[0])), A_ub=af, b_ub=bf, method='highs')
    if result.success:
        x = rational(result.x)
        if not feasible(A, b, x):
            from sympy.solvers.simplex import linprog as exact_lp
            _, sx = exact_lp([0] * len(A[0]), A, b)
            x = [F(z) for z in sx]
        assert feasible(A, b, x) and x[0] > 0
        return {'kind': 'price', 'x': list(map(str, x))}
    # y>=0, A^T y>=0, b^T y<=-1 is an exact Farkas witness.
    dual = linprog(np.ones(len(A)), A_ub=np.vstack([-af.T, bf]),
                   b_ub=np.r_[np.zeros(len(A[0])), -1], method='highs')
    if not dual.success:
        raise RuntimeError(('no certificate', result.message, dual.message))
    y = rational(dual.x)
    assert farkas(A, b, y), 'floating result was not rationally certified'
    return {'kind': 'infeasible', 'y': list(map(str, y))}


def analyze(name, types, counts, m, k):
    ws = committees(m, k)
    U = {w: [bin(a & w).count('1') for a in types] for w in ws}
    rows = []
    for w in ws:
        dominators = [v for v in ws if U[v] != U[w] and
                      all(x >= y for x, y in zip(U[v], U[w]))]
        rows.append({'w': w, 'utilities': U[w], 'dominators': dominators,
                     **solve(types, counts, m, w)})
    return {'name': name, 'types': types, 'counts': counts, 'm': m, 'k': k,
            'committees': rows}


if __name__ == '__main__':
    # candidate bits a=1,b=2,c=4,d=8
    instances = [
        ('dominance_trap_13', [5, 13, 9, 6, 10], [1, 1, 4, 1, 6], 4, 2),
        ('bgp_example_D1', [3, 5, 8], [5, 5, 3], 4, 2),
        ('book_A9_control', [5, 13, 9, 10, 6], [2, 1, 1, 1, 3], 4, 2),
    ]
    for args in instances:
        z = analyze(*args)
        with open(args[0] + '.json', 'w') as f: json.dump(z, f, indent=2)
        print(json.dumps({'name': args[0], 'committees': len(z['committees']),
              'priceable': sum(r['kind'] == 'price' for r in z['committees']),
              'po': sum(not r['dominators'] for r in z['committees']),
              'both': [r['w'] for r in z['committees'] if not r['dominators'] and r['kind'] == 'price']}), flush=True)
    # A zero-margin MILP incumbent is not a counterexample. Still certify every
    # committee independently so that the numerical near miss is reviewable.
    log = __import__('pathlib').Path('synthesis.jsonl')
    if log.exists():
        for line in log.read_text().splitlines():
            row = json.loads(line)
            if 'candidate_counts' not in row: continue
            z = analyze(row['name'] + '_incumbent', row['types'], row['candidate_counts'], row['m'], row['k'])
            with open(z['name'] + '.json', 'w') as f: json.dump(z, f, indent=2)
            print(json.dumps({'name': z['name'], 'committees': len(z['committees']),
                  'both': [r['w'] for r in z['committees'] if not r['dominators'] and r['kind'] == 'price']}), flush=True)
