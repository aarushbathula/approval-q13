# Depth-one EVERY pilot

Session started 2026-11-30; report date 2026-12-01. Offline; no novelty claim. S2 remains DEAD. Nothing was sent or published at the time.

## Verdict

Status counts: NOT RUN: 7, UNSAT: 23.

no depth-1 EVERY witness for the (m,k) marked UNSAT

This does not establish existence of a rule. Other verdicts are inconclusive. No depth-two search was run.

Every search row uses integer counts for every ballot subset, including the empty subset; electorate size is unbounded. Only JR is encoded.

| m | k | Definition | Verdict | Solver / validation | Wall seconds | Peak bytes |
|---:|---:|---|---|---|---:|---:|
| 3 | 2 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.26320750000000004 | 73269248 |
| 3 | 2 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.135398792 | 73416704 |
| 4 | 2 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.4870385 | 75661312 |
| 4 | 2 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.6271766670000001 | 77660160 |
| 4 | 3 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.21982341600000002 | 74481664 |
| 4 | 3 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.292196083 | 75612160 |
| 5 | 2 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 4.688389249999999 | 78905344 |
| 5 | 2 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 6.898655667 | 101236736 |
| 5 | 3 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 2.602340375 | 84705280 |
| 5 | 3 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 4.372685042 | 91537408 |
| 5 | 4 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 0.577650917 | 78053376 |
| 5 | 4 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 1.089873166 | 81854464 |
| 6 | 2 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 63.491618167 | 159039488 |
| 6 | 2 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 86.5286435 | 334233600 |
| 6 | 3 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 76.564529084 | 125452288 |
| 6 | 3 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 183.023505959 | 198311936 |
| 6 | 4 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 15.821911083000002 | 118177792 |
| 6 | 4 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 50.637872417000004 | 176766976 |
| 6 | 5 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 1.9817968329999998 | 88457216 |
| 6 | 5 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 8.787206792000001 | 106102784 |
| 7 | 2 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 815.94868275 | 716898304 |
| 7 | 2 | book | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 1011.309629792 | 1102004224 |
| 7 | 3 | 2019 | UNSAT | Z3 + cvc5 export A + independent encoding B (cvc5) | 2476.742320333 | 1028620288 |
| 7 | 3 | book | NOT RUN | Z3 | — | — |
| 7 | 4 | 2019 | NOT RUN | Z3 | — | — |
| 7 | 4 | book | NOT RUN | Z3 | — | — |
| 7 | 5 | 2019 | NOT RUN | Z3 | — | — |
| 7 | 5 | book | NOT RUN | Z3 | — | — |
| 7 | 6 | 2019 | NOT RUN | Z3 | — | — |
| 7 | 6 | book | NOT RUN | Z3 | — | — |

## Controls

Control verdict: RUNNING. Recorded checks passed: 42 of 42. Failures: 0.

Control code commit: `93131f90a3eaee28af9f94ce47e6c1942e259b7d`. Source hashes are in controls.json.

| Check | Domain | Definition | n | Engine | Actual | Expected | Verdict |
|---|---|---|---|---|---|---|---|
| C1-JR-2019 | (6,4) | 2019 | 8 | Z3 | [15, 23, 39, 29, 45, 53, 57] | [15, 23, 39, 29, 45, 53, 57] | PASS |
| C1-survivors-2019 | (6,4) | 2019 | 8 | Z3 | [15, 23, 39, 29, 45, 53] | [15, 23, 39, 29, 45, 53] | PASS |
| C1-brute-2019 | (6,4) | 2019 | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53]] | PASS |
| C1-JR-book | (6,4) | book | 8 | Z3 | [15, 23, 39, 29, 45, 53, 57] | [15, 23, 39, 29, 45, 53, 57] | PASS |
| C1-survivors-book | (6,4) | book | 8 | Z3 | [15, 23, 39] | [15, 23, 39] | PASS |
| C1-brute-book | (6,4) | book | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39]] | PASS |
| C3-3-2-2019 | (3,2) | 2019 | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-3-2-book | (3,2) | book | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-4-2-2019 | (4,2) | 2019 | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-4-2-book | (4,2) | book | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-4-3-2019 | (4,3) | 2019 | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-4-3-book | (4,3) | book | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-5-2-2019 | (5,2) | 2019 | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-5-2-book | (5,2) | book | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-5-3-2019 | (5,3) | 2019 | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-5-3-book | (5,3) | book | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-5-4-2019 | (5,4) | 2019 | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C3-5-4-book | (5,4) | book | unbounded | Z3 | "unsat" | "unsat" | PASS |
| C4-2019-disabled=False | (6,4) | 2019 | 8 | Z3 | "sat" | "sat" | PASS |
| C4-cvc5-export-2019-disabled=False | (6,4) | 2019 | 8 | cvc5 | "SAT" | "SAT" | PASS |
| C4-2019-disabled=True | (6,4) | 2019 | 8 | Z3 | "unsat" | "unsat" | PASS |
| C4-cvc5-export-2019-disabled=True | (6,4) | 2019 | 8 | cvc5 | "UNSAT" | "UNSAT" | PASS |
| C5-2019-use-x | (6,4) | 2019 | 8 | Z3 | [7, 7] | [7, 7] | PASS |
| C5-brute-2019-use-x | (6,4) | 2019 | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | PASS |
| C5-2019-drop-f | (6,4) | 2019 | 8 | Z3 | [7, 6] | [7, 6] | PASS |
| C5-brute-2019-drop-f | (6,4) | 2019 | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53]] | PASS |
| C5-2019-strict | (6,4) | 2019 | 8 | Z3 | [15, 15] | [15, 15] | PASS |
| C5-brute-2019-strict | (6,4) | 2019 | 8 | Z3 + independent brute | [[15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60], [15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60]] | [[15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60], [15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60]] | PASS |
| C5-2019-drop-disjuncts | (6,4) | 2019 | 8 | Z3 | [7, 7] | [7, 7] | PASS |
| C5-brute-2019-drop-disjuncts | (6,4) | 2019 | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | PASS |
| C4-book-disabled=False | (6,4) | book | 8 | Z3 | "sat" | "sat" | PASS |
| C4-cvc5-export-book-disabled=False | (6,4) | book | 8 | cvc5 | "SAT" | "SAT" | PASS |
| C4-book-disabled=True | (6,4) | book | 8 | Z3 | "unsat" | "unsat" | PASS |
| C4-cvc5-export-book-disabled=True | (6,4) | book | 8 | cvc5 | "UNSAT" | "UNSAT" | PASS |
| C5-book-use-x | (6,4) | book | 8 | Z3 | [7, 7] | [7, 7] | PASS |
| C5-brute-book-use-x | (6,4) | book | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | PASS |
| C5-book-drop-f | (6,4) | book | 8 | Z3 | [7, 6] | [7, 6] | PASS |
| C5-brute-book-drop-f | (6,4) | book | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53]] | PASS |
| C5-book-strict | (6,4) | book | 8 | Z3 | [15, 15] | [15, 15] | PASS |
| C5-brute-book-strict | (6,4) | book | 8 | Z3 + independent brute | [[15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60], [15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60]] | [[15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60], [15, 23, 39, 27, 43, 51, 29, 45, 53, 57, 30, 46, 54, 58, 60]] | PASS |
| C5-book-drop-disjuncts | (6,4) | book | 8 | Z3 | [7, 7] | [7, 7] | PASS |
| C5-brute-book-drop-disjuncts | (6,4) | book | 8 | Z3 + independent brute | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | [[15, 23, 39, 29, 45, 53, 57], [15, 23, 39, 29, 45, 53, 57]] | PASS |

Seeded comparisons validate implementation on the saved profiles; they are not evidence of absence of a witness. The independently written brute-force checker imports no encoding helpers.

| Definition | Profiles tested | Nontrivial (survivors fewer than JR) | Distinct ballot multisets | Distinct nontrivial multisets |
|---|---:|---:|---:|---:|
| 2019 | 70 | 24 | 43 | 1 |
| book | 70 | 34 | 43 | 9 |

Committee lists in the controls use bit masks: bit c denotes candidate c. C4 tests exclusion to emptiness with artificial inadmissibility. Each mutant uses the same Encoding class and flags. C3 uses unrestricted electorate size. All C3 results beside search queries are saved in the corresponding raw result.

## Proofs and provenance

Proofs committed before controls at `18d89fd`. Current search implementation pin: `bfb6623d1b8e6729771d6af5bc5ca3c3296e0753`. The stored COMMIT.txt identifies the search implementation; raw results record it per query.

The written proofs cover the witness implication for labelled rules, count sufficiency, the exact encoding, the one-event obstruction, and the two SAT implications. No proof-assistant check is claimed. Full decided Encoding A formulas for UNSAT are under smt2/. A result receives a multi-solver label only if cvc5 also returns UNSAT on that export and on separately written direct encoding B. Each result records versions and metadata.

JR, PJR and EJR are distinct. The all-JR correspondence satisfies SOME under both definitions (see recheck/some-jr.md). Prior-art attributions, from the project's private status log only: [Dong–J. Peters](https://arxiv.org/abs/2605.04612); [J. Peters](https://arxiv.org/abs/2410.10095); [Sánchez-Fernández–Fisteus](https://aamas.csc.liv.ac.uk/Proceedings/aamas2019/pdfs/p485.pdf), whose open question concerns PJR/EJR with strong SMWOPI and whose conclusion suggests SAT. No new literature search was made.

## Failures, reruns and changes

Search code commits represented in current result rows: `bfb6623d1b8e6729771d6af5bc5ca3c3296e0753`. Each row retains its own committed implementation identifier.

- A syntax-compilation attempt used the host default bytecode cache location and was denied before creating that directory. It was rerun successfully with the bytecode cache confined to s5/.pycache. No solver/control code change was involved.
- A read-only process-status inspection was denied by the sandbox. Progress is instead checked from the flushed raw control records; cause of the denial was the sandbox diagnostic.
- Reporting and sequential batch-driver files were added while the initial controls were running. The Encoding A, brute checker, and control-runner sources remained unchanged from the control commit. The unexecuted depth-two proposal and encoding B proof were added before search.
- Before any encoding B run, its negative unit constants were changed to the standard SMT-LIB form (- 1), found during code review. No observed solver result prompted this change.
- CLI scripts were marked executable before search. This changed file modes only; the source hashes certified by controls are unchanged.
- Before search, the batch budget was made conservative by charging the completed control wall time against the total budget as well as query wall times. No solver or control source changed.
- While controls ran, make_report.py was expanded to emit proposed STATUS changes, distinguish repeated draws from distinct ballot multisets, and describe the conservative budget. These reporting changes do not alter the certified SMT or brute-force decisions.
- Before search, reporting assertions were strengthened to replay Encoding A export hashes and check the transitive closure of the proved SAT implications. Solver/control sources remained unchanged.
- The first full control run passed. Preliminary searches then produced parser exceptions in cvc5 after Z3 UNSAT for singleton-support sums; those preliminary rows were UNKNOWN, not promoted to UNSAT. Every preliminary raw row and export is retained under attempt1/.
- The batch was intentionally stopped after the active query by a reporting exit. The nonzero batch exit was this requested internal pause, not a solver/control failure. No query was interrupted.
- parser_diagnostic.json isolates the issue: cvc5 rejects the singleton sum (+ q), while the equivalent q parses and returns SAT. The portable serializer now removes only singleton associative applications, proved value-preserving in proof.md. Independent B constructors avoid such applications separately.
- After preliminary results, search.py changed serialization, added C3 exports, and preserved an already-decided Z3 UNSAT if optional validation stops. Encoding A construction and its survivor/final clauses did not change. The control runner gained cvc5 replay of both C4 outcomes and C3 exports.
- All controls and all searches are being replayed on the amended committed code. Initial control and query wall times are charged against the total budget. No control failed and no expected control value was edited.
- During the amended control run, reporting was expanded to show each preliminary domain and diagnostic, include its recorded wall costs, and name each control engine. Search, serializer, independent encoding, and control sources remained unchanged.
- After the amended full control pass, report assertions were expanded to validate C3 export hashes, dual-solver labels, and the recorded byte-for-byte identity of both full profile-comparison runs. No search or control source changed.
- The amended (m,k)=(7,3), book query saved Z3 UNSAT and its full export, but its internal thread guard did not finalize the record at the observed wall limit. The batch was manually interrupted. The log-mtime wall estimate and missing peak-memory metadata are recorded under attempt2/incident.json; this attempt did not meet the resource-reporting requirement.
- An initial attribution of the guard failure to the native call was withdrawn: cause unknown. A bounded native-thread diagnostic was externally killed before it isolated the cause. Its raw output is retained. A file-handle control verified the stopped query was no longer holding its log.
- Resource supervision was moved to a separate parent process using kernel kill and wait4 child peak statistics, with live RSS sampling. Local allocation diagnostics validate the RSS field on this machine. Z3 and each cvc5 call now run sequentially in separate supervised children; optional cvc5 checks are capped per call to leave time for remaining integer searches.
- The Encoding class was moved, without source changes, into engine.py. encoding_source_identity.json records identical source hashes. The only active encoding is shared by the search wrapper and controls. No mathematical constraints, expected control values, or electorate bounds changed.
- Full controls and the interrupted domain will be replayed after external-guard failure-injection controls. Completed earlier domain results remain associated with their original committed code. Earlier control, interrupted query and diagnostic wall times are charged against the total budget.
- Report formatting changes after earlier results added preliminary commit hashes, a committee-mask legend, explicit V/N labels in proposed STATUS changes, and earlier-attempt costs. Search constraints remained unchanged.

Preliminary control verdict: PASS. Preliminary query statuses: UNKNOWN: 6, UNSAT: 8. Records retained in attempt1/.

Preliminary control code commit: `89d0b82401e725564737d9db75b0d1cfda67495f`. Preliminary search code commits: `2cf890b7b070fd6fee53221378fe298d403d4ae5`.

| Preliminary domain | Definition | n | Engine | Verdict | Diagnostic |
|---|---|---|---|---|---|
| (3,2) | 2019 | unbounded | single-solver (Z3) | UNKNOWN | RuntimeError: invalid kind 'ADD', expected Terms with kind ADD must have at least 2 children and at most 67108863 children (the one under construction has 1) |
| (3,2) | book | unbounded | single-solver (Z3) | UNKNOWN | RuntimeError: invalid kind 'ADD', expected Terms with kind ADD must have at least 2 children and at most 67108863 children (the one under construction has 1) |
| (4,2) | 2019 | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (4,2) | book | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (4,3) | 2019 | unbounded | single-solver (Z3) | UNKNOWN | RuntimeError: invalid kind 'ADD', expected Terms with kind ADD must have at least 2 children and at most 67108863 children (the one under construction has 1) |
| (4,3) | book | unbounded | single-solver (Z3) | UNKNOWN | RuntimeError: invalid kind 'ADD', expected Terms with kind ADD must have at least 2 children and at most 67108863 children (the one under construction has 1) |
| (5,2) | 2019 | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (5,2) | book | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (5,3) | 2019 | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (5,3) | book | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (5,4) | 2019 | unbounded | single-solver (Z3) | UNKNOWN | RuntimeError: invalid kind 'ADD', expected Terms with kind ADD must have at least 2 children and at most 67108863 children (the one under construction has 1) |
| (5,4) | book | unbounded | single-solver (Z3) | UNKNOWN | RuntimeError: invalid kind 'ADD', expected Terms with kind ADD must have at least 2 children and at most 67108863 children (the one under construction has 1) |
| (6,2) | 2019 | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |
| (6,2) | book | unbounded | Z3 + cvc5 export A + independent encoding B (cvc5) | UNSAT | — |

The interrupted attempt at (7,3), book, Z3, n unbounded saved UNSAT but did not meet the resource-recording protocol. Its estimated wall seconds were 7227.475700378418 (batch interrupt log mtime minus started_utc, approximately second precision); peak memory was NOT RECORDED. cvc5 A was NOT FINISHED; cvc5 B was NOT RUN. This attempt is archived rather than treated as a clean completed run. Underlying cause: unknown.

External resource-guard controls: PASS. Source commit: `8b97936d280bd830322def4a2ad33aa05c4a96be` (provenance recorded after the run; sources unchanged).

| Resource control | Expected | Actual | Wall seconds | Child peak bytes |
|---|---|---|---:|---:|
| native | TIMEOUT | TIMEOUT | 1.0050101280212402 | 14974976 |
| memory | MEMORY | MEMORY | 0.11994099617004395 | 187727872 |
| normal | EXITED | EXITED | 0.10960587500000019 | 31834112 |

## Costs and limits

Recorded query wall seconds: 4813.092152085001. Control wall seconds: 70.044337375. Earlier attempt wall seconds charged to budget: 11651.804973309198.
Query limit seconds: 7200; session search budget seconds: 43200; memory limit GB per query: 5. Earlier completed rows record a single solver process's own peak. The repaired runner records each sequential solver child's own peak using wait4 and monitors live RSS from an external controller; the table reports the largest per-process peak, including the controller. This is not a measurement of summed process-group RAM. The earlier thread-guard attempt failed the nominal wall cap and lacked a peak record, as disclosed above. Control wall time is also charged against that cumulative budget. Only one query and one solver child run at a time; the supervising parent does not solve. Optional cvc5 calls on the repaired runner are capped at 300 seconds each, within the query cap. Idle time and unmetered planning/editing are excluded from the execution-time ledger. Token and dollar costs were not metered.

The depth-two proposal is in proof.md; it was not executed. Claims of universal absence are limited to the UNSAT domains in the table. No cause is inferred for an inconclusive result beyond the saved solver or watchdog reason.

## Reporting-rule audit

- R1 — MET: This entire report is generated by make_report.py from raw JSON and JSONL. Assertions validate verdict domains, control counts, comparison agreement, and SAT implication consistency.
- R2 — MET: Controls run the same encoding code with flags; source hashes and commit identify it. Nontrivial comparison counts are tabulated. Mutants and artificial inadmissibility can fail.
- R3 — MET: Causes are stated only as recorded diagnostic reasons; otherwise cause unknown.
- R4 — MET: Process claims name commits above. No blinded or pre-registration claim is made.
- R5 — MET: Each result names its candidate/committee domain, definition and solver; n is explicitly unbounded for search and fixed for profile controls.
- R6 — MET: Solver and brute-force decisions use integers. Timings and memory telemetry do not affect mathematical feasibility. Seeded comparisons are implementation checks only.
- R7 — MET: Failures, reruns, changes and inconclusive or unrun domains are listed explicitly. Resource-protocol compliance was NOT MET by the interrupted archived attempt; the revised guard has separate fault-injection controls.
- R8 — MET: JR is kept separate from PJR/EJR; SOME and the requested local-source citations are stated above.
