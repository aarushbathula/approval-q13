# S3 audit and simulation report

30 November 2026 (Europe/London). All work was offline and confined to `s3/`. **No real ballots were used. The spatial and noise models are invented simulations.** No novelty is claimed;  `mudfold-check/` and `PROJECT_LOG.md` were read only. S2 remains DEAD and S5 remains on hold.

## Definitions and scope

The code follows the supplied ballot A and unoriented-axis definitions exactly. Empty ballots are dropped. Every cost minimiser is retained. H minimises total FT divided by the independence expectation; an axis with zero expectation receives ratio zero. Axis-error counts compare the candidate order with 0,…,6 and take the better orientation. Equal score pairs contribute 1/2 before that minimum. The picked-axis column draws one of all tied optimal axes uniformly; the random floor draws a uniform unoriented axis.

## Part 1: clone-proximity

The old `mudfold-check/hrule.py:79` predicate contains an unreachable loop and always returns false. The replacement checks every pair of identically approved candidates with at least one approver, every candidate between them, and every optimal axis. It first exhausts all nonempty ballot multisets for m=3,4 and n≤5, then all four-candidate multisets with a duplicated column at m=5 and n≤4, and then 100,000 fresh five-candidate profiles with a duplicated column. The exhaustive and random searches together tested 131,794 profiles (seed 2026113017). The four expected negative controls all failed, establishing that the test is non-vacuous.

| Rule | Profiles with a violation | Directly rechecked witness |
|---|---:|---|
| VD | 3,188 | yes; optimum 1.000, 14 optimal axes |
| MF | 1,170 | yes; optimum 1.000, 18 optimal axes |
| BC | 1,202 | yes; optimum 1.000, 10 optimal axes |
| MS | 2,270 | yes; optimum 2.000, 20 optimal axes |
| FT | 0 | none |
| H | 398 | yes; optimum 1.125, 6 optimal axes |

The smallest H violation found by candidate and voter count has m=5, n=3: ballots `[[0, 1, 0, 1, 1], [0, 0, 1, 1, 1], [1, 0, 0, 1, 1]]`, optimal axis `[0, 3, 1, 4, 2]`. Candidates 3 and 4 are clones, but candidate 1 lies between them and is omitted by one of their approvers. Exact-fraction enumeration gives H ratio 9/8, the minimum over all 60 unoriented axes; **all six** optimal axes violate clone-proximity. No H violation occurred at m≤4,n≤5 or in the exhaustive cloned m=5,n≤2 cases. The 100,000 random cases are a search, not a general proof. **FT: none found** in the tested profiles; its general property is stated in Proposition 6 of the axis paper, not proved here.

## Part 2: read-only audit of `pca.py`

The original script was rerun unchanged with seed 424242. Replaying the same 3,200 profiles, exact equal-score ties count 1/2; a 1e−10 absolute tolerance also treats machine-roundoff differences as ties. Every mean changed by either correction is shown below:

| n | spread | slope | Method | Original | Exact-tie correction | 1e−10 tolerance |
|---:|---:|---:|---|---:|---:|---:|
| 100 | 2 | 10 | PCAcov | 3.7250 | 3.7250 | 3.7225 |
| 100 | 2 | 10 | PCAcor | 3.1800 | 3.1800 | 3.1825 |
| 100 | 2 | 10 | CA | 2.4600 | 2.4600 | 2.4575 |
| 100 | 2 | 6 | PCAcov | 4.3050 | 4.3075 | 4.3100 |
| 100 | 2 | 6 | PCAcor | 3.6350 | 3.6400 | 3.6400 |
| 100 | 2 | 6 | CA | 4.0450 | 4.0350 | 4.0325 |

The added tolerance changes the exact-tie means in only two settings, by at most 0.0025 per method. All other means were unchanged. The replayed original means matched the unchanged script's printed means to two decimals in all 16 settings. The original log is `pca-original.log`; `pca-audit.json` contains all 16 settings.

At least one candidate column had no approvals in 20/3,200 profiles. It occurred only in the four settings below. Excluded is the tie-corrected mean after removing whole affected profiles; mean-tied assigns zero-approval candidates the mean of the other candidate scores within each affected profile.

| n | spread | slope | Empty / 200 | Method | Default tie-corrected | Excluded | Mean-tied |
|---:|---:|---:|---:|---|---:|---:|---:|
| 100 | 2 | 10 | 1 | PCAcov | 3.723 | 3.716 | 3.723 |
| 100 | 2 | 10 | 1 | PCAcor | 3.183 | 3.178 | 3.183 |
| 100 | 2 | 10 | 1 | CA | 2.458 | 2.440 | 2.458 |
| 100 | 2 | 6 | 17 | PCAcov | 4.310 | 4.279 | 4.282 |
| 100 | 2 | 6 | 17 | PCAcor | 3.640 | 3.623 | 3.652 |
| 100 | 2 | 6 | 17 | CA | 4.032 | 3.902 | 4.048 |
| 1000 | 2 | 10 | 1 | PCAcov | 3.215 | 3.221 | 3.220 |
| 1000 | 2 | 10 | 1 | PCAcor | 2.420 | 2.422 | 2.420 |
| 1000 | 2 | 10 | 1 | CA | 2.060 | 2.055 | 2.055 |
| 1000 | 2 | 6 | 1 | PCAcov | 3.700 | 3.698 | 3.700 |
| 1000 | 2 | 6 | 1 | PCAcor | 2.565 | 2.548 | 2.565 |
| 1000 | 2 | 6 | 1 | CA | 3.055 | 3.060 | 3.060 |

The shifts are small in these settings, but the default CA score for an empty column is an artefact of the 1e−9 denominator guard, so the choice can change an individual axis. The original code's broad means are not driven by empty columns.

Random candidate relabelling, with the true order carried through the permutation, gave these changes in 100 trials per case:

| Case | Axis methods with tolerance (VD/MF/BC/MS/FT/H) | CA exact → tolerant | PCA covariance exact → tolerant | PCA correlation exact → tolerant |
|---|---:|---:|---:|---:|
| full_rank | 0,0,0,0,0,0 | 0 → 0 | 0 → 0 | 0 → 0 |
| near_degenerate | 0,0,0,0,0,0 | 78 → 0 | 94 → 0 | 98 → 0 |
| model_draw | 0,0,0,0,0,0 | 0 → 0 | 0 → 0 | 0 → 0 |

The near-degenerate design has repeated balanced ballot patterns plus one extra ballot. Its leading covariance eigenvalues are 0.25616 and 0.25197, leading correlation eigenvalues 1.02072 and 1.00394, and leading CA singular values 0.41185 and 0.40505. Six candidates are exactly symmetric; their computed scores differ only at about 1e−15. Treating those differences as strict order produced the earlier 78–98/100 apparent changes. With the 1e−10 tolerance, all three spectral methods have 0/100 relabelling changes in this design. The earlier failure was a rounding artefact, not evidence against CA or PCA. This check covers these three profiles and does not establish universal label invariance. Axis-rule optimal-set error was invariant in all 300 relabellings.

## Part 3: independent comparison

Before simulation, each of VD, MF, BC, MS, and FT was checked against a direct ballot/axis implementation on 1,000 random cases; FT was also checked against an independent voter-triple count in each case. A second 1,000-case full-profile check independently recomputed all six costs, including H's expectation and zero-denominator convention. All checks passed. CA and both PCAs follow the spectral formulas in `pca.py`, implemented separately. M1 has its 16 settings; M2 has the five `rec.py` models; M3 has the 16 M1-at-n=1000 settings with normal or bimodal voter positions. M3's normal is clipped N(.5,.2²), and its bimodal mixture is clipped N(.25,.1²)/N(.75,.1²) with equal weights. These settings were specified in the user prompt; no dated preregistration or commit is claimed. All methods share each profile. There are 500 profiles per setting and fresh seeds.

The complete 666-row paired table is [PAIRED.md](PAIRED.md) (also [paired.csv](paired.csv)). Every CA-minus-rule and PCA-correlation-minus-rule contrast gives its mean, paired standard error, 95% normal interval, and Holm p-value. Holm adjustment is within M1, M2, or M3 across both anchors, all settings, and all nine comparator methods. Negative means the anchor is better. No figure was made.

| Model | Anchor | Significant wins over six axis rules | Significant losses | Contrasts |
|---|---|---:|---:|---:|
| M1 | CA | 78 | 0 | 96 |
| M1 | PCAcor | 39 | 39 | 96 |
| M2 | CA | 7 | 17 | 30 |
| M2 | PCAcor | 1 | 25 | 30 |
| M3 | CA | 77 | 0 | 96 |
| M3 | PCAcor | 33 | 42 | 96 |

CA's clear losses are in M2 Euclidean models: 17 of 18 CA-versus-axis contrasts there have positive mean and Holm p<.05; the remaining BC contrast at noise 0.2 is not significant. In M1 and M3 it has no significant losses to the axis rules, although some setting means favor a competitor. CA has lower mean error than H in 15 of the 16 M1 settings; at n=1000, spread=0, slope=10, their means tie at 0.288 (paired mean difference 0). PCA-correlation wins some high-spread settings, and loses many low-spread and Euclidean settings. These are model-conditional findings, not evidence about actual elections.

### Mean Kendall error by setting: all optimal axes

| Model | Setting | VD | MF | BC | MS | FT | H | CA | PCAcov | PCAcor | Random |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 | n=100;spread=0;slope=10 | 1.40 | 1.17 | 0.99 | 0.98 | 0.93 | 0.95 | 0.91 | 3.23 | 2.58 | 7.84 |
| M1 | n=100;spread=0;slope=6 | 2.44 | 2.12 | 1.78 | 1.65 | 1.53 | 1.61 | 1.58 | 3.11 | 2.55 | 7.66 |
| M1 | n=100;spread=0.6;slope=10 | 1.95 | 1.78 | 1.69 | 1.69 | 1.56 | 1.33 | 1.17 | 3.21 | 2.65 | 8.01 |
| M1 | n=100;spread=0.6;slope=6 | 3.22 | 2.89 | 2.77 | 2.70 | 2.63 | 1.94 | 1.86 | 3.14 | 2.58 | 7.66 |
| M1 | n=100;spread=1.2;slope=10 | 2.94 | 2.83 | 2.72 | 2.69 | 2.55 | 1.96 | 1.69 | 3.17 | 2.74 | 7.84 |
| M1 | n=100;spread=1.2;slope=6 | 4.38 | 4.18 | 3.99 | 4.00 | 3.86 | 2.88 | 2.61 | 3.49 | 2.97 | 7.88 |
| M1 | n=100;spread=2;slope=10 | 4.07 | 3.88 | 3.65 | 3.66 | 3.57 | 2.94 | 2.54 | 3.45 | 2.97 | 7.84 |
| M1 | n=100;spread=2;slope=6 | 5.32 | 5.18 | 4.91 | 4.85 | 4.84 | 3.96 | 3.80 | 3.99 | 3.44 | 7.55 |
| M1 | n=1000;spread=0;slope=10 | 0.48 | 0.40 | 0.31 | 0.30 | 0.28 | 0.29 | 0.29 | 3.03 | 2.14 | 7.82 |
| M1 | n=1000;spread=0;slope=6 | 0.94 | 0.76 | 0.63 | 0.53 | 0.50 | 0.56 | 0.53 | 2.29 | 1.32 | 7.72 |
| M1 | n=1000;spread=0.6;slope=10 | 1.39 | 1.27 | 1.19 | 1.26 | 1.18 | 0.87 | 0.73 | 2.89 | 2.14 | 7.91 |
| M1 | n=1000;spread=0.6;slope=6 | 2.52 | 2.26 | 2.25 | 2.29 | 2.14 | 1.28 | 1.13 | 2.51 | 1.65 | 7.97 |
| M1 | n=1000;spread=1.2;slope=10 | 2.61 | 2.52 | 2.45 | 2.49 | 2.34 | 1.76 | 1.42 | 2.96 | 2.29 | 7.95 |
| M1 | n=1000;spread=1.2;slope=6 | 3.77 | 3.71 | 3.58 | 3.56 | 3.50 | 2.27 | 1.95 | 2.88 | 1.87 | 7.73 |
| M1 | n=1000;spread=2;slope=10 | 3.49 | 3.38 | 3.26 | 3.29 | 3.16 | 2.53 | 1.94 | 3.45 | 2.67 | 7.69 |
| M1 | n=1000;spread=2;slope=6 | 4.76 | 4.75 | 4.58 | 4.61 | 4.52 | 3.28 | 3.02 | 3.56 | 2.39 | 7.79 |
| M2 | euclid_0.02 | 0.47 | 0.41 | 0.49 | 0.47 | 0.44 | 0.49 | 1.05 | 4.49 | 3.97 | 7.83 |
| M2 | euclid_0.1 | 1.03 | 1.01 | 1.33 | 1.10 | 1.09 | 1.39 | 2.04 | 4.53 | 4.06 | 7.80 |
| M2 | euclid_0.2 | 2.69 | 2.11 | 3.06 | 2.53 | 2.22 | 2.42 | 3.15 | 4.73 | 4.46 | 7.95 |
| M2 | logit | 1.25 | 1.09 | 0.98 | 0.94 | 0.92 | 0.96 | 1.00 | 4.14 | 3.31 | 7.80 |
| M2 | valence | 3.05 | 2.80 | 2.69 | 2.71 | 2.57 | 2.00 | 1.74 | 3.15 | 2.62 | 7.79 |
| M3 | voter=normal;n=1000;spread=0;slope=10 | 0.73 | 0.62 | 0.66 | 0.52 | 0.46 | 0.34 | 0.35 | 4.15 | 2.97 | 7.79 |
| M3 | voter=normal;n=1000;spread=0;slope=6 | 1.29 | 1.20 | 1.28 | 1.10 | 1.01 | 0.65 | 0.56 | 3.92 | 2.28 | 7.75 |
| M3 | voter=normal;n=1000;spread=0.6;slope=10 | 1.45 | 1.34 | 1.36 | 1.35 | 1.30 | 1.07 | 0.96 | 3.71 | 2.72 | 7.79 |
| M3 | voter=normal;n=1000;spread=0.6;slope=6 | 2.52 | 2.36 | 2.47 | 2.52 | 2.41 | 1.48 | 1.47 | 3.50 | 2.27 | 7.87 |
| M3 | voter=normal;n=1000;spread=1.2;slope=10 | 2.50 | 2.44 | 2.46 | 2.47 | 2.38 | 1.82 | 1.75 | 3.77 | 2.81 | 7.79 |
| M3 | voter=normal;n=1000;spread=1.2;slope=6 | 4.00 | 3.81 | 3.89 | 3.87 | 3.86 | 2.48 | 2.52 | 3.78 | 2.55 | 7.70 |
| M3 | voter=normal;n=1000;spread=2;slope=10 | 3.48 | 3.39 | 3.26 | 3.34 | 3.25 | 2.55 | 2.34 | 3.90 | 2.97 | 7.81 |
| M3 | voter=normal;n=1000;spread=2;slope=6 | 5.10 | 4.95 | 4.96 | 4.94 | 4.91 | 3.46 | 3.45 | 4.28 | 2.99 | 7.65 |
| M3 | voter=bimodal;n=1000;spread=0;slope=10 | 0.64 | 0.49 | 0.36 | 0.36 | 0.34 | 0.37 | 0.32 | 3.25 | 2.68 | 7.81 |
| M3 | voter=bimodal;n=1000;spread=0;slope=6 | 1.00 | 0.72 | 0.64 | 0.54 | 0.55 | 0.64 | 0.54 | 2.86 | 1.99 | 7.75 |
| M3 | voter=bimodal;n=1000;spread=0.6;slope=10 | 1.69 | 1.54 | 1.35 | 1.40 | 1.33 | 1.04 | 0.96 | 3.02 | 2.59 | 7.86 |
| M3 | voter=bimodal;n=1000;spread=0.6;slope=6 | 2.69 | 2.43 | 2.33 | 2.35 | 2.23 | 1.43 | 1.37 | 2.57 | 1.83 | 7.68 |
| M3 | voter=bimodal;n=1000;spread=1.2;slope=10 | 2.64 | 2.46 | 2.36 | 2.41 | 2.29 | 1.70 | 1.45 | 2.92 | 2.43 | 7.97 |
| M3 | voter=bimodal;n=1000;spread=1.2;slope=6 | 3.58 | 3.53 | 3.35 | 3.43 | 3.35 | 2.28 | 2.15 | 3.07 | 2.18 | 7.71 |
| M3 | voter=bimodal;n=1000;spread=2;slope=10 | 3.66 | 3.47 | 3.40 | 3.40 | 3.25 | 2.66 | 2.20 | 3.36 | 2.66 | 7.73 |
| M3 | voter=bimodal;n=1000;spread=2;slope=6 | 4.63 | 4.52 | 4.42 | 4.39 | 4.32 | 3.24 | 3.03 | 3.73 | 2.66 | 7.71 |

### Mean Kendall error by setting: one randomly picked optimal axis

| Model | Setting | VD | MF | BC | MS | FT | H | CA | PCAcov | PCAcor | Random |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M1 | n=100;spread=0;slope=10 | 1.38 | 1.17 | 1.00 | 0.99 | 0.94 | 0.95 | 0.91 | 3.23 | 2.58 | 7.84 |
| M1 | n=100;spread=0;slope=6 | 2.45 | 2.12 | 1.75 | 1.65 | 1.54 | 1.61 | 1.58 | 3.11 | 2.55 | 7.66 |
| M1 | n=100;spread=0.6;slope=10 | 1.93 | 1.79 | 1.70 | 1.68 | 1.56 | 1.33 | 1.17 | 3.21 | 2.65 | 8.01 |
| M1 | n=100;spread=0.6;slope=6 | 3.26 | 2.87 | 2.77 | 2.70 | 2.63 | 1.93 | 1.86 | 3.14 | 2.58 | 7.66 |
| M1 | n=100;spread=1.2;slope=10 | 2.92 | 2.81 | 2.71 | 2.69 | 2.57 | 1.96 | 1.69 | 3.17 | 2.74 | 7.84 |
| M1 | n=100;spread=1.2;slope=6 | 4.38 | 4.22 | 3.95 | 4.00 | 3.87 | 2.88 | 2.61 | 3.49 | 2.97 | 7.88 |
| M1 | n=100;spread=2;slope=10 | 4.04 | 3.84 | 3.70 | 3.64 | 3.56 | 2.95 | 2.54 | 3.45 | 2.97 | 7.84 |
| M1 | n=100;spread=2;slope=6 | 5.29 | 5.12 | 4.93 | 4.83 | 4.78 | 3.93 | 3.80 | 4.00 | 3.44 | 7.55 |
| M1 | n=1000;spread=0;slope=10 | 0.48 | 0.40 | 0.31 | 0.29 | 0.28 | 0.29 | 0.29 | 3.03 | 2.14 | 7.82 |
| M1 | n=1000;spread=0;slope=6 | 0.94 | 0.75 | 0.62 | 0.53 | 0.49 | 0.56 | 0.53 | 2.29 | 1.32 | 7.72 |
| M1 | n=1000;spread=0.6;slope=10 | 1.39 | 1.28 | 1.19 | 1.26 | 1.18 | 0.87 | 0.73 | 2.89 | 2.14 | 7.91 |
| M1 | n=1000;spread=0.6;slope=6 | 2.52 | 2.26 | 2.24 | 2.29 | 2.13 | 1.28 | 1.13 | 2.51 | 1.65 | 7.97 |
| M1 | n=1000;spread=1.2;slope=10 | 2.60 | 2.52 | 2.44 | 2.49 | 2.34 | 1.76 | 1.42 | 2.96 | 2.29 | 7.95 |
| M1 | n=1000;spread=1.2;slope=6 | 3.77 | 3.70 | 3.57 | 3.55 | 3.50 | 2.27 | 1.95 | 2.88 | 1.87 | 7.73 |
| M1 | n=1000;spread=2;slope=10 | 3.48 | 3.38 | 3.26 | 3.28 | 3.16 | 2.53 | 1.94 | 3.45 | 2.67 | 7.69 |
| M1 | n=1000;spread=2;slope=6 | 4.72 | 4.71 | 4.59 | 4.61 | 4.53 | 3.28 | 3.02 | 3.56 | 2.39 | 7.79 |
| M2 | euclid_0.02 | 0.51 | 0.40 | 0.48 | 0.43 | 0.46 | 0.49 | 1.05 | 4.49 | 3.96 | 7.83 |
| M2 | euclid_0.1 | 0.99 | 1.02 | 1.33 | 1.12 | 1.08 | 1.39 | 2.04 | 4.53 | 4.06 | 7.80 |
| M2 | euclid_0.2 | 2.69 | 2.15 | 3.07 | 2.48 | 2.21 | 2.42 | 3.15 | 4.73 | 4.46 | 7.95 |
| M2 | logit | 1.25 | 1.10 | 1.00 | 0.94 | 0.91 | 0.97 | 1.00 | 4.14 | 3.31 | 7.80 |
| M2 | valence | 3.04 | 2.83 | 2.69 | 2.71 | 2.56 | 2.00 | 1.74 | 3.15 | 2.62 | 7.79 |
| M3 | voter=normal;n=1000;spread=0;slope=10 | 0.73 | 0.62 | 0.66 | 0.52 | 0.46 | 0.34 | 0.35 | 4.15 | 2.97 | 7.79 |
| M3 | voter=normal;n=1000;spread=0;slope=6 | 1.29 | 1.21 | 1.28 | 1.11 | 1.01 | 0.65 | 0.56 | 3.92 | 2.28 | 7.75 |
| M3 | voter=normal;n=1000;spread=0.6;slope=10 | 1.45 | 1.33 | 1.36 | 1.35 | 1.30 | 1.07 | 0.96 | 3.71 | 2.72 | 7.79 |
| M3 | voter=normal;n=1000;spread=0.6;slope=6 | 2.51 | 2.36 | 2.47 | 2.53 | 2.41 | 1.48 | 1.47 | 3.50 | 2.27 | 7.87 |
| M3 | voter=normal;n=1000;spread=1.2;slope=10 | 2.52 | 2.44 | 2.46 | 2.47 | 2.38 | 1.82 | 1.75 | 3.77 | 2.81 | 7.79 |
| M3 | voter=normal;n=1000;spread=1.2;slope=6 | 3.97 | 3.81 | 3.90 | 3.87 | 3.86 | 2.48 | 2.52 | 3.78 | 2.55 | 7.70 |
| M3 | voter=normal;n=1000;spread=2;slope=10 | 3.46 | 3.38 | 3.24 | 3.33 | 3.25 | 2.55 | 2.34 | 3.90 | 2.97 | 7.81 |
| M3 | voter=normal;n=1000;spread=2;slope=6 | 5.11 | 4.96 | 4.96 | 4.94 | 4.92 | 3.47 | 3.45 | 4.28 | 2.99 | 7.65 |
| M3 | voter=bimodal;n=1000;spread=0;slope=10 | 0.63 | 0.49 | 0.36 | 0.36 | 0.33 | 0.37 | 0.32 | 3.25 | 2.68 | 7.81 |
| M3 | voter=bimodal;n=1000;spread=0;slope=6 | 1.01 | 0.72 | 0.64 | 0.54 | 0.55 | 0.64 | 0.54 | 2.86 | 1.99 | 7.75 |
| M3 | voter=bimodal;n=1000;spread=0.6;slope=10 | 1.70 | 1.53 | 1.36 | 1.40 | 1.33 | 1.04 | 0.96 | 3.02 | 2.59 | 7.86 |
| M3 | voter=bimodal;n=1000;spread=0.6;slope=6 | 2.69 | 2.44 | 2.33 | 2.35 | 2.23 | 1.43 | 1.37 | 2.57 | 1.83 | 7.68 |
| M3 | voter=bimodal;n=1000;spread=1.2;slope=10 | 2.64 | 2.46 | 2.36 | 2.40 | 2.29 | 1.70 | 1.45 | 2.92 | 2.43 | 7.97 |
| M3 | voter=bimodal;n=1000;spread=1.2;slope=6 | 3.58 | 3.53 | 3.35 | 3.44 | 3.35 | 2.28 | 2.15 | 3.07 | 2.18 | 7.71 |
| M3 | voter=bimodal;n=1000;spread=2;slope=10 | 3.62 | 3.46 | 3.39 | 3.39 | 3.24 | 2.66 | 2.20 | 3.36 | 2.66 | 7.73 |
| M3 | voter=bimodal;n=1000;spread=2;slope=6 | 4.57 | 4.55 | 4.41 | 4.39 | 4.31 | 3.25 | 3.03 | 3.73 | 2.66 | 7.71 |

The exact values and empty-column counts are in [means.csv](means.csv); individual replicate errors are in `samples.npz`. The paired inference uses all-optimal-axis averages. Picking one tied axis adds random tie-breaking variation; it does not change the primary estimator.

## Commands, seeds, runtimes, failures

Commands run from the project root (all generated files are in `s3/`):

```sh
python3 mudfold-check/pca.py > s3/pca-original.log
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/audit_pca.py > s3/pca-audit.log 2>&1
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/compare.py > s3/compare.log 2>&1
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/relabel.py > s3/relabel.log 2>&1
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/clone.py > s3/clone.log 2>&1
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/verify_witnesses.py > s3/witness-check.log
PYTHONDONTWRITEBYTECODE=1 python3 s3/verify_h_exact.py > s3/h-exact.log
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 s3/validate_costs.py > s3/validation.log 2>&1
python3 s3/make_report.py
```

Seeds: original PCA 424242; clone 2026113017; comparison checks 2026113001, profiles 2026113002, picked-axis draws 2026113003; full-cost validation 2026113005; relabel 2026113004; original `rec.py` seed 3 was inspected but not used for the fresh comparison. Measured runtimes: PCA audit 34.2s; comparison cost checks 22.4s inside comparison 80.2s; full-cost validation 24.6s; clone search 46.9s; relabel 41.9s. The unchanged `pca.py` run and report assembly were not timed. No dollar or token costs were metered.

Failures during execution: an initial slow clone run was interrupted before results and replaced by a vectorised equivalent; the first relabel JSON write and first witness-check JSON write failed on NumPy integer serialization, then passed after casting counts to Python integers; a `py_compile` attempt was denied because Python tried to write its cache outside the writable roots. The final clone and verification runs completed. The apparent near-degenerate spectral label-dependence was caused by treating score differences around 1e−15 as strict order; the 1e−10 tie tolerance removes it in the tested cases.

The JR/PJR/EJR support-monotonicity issue is separate and was not worked on. For context only, `PROJECT_LOG.md` records all-JR satisfying SOME, making EVERY the JR target. See [Dong and J. Peters (2026)](https://arxiv.org/abs/2605.04612), [J. Peters (2024/2025)](https://arxiv.org/abs/2410.10095), and [Sánchez-Fernández and Fisteus (2019)](https://arxiv.org/abs/1710.04246), whose open question concerns PJR/EJR and whose conclusion suggests SAT solvers. These are distinct targets.
