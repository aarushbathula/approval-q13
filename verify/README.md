# verify/

Independent checks of the finite results in `proofs/candidate6.md` and the `s5/` notes.

## Build the C++ tools first

```sh
sh verify/build.sh        # uses clang++ by default; set CXX to change
```

This writes `fixpoint`, `price`, `nonvacuity`, `price-queries`, `compare-sm2` and `original-sm` into this folder. They are gitignored.

## Scripts

| Script | Needs | What it does | Runtime |
|---|---|---|---|
| `compare_original_sm.py` | `fixpoint` and the `A-*-multi.jsonl` files it writes | Checks 64 original runs against the multiset results. Prints `64/64 original multiset runs agree exactly`. | Seconds, after the 16 `fixpoint ... multi` runs. Tested: 64/64 passed. |
| `compare_prices.py` | `price-queries` and the committed `C-*-certificates.jsonl` | Replays the price certificates with exact arithmetic. | Completed on the test machine: all 5 certificate files, 145,394 checks, 0 mismatches, 185 seconds. |
| `run_phase1.py` | `fixpoint`, `price`, `nonvacuity` | Regenerates the `A-*` and `C-*` outputs. Its certificate runs have limits of 900–1200 seconds each. | Hours. Not run to completion. |
| `run_originals.py` | `clang++`; compiles `audit-checks/sm.cpp` itself | Reruns the original code, with 240-second limits per run. | Hours. Not run to completion. |

The `A-*-multi.jsonl` files and the `C-*` outputs are generated, not committed (except the certificate files, which are committed). Running these scripts writes into this folder. Commit only what you intend to keep.
