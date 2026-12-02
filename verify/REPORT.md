# Independent computational verification

Completed 2026-11-30 16:19 GMT. Offline. Existing files were left unchanged. No novelty claim, and no external communication or publication.

## Claim outcomes

| Claim | Verdict | Scope and evidence |
|---|---|---|
| S4.6f: all 64 fixpoint cases compatible | **CONFIRMED** | All 16 domains × JR/EJR × 2019/book, fully ordered, then multisets; no empty rule value. |
| S4.6g: 32 zero-deletion 2019 runs; 24 book runs delete | **CONFIRMED** | Exact counts below; all original multiset deletion counts match. |
| S4.6h: all-JR fails 2019 at the specified eight-voter profile | **CONFIRMED** | EVERY fails under both versions; SOME holds for this transition. |
| S4.2c: listed EF1⇒PROPf1 zero cases | **CONFIRMED** | Exact inequality proof, independently of the original floating LP. |
| S4.2d: positive gaps at (3,4),(4,3),(3,5) | **CONFIRMED** | Exact gaps 1/6,1/6,4/15, with rational witnesses. All 24 requested cells resolved below. |
| S4.3a: covered exhaustive (4,5,2) has a priceable PO committee | **CONFIRMED** | Every one of 35,954 voter multisets (759,375 ordered profiles); original's 11,628 candidate multisets cover the same matrices. |
| S4.3b: sampled covered profiles have such a committee | **CONFIRMED by outcome only** | Fresh 20,000 per domain; not a replication of historical sample counts or draws. Original script also rerun unchanged. |
| Universal existence of priceable + PO for arbitrary covered profiles | **PARTIAL** | Exhaustion and finite samples are not a general proof. Without candidate-coverage assumptions the unrestricted statement is false, e.g. fewer than k candidates have any supporters. |
| sm2 depth-1 predicate agreement | **CONFIRMED** | 10,000 identical profiles/version; zero mismatches. Necessary-condition proof in AUDIT.md; no large sampled sm2 search repeated. |
| Required non-vacuity | **CONFIRMED** | Handmade failures and explicit omitted-constraint mutants caught; details below. |

## A. Complete fixed-point results

All 2019 deletion counts are **0**, and all 2019 starting rules already satisfy SM. Every case below is **compatible**. Each table entry is `ordered deletions / multiset deletions`. A book starting rule already satisfies SM exactly when its entry is `0 / 0`.

| (n,m,k) | JR book | EJR book |
|---|---:|---:|
| (2, 3, 2) | 18 / 12 | 12 / 6 |
| (3, 3, 2) | 0 / 0 | 0 / 0 |
| (3, 4, 2) | 0 / 0 | 0 / 0 |
| (3, 4, 3) | 2,580 / 588 | 2,052 / 396 |
| (3, 5, 2) | 0 / 0 | 0 / 0 |
| (3, 5, 3) | 20,760 / 4,740 | 14,760 / 2,730 |
| (4, 3, 2) | 234 / 36 | 228 / 30 |
| (4, 4, 2) | 936 / 144 | 912 / 120 |
| (4, 4, 3) | 468 / 72 | 360 / 36 |
| (4, 5, 2) | 2,340 / 360 | 2,280 / 300 |
| (4, 5, 3) | 2,340 / 360 | 1,800 / 180 |
| (4, 5, 4) | 906,070 / 51,310 | 792,180 / 40,470 |
| (5, 4, 2) | 0 / 0 | 0 / 0 |
| (6, 3, 2) | 2,538 / 72 | 2,532 / 66 |
| (6, 4, 2) | 10,152 / 288 | 10,128 / 264 |
| (6, 4, 3) | 1,981,956 / 11,952 | 1,940,532 / 10,320 |

No ordered domain was omitted or timed out. Largest ordered domain: 16,777,216 profiles. The deletion loop explicitly considers every nonempty X with |X|<=k (and disjointness for 2019), enforcing both clauses. It uses integers throughout, including exact thresholds. At completion every ordered profile agrees with its sorted representative, canonical orbit hashes match multiset computations, and multiset orbit-weighted deletion totals equal ordered totals. See A-comparison.json and all A-*.jsonl. All 64 reruns of unchanged sm.cpp match the multiset deletion totals and compatibility results (original-sm-comparison.json).

## B. All JR committees and the violation

Before: `{x,c,y,u}`, `{x,c,y,v}`, `{x,c,y,w}`.

After voter 3 adds `{x,y}`: those three, plus `{x,y,u,v}`, `{x,y,u,w}`, `{x,y,v,w}`, `{x,u,v,w}`.

Every before committee contains X={x,y}, and the after committee {x,u,v,w} excludes y. The added X is disjoint from voter 3's original {c}; thus EVERY fails under **2019 and book**. SOME does not fail for this update: every candidate subset contained in a before committee is still contained in that same committee afterwards. Original hand6.py agrees. Raw lists: B.json.

## C. Exact price systems and Pareto comparisons

Uniform labelled ballots from `std::mt19937_64`; each ballot is `rng() & ((1<<m)-1)`. Reject profiles missing any candidate. This explicit conditioning gives uniform covered approval matrices, permits empty voter ballots, and avoids the trivial unsupported-candidate obstruction. Each seed starts a fresh generator for its domain.

| Domain | Accepted profiles | Rejected uncovered draws | Seed | Exact LP calls | Runtime (s) |
|---|---:|---:|---:|---:|---:|
| (4,5,2) exhaustive multisets | 35,954 | 16,406 | n/a | 40,341 | 1.181 |
| (5,6,3) random | 20,000 | 4,173 | 202611300731 | 21,572 | 1.980 |
| (6,6,3) random | 20,000 | 2,041 | 202611400734 | 22,426 | 3.188 |
| (6,7,3) random | 20,000 | 2,333 | 202611500737 | 22,410 | 3.157 |
| (7,7,4) random | 20,000 | 1,206 | 202611600740 | 21,688 | 5.827 |

Zero uncovered or failed profiles were silently counted as successes. Each acceptance has exact rational b and payments in C-*-certificates.jsonl. Every accepted committee passed the full rational price-system validator and was compared with every size-k committee for Pareto dominance. Independent Python Fraction replay passed for **115,954** witnesses in 25.696s. Rational tableau arithmetic uses checked integers; no floating feasibility decisions, overflows, or pivot-limit failures occurred.

Both checkers received all **115,954 identical saved profiles** and their accepted committees. For the first 256 profiles in each of five batches, **all committees** were also tested. Result: **145,394 committee checks, 6,240 exact infeasibilities, zero mismatches**, 83.834s. Raw per-batch counts: price-comparison.jsonl; mismatch file is empty. This checks all accepted witnesses against the original, but does not compare every committee at every saved profile.

The original price.py was separately run unchanged: 

```text
exhaustive n=4,m=5,k=2 profiles 11628 no PO+priceable: 0 [] 4
random 5 6 3 profiles 135963 failures 0 []
random 6 6 3 profiles 106428 failures 0 []
random 6 7 3 profiles 113275 failures 0 []
random 7 7 4 profiles 101729 failures 0 []
```

The historical 273,113-profile sample is compared by outcome only; neither fresh samples nor time-dependent rerun counts reproduce it. Candidate-column versus voter-row symmetry counts are reconciled exactly in phase2-audit.json: both represent 15^5=759,375 ordered covered matrices.

## D. Exact EF1 / PROPf1 answer

With n bundles of k items in [0,1], global minimum 0, the largest **positive** shortfall is

`max(0, 1 - 2/k - 1/n, 1 - 2/n - 1/k)`.

A zero entry proves EF1⇒PROPf1; a positive entry refutes it. All positive cells have an exact attaining rational allocation in D.json, rechecked against EF1 and the best possible swap. D-proof.md gives an exact inequality proof for every zero case and the global upper bound for every positive case.

| n \ k | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 0 | 0 | 1/10 | 1/6 | 3/14 |
| 3 | 0 | 0 | 1/6 | 4/15 | 1/3 | 8/21 |
| 4 | 0 | 1/6 | 1/4 | 7/20 | 5/12 | 13/28 |
| 5 | 1/10 | 4/15 | 7/20 | 2/5 | 7/15 | 18/35 |

For example n=2,k=5: own five items each 3/5; other bundle {0,1,1,1,1}. EF1 holds at equality 3>=4−1; T=7/2, best swapped value=17/5, gap=1/10. General witnesses and their exact gaps appear in D.json. All 24 rounded outputs of the original LP agree with the exact answers; its floating arithmetic is not treated as a certificate.

## E. Non-vacuity and failure reporting

- JR checker: a threshold-equality violating group is rejected; mutant replacing >= by > is caught. EJR checker: a 2-cohesive group with only one represented candidate is rejected; mutant testing JR alone is caught. Direct voter-group and candidate-subset formulations also agree on 20,000 checks (seed 419).
- SM checker: SOME and EVERY have distinct negative rule-pair inputs. Mutants omitting each clause are caught. The B transition rejects a return-all-JR implementation. The actual sm2 predicate narrows B-after from 7 committees to 6 under 2019 and to 3 under book; mutant returning all JR is caught.
- Price feasibility rejects an unsupported winner; a mutant dropping winner funding accepts it and is caught. Price-system validation rejects excessive supporter residuals; a mutant omitting residual constraints is caught. The rational simplex rejects x<=0,x>=1; a mutant dropping the latter row is caught.
- Pareto checker rejects a committee weakly dominated with one indifferent voter; a mutant requiring every voter to strictly improve is caught.
- EF1 rejects owned {0,0} versus {1,1}; mutant subtracting two outside maxima is caught. PROPf1 rejects the rational n=2,k=5 example; mutant forgetting removal of the owned item is caught. A constant-zero optimizer is contradicted by the same exact witness.

Raw outputs: nonvacuity.txt, nonvacuity-python.txt, sm2-comparison.txt. Negative inputs are unit controls, not expanded profile searches.

**What failed during development:** the first Phase 1 runner's JSON bookkeeping could not serialize a Path, after the mathematical jobs had run. It was fixed and the complete runner rerun before commitment. A JR negative-control fixture initially missed the intended equality boundary; the mutant-catching test failed as designed. That fixture and the isolated SOME fixture were corrected before commitment; all controls passed. No production mathematical result was changed after opening originals. No requested mathematical run failed or timed out, and no original-versus-independent outcome mismatch was found. These are the only development corrections; see PHASE1.md.

**Limits:** A is finite-domain evidence, C is a finite exhaustion plus samples, and sm2 agreement is depth 1 plus the stated necessity proof. None proves unrestricted compatibility/existence. No claim of novelty was assessed. The original LPs use floating point; their agreement on these runs is not a proof about all possible numeric inputs. The original sm.cpp has a latent initial-empty-value reporting limitation at lines 29,33–35,42, irrelevant to these nonempty JR/EJR starts. Full line-level reasoning and float/multiset/popcount audits are in AUDIT.md.

## Commands and costs

Run from the project root (all output files go under verify/):

```sh
clang++ -O3 -std=c++17 verify/fixpoint.cpp -o verify/fixpoint
clang++ -O3 -std=c++17 verify/price.cpp -o verify/price
python3 verify/run_phase1.py
python3 verify/bd.py
clang++ -O3 -std=c++17 verify/nonvacuity.cpp -o verify/nonvacuity
verify/nonvacuity
python3 verify/nonvacuity.py
python3 verify/phase1_summary.py
python3 verify/replay_certificates.py
# Blinded commit was made here, before the following work.
python3 verify/run_originals.py
clang++ -O3 -std=c++17 verify/compare_sm2.cpp -o verify/compare-sm2
verify/compare-sm2
clang++ -O3 -std=c++17 verify/price_queries.cpp -o verify/price-queries
python3 verify/compare_prices.py
python3 verify/phase2_audit.py
python3 verify/compare_original_sm.py
```

The saved outputs were redirected to their correspondingly named logs. `runs.jsonl` records individual A/C commands, budgets, return codes and elapsed time; `phase1-run-2.log` records the successful full rerun. `original-runs.jsonl` records every original run. Compiled executables are local reproducible artifacts. The wrappers retain original source filenames for line diagnosis. No installation, paid service, or network use. Actual model/API monetary cost is unavailable and is not estimated. Proposals for the main status file are in STATUS-changes.md; PROJECT_LOG.md itself is unchanged.

Largest A invocation: 28.200s including orbit checks. Original full price.py: 245.776s. Session elapsed approximately from 16:07 GMT to 2026-11-30 16:19 GMT; detailed process runtimes overlap and must not be summed as wall time.

## Exact positive-case witnesses

Entries give the owned bundle first, then every outside bundle, with all values rational.

| (n,k) | Bundles |
|---|---|
| (2,5) | [3/5, 3/5, 3/5, 3/5, 3/5]; [0, 1, 1, 1, 1] |
| (2,6) | [2/3, 2/3, 2/3, 2/3, 2/3, 2/3]; [0, 1, 1, 1, 1, 1] |
| (2,7) | [5/7, 5/7, 5/7, 5/7, 5/7, 5/7, 5/7]; [0, 1, 1, 1, 1, 1, 1] |
| (3,4) | [1/2, 1/2, 1/2, 1/2]; [1, 1, 1, 0]; [0, 1, 1, 1] |
| (3,5) | [3/5, 3/5, 3/5, 3/5, 3/5]; [1, 1, 1, 1, 0]; [0, 1, 1, 1, 1] |
| (3,6) | [2/3, 2/3, 2/3, 2/3, 2/3, 2/3]; [1, 1, 1, 1, 1, 0]; [0, 1, 1, 1, 1, 1] |
| (3,7) | [5/7, 5/7, 5/7, 5/7, 5/7, 5/7, 5/7]; [1, 1, 1, 1, 1, 1, 0]; [0, 1, 1, 1, 1, 1, 1] |
| (4,3) | [2/3, 2/3, 2/3]; [1, 1, 1]; [1, 1, 1]; [0, 1, 1] |
| (4,4) | [3/4, 3/4, 3/4, 3/4]; [1, 1, 1, 1]; [1, 1, 1, 1]; [0, 1, 1, 1] |
| (4,5) | [3/5, 3/5, 3/5, 3/5, 3/5]; [1, 1, 1, 1, 0]; [1, 1, 1, 1, 0]; [0, 1, 1, 1, 1] |
| (4,6) | [2/3, 2/3, 2/3, 2/3, 2/3, 2/3]; [1, 1, 1, 1, 1, 0]; [1, 1, 1, 1, 1, 0]; [0, 1, 1, 1, 1, 1] |
| (4,7) | [5/7, 5/7, 5/7, 5/7, 5/7, 5/7, 5/7]; [1, 1, 1, 1, 1, 1, 0]; [1, 1, 1, 1, 1, 1, 0]; [0, 1, 1, 1, 1, 1, 1] |
| (5,2) | [1/2, 1/2]; [1, 1]; [1, 1]; [1, 1]; [0, 1] |
| (5,3) | [2/3, 2/3, 2/3]; [1, 1, 1]; [1, 1, 1]; [1, 1, 1]; [0, 1, 1] |
| (5,4) | [3/4, 3/4, 3/4, 3/4]; [1, 1, 1, 1]; [1, 1, 1, 1]; [1, 1, 1, 1]; [0, 1, 1, 1] |
| (5,5) | [4/5, 4/5, 4/5, 4/5, 4/5]; [1, 1, 1, 1, 1]; [1, 1, 1, 1, 1]; [1, 1, 1, 1, 1]; [0, 1, 1, 1, 1] |
| (5,6) | [2/3, 2/3, 2/3, 2/3, 2/3, 2/3]; [1, 1, 1, 1, 1, 0]; [1, 1, 1, 1, 1, 0]; [1, 1, 1, 1, 1, 0]; [0, 1, 1, 1, 1, 1] |
| (5,7) | [5/7, 5/7, 5/7, 5/7, 5/7, 5/7, 5/7]; [1, 1, 1, 1, 1, 1, 0]; [1, 1, 1, 1, 1, 1, 0]; [1, 1, 1, 1, 1, 1, 0]; [0, 1, 1, 1, 1, 1, 1] |

Final timed replays (Phase 1 content unchanged): B/D 0.130s; C++ non-vacuity 0.016s; Python non-vacuity 0.062s. Commands and return codes: final-small-check-runtimes.json.
