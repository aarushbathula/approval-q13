"""Non-vacuous clone-proximity test on every optimal unoriented axis."""
import itertools
import json
import time
import numpy as np
from core import geometry, axis_costs, best

start = time.time()
R = ("VD", "MF", "BC", "MS", "FT", "H")
counts = {r: 0 for r in R}
trials = {r: 0 for r in R}
witnesses = {r: None for r in R}
tested = 0
between_cache = {}

def between_masks(m):
    if m not in between_cache:
        axes = geometry(m)[0]
        pos = np.argsort(axes, axis=1)
        between_cache[m] = np.array([[
            sum(1 << int(c) for c in ax[min(pos[i, a], pos[i, b]) + 1:max(pos[i, a], pos[i, b])])
            for a in range(m) for b in range(a + 1, m)] for i, ax in enumerate(axes)], dtype=np.int16)
    return between_cache[m]

def violation(X, ax):
    m = X.shape[1]
    for a in range(m):
        for ap in range(a + 1, m):
            if not np.array_equal(X[:, a], X[:, ap]) or not X[:, a].any():
                continue
            i, j = sorted((int(np.where(ax == a)[0][0]), int(np.where(ax == ap)[0][0])))
            for c in ax[i + 1:j]:
                if np.any((X[:, a] == 1) & (X[:, c] == 0)):
                    return (a, ap, int(c))
    return None

def check(X, source):
    global tested
    if len(X) == 0:
        return
    tested += 1
    m = X.shape[1]
    axes = geometry(m)[0]
    pairs = list(itertools.combinations(range(m), 2))
    bad = np.zeros(len(axes), dtype=bool)
    masks = between_masks(m)
    for pi, (a, ap) in enumerate(pairs):
        if not np.array_equal(X[:, a], X[:, ap]) or not X[:, a].any(): continue
        forbidden = sum(1 << c for c in range(m) if np.any((X[:, a] == 1) & (X[:, c] == 0)))
        bad |= (masks[:, pi] & forbidden) != 0
    costs = axis_costs(X)
    for ri, rule in enumerate(R):
        trials[rule] += 1
        opts = best(costs[ri])
        match = opts[bad[opts]]
        if len(match):
                idx = int(match[0])
                v = violation(X, axes[idx])
                assert v is not None
                counts[rule] += 1
                w = {"X": X.tolist(), "axis": axes[idx].tolist(), "pair_between": v,
                     "cost": float(costs[ri, idx]), "source": source}
                old = witnesses[rule]
                key = (X.shape[1], len(X), int(X.sum()), tuple(map(tuple, X.tolist())))
                if old is None or key < (len(old["axis"]), len(old["X"]),
                                          sum(map(sum, old["X"])), tuple(map(tuple, old["X"]))):
                    witnesses[rule] = w

# Exhaust all nonempty ballot multisets for m <= 4, n <= 5.
for m in (3, 4):
    patterns = np.array([[(b >> j) & 1 for j in range(m)] for b in range(1, 1 << m)], dtype=np.int8)
    for n in (1, 2, 3, 4, 5):
        for ids in itertools.combinations_with_replacement(range(len(patterns)), n):
            check(patterns[list(ids)], f"exhaustive m={m} n={n}")

# Exhaust reduced four-candidate profiles, duplicate each column, m=5, n <= 4.
patterns = np.array([[(b >> j) & 1 for j in range(4)] for b in range(1, 16)], dtype=np.int8)
for n in (1, 2, 3, 4):
    for ids in itertools.combinations_with_replacement(range(15), n):
        P = patterns[list(ids)]
        for a in range(4):
            check(np.column_stack((P, P[:, a])), f"exhaustive cloned m=5 n={n}")

# Independent fresh stream, exactly 100,000 five-candidate profiles with a clone pair.
rng = np.random.default_rng(2026113017)
for _ in range(100_000):
    n = int(rng.integers(2, 9))
    P = (rng.random((n, 4)) < rng.choice([.25, .4, .5, .6, .75])).astype(np.int8)
    P = P[P.sum(1) > 0]
    if len(P) == 0:
        # Keep the prescribed count by a one-voter nonempty fallback.
        P = np.array([[1, 0, 0, 0]], dtype=np.int8)
    eligible = np.flatnonzero(P.sum(0) > 0)
    a = int(rng.choice(eligible))
    X = np.column_stack((P, P[:, a]))
    check(X, "random m=5")

result = {"tested": tested, "trials": trials, "violations": counts,
          "witnesses": witnesses, "runtime_seconds": time.time() - start,
          "random_seed": 2026113017}
with open("s3/clone.json", "w") as f:
    json.dump(result, f, indent=2)
print(json.dumps({k: result[k] for k in ("tested", "violations", "runtime_seconds")}))
for rule in R:
    print(rule, witnesses[rule])
