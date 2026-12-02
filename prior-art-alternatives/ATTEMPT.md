# Peters–Skowron priceability and Pareto optimality: bounded structural attempt

**1 December continuation:** the [coupled-trap report](coupled-2026-12-01/REPORT.md) proves that disjoint unions of these traps always have jointly acceptable committees, and gives a shared-candidate family that blocks both old escapes but has an explicit replacement. The bounded overlapping search found no main-question counterexample. Its exact certificates, logs and scope are separate from the 30 November evidence below.

**30 November 2026. Outcome: unresolved.** This attempt establishes neither universal existence nor a counterexample to it. It proves that two natural improvement arguments fail, gives a fully certified family illustrating the obstruction, and implements an adversarial search over voter-group sizes. There is no claim of novelty. The original pilot and its evidence are unchanged. S2 was not reopened; S5 was not started. Nothing was emailed, posted, or published.

All new code and logs are in [attempt-2026-11-30/](attempt-2026-11-30/). Labels follow `PROJECT_LOG.md`: **V** means a written proof or checked exact finite result, **C** a source claim, and **N** an unproved proposition or search nonmatch.

## 1. Exact question and definition

Let $N=\{1,\ldots,n\}$, let $C$ have $m$ candidates, and let $1\leq k\leq m$. Voter $i$'s ballot is $A_i\subseteq C$, and $u_i(W)=|A_i\cap W|$. The profile is **covered** if every candidate has an approver. Empty ballots are allowed. A size-$k$ committee is **Pareto optimal (PO)** if no size-$k$ committee $V$ satisfies $u_i(V)\geq u_i(W)$ for every voter, with strict inequality for at least one.

Use the original [Peters–Skowron §4.1 definition](https://arxiv.org/html/1911.11747v3#S4.SS1): each voter has budget **one**; there is one common price $p>0$, and nonnegative payments $x_{ic}$, such that

\[
x_{ic}=0\quad\text{unless }c\in A_i\cap W,\qquad
s_i:=\sum_{c\in W}x_{ic}\leq1,
\]
\[
\sum_i x_{ic}=p\quad(c\in W),\qquad
\sum_{i:c\in A_i}(1-s_i)\leq p\quad(c\notin W).
\tag{PS}
\]

Payments to losers are zero. The final inequality is **weak**. Equivalently, divide every payment by $p$: winners cost one and each voter has common budget $b=1/p$. This rescaling is reversible. In particular, **do not fix $b=k/n$**: that would impose an extra condition. The question in [Peters–Skowron §6](https://arxiv.org/html/1911.11747v3#S6) is whether a jointly priceable and PO size-$k$ committee always exists.

**Terminology and current source status (C).** [Becker–Greger–Peters v2, 3 November 2026, Proposition 6.6 and Appendix D.1](https://arxiv.org/html/2609.11912v2#S6) give a PO core+ outcome but explicitly retain this question. Their certificates cap winner receipts at a quota; (PS) makes every winner receive the *same* price. Lindahl priceability uses personalized prices and individual affordability tests; core+ is equivalent to its frugal version in their Appendix A.2. Neither is being substituted for (PS). [Baychkov, 24 November 2026](https://arxiv.org/html/2611.33521v1) provides priceable extensions of partial outcomes; a **priceable completion** supplies no PO conclusion for the extension.

The [dated source/search record](attempt-2026-11-30/SOURCES.md) records the reads, queries, coverage limits, and a particularly relevant earlier example. No resolution was found in this limited search (**N** as a nonmatch).

## 2. A valid exchange lemma, and its exact limitation

**Lemma 1 (V).** Suppose $W$ satisfies (PS), $a\in W$, $d\notin W$, and every approver of $a$ approves $d$. Then $W-a+d$ is priceable at the *same* price.

**Proof.** Transfer every payment to $a$ to $d$; keep all other payments. Transfers are to approved candidates, every voter's spending is unchanged, and each new winner receives exactly $p$. All candidates remaining outside the committee retain their old reserve bounds. The newly losing candidate $a$ has supporters contained in those of the formerly losing $d$; their total reserve is therefore at most $p$. This verifies every condition of (PS). ∎

Every weak Pareto improvement that changes just one candidate has the required supporter containment. If some voter strictly benefits, the sum of utilities increases. Consequently, repeatedly applying such improving exchanges terminates, preserving priceability, at a committee admitting no improving **single** exchange: the integer utility sum increases and is bounded by $nk$.

**This does not prove PO.** A general Pareto improvement may require simultaneous exchanges. The following family shows that even allowing *every* Pareto improvement within the priceable set can get stuck.

## 3. A whole family refuting the improvement argument

For an integer $t\geq4$, take $k=2$, candidates $a,b,c,d$, and these five voter types:

| Ballot | Number |
|---|---:|
| $\{a,c\}$ | 1 |
| $\{a,c,d\}$ | 1 |
| $\{a,d\}$ | $t$ |
| $\{b,c\}$ | 1 |
| $\{b,d\}$ | $t+2$ |

Thus $n=2t+5$. This is a covered profile. **Credit:** the same five ballot types appear with different multiplicities in [Lackner–Skowron, Proposition A.9, arXiv v5, p. 133](https://arxiv.org/abs/2007.01795v5), as an incompatibility example for perfect representation and Pareto efficiency. We use a reweighting to investigate (PS), and do not claim that the pattern or resulting observation is new.

**Proposition 2 (V).** In this family the priceable committees are exactly $ab,ad,bd$. The PO committees are exactly $ac,ad,bc,bd,cd$. In particular $ab$ is priceable, is not PO, and has **no priceable Pareto dominator**.

Here is the complete enumeration. Utility vectors follow the five rows above, regardless of multiplicity.

| Committee | Utility vector | Pareto status | Priceability |
|---|---|---|---|
| $ab$ | $(1,1,1,1,1)$ | Unique dominator: $cd$ | Yes |
| $ac$ | $(2,2,1,1,0)$ | PO | No |
| $ad$ | $(1,2,2,0,1)$ | PO | Yes |
| $bc$ | $(1,1,0,2,1)$ | PO | No |
| $bd$ | $(0,1,1,1,2)$ | PO | Yes |
| $cd$ | $(1,2,1,1,1)$ | PO | No |

**Proof of the Pareto column.** The committee $cd$ improves the triple-ballot voter over $ab$, keeping every other utility equal. Each mixed committee has an exclusive two-candidate ballot achieving utility two, so no other size-two committee can dominate it. A dominator of $cd$ must give the triple-ballot voter two approvals; only $ac,ad,cd$ do so. Committee $ac$ hurts the $bd$ voters and $ad$ hurts the $bc$ voter. Finally, each mixed committee leaves some voter unrepresented, so none dominates $ab$. These observations exhaust all six committees.

**Explicit payment witnesses.** All prices below use the original unit voter budgets.

* For $ab$, set $p=t+2$. Every $a$-approver pays one to $a$. Each of the $t+3$ $b$-approvers pays $(t+2)/(t+3)$ to $b$. Loser $c$'s supporters retain $1/(t+3)$; loser $d$'s supporters retain $(t+2)/(t+3)$. Both are at most $p$.
* For $ad$, set $p=t+2$. Every $a$-approver pays one to $a$, and every $bd$ voter pays one to $d$. Only the $bc$ voter retains money. Both losing candidates' supporters retain one, at most $p$.
* For $bd$, set $p=t+1$. The triple-ballot voter and all $t$ $ad$ voters pay one to $d$. The $bc$ voter and any $t$ of the $t+2$ $bd$ voters pay one to $b$. The $ac$ voter and two $bd$ voters retain their units. Supporters of either loser $a$ or $c$ retain exactly one, at most $p$.

Each construction charges only approved winners, respects every unit budget, and gives both winners exactly $p$.

**Exact infeasibility arguments.** Candidate $c$ has three supporters, so any committee containing $c$ has $p\leq3$.

* For $ac$, all $t+2$ $bd$ voters spend zero. Since $b$ is a loser, $p\geq t+2>3$, a contradiction.
* For $bc$, all $t$ $ad$ voters spend zero. Since $d$ is a loser, $p\geq t>3$, a contradiction.
* For $cd$, the supporters of losing $a$ and $b$ partition the voters. Total spending is $2p$, so summing their two reserve bounds gives $n-2p\leq2p$. Hence $p\geq n/4=(2t+5)/4>3$, again a contradiction. ∎

These are algebraic infeasibility certificates, independent of any solver. At $t=4$, all six statuses were also certified by saved rational witnesses/Farkas vectors in [dominance_trap_13.json](attempt-2026-11-30/dominance_trap_13.json), and replayed by a separate implementation.

**Failed proposed lemmas (V, false).** Priceability is not upward closed under Pareto domination. A non-PO priceable committee need not have any priceable Pareto dominator. A Pareto-maximal element of the priceable set need not be PO in the full committee set. The family refutes all three statements, even for $k=2$. It does **not** refute the original existence question: $ad$ and $bd$ satisfy both properties throughout the family.

## 4. Two other proof routes and their obstructions

**Maximize the common winner price, then break ties by welfare: fails (V).** The *original* book A.9 multiplicities are $2,1,1,3,1$ in our row order $ac,acd,ad,bc,bd$. There are eight voters, four approving $a$ and four approving $b$. Committee $ab$ supports $p=4$ with every voter spending one. No size-two committee can have price greater than four, by total budgets.

Every mixed committee leaves at least one voter with no approved winner; its total receipts are at most seven, so its common price is at most $7/2<4$. Committee $cd$ has price at most three, because $d$ has three approvers. Therefore $ab$ is the **unique** committee maximizing the achievable common price, even before the loser reserve constraints are imposed. Yet $cd$ Pareto dominates it. No tie-break can repair this construction. The [complete exact control](attempt-2026-11-30/book_A9_control.json) also verifies that $cd$ itself is priceable. This argument uses the published example and is not presented as a new incompatibility theorem.

**Transfer payments as in harmonic entropy, then equalize receipts: unresolved equalization step.** Under row-by-row Pareto domination, approved departing winners can be matched injectively to approved arriving winners for each voter. Transferring payments preserves voter spending, but need not preserve *column totals*. Lemma 1 works because the same candidate replacement serves every voter. The family above proves that an unrestricted row-by-row transfer cannot always be repaired into (PS), even allowing a different common price.

The November paper's proof uses upper bounds on receipts, rather than equalities. Replacing those bounds by equalities is therefore an extra unproved step. Its Example D.1 was independently enumerated here as a source control: ballots $5\times ab,5\times ac,3\times d$, $k=2$. Its PO committee $ad$ is not priceable, while $ab$ and $ac$ are jointly acceptable; see [all six certificates](attempt-2026-11-30/bgp_example_D1.json). This reproduces its priceability obstruction without claiming a counterexample to joint existence.

## 5. An exact dual formulation for adversarial construction

The following is a direct LP-duality reformulation, with proof, rather than a new general existence theorem.

Aggregate identical ballots into positive-count types $A_t$ of multiplicity $v_t$. Let $z_{tw}\geq0$ denote the total payment from type $t$ to approved winner $w$, and let $p\geq0$. The primal system is

\[
\sum_w z_{tw}\leq v_t,\quad
\sum_t z_{tw}=p\ (w\in W),\quad
\sum_{t:c\in A_t}\left(v_t-\sum_w z_{tw}\right)\leq p\ (c\notin W).
\tag{A}
\]

Aggregation is exact: summing original payments yields (A); conversely divide each type's payments equally among its $v_t$ voters. Budgets and reserves then have precisely the required values. For a covered election with $m>k$, (A) automatically has $p>0$: if $p=0$, winner equalities force every payment to zero, and a covered losing candidate violates its reserve bound. If $m=k$, the sole committee is trivially PO and priceable as follows: designate one approver for each candidate and charge that approver price $p=1/m$ for it. Each voter is designated for at most $m$ candidates, so spends at most one; there are no loser constraints and no alternative size-$m$ committee.

**Proposition 3 (V).** For $m>k$, a committee is nonpriceable iff there exist nonnegative numbers $\lambda_t$ and $\eta_c$ for losers, and unrestricted numbers $\beta_w$ for winners, such that, writing $G_t=\sum_{c\notin W:c\in A_t}\eta_c$,

\[
\sum_{w\in W}\beta_w\geq\sum_{c\notin W}\eta_c,
\qquad
\lambda_t-G_t-\beta_w\geq0\quad(w\in A_t\cap W),
\]
\[
\sum_t(\lambda_t-G_t)v_t<0.
\tag{D}
\]

**Proof.** Express (A) as $Ax\leq Bv$, $x\geq0$, using both signs for winner equalities. Farkas' alternative says that infeasibility is equivalent to nonnegative row multipliers with $y^TA\geq0$ and $y^TBv<0$. Let $\lambda_t$ multiply a budget row, $\eta_c$ a loser row, and let $\beta_w$ be the multiplier of the negative winner equality minus that of the positive equality. The coefficient of $p$ is $\sum_w\beta_w-\sum_c\eta_c$. The coefficient of $z_{tw}$ is $\lambda_t-G_t-\beta_w$, and the combined right side is $\sum_t(\lambda_t-G_t)v_t$. These are exactly (D). Conversely, any free $\beta_w$ can be represented as a difference of two nonnegative equality multipliers, reconstructing a Farkas certificate. ∎

For fixed ballot types, every saved dual vector supplies a **universal necessary linear inequality in multiplicities**, $h\cdot v\geq0$. PO depends only on which ballot types have positive counts, not on their multiplicities. This makes it possible to search adversarially for positive integer $v$ violating one such inequality for *each* PO committee simultaneously.

## 6. Bounded computational attempt and independent checks

[synthesize.py](attempt-2026-11-30/synthesize.py) used 18 fixed ballot supports: the source example, the trap pattern, two- and three-row/column grids with overlaps, grids with a disjoint anchor, linked common-candidate forks, and cycles with and without extra approvals. The full supports and dimensions are in [synthesis.jsonl](attempt-2026-11-30/synthesis.jsonl). These are chosen conflict structures, not uniform random profiles.

For each support, 1-heavy-type and 2-heavy-type count vectors, plus the all-one vector, were used to extract dual inequalities. There were **706 support/count probes and 20,858 floating primal LP calls**. Only rationally verified dual witnesses entered the pool: **8,302 inequalities**, all independently replayed by [check_rays.py](attempt-2026-11-30/check_rays.py); see [rays-replay.log](attempt-2026-11-30/rays-replay.log). A numerical feasibility status during this discovery phase is not a certificate and is not used as a mathematical result.

A disjunctive MILP then tried to select an inequality violated for each PO committee, with type counts between 1 and 100 and total voters at most 300. Each MILP had a three-second solver limit. Five reported infeasibility and thirteen reached the limit. **Neither is an exact nonexistence certificate**, and the available ray pools are incomplete anyway. Thus no claim is made that these supports or weight ranges are fully searched.

The sole saved incumbent, on the seven-cycle support, had a floating violation margin about $1.42\times10^{-14}$. Its exact margin was **zero**, so it was rejected. Its counts were $(21,1,73,1,14,8,1)$, $m=7,k=3$. All 35 committees were then certified exactly: it has three priceable PO committees, masks 13, 14, 44 (candidate indices are zero-based, so these are $\{0,2,3\},\{1,2,3\},\{2,3,5\}$). See [cycle7_incumbent.json](attempt-2026-11-30/cycle7_incumbent.json). This is an explicit numerical near miss, not evidence of a counterexample.

[exact.py](attempt-2026-11-30/exact.py) produces either rational payments or a rational Farkas vector for **every** committee of each retained instance. [check_certificates.py](attempt-2026-11-30/check_certificates.py) imports no LP solver or producer code. It independently enumerates all committees and all dominators, checks payments directly against (PS), and reconstructs each Farkas combination with Python's arbitrary-precision `Fraction`. [replay.log](attempt-2026-11-30/replay.log) covers **53 committees: 14 payment witnesses and 39 infeasibility witnesses**, including all four retained profiles. The checker also rejected an omitted committee, a zero price, an omitted dominator, and a zeroed Farkas vector; [audit.log](attempt-2026-11-30/audit.log).

The algebraic family proofs above are general in $t\geq4$; the JSON replay concerns only the saved finite examples. No new positive finite boundary was sought, and no brute-force domain expansion followed the nonfindings.

## 7. What remains, and next step

The logical gap is unchanged: there might always be a PO priceable committee elsewhere in the utility space, even when all priceable Pareto improvements of a given committee are impossible. Proposition 2 makes that gap concrete. Maximizing the common price is also insufficient. The November core+ proof does not eliminate it because equalizing winner receipts is an additional constraint.

The most promising counterexample direction from this attempt is to **couple several reweighted traps so that the PO escape committees $ad,bd$ become infeasible**, while retaining exact control over the new PO committees. Adding a block can create new escapes, so each design must begin with full utility-vector enumeration. The dual inequalities above provide a way to formulate the required competing payment bounds before expanding the electorate.

A useful competing proof target is: does **maximizing total utility over all priceable committees** necessarily leave a PO maximizer? Proposition 2 alone does not refute this: its two escapes have higher total utility than $ab$. That stronger statement remains **N**; no proof is supplied. It should not be silently used as an existence theorem.

[welfare_lemma.py](attempt-2026-11-30/welfare_lemma.py) made twelve bounded adversarial attempts to refute a sufficient version of this idea. It imposed a chosen non-PO committee's priceability primal and tried to ensure that every PO committee was either excluded by an exact dual inequality or had strictly lower total utility. Counts obeyed the same 1–100 and total-300 bounds, with a two-second MILP limit. Eight runs reported infeasibility and four timed out; no candidate was produced. This took 12.510 seconds; [welfare-lemma.jsonl](attempt-2026-11-30/welfare-lemma.jsonl). These numerical nonfindings establish nothing general and do not exclude tied non-PO welfare maximizers. This was the last search; no domains were expanded afterward.

### Reproduction

From `prior-art-alternatives/attempt-2026-11-30/`, using Python 3.9.6 and SciPy 1.13.1:

```sh
OPENBLAS_NUM_THREADS=1 python3 synthesize.py > synthesis.jsonl 2> synthesis.stderr
OPENBLAS_NUM_THREADS=1 python3 welfare_lemma.py > welfare-lemma.jsonl 2> welfare-lemma.stderr
python3 check_rays.py > rays-replay.log
python3 exact.py > exact.log 2>&1
python3 check_certificates.py dominance_trap_13.json bgp_example_D1.json book_A9_control.json cycle7_incumbent.json > replay.log
python3 audit.py > audit.log 2>&1
```

MILP time limits make discovery runs machine dependent; saved exact witnesses can be replayed without rerunning discovery. The two checkers require only the Python standard library. The certificate producer uses floating proposals followed by exact checks; it stops on an uncertified status instead of declaring a result.

**Costs and development failures.** The main synthesis took 114.981 seconds wall time; monetary, token and CPU costs were not metered. The first certificate-generation run used `int.bit_count`, unavailable in the local Python 3.9, and was fixed before successful generation. A dependent replay initially found no generated file; a few diagnostic reads used the wrong working directory. The first ray replay ran before synthesis finished; the final replay verifies all 8,302 saved rays. No prior evidence was overwritten.
