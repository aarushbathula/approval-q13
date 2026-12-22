# Offline depth-one EVERY pilot

An SMT search for a depth-one EVERY witness under JR: a ballot profile where
every JR committee misses a candidate that some single-ballot change forces.
Results: 23 UNSAT, 7 NOT RUN (see [REPORT.md](REPORT.md) and
[results.csv](results.csv)). UNSAT means no depth-one witness at that
(m, k); it does not establish that a voting rule exists. Proofs are in
[proof.md](proof.md).

This pilot ran in its own private repository and was moved here unchanged
apart from path and provenance edits. Commit hashes in REPORT.md and
`COMMIT.txt` refer to that original history, which is not published.

## Run

From the repository root, with `z3-solver` installed (and `cvc5` for the
second-solver checks):

```sh
PYTHONDONTWRITEBYTECODE=1 python s5/depth-one/rerun_controls.py
PYTHONDONTWRITEBYTECODE=1 python s5/depth-one/search.py --m 3 --k 2 --defn 2019 --timeout 7200 --mem-gb 5 --out s5/depth-one/raw/m3-k2-2019.json
PYTHONDONTWRITEBYTECODE=1 python s5/depth-one/run_batch.py
```

`search.py` also accepts the same standalone arguments. The batch driver
requires passing controls and unchanged certified source hashes, runs one
query process at a time in `plan.json` order, and enforces a cumulative wall
budget, charging control wall time as well. Each query also checks the
one-event control first.

`run_batch.py` rebuilds the report only if `history.json` is present; that file is
not published, so from this checkout the stored report is kept.

A finished result is skipped on restart. A SAT result or a FAILED control stops
the batch. UNKNOWN, TIMEOUT, MEMORY, and NOT RUN are inconclusive. UNSAT refers
only to the full depth-one formula at the stated candidate/committee domain,
with electorate size unbounded. It does not imply existence of a voting rule.

Controls sample with replacement. control_profiles.jsonl saves each tested draw,
including repeats and trivial cases. REPORT.md distinguishes tested draws from
distinct ballot multisets. Brute checks and SMT survivors are both stored.

UNSAT exports are complete Encoding A formulas. Multi-solver labels require
cvc5 UNSAT on the export and on independently written encoding B. Otherwise the
result is explicitly single-solver (Z3). The result JSON saves each solver's
verdict separately. Timings and memory are telemetry, not feasibility arithmetic.

## Not included

The SMT exports (about 800 MB), the per-attempt logs in `attempt1/` and
`attempt2/`, `control_profiles.jsonl`, and the guard and diagnostic logs stay
out of the repository. `make_report.py` reads some of them, so it cannot
regenerate REPORT.md from this checkout alone; `rerun_controls.py` and
`search.py` recreate the SMT files they need.
