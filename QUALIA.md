# Qualia-dependent scripts

95 Python files import `qualia`. They fail with `ModuleNotFoundError` unless the client is installed. The repository now includes `tools/qualia_local/qualia.py`, a local stand-in for the parts of the client the scripts use. Run scripts with:

```sh
PYTHONPATH=tools/qualia_local python <script>
```

The stand-in implements `await qualia.add_evidence(kind, description=..., **fields)`, which appends a line to `results/evidence.jsonl`, and `qualia.table(name, ...)`, whose `await table.write(rows, row_ids=...)` saves `results/tables/<name>.json`. `await table.read()` loads that file. If the table was written only to the private Qualia store, `read()` raises `LocalStoreError`. `results/` is gitignored; set `QUALIA_LOCAL_DIR` to change it.

## What was run

Each script cited by the README or PROJECT_LOG (72 Python, 14 C++), and 10 other Qualia importers sampled with a fixed seed, was run with the stand-in. Each run used a fresh clone of the commit, so committed files were not overwritten. A 90-second limit applied. C++ files were syntax-checked only, not executed.

- Ran to completion (exit 0): 59 Python scripts; 14 C++ files passed a syntax check.
- Did not run cleanly: 23 scripts, listed below with the reason.

## Committed outputs that a run changed

A run in a clean clone wrote over these committed files. No file came out identical: git reported a content change for each. The logs are under the run's `runlogs/diffs` folder, not in this repository.

- `s3/pca-audit.json` (written by `s3/audit_pca.py`): different: 1 line(s) replaced by 1. Example new value: `"runtime_seconds": 37.54775404930115`.
- `s3/clone.json` (written by `s3/clone.py`): different: 1 line(s) replaced by 1. Example new value: `"runtime_seconds": 35.887640953063965,`.
- `s3/REPORT.md` (written by `s3/make_report.py`): different: 1 line(s) replaced by 1. Example new value: `The JR/PJR/EJR support-monotonicity issue is separate and was not worked on. For context o`.
- `s3/relabel.json` (written by `s3/relabel.py`): different: 1 line(s) replaced by 1. Example new value: `"runtime_seconds": 54.642834186553955`.
- `s3/validation.json` (written by `s3/validate_costs.py`): different: 1 line(s) replaced by 1. Example new value: `"runtime_seconds": 26.514809131622314`.
- `verify/A-comparison.json` (written by `verify/phase1_summary.py`): different: 834 line(s) replaced by 1. Example new value: `[]`.
- `verify/original-hand6.py.txt` (written by `verify/run_originals.py`): different: 1 line(s) replaced by 1. Example new value: `JR committees at A [('x', 'c', 'y', 'u'), ('x', 'c', 'y', 'v'), ('x', 'c', 'y', 'w')] forc`.
- `verify/original-price.py.txt` (written by `verify/run_originals.py`): different: 5 line(s) replaced by 2. Example new value: `exhaustive n=4,m=5,k=2 profiles 11628 no PO+priceable: 0 [] 5`.
- `verify/original-runs.jsonl` (written by `verify/run_originals.py`): different: 0 line(s) replaced by 66. Example new value: `{"command": ["python3", "<tmp>`.
- `verify/C-5-6-3.json` (written by `verify/run_phase1.py`): **emptied**: the run truncated the file to zero bytes. The committed content was lost in the clone (the real repository was not touched).
- `verify/C-6-6-3.json` (written by `verify/run_phase1.py`): **emptied**: the run truncated the file to zero bytes. The committed content was lost in the clone (the real repository was not touched).
- `verify/C-6-7-3.json` (written by `verify/run_phase1.py`): **emptied**: the run truncated the file to zero bytes. The committed content was lost in the clone (the real repository was not touched).
- `verify/C-7-7-4.json` (written by `verify/run_phase1.py`): **emptied**: the run truncated the file to zero bytes. The committed content was lost in the clone (the real repository was not touched).
- `verify/C-exhaust.json` (written by `verify/run_phase1.py`): **emptied**: the run truncated the file to zero bytes. The committed content was lost in the clone (the real repository was not touched).

The `C-*.json` files were emptied by `run_phase1.py` in the clone. The script opened each output file for writing before it ran the binary, and the binary was missing, so the file was left empty. The run was made before the script gained its guard, which now exits before any file is opened. The committed versions are the only copies of those numbers, and they are intact in this repository. Likewise, `phase1_summary.py` has since gained a guard that leaves `A-comparison.json` unchanged when there are no inputs.

The other changes are regeneration differences (timings, or results written by a different run). Treat the committed files as the record, not as something the script reproduces exactly.

## Scripts that did not run cleanly

| Script | Result | Why |
|---|---|---|
| `audit-checks/effx.py` | timeout | did not finish in 90 s (not a verified failure) |
| `audit-checks/price.py` | timeout | did not finish in 90 s (not a verified failure) |
| `prior-art-alternatives/attempt-2026-11-30/check_rays.py` | fail | needs an uncompiled binary or an intermediate file not in the repo |
| `prior-art-alternatives/attempt-2026-11-30/synthesize.py` | timeout | did not finish in 90 s (not a verified failure) |
| `prior-art-alternatives/coupled-2026-12-01/audit.py` | fail | needs an uncompiled binary or an intermediate file not in the repo |
| `recheck/variants.py` | fail | needs an input argument |
| `s3/compare.py` | timeout | did not finish in 90 s (not a verified failure) |
| `s5/branching/branch_search.py` | fail | needs command-line arguments; run with the arguments in its note |
| `s5/conflict/minimize.py` | fail | needs command-line arguments; run with the arguments in its note |
| `s5/conflict/search.py` | fail | needs command-line arguments; run with the arguments in its note |
| `s5/conflict/verify.py` | fail | needs command-line arguments; run with the arguments in its note |
| `s5/creative/construction/search_targeted_every.py` | fail | needs command-line arguments; run with the arguments in its note |
| `s5/creative/gpu-conflict/conflict_search.py` | fail | needs PyTorch and CUDA (not installed) |
| `s5/creative/gpu-conflict/search_neighbors.py` | fail | needs PyTorch and CUDA (not installed) |
| `s5/session-30m/some-witness/star_search.py` | fail | needs command-line arguments; run with the arguments in its note |
| `verify/compare_original_sm.py` | fail | Needs the `A-*-multi.jsonl` files from `fixpoint`, which are not committed. It passes (64/64) once they are generated; see `verify/README.md`. |
| `verify/compare_prices.py` | fail | Needs the compiled `price-queries` binary. Build with `sh verify/build.sh`; it then passes (145,394 checks, 0 mismatches; `verify/README.md`). |
| `verify/run_originals.py` | timeout | Compiles `audit-checks/sm.cpp` itself, then runs jobs with 240-second limits. Its runs take hours; the 90-second driver limit ended it. See `verify/README.md`. |
| `verify/run_phase1.py` | fail | Needs the compiled `fixpoint`, `price` and `nonvacuity` binaries. Build with `sh verify/build.sh`. Its runs take hours; see `verify/README.md`. |
| `s5/full-conflict/witness_search.py` | fail | needs command-line arguments; run with the arguments in its note |
| `s5/obstruction/run_search.py` | fail | needs an uncompiled binary or an intermediate file not in the repo |
| `s5/session-30m/core-boundary/check_some_failure.py` | fail | needs an uncompiled binary or an intermediate file not in the repo |
| `s5/session-30m/core-feasibility/conditional_hall.py` | fail | needs command-line arguments; run with the arguments in its note |

## Not run

These five scripts call `read()` on tables that were written only to the private store. They were not in the cited or sampled sets, so they were not executed. From the code, they need the private store to read a table; a run without it raises `LocalStoreError`:
- `s5/conflict/record_results.py`
- `s5/maxgpu/audit_pilots.py`
- `s5/maxgpu/deep_search.py`
- `s5/maxgpu/search.py`
- `s5/session-30m/multibranch/review.py`

## Full file list

### `s5/analysis/`
- `core_propagation.py`
- `jr_approval_rule.py`
- `persistence_counterexample.py`
- `validate_core_controls.py`

### `s5/branching/`
- `branch_search.py`
- `record_controls.py`
- `targeted.py`

### `s5/conflict/`
- `record_minimizer.py`
- `record_results.py`

### `s5/constructive/`
- `check_core.py`
- `check_rules.py`
- `run_every.py`
- `verify_every.py`

### `s5/creative/`
- `one-seat-check.py`

### `s5/creative/cascade/`
- `glue_cases.py`
- `record_trace.py`
- `trace_cascade.py`

### `s5/creative/construction/`
- `check_closed_quota.py`
- `check_pav_families.py`
- `check_rules.py`
- `reduce_closed_witness.py`
- `search_small_closed_quota.py`
- `search_targeted_every.py`

### `s5/creative/gpu-conflict/`
- `conflict_search.py`
- `replay_witness.py`
- `search_neighbors.py`

### `s5/creative/quota-one/`
- `check_quota_one.py`

### `s5/full-conflict/`
- `check_full.py`
- `find_control.py`
- `verify_interaction_control.py`
- `witness_search.py`

### `s5/jr-synthesis/`
- `record_controls.py`
- `square_search.py`
- `verify_cut.py`

### `s5/lift/`
- `jr_background.py`
- `jr_gadget.py`
- `minimize.py`
- `replay.py`
- `search.py`

### `s5/maxgpu/`
- `audit_pilots.py`
- `deep_search.py`
- `estimate_cost.py`
- `search.py`
- `smoke.py`
- `summarize.py`
- `summarize_deep.py`

### `s5/obstruction/`
- `anchor_gadget.py`
- `check_seed.py`
- `run_gain_search.py`
- `run_search.py`
- `verify_target.py`

### `s5/session-30m/core-boundary/`
- `campaign.py`
- `check_some_failure.py`
- `recover_diagnostics.py`
- `replay.py`
- `some_failure_target.py`
- `structured.py`

### `s5/session-30m/core-feasibility/`
- `conditional_hall.py`
- `coverage_check.py`
- `coverage_reconvergence.py`
- `crosscheck.py`
- `quota_check.py`
- `reconvergence_both.py`
- `reconvergence_example.py`

### `s5/session-30m/multibranch/`
- `control_evidence.py`
- `diagnostics.py`
- `direct.py`
- `direct_control.py`
- `example.py`
- `extend.py`
- `persistent.py`
- `persistent_control.py`
- `review.py`
- `rich.py`
- `search.py`
- `square_witness.py`
- `subrule_replay.py`
- `triples.py`

### `s5/session-30m/some-witness/`
- `capture_full_653.py`
- `cover_reduction.py`
- `coverage_search.py`
- `downset_check.py`
- `downset_replay.py`
- `graph_replay.py`
- `sample_downsets.py`
- `score_family.py`
- `score_family_replay.py`
- `some_failure_combined.py`
- `some_failure_replay.py`
- `star_search.py`
- `targeted_m6.py`
- `union_graph_replay.py`
- `union_repair.py`

### `s5/session-30m/two-seat/`
- `check_av_boundary.py`
- `check_independent.py`
