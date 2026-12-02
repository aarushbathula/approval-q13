"""Recheck reported clone witnesses by direct ballot and axis enumeration."""
import json
import itertools
import numpy as np
from core import geometry, brute_cost

src = json.load(open("s3/clone.json"))
verified = {}
for ri, rule in enumerate(("VD", "MF", "BC", "MS", "FT", "H")):
    w = src["witnesses"][rule]
    if w is None:
        verified[rule] = None
        continue
    X = np.array(w["X"], dtype=np.int8)
    m = X.shape[1]
    axes = geometry(m)[0]
    p = X.mean(axis=0)
    vals = []
    for ax in axes:
        raw = sum(brute_cost(row, ax)[ri] for row in X) if ri < 5 else sum(brute_cost(row, ax)[4] for row in X)
        if ri == 5:
            expected = sum(len(X) * p[ax[x]] * (1 - p[ax[z]]) * p[ax[y]]
                           for x, z, y in itertools.combinations(range(m), 3))
            val = raw / expected if expected > 1e-12 else 0.0
        else:
            val = raw
        vals.append(val)
    idx = next(i for i, ax in enumerate(axes) if ax.tolist() == w["axis"])
    assert abs(vals[idx] - min(vals)) < 1e-9
    a, ap, c = w["pair_between"]
    assert np.array_equal(X[:, a], X[:, ap])
    assert any(X[:, a] & (1 - X[:, c]))
    i, j = sorted((w["axis"].index(a), w["axis"].index(ap)))
    assert c in w["axis"][i + 1:j]
    verified[rule] = {"cost": float(vals[idx]), "minimum": float(min(vals)),
                      "n_optimal": int(sum(abs(v - min(vals)) < 1e-9 for v in vals))}
with open("s3/witness-check.json", "w") as f: json.dump(verified, f, indent=2)
print(json.dumps(verified))
