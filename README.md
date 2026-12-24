# Project Edgeworth

Project Edgeworth studies open questions in computational social choice. The focus is Question 13 in [Lackner and Skowron's book](https://link.springer.com/chapter/10.1007/978-3-031-09016-5_7): can an approval-based committee rule guarantee justified representation (JR) and still respond consistently when a voter adds approvals?

**The general question is still open.** The repository has two proved special cases, counterexamples to natural approaches, and the code behind them.

## The question

The rule returns committees of size `k`. JR means: if at least `n/k` voters all approve a common candidate, every winning committee includes someone approved by a member of that group.

Replace a voter's ballot `B` by `B ∪ X`. The book asks for two guarantees:

- **SOME:** if some winner before the change contains all of `X`, some winner after the change does too.
- **EVERY:** if every winner before the change contains all of `X`, every winner after the change does too.

Here `X` may overlap `B`. The disjoint version in [Sánchez-Fernández and Fisteus (2019)](https://arxiv.org/abs/1710.04246) restricts `X` to be disjoint from `B`. A rule meeting the book's guarantees therefore also meets the disjoint version, but not conversely.

## Why it matters

Justified representation and support monotonicity are both basic demands. The proportional rules studied by Sánchez-Fernández and Fisteus (2019) fail the strong form of support monotonicity. The results below give positive answers in restricted cases, and counterexamples suggest the difficulty starts at `k = 3` with `n > k`. These are special cases, not a resolution of Q13.

## What is proved

- **Two seats.** The rule returns every approval-maximising pair that satisfies JR. It is nonempty, and its winners satisfy EJR and both clauses ([two-seat proof](s5/session-30m/two-seat/TWO-SEAT-PROOF.md); a JR maximiser exists by [Aziz et al., Theorem 3](https://cgi.cse.unsw.edu.au/~tw/abcefwscw17.pdf), k = 2). The check below is bounded; the all-sizes claim rests on the proof.
- **At least as many seats as voters** (`n ≤ k ≤ m`). A matching-based rule satisfies JR and both clauses on every profile ([quota-one proof](s5/creative/quota-one/QUOTA-ONE-PROOF.md)). This is a written proof only.

## What fails, and why

- **The EVERY-only shortcut.** On one checked domain (2,048 profiles, a complete downset of a six-voter, six-candidate top profile), the greatest EVERY-only correspondence fails SOME, while a smaller nonempty rule satisfies both clauses ([example](s5/session-30m/some-witness/REPORT.md); [trace](s5/creative/cascade/CASCADE.md)).
- **The quota-block extension** gives JR and SOME for arbitrary sizes but fails EVERY ([proof note](s5/creative/construction/QUOTA-BLOCK-PROOF.md)). For `k ≥ 3`, maximizing approval score over JR committees can fail either clause ([examples](s5/session-30m/some-witness/REPORT.md#why-jr-constrained-approval-scoring-does-not-extend-unchanged)).

## Exact search

The [finite-deletion argument](proofs/candidate6.md) removes JR winners that fail SOME or EVERY until nothing changes. The 2019 paper suggested solver-based search for these questions. The [GPU pilot](s5/creative/gpu-conflict/gpu-conflict-report.md) cross-checks selected results on the CPU. The [largest run](s5/maxgpu/deep-019-summary.json) covers eight overlapping families of 524,288 profiles, not the whole domain. Raw checkpoints are private, available on request.

A separate [depth-one SMT pilot](s5/depth-one/README.md) searched for a profile where every JR committee misses a candidate forced by one ballot change. It found no such witness (UNSAT) at 23 of its 30 (m, k, definition) settings; the other 7 were not run. That rules out depth-one witnesses there, not deeper ones, and does not show that a rule exists.

## How to check it

Requires Python 3.10 or later. Both scripts use only the standard library:

```sh
python audit-checks/hand6.py
python audit-checks/two_seat_check.py
```

`hand6.py` prints the JR committees for a hand-built 8-voter profile; the failure of EVERY follows from the printed sets. `two_seat_check.py` checks every anonymous profile with n ≤ 6 and m ≤ 4, and with n ≤ 4 and m = 5, for nonemptiness, EJR, and SOME and EVERY with |X| ≤ 2 (larger X has a false antecedent). Scripts that import the Qualia client run with the local stand-in in `tools/qualia_local` (`PYTHONPATH=tools/qualia_local python <script>`); see [QUALIA.md](QUALIA.md) for what runs and what needs the private store.

## What's next

The positive proofs still need a full literature review, especially for ties and overlapping approvals. For `k ≥ 3` and `n > k`, the open question is whether a SOME deletion can create an EVERY obligation no winner can meet. I would rather find a general argument or a small example than run more similar searches.

## Prior art

[Aziz et al. (2017)](https://cgi.cse.unsw.edu.au/~tw/abcefwscw17.pdf) introduced JR and EJR. Their Theorem 3 (Section 4) gives JR for approval voting at `k = 2` when ties favour JR committees. That is existence only, with nothing on monotonicity.

[Sánchez-Fernández and Fisteus (2019)](https://arxiv.org/abs/1710.04246) define strong and weak support monotonicity, with and without population increase. Approval voting and satisfaction approval voting meet the strong version without population increase, called SMWOPI here (their Theorem 3). Perfect representation conflicts with strong monotonicity with population increase and with committee monotonicity (their Theorems 8 and 9). No rule they study that satisfies PJR also meets strong SMWOPI. Section 7 leaves EJR and PJR open, and Table 2 marks JR, PJR and EJR as "Wk.(Str.?)" for strong SMWOPI. Lackner and Skowron ([arXiv:2007.01795v5](https://arxiv.org/abs/2007.01795v5), Definition 3.3 in Section 3.4; Q13 in Section 7.1) ask whether JR is compatible with support monotonicity without additional voters, where X may overlap B. Definition 3.3 has no disjointness condition. The published Springer edition's numbering may differ. Q13 states that AV and SAV are the only rules known to satisfy Definition 3.3, and neither is proportional.

Nearby newer work: [Kehne, Schmidt-Kraepelin and Sornat (2025)](https://arxiv.org/abs/2506.18643) give a randomized rule with ex-post EJR+ and ex-ante probability monotonicity. [J. Peters (2024)](https://arxiv.org/abs/2410.10095) treats lotteries and non-resolute rules. Neither, as far as checked, treats the set-valued SOME and EVERY clauses used here.

For k = 2, the two-seat rule satisfies EJR, hence PJR and JR, and both book clauses, hence strong SMWOPI. If the proof is correct, this answers the 2019 compatibility question for k = 2 only; that question concerns rules for every k. The bounded brute-force check covers EJR and both clauses on the small domains listed under How to check it; the all-sizes claim rests on the written proof. The n ≤ k rule answers the JR case when seats are at least voters. A focused search found no earlier statement of either result. It was not exhaustive, so no novelty is claimed. The search is dated 2 December 2026 ([record](s5/creative/literature/PRIOR-ART.md)).

## AI use

I chose the question and the leads to pursue, and directed the work toward proofs and small counterexamples. Claude and Qualia explored proof ideas, wrote and ran code, and drafted notes. Codex, a second AI agent, re-ran selected computations and did a literature search; I reviewed its results before merging them.

## Licence

Code is under the [MIT licence](LICENSE). Text (this README, the notes and the proofs) is under [CC BY 4.0](LICENSE-TEXT.md). Third-party papers and other external material are cited by link, not included.
