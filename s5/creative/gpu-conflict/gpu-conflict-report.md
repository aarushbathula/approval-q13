---
qualia: writeup
---

# GPU search for a support-monotonicity conflict

## Result

Nine sampled complete predecessor downsets expanding the known six-voter, six-candidate, three-seat SOME-failure example each have a nonempty correspondence satisfying justified representation (JR) and both book-style support-monotonicity clauses. Six downsets have 4,096 profiles and three have 8,192 profiles. The result is a finite compatibility check on these selected domains, not a full-domain existence theorem. [[claim:C-bb798b881f3a]]

A complete predecessor downset consists of all profiles obtained by deleting zero or more approvals from each ballot of a specified top profile. The six smaller expansions add one approval to the previously studied top profile; the three larger expansions add two. Their selection is reproducible from random seed 20261202. The search uses actual approval ballots and all size-three committees; it does not impose artificial eligibility restrictions. [[claim:C-8ef0f920e83b]]

## Checks and method

For each support event, a voter adds a nonempty support set, including sets that overlap the old ballot. SOME requires a target winner containing the set whenever some source winner contains it; EVERY requires all target winners to contain it whenever all source winners do. Starting from all JR committees, the algorithm simultaneously removes source committees without SOME witnesses and target committees forbidden by EVERY, repeating until stable or some profile has no winners. A nonempty fixed point explicitly supplies a rule on that graph; an empty set is an impossibility candidate that requires independent replay. The finite deletion method and its scope are described in the earlier proof. [[claim:C-9f294f440e80]]

The GPU computes eligibility using integer candidate masks and repeated tensor reductions; a CPU implementation independently tests JR by literal voter groups and applies event-by-event deletion. Their fixed-point winners agree on all sampled downsets. A separate consumer reconstructed events by enumerating target ballots and support sets, checked literal group JR, and replayed the saved 8,192-profile witness with 156,672 events. The small smoke downset and the planted satisfiable and unsatisfiable controls were also checked with a SAT encoding; the artificial controls are not JR impossibility examples. [[claim:C-8ef0f920e83b]] [[claim:C-85450d1d59c5]] [[claim:C-a38879c4489a]]

The independent event-generator replay covers the cited large witness and smoke cases. For the other sampled downsets, GPU and CPU closure use the same generated event list, although the separate group-JR and closure implementations agree. This limits the degree of implementation independence for those other results. [[claim:C-8ef0f920e83b]] [[claim:C-a38879c4489a]]

## Kernel benchmark

The same tensor operations were timed on an NVIDIA L4 and on one CPU core, using the same generated profiles and events. Timings include JR eligibility, event tensor construction, data transfer, and the complete fixed-point calculation, after GPU warmup. They exclude graph/event generation, the independent CPU verifier, file output, and framework startup. Throughput is profile count divided by this kernel-section time, so comparisons across workload sizes also change the number of events per profile. [[claim:C-57f71ea2a22a]]

| Downset profiles | Backend | Time (ms) | Profiles/s | Peak memory (MiB) |
| ---: | --- | ---: | ---: | ---: |
| 512 | L4 | 4.94 | 103,604 | 1.81 device allocations |
| 512 | One CPU core | 8.78 | 58,313 | 5,092.68 process high-water RSS |
| 2,048 | L4 | 18.07 | 113,362 | 11.53 device allocations |
| 2,048 | One CPU core | 52.22 | 39,219 | 5,108.63 process high-water RSS |

Table: Warmed tensor-section benchmark on the same inputs. [[claim:C-57f71ea2a22a]]

The memory figures are different measures: GPU values are peak PyTorch device allocations, while CPU values are process-lifetime resident-memory high-water marks in a process that has already initialized the GPU runtime. The CPU figures are not isolated allocation peaks for the CPU calculation and should not be compared directly with device memory. The kernel speedup does not establish an end-to-end speedup, because graph generation and exact verification are excluded. [[claim:C-da5e36bd8cb3]]

## Reproduction

Run from the workspace root with PyTorch and CUDA, `python-sat`, `tqdm`, and the Qualia Python client available:

```sh
python s5/creative/gpu-conflict/conflict_search.py --mode smoke
python s5/creative/gpu-conflict/replay_witness.py s5/creative/gpu-conflict/real-smoke.json s5/creative/gpu-conflict/artificial-sat.json s5/creative/gpu-conflict/artificial-unsat.json s5/creative/gpu-conflict/downset-2048.json s5/creative/gpu-conflict/neighbor-07.json
python s5/creative/gpu-conflict/conflict_search.py --mode benchmark
python s5/creative/gpu-conflict/search_neighbors.py
```

The benchmark and search write named runtime-table records and saved witness JSON files. The search checks its elapsed-time budget between completed cases, applies a per-GPU-closure timeout, writes a checkpoint after each completed case, and has an outer process timeout in the executed command. It does not automatically resume a partial checkpoint. If a future search produces an empty fixed point, the saved data must be independently checked and minimized before treating it as a full-domain obstruction.
