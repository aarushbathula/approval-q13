"""Candidate-label invariance audit for all methods."""
import json
import time
import numpy as np
from core import geometry, axis_costs, best, axis_errors, error_scores, spectral_scores, gen_m1

start = time.time()
rng = np.random.default_rng(2026113004)
full = (rng.random((211, 7)) < rng.uniform(.2, .8, 7)).astype(np.int8)
full = full[full.sum(1) > 0]
complete = np.array([[(b >> j) & 1 for j in range(7)] for b in range(1, 128)], dtype=np.int8)
near = np.vstack((np.repeat(complete, 2, axis=0), complete[[0]]))
realistic = gen_m1(rng, 100, 1.2, 10)
cases = {"full_rank": full, "near_degenerate": near, "model_draw": realistic}
axes = geometry(7)[0]
out = {}
for cname, X in cases.items():
    orig = axis_costs(X)
    orig_err = axis_errors(axes)
    org_avg = [float(orig_err[best(orig[j])].mean()) for j in range(6)]
    org_sp = {k: error_scores(v, range(7)) for k, v in spectral_scores(X).items()}
    org_sp_exact = {k: error_scores(v, range(7), tie_atol=0) for k, v in spectral_scores(X).items()}
    changes = {k: 0 for k in ("VD", "MF", "BC", "MS", "FT", "H", "CA", "PCAcov", "PCAcor")}
    exact_changes = {k: 0 for k in ("CA", "PCAcov", "PCAcor")}
    for _ in range(100):
        perm = rng.permutation(7)
        inverse = np.argsort(perm)
        Y = X[:, perm]
        c = axis_costs(Y)
        err = axis_errors(axes, inverse)
        for j, k in enumerate(("VD", "MF", "BC", "MS", "FT", "H")):
            changes[k] += int(abs(err[best(c[j])].mean() - org_avg[j]) > 1e-8)
        sp = spectral_scores(Y)
        for k in ("CA", "PCAcov", "PCAcor"):
            changes[k] += int(abs(error_scores(sp[k], inverse) - org_sp[k]) > 1e-8)
            exact_changes[k] += int(abs(error_scores(sp[k], inverse, tie_atol=0) - org_sp_exact[k]) > 1e-8)
    out[cname] = {"tolerant": changes, "exact": exact_changes}
result = {"relabels_per_case": 100, "changes": out, "seed": 2026113004,
          "runtime_seconds": time.time() - start}
with open("s3/relabel.json", "w") as f: json.dump(result, f, indent=2)
print(json.dumps(result))
