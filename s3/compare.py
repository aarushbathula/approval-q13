"""Prompt-specified S3 simulation and paired inference, using independent costs."""
import csv
import itertools
import json
import time
import numpy as np
from scipy import stats
from core import (geometry, axis_costs, brute_cost, best, axis_errors,
                  error_scores, spectral_scores, gen_m1, gen_m2)

start = time.time()
seed_check, seed_profiles, seed_pick = 2026113001, 2026113002, 2026113003
rng = np.random.default_rng(seed_check)
axes, _, lookup, _ = geometry(7)
checks = 0
for _ in range(1000):
    ballot = rng.integers(0, 2, 7, dtype=np.int8)
    if not ballot.any(): ballot[0] = 1
    ai = int(rng.integers(len(axes)))
    bi = int(ballot @ (1 << np.arange(7))) - 1
    assert tuple(lookup[:, bi, ai]) == brute_cost(ballot, axes[ai])
    # The fifth component is an independent sum over actual voter triples.
    X = rng.integers(0, 2, (int(rng.integers(1, 9)), 7), dtype=np.int8)
    X = X[X.sum(1) > 0]
    if len(X):
        ft = sum(int(row[axes[ai, i]] and not row[axes[ai, j]] and row[axes[ai, k]])
                 for row in X for i, j, k in itertools.combinations(range(7), 3))
        assert ft == axis_costs(X)[4, ai]
    checks += 1
check_seconds = time.time() - start

settings = []
for n in (100, 1000):
    for spread in (0, .6, 1.2, 2):
        for slope in (10, 6):
            settings.append(("M1", f"n={n};spread={spread};slope={slope}",
                             lambda rng, n=n, spread=spread, slope=slope: gen_m1(rng, n, spread, slope)))
for name in ("euclid_0.02", "euclid_0.1", "euclid_0.2", "logit", "valence"):
    settings.append(("M2", name, lambda rng, name=name: gen_m2(rng, name)))
for voter in ("normal", "bimodal"):
    for spread in (0, .6, 1.2, 2):
        for slope in (10, 6):
            settings.append(("M3", f"voter={voter};n=1000;spread={spread};slope={slope}",
                             lambda rng, spread=spread, slope=slope, voter=voter:
                             gen_m1(rng, 1000, spread, slope, voter=voter)))

names = ("VD", "MF", "BC", "MS", "FT", "H", "CA", "PCAcov", "PCAcor", "Random")
axis_err = axis_errors(axes)
gen_rng = np.random.default_rng(seed_profiles)
pick_rng = np.random.default_rng(seed_pick)

def picked_spectral_error(score):
    """Pick one order uniformly within each numerical tie group."""
    order = np.argsort(score, kind="stable")
    picked = []
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and abs(score[order[j]] - score[order[i]]) <= 1e-10:
            j += 1
        picked.extend(pick_rng.permutation(order[i:j]))
        i = j
    positions = np.empty(len(score), dtype=int)
    positions[picked] = np.arange(len(score))
    return error_scores(positions, range(len(score)), tie_atol=0)

mean_rows = []
pair_rows = []
samples = {}
per_setting_seconds = {}
for family, setting, generator in settings:
    t0 = time.time()
    avg = np.zeros((500, len(names)))
    picked = np.zeros_like(avg)
    empty = 0
    for rep in range(500):
        X = generator(gen_rng)
        empty += int(np.any(X.sum(0) == 0))
        cost = axis_costs(X)
        for j in range(6):
            opt = best(cost[j])
            avg[rep, j] = axis_err[opt].mean()
            picked[rep, j] = axis_err[int(pick_rng.choice(opt))]
        score = spectral_scores(X)
        for j, name in enumerate(("CA", "PCAcov", "PCAcor"), 6):
            avg[rep, j] = error_scores(score[name], range(7))
            picked[rep, j] = picked_spectral_error(score[name])
        ri = int(pick_rng.integers(len(axes)))
        avg[rep, 9] = picked[rep, 9] = axis_err[ri]
    samples[(family, setting)] = avg
    per_setting_seconds[family + ":" + setting] = time.time() - t0
    mean_rows.append({"model": family, "setting": setting, "empty_columns": empty,
                      **{name + "_all": float(avg[:, j].mean()) for j, name in enumerate(names)},
                      **{name + "_picked": float(picked[:, j].mean()) for j, name in enumerate(names)}})
    print(family, setting, "seconds", round(per_setting_seconds[family + ':' + setting], 2), flush=True)

for family, setting, _ in settings:
    data = samples[(family, setting)]
    for anchor in ("CA", "PCAcor"):
        for other in names:
            if other == anchor: continue
            delta = data[:, names.index(anchor)] - data[:, names.index(other)]
            se = float(delta.std(ddof=1) / np.sqrt(len(delta)))
            pval = float(stats.ttest_1samp(delta, 0).pvalue) if se else (0.0 if delta.mean() else 1.0)
            pair_rows.append({"model": family, "setting": setting, "contrast": anchor + " minus " + other,
                              "mean": float(delta.mean()), "se": se,
                              "ci_low": float(delta.mean() - 1.96 * se),
                              "ci_high": float(delta.mean() + 1.96 * se), "p": pval})

# Holm family is each generator family (M1/M2/M3), across its settings and both anchors.
for family in ("M1", "M2", "M3"):
    rr = [r for r in pair_rows if r["model"] == family]
    ordered = sorted(range(len(rr)), key=lambda i: rr[i]["p"])
    running = 0.0
    for rank, i in enumerate(ordered):
        running = max(running, min(1.0, (len(rr) - rank) * rr[i]["p"]))
        rr[i]["holm_p"] = running

with open("s3/means.csv", "w", newline="") as f:
    w = csv.DictWriter(f, mean_rows[0].keys()); w.writeheader(); w.writerows(mean_rows)
with open("s3/paired.csv", "w", newline="") as f:
    w = csv.DictWriter(f, pair_rows[0].keys()); w.writeheader(); w.writerows(pair_rows)
with open("s3/PAIRED.md", "w") as f:
    f.write("# Paired differences: 500 profiles per setting\n\n")
    f.write("Negative means the anchor has lower error. CI is mean ± 1.96 SE. Holm p is adjusted within M1, M2, or M3 across all contrasts and settings.\n\n")
    f.write("| Model | Setting | Contrast | Mean | SE | 95% interval | Holm p |\n|---|---|---|---:|---:|---:|---:|\n")
    for r in pair_rows:
        f.write(f"| {r['model']} | {r['setting']} | {r['contrast']} | {r['mean']:.3f} | {r['se']:.3f} | [{r['ci_low']:.3f}, {r['ci_high']:.3f}] | {r['holm_p']:.4g} |\n")
np.savez_compressed("s3/samples.npz", **{f"S{i}": samples[(fa, se)] for i, (fa, se, _) in enumerate(settings)})
meta = {"seed_check": seed_check, "seed_profiles": seed_profiles, "seed_pick": seed_pick,
        "brute_checks": checks, "check_seconds": check_seconds,
        "per_setting_seconds": per_setting_seconds, "runtime_seconds": time.time() - start,
        "settings": len(settings), "repetitions": 500}
with open("s3/compare-meta.json", "w") as f: json.dump(meta, f, indent=2)
print("completed", json.dumps({k: meta[k] for k in ("brute_checks", "check_seconds", "runtime_seconds")}))
