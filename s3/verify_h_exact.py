"""Exact-fraction check of the reported H clone-proximity witness."""
import itertools
import json
from fractions import Fraction

record = json.load(open("s3/clone.json"))["witnesses"]["H"]
X = record["X"]
m = len(X[0]); n = len(X)
p = [Fraction(sum(row[c] for row in X), n) for c in range(m)]

def bad(axis):
    for a, ap in itertools.combinations(range(m), 2):
        if any(row[a] for row in X) and all(row[a] == row[ap] for row in X):
            i, j = sorted((axis.index(a), axis.index(ap)))
            if any(any(row[a] and not row[c] for row in X) for c in axis[i + 1:j]):
                return True
    return False

out = []
for ax in itertools.permutations(range(m)):
    if ax[0] > ax[-1]: continue
    triples = list(itertools.combinations(range(m), 3))
    observed = sum(row[ax[h]] * (1 - row[ax[l]]) * row[ax[k]]
                   for row in X for h, l, k in triples)
    expected = sum(n * p[ax[h]] * (1 - p[ax[l]]) * p[ax[k]]
                   for h, l, k in triples)
    ratio = Fraction(observed, 1) / expected if expected else Fraction(0)
    out.append((ratio, list(ax), bad(list(ax))))
minimum = min(v[0] for v in out)
optimal = [v for v in out if v[0] == minimum]
assert minimum == Fraction(9, 8) and len(optimal) == 6
assert all(v[2] for v in optimal)
result = {"ratio": "9/8", "optimal_axes": [v[1] for v in optimal],
          "all_optimal_axes_violate": True, "axes_checked": len(out)}
with open("s3/h-exact.json", "w") as f: json.dump(result, f, indent=2)
print(json.dumps(result))
