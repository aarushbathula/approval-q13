"""Read-only reproduction of pca.py's 16 settings and sensitivity checks."""
import json
import time
import numpy as np
from core import gen_m1, geometry, axis_costs, best, axis_errors, error_scores, spectral_scores

start = time.time()
rng = np.random.default_rng(424242)
axes = geometry(7)[0]
ae = axis_errors(axes)
rows = []
for n in (100, 1000):
    for spread in (0, .6, 1.2, 2):
        for slope in (10, 6):
            records = []
            for _ in range(200):
                X = gen_m1(rng, n, spread, slope)
                costs = axis_costs(X)
                sp = spectral_scores(X)
                sm = spectral_scores(X, empty_mean=True)
                old = {}
                exact = {}
                new = {}
                for name, score in sp.items():
                    d = sum(score[i] > score[j] for i in range(7) for j in range(i + 1, 7))
                    old[name] = min(d, 21 - d)
                    exact[name] = error_scores(score, range(7), tie_atol=0)
                    new[name] = error_scores(score, range(7))
                for name, score in sm.items():
                    new[name + "_mean"] = error_scores(score, range(7))
                records.append({"old": old, "exact": exact, "new": new,
                                "empty": int(np.any(X.sum(0) == 0))})
            affected = [r for r in records if r["empty"]]
            row = {"n": n, "spread": spread, "slope": slope, "total": len(records), "empty": len(affected)}
            for name in ("PCAcov", "PCAcor", "CA"):
                row[name] = {
                    "old": float(np.mean([r["old"][name] for r in records])),
                    "exact": float(np.mean([r["exact"][name] for r in records])),
                    "tie": float(np.mean([r["new"][name] for r in records])),
                    "excluded": float(np.mean([r["new"][name] for r in records if not r["empty"]])),
                    "empty_at_mean": float(np.mean([r["new"][name + "_mean"] for r in records])),
                }
            rows.append(row)

# Relabel the observed candidate columns and carry the known truth through the permutation.
def relabel(X, seed=12, repeats=100):
    rng = np.random.default_rng(seed)
    reference = {k: error_scores(v, range(X.shape[1])) for k, v in spectral_scores(X).items()}
    changes = {k: 0 for k in reference}
    for _ in range(repeats):
        perm = rng.permutation(X.shape[1])
        truth = np.argsort(perm)
        scores = spectral_scores(X[:, perm])
        for k in reference:
            changes[k] += abs(error_scores(scores[k], truth) - reference[k]) > 1e-8
    return {"reference": reference, "changes": changes, "repeats": repeats}

rng2 = np.random.default_rng(2244)
full = (rng2.random((211, 7)) < rng2.uniform(.2, .8, 7)).astype(np.int8)
full = full[full.sum(1) > 0]
complete = np.array([[(b >> j) & 1 for j in range(7)] for b in range(1, 128)], dtype=np.int8)
# Symmetric candidates create score differences at machine precision.
degenerate = np.repeat(complete, 2, axis=0)
degenerate = np.vstack((degenerate, complete[[0]]))
result = {"settings": rows, "relabel_full_rank": relabel(full),
          "relabel_near_degenerate": relabel(degenerate), "runtime_seconds": time.time() - start}
with open("s3/pca-audit.json", "w") as f:
    json.dump(result, f, indent=2)
print("audit", round(result["runtime_seconds"], 2), "seconds")
print("settings with empty columns", [(r["n"], r["spread"], r["slope"], r["empty"]) for r in rows if r["empty"]])
print("relabel", result["relabel_full_rank"], result["relabel_near_degenerate"])
