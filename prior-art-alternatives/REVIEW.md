# Prior-art review: three alternatives to candidate 6

**Search date:** 30 November 2026 (Europe/London). **Scope:** the three questions discussed in the preceding Codex answer: equal-size PROPf1 plus efficiency; priceability plus Pareto optimality; and subjective EF1 plus Pareto optimality with market EF1. This is a source-led review of the questions and closest later work, not a proof audit or a guarantee that every unpublished result was found. No result here is called novel. No pilot was run.

## Executive finding

| Question | Best current status from sources checked | Research implication |
|---|---|---|
| Equal-size PROPf1 + PO | **May resolve this; not checked against a full manuscript.** A June/August 2026 talk abstract by Anna Bogomolnaia claims existence of fully efficient allocations proportional “up to one upgrade” for fixed quotas. An accessible full cardinal proof/definition was not located. This appears likely to cover the equal-quota PROPf1 question, but equivalence has **not** been established from the abstract alone. | Do not start a counterexample search on the premise that the question is open. Obtain the cardinal manuscript or exact theorem first. The earlier recommendation of this as the best fallback is withdrawn. |
| Priceability + PO committee | **Explicitly open in a 3 November 2026 paper**, under the Peters–Skowron priceability definition. Closely related core+, Lindahl priceability, affordable PAV, and priceable completions do not supply both properties in that paper. | Strongest surviving fallback of these three, conditional on a broader forward-citation and unpublished-work check. |
| Subjective EF1 + PO + market EF1 | Explicit question in the market-values paper. Its own appendix rules out replacing PO by the stronger fPO. I found no primary source resolving the PO version. | Plausible third option, but distinguish equal market values (balancedness) from arbitrary additive market values and confirm later status before a pilot. |

“Open” above means **open according to the cited recent primary source**, not certified open as of every unpublished result. The source-specific claims below are **C** in the project's ledger convention. Search nonmatches are **N** and never prove absence.

## Search method and coverage

I read the existing project prior-art ledger and nine-candidate audit (not in this repository), then searched the web on 30 November 2026 for exact terms and nearby concepts: `PROPf1`, `PROP1f`, `proportional up to one upgrade`, `fair division under objective constraints`, `balanced EF1 fPO`, `priceability Pareto optimality committee`, `affordable PAV`, `market values EF1 Pareto optimal`, and combinations with 2026. I checked original papers, later author papers, and the Bogomolnaia talk abstract. Search results also surfaced secondary summaries, but status conclusions below rest on primary papers or an author talk abstract.

Coverage limits: I did not complete a systematic citation graph for every seed paper, inspect every 2026 preprint in full, obtain Bogomolnaia's cardinal manuscript, or contact authors. Google Scholar, DBLP, and publisher citation graphs were not comprehensively audited. Consequently, the market-values nonresolution is especially tentative. Existing project code was not rerun; its limited findings are cited as local evidence, not prior art.

## A. Equal-size PROPf1 and Pareto optimality

### Exact target

[Bogomolnaia, Baklanov, and Victorova, *Teams formation: Efficiency and approximate fairness* (2025), §7.3](https://eprints.gla.ac.uk/366742/1/366742.pdf) ask whether efficiency is always compatible with proportionality up to one flip (their typography varies between `PROP1f` and `PROPf1`). There are `n` agents and `m=nk` indivisible items; each agent gets exactly `k` items. Utilities are additive and may be real-valued. Agent `i` meets PROPf1 if her bundle reaches `u_i(M)/n`, or one exchange of an item she owns for one outside item reaches that threshold. Pareto comparisons range over **equal-size feasible allocations**. This is distinct from unrestricted PROP1, EF1, and balanced EF1.

The 2025 paper proves compatibility in special cases, including two agents, identical utilities, and binary utilities, and explicitly lists the general question as open. It notes that ordinary Pareto improvements need not preserve flip fairness. Its separate open question about unrestricted allocations when `m=nk` must not be conflated with the equal-size feasibility model.

### Closest later work

* [Kawase and Mahara, *Fair and Efficient Balanced Allocation for Indivisible Goods* (AAAI 2026)](https://ojs.aaai.org/index.php/AAAI/article/view/38755) prove balanced EF1 plus fractional Pareto efficiency for two valuation-type or personalized-bivalued cases.
* [Cookson, Shah, and Verma, *Fair and Efficient Balanced Allocations for Additive Valuations* (6 August 2026)](https://arxiv.org/abs/2608.06325) claim balanced EF1 plus fractional Pareto efficiency for arbitrary additive valuations. This is strong nearby work, but EF1 does not automatically give PROPf1. The project's [exact local analysis](../verify/D-proof.md) finds that implication in some small `(n,k)` cells and failures in others. Those failures concern an implication, **not** nonexistence of PROPf1 + PO.
* A [Hausdorff Institute page for Bogomolnaia's June 2026 talk](https://www.mathematics.uni-bonn.de/him/video-recordings/tp_2026_02_ws_2) and an [August 2026 invited-session abstract](https://www.iwgtea.fea.usp.br/wp-content/uploads/2026/08/iwgtea_2026_boa_13-08.pdf) both say that, for cardinal utilities under predetermined quotas, **fully efficient and proportional-up-to-one-upgrade allocations exist**. A one-item upgrade sounds like the flip in the 2025 question; equal quotas are a subcase of quotas. This is an inference, not a verified theorem match. The abstracts omit the exact fairness denominator, feasibility domain, and proof. I found an [ordinal fixed-quota manuscript](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7001312), but it does not supply the cardinal theorem.

**Assessment:** The talk claim is too close to ignore. Mark the 2025 question **potentially resolved by announced work; exact scope unverified**. Before a research pilot, obtain the cardinal paper or slides and compare definitions term by term. If they match, drop this target. A search for a small counterexample would then be misdirected.

## B. Priceability and Pareto optimality in approval committees

### Exact target

[Peters and Skowron, *Proportionality and the Limits of Welfarism* (2020)](https://arxiv.org/abs/1911.11747) ask whether every approval election admits a size-`k` committee that is both **priceable** and **Pareto optimal** under voter utility `|A_i ∩ W|`. Priceability uses voter budgets and payments to approved winners, with losing candidates unable to collect enough unused budget. This is a committee-existence question; failure of one familiar rule does not answer it.

### Closest later work and terminology traps

* [Becker, Greger, and Peters, *Existence of the Core in Approval-Based Committee Elections*, revised 3 November 2026, §6](https://arxiv.org/html/2609.11912v2) prove existence of a core+ committee that is Pareto optimal. They explicitly say their harmonic-entropy rule **fails Peters–Skowron priceability** and conclude that priceability plus Pareto optimality remains open. Core+, Lindahl priceability, frugal Lindahl priceability, and the target priceability have related payment certificates but are **different definitions**. One must not substitute the word “priceable” across them without checking the axioms.
* [Baychkov, *Beyond the Limits of Welfarism: An Affordable Proportional Approval Voting Rule*, submitted 24 November 2026](https://arxiv.org/abs/2611.33521) obtains outcomes admitting a **priceable completion**. The abstract does not claim that such a completion is Pareto optimal. The project's prior read records that this does not settle the joint question; its full proof was not audited in this review.
* [The `abcvoting` project](https://abcvoting.readthedocs.io/en/stable/properties.html) has separate property checks for Pareto optimality and priceability. That is useful for candidate examples, but a numerical LP pass alone is not a general existence result.

Local evidence: [the verification report](../verify/REPORT.md) gives exhaustive exact positive results for the specified `(n,m,k)=(4,5,2)` domain and samples in several larger domains. The exhaustive result has its stated coverage restrictions; the sampled results cannot settle the universal question. A genuine negative result needs one election plus a certificate excluding every size-`k` committee: a Pareto dominator or a valid infeasibility certificate for the priceability constraints, with the exact priceability variant fixed in advance.

**Assessment:** Among these three, this has the clearest recent source explicitly retaining the question. A pilot should first formalize the exact payment axiom and independent rational certificate checker; the project already contains partial infrastructure. Novelty of any new finite boundary or algorithm would require another dated search.

## C. Subjective EF1 + PO and market EF1

### Exact target

[Barman, Ebadian, Latifian, and Shah, *Fair Division with Market Values* (AAAI 2025), Open Question 2](https://www.cs.toronto.edu/~nisarg/papers/market-values.pdf) ask whether every allocation instance with additive subjective utilities `u_i` and one common additive market valuation `v` has an allocation that is **EF1 and Pareto optimal for the subjective utilities**, and **EF1 for market value**. If every good has the same market value, market EF1 is balancedness. The arbitrary-value question is stronger than that special case.

### Known boundary

The same paper's Theorem 4 excludes subjective PO together with **market SD-EF1** in a two-agent, six-good example. That does not answer market **EF1**, which is weaker. Its Appendix Proposition 1 excludes subjective EF1 + **fractional** PO + market EF1 in a two-agent, four-good example. Fractional PO is stronger than integral PO, so that counterexample also does **not** answer Open Question 2. The paper obtains subjective PO together with market EF1 when subjective EF1 is omitted. Thus each pair of desiderata has different status.

[Cookson, Shah, and Verma (August 2026)](https://arxiv.org/abs/2608.06325) claim balanced EF1 and fractional PO for arbitrary additive utilities. This appears to settle the **equal-market-values / balancedness subcase** of Open Question 2, assuming the paper's efficiency notion covers the same feasible allocations. It does not cover arbitrary market weights. I did not find a later primary paper settling arbitrary-market EF1 plus subjective EF1 and integral PO in the targeted searches; this is a **coverage-limited nonmatch**, not proof of openness.

**Assessment:** The remaining target should be stated with **nonuniform additive market values**. A constructive result or finite counterexample would need to address arbitrary weights; a balancedness-only result overlaps the 2026 paper. Before coding, screen the citation trail of the 2025 paper and recent market-values work more systematically.

## Decision for this review

1. **Suspend the old ranking of equal-size PROPf1 + PO.** The 2026 talk abstract may resolve this question. Its exact manuscript is the first missing source.
2. **Priceability + PO is the best documented surviving alternative** to candidate 6 among these three, because a 3 November 2026 paper explicitly retains it.
3. **Market EF1 + subjective EF1 + PO remains a candidate only for nonuniform market values**, with current status less certain than priceability.

No thread is started or reopened here. In particular S2 remains DEAD, and S5 remains on hold. This review makes no claim of a new theorem or new counterexample.
