"""Assemble the S3 report from saved run artifacts."""
import csv
import json

audit = json.load(open("s3/pca-audit.json"))
clone = json.load(open("s3/clone.json"))
relabel = json.load(open("s3/relabel.json"))
compare = json.load(open("s3/compare-meta.json"))
means = list(csv.DictReader(open("s3/means.csv")))
paired = list(csv.DictReader(open("s3/paired.csv")))
check = json.load(open("s3/witness-check.json"))
validation = json.load(open("s3/validation.json"))
hexact = json.load(open("s3/h-exact.json"))

with open("s3/REPORT.md", "w") as f:
    f.write("""# S3 audit and simulation report

30 November 2026 (Europe/London). All work was offline and confined to `s3/`. **No real ballots were used. The spatial and noise models are invented simulations.** No novelty is claimed;  `mudfold-check/` and `PROJECT_LOG.md` were read only. S2 remains DEAD and S5 remains on hold.

## Definitions and scope

The code follows the supplied ballot A and unoriented-axis definitions exactly. Empty ballots are dropped. Every cost minimiser is retained. H minimises total FT divided by the independence expectation; an axis with zero expectation receives ratio zero. Axis-error counts compare the candidate order with 0,…,6 and take the better orientation. Equal score pairs contribute 1/2 before that minimum. The picked-axis column draws one of all tied optimal axes uniformly; the random floor draws a uniform unoriented axis.

## Part 1: clone-proximity

The old `mudfold-check/hrule.py:79` predicate contains an unreachable loop and always returns false. The replacement checks every pair of identically approved candidates with at least one approver, every candidate between them, and every optimal axis. It first exhausts all nonempty ballot multisets for m=3,4 and n≤5, then all four-candidate multisets with a duplicated column at m=5 and n≤4, and then 100,000 fresh five-candidate profiles with a duplicated column. The exhaustive and random searches together tested """)
    f.write(f"{clone['tested']:,} profiles (seed {clone['random_seed']}). The four expected negative controls all failed, establishing that the test is non-vacuous.\n\n")
    f.write("| Rule | Profiles with a violation | Directly rechecked witness |\n|---|---:|---|\n")
    for name in ("VD", "MF", "BC", "MS", "FT", "H"):
        status = "none" if check[name] is None else f"yes; optimum {check[name]['cost']:.3f}, {check[name]['n_optimal']} optimal axes"
        f.write(f"| {name} | {clone['violations'][name]:,} | {status} |\n")
    h = clone["witnesses"]["H"]
    f.write(f"\nThe smallest H violation found by candidate and voter count has m=5, n=3: ballots `{h['X']}`, optimal axis `{h['axis']}`. Candidates {h['pair_between'][0]} and {h['pair_between'][1]} are clones, but candidate {h['pair_between'][2]} lies between them and is omitted by one of their approvers. Exact-fraction enumeration gives H ratio {hexact['ratio']}, the minimum over all {hexact['axes_checked']} unoriented axes; **all six** optimal axes violate clone-proximity. No H violation occurred at m≤4,n≤5 or in the exhaustive cloned m=5,n≤2 cases. The 100,000 random cases are a search, not a general proof. **FT: none found** in the tested profiles; its general property is stated in Proposition 6 of the axis paper, not proved here.\n\n")
    f.write("## Part 2: read-only audit of `pca.py`\n\n")
    f.write("The original script was rerun unchanged with seed 424242. Replaying the same 3,200 profiles, exact equal-score ties count 1/2; a 1e−10 absolute tolerance also treats machine-roundoff differences as ties. Every mean changed by either correction is shown below:\n\n")
    f.write("| n | spread | slope | Method | Original | Exact-tie correction | 1e−10 tolerance |\n|---:|---:|---:|---|---:|---:|---:|\n")
    for row in audit["settings"]:
        for method in ("PCAcov", "PCAcor", "CA"):
            x = row[method]
            if abs(x["old"] - x["tie"]) > 1e-9:
                f.write(f"| {row['n']} | {row['spread']} | {row['slope']} | {method} | {x['old']:.4f} | {x['exact']:.4f} | {x['tie']:.4f} |\n")
    f.write("\nThe added tolerance changes the exact-tie means in only two settings, by at most 0.0025 per method. All other means were unchanged. The replayed original means matched the unchanged script's printed means to two decimals in all 16 settings. The original log is `pca-original.log`; `pca-audit.json` contains all 16 settings.\n\n")
    f.write("At least one candidate column had no approvals in 20/3,200 profiles. It occurred only in the four settings below. Excluded is the tie-corrected mean after removing whole affected profiles; mean-tied assigns zero-approval candidates the mean of the other candidate scores within each affected profile.\n\n")
    f.write("| n | spread | slope | Empty / 200 | Method | Default tie-corrected | Excluded | Mean-tied |\n|---:|---:|---:|---:|---|---:|---:|---:|\n")
    for row in audit["settings"]:
        if not row["empty"]: continue
        for method in ("PCAcov", "PCAcor", "CA"):
            x = row[method]
            f.write(f"| {row['n']} | {row['spread']} | {row['slope']} | {row['empty']} | {method} | {x['tie']:.3f} | {x['excluded']:.3f} | {x['empty_at_mean']:.3f} |\n")
    f.write("\nThe shifts are small in these settings, but the default CA score for an empty column is an artefact of the 1e−9 denominator guard, so the choice can change an individual axis. The original code's broad means are not driven by empty columns.\n\n")
    f.write("Random candidate relabelling, with the true order carried through the permutation, gave these changes in 100 trials per case:\n\n")
    f.write("| Case | Axis methods with tolerance (VD/MF/BC/MS/FT/H) | CA exact → tolerant | PCA covariance exact → tolerant | PCA correlation exact → tolerant |\n|---|---:|---:|---:|---:|\n")
    for case, record in relabel["changes"].items():
        x, e = record["tolerant"], record["exact"]
        f.write(f"| {case} | {','.join(str(x[k]) for k in ('VD','MF','BC','MS','FT','H'))} | {e['CA']} → {x['CA']} | {e['PCAcov']} → {x['PCAcov']} | {e['PCAcor']} → {x['PCAcor']} |\n")
    f.write("\nThe near-degenerate design has repeated balanced ballot patterns plus one extra ballot. Its leading covariance eigenvalues are 0.25616 and 0.25197, leading correlation eigenvalues 1.02072 and 1.00394, and leading CA singular values 0.41185 and 0.40505. Six candidates are exactly symmetric; their computed scores differ only at about 1e−15. Treating those differences as strict order produced the earlier 78–98/100 apparent changes. With the 1e−10 tolerance, all three spectral methods have 0/100 relabelling changes in this design. The earlier failure was a rounding artefact, not evidence against CA or PCA. This check covers these three profiles and does not establish universal label invariance. Axis-rule optimal-set error was invariant in all 300 relabellings.\n\n")
    f.write("## Part 3: independent comparison\n\n")
    f.write(f"Before simulation, each of VD, MF, BC, MS, and FT was checked against a direct ballot/axis implementation on {compare['brute_checks']:,} random cases; FT was also checked against an independent voter-triple count in each case. A second {validation['cases']:,}-case full-profile check independently recomputed all six costs, including H's expectation and zero-denominator convention. All checks passed. CA and both PCAs follow the spectral formulas in `pca.py`, implemented separately. M1 has its 16 settings; M2 has the five `rec.py` models; M3 has the 16 M1-at-n=1000 settings with normal or bimodal voter positions. M3's normal is clipped N(.5,.2²), and its bimodal mixture is clipped N(.25,.1²)/N(.75,.1²) with equal weights. These settings were specified in the user prompt; no dated preregistration or commit is claimed. All methods share each profile. There are 500 profiles per setting and fresh seeds.\n\n")
    f.write("The complete 666-row paired table is [PAIRED.md](PAIRED.md) (also [paired.csv](paired.csv)). Every CA-minus-rule and PCA-correlation-minus-rule contrast gives its mean, paired standard error, 95% normal interval, and Holm p-value. Holm adjustment is within M1, M2, or M3 across both anchors, all settings, and all nine comparator methods. Negative means the anchor is better. No figure was made.\n\n")
    f.write("| Model | Anchor | Significant wins over six axis rules | Significant losses | Contrasts |\n|---|---|---:|---:|---:|\n")
    for family in ("M1", "M2", "M3"):
        for anchor in ("CA", "PCAcor"):
            rr = [r for r in paired if r["model"] == family and r["contrast"].startswith(anchor + " minus ") and r["contrast"].split(" minus ")[1] in ("VD","MF","BC","MS","FT","H")]
            wins = sum(float(r["mean"]) < 0 and float(r["holm_p"]) < .05 for r in rr)
            loses = sum(float(r["mean"]) > 0 and float(r["holm_p"]) < .05 for r in rr)
            f.write(f"| {family} | {anchor} | {wins} | {loses} | {len(rr)} |\n")
    f.write("\nCA's clear losses are in M2 Euclidean models: 17 of 18 CA-versus-axis contrasts there have positive mean and Holm p<.05; the remaining BC contrast at noise 0.2 is not significant. In M1 and M3 it has no significant losses to the axis rules, although some setting means favor a competitor. CA has lower mean error than H in 15 of the 16 M1 settings; at n=1000, spread=0, slope=10, their means tie at 0.288 (paired mean difference 0). PCA-correlation wins some high-spread settings, and loses many low-spread and Euclidean settings. These are model-conditional findings, not evidence about actual elections.\n\n")
    f.write("### Mean Kendall error by setting: all optimal axes\n\n")
    methods = ("VD","MF","BC","MS","FT","H","CA","PCAcov","PCAcor","Random")
    f.write("| Model | Setting | " + " | ".join(methods) + " |\n|---|---|" + "---:|" * len(methods) + "\n")
    for row in means:
        f.write("| " + row["model"] + " | " + row["setting"] + " | " + " | ".join(f"{float(row[k+'_all']):.2f}" for k in methods) + " |\n")
    f.write("\n### Mean Kendall error by setting: one randomly picked optimal axis\n\n")
    f.write("| Model | Setting | " + " | ".join(methods) + " |\n|---|---|" + "---:|" * len(methods) + "\n")
    for row in means:
        f.write("| " + row["model"] + " | " + row["setting"] + " | " + " | ".join(f"{float(row[k+'_picked']):.2f}" for k in methods) + " |\n")
    f.write("\nThe exact values and empty-column counts are in [means.csv](means.csv); individual replicate errors are in `samples.npz`. The paired inference uses all-optimal-axis averages. Picking one tied axis adds random tie-breaking variation; it does not change the primary estimator.\n\n")
    f.write("## Commands, seeds, runtimes, failures\n\n")
    f.write("Commands run from the project root (all generated files are in `s3/`):\n\n")
    f.write("```sh\npython3 mudfold-check/pca.py > s3/pca-original.log\nOPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/audit_pca.py > s3/pca-audit.log 2>&1\nOPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/compare.py > s3/compare.log 2>&1\nOPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/relabel.py > s3/relabel.log 2>&1\nOPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/clone.py > s3/clone.log 2>&1\nOPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/verify_witnesses.py > s3/witness-check.log\nPYTHONDONTWRITEBYTECODE=1 python3 s3/verify_h_exact.py > s3/h-exact.log\nOPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/validate_costs.py > s3/validation.log 2>&1\npython3 s3/make_report.py\n```\n\n")
    f.write(f"Seeds: original PCA 424242; clone {clone['random_seed']}; comparison checks {compare['seed_check']}, profiles {compare['seed_profiles']}, picked-axis draws {compare['seed_pick']}; full-cost validation {validation['seed']}; relabel {relabel['seed']}; original `rec.py` seed 3 was inspected but not used for the fresh comparison. Measured runtimes: PCA audit {audit['runtime_seconds']:.1f}s; comparison cost checks {compare['check_seconds']:.1f}s inside comparison {compare['runtime_seconds']:.1f}s; full-cost validation {validation['runtime_seconds']:.1f}s; clone search {clone['runtime_seconds']:.1f}s; relabel {relabel['runtime_seconds']:.1f}s. The unchanged `pca.py` run and report assembly were not timed. No dollar or token costs were metered.\n\n")
    f.write("Failures during execution: an initial slow clone run was interrupted before results and replaced by a vectorised equivalent; the first relabel JSON write and first witness-check JSON write failed on NumPy integer serialization, then passed after casting counts to Python integers; a `py_compile` attempt was denied because Python tried to write its cache outside the writable roots. The final clone and verification runs completed. The apparent near-degenerate spectral label-dependence was caused by treating score differences around 1e−15 as strict order; the 1e−10 tie tolerance removes it in the tested cases.\n\n")
    f.write("The JR/PJR/EJR support-monotonicity issue is separate and was not worked on. For context only, `PROJECT_LOG.md` records all-JR satisfying SOME, making EVERY the JR target. See [Dong and J. Peters (2026)](https://arxiv.org/abs/2605.04612), [J. Peters (2024/2025)](https://arxiv.org/abs/2410.10095), and [Sánchez-Fernández and Fisteus (2019)](https://aamas.csc.liv.ac.uk/Proceedings/aamas2019/pdfs/p485.pdf), whose open question concerns PJR/EJR and whose conclusion suggests SAT solvers. These are distinct targets.\n")
