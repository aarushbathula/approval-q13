"""Direct full-profile validation of all six costs on 1,000 random cases."""
import itertools
import json
import time
import numpy as np
from core import geometry, axis_costs, brute_cost

start = time.time()
rng = np.random.default_rng(2026113005)
for i in range(1000):
    m = int(rng.integers(3, 8))
    X = rng.integers(0, 2, (int(rng.integers(1, 10)), m), dtype=np.int8)
    X = X[X.sum(1) > 0]
    if not len(X): X = np.eye(m, dtype=np.int8)[:1]
    axes = geometry(m)[0]
    ai = int(rng.integers(len(axes)))
    ax = axes[ai]
    actual = axis_costs(X)[:, ai]
    direct = np.sum([brute_cost(row, ax) for row in X], axis=0)
    assert np.array_equal(actual[:5], direct)
    p = X.mean(axis=0)
    expected = sum(len(X) * p[ax[h]] * (1 - p[ax[l]]) * p[ax[k]]
                   for h, l, k in itertools.combinations(range(m), 3))
    h = direct[4] / expected if expected > 1e-12 else 0.0
    assert abs(actual[5] - h) < 1e-9
result = {"cases": 1000, "seed": 2026113005, "m_range": [3, 7],
          "all_six_passed": True, "runtime_seconds": time.time() - start}
with open("s3/validation.json", "w") as f: json.dump(result, f, indent=2)
print(json.dumps(result))
