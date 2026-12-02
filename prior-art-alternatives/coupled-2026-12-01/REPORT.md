# Coupled traps: bounded continuation

**1 December 2026. Main question unresolved. No novelty claim.** This continues the [30 November report](../ATTEMPT.md), using exactly its Peters–Skowron priceability constraints. The attempt did eliminate the original priceable PO escape committees in a coupled example, but a replacement committee survives. Two structural results explain why the simplest couplings fail:

1. Every disjoint union of these traps has a PO priceable committee for **every** seat count, even with unequal sizes.
2. A particular shared-candidate coupling blocks both original escapes throughout a parameter regime, but admits an explicit replacement throughout that same regime.

The remaining tests were bounded candidate-sharing constructions, followed by eight explicit three-trap cases. None is a counterexample. All retained candidate profiles have complete independent exact certificates. Existing proof code, old certificates and old logs were preserved. S2 and S5 were untouched; nothing was sent or published.

## Definition and scope

Voter $i$ approves $A_i$ and has utility $u_i(W)=|A_i\cap W|$. Pareto comparisons use committees of the same cardinality. Coverage means every candidate is approved by someone.

The target is [Peters–Skowron §4.1](https://arxiv.org/html/1911.11747v3#S4.SS1): unit voter budgets, a **common positive winner price** $p$, nonnegative payments only to approved winners, each voter's spending at most one, each winner's receipts exactly $p$, and the supporters of each loser holding total unspent money **at most** $p$. This is PS below. No fixed total expenditure is imposed. The distinct Lindahl, core+, and completion definitions in the previous report are not used.

Identical ballots can be aggregated: a type of $v$ voters has capacity $v$; dividing its total payments equally among its voters recovers individual unit-budget payments. All displayed payment quantities below are type totals.

The seed trap has candidates $a,b,c,d$, ballots $ac,acd,ad,bc,bd$, and respective counts $1,1,t,1,t+2$, $t\geq4$. At size two its priceable PO committees are $ad$ and $bd$. The ballot pattern is credited to [Lackner–Skowron, Proposition A.9](https://arxiv.org/abs/2007.01795v5), as in the previous report. Labels: V = proof or exact replay; C = source claim; N = unproved/nonmatch. No fresh literature-status claim or claim of originality is made in this continuation.

## 1. Disjoint copies cannot provide a counterexample

**Theorem D (V).** Consider any finite collection of pairwise candidate-disjoint and voter-disjoint blocks. Block $i$ has ballots

| Ballot | Count |
|---|---:|
| $a_i c_i$ | $s_i$ |
| $a_i c_i d_i$ | $s_i$ |
| $a_i d_i$ | $T_i$ |
| $b_i c_i$ | $s_i$ |
| $b_i d_i$ | $T_i+2s_i$ |

Here $s_i,T_i$ are positive integers with $T_i\geq4s_i$. For every $0\leq k\leq4r$, where $r$ is the number of blocks, the union election admits a size-$k$ committee that is both PS priceable and PO. Thus arbitrary unequal scaling of independent traps cannot refute the original question.

**Proof, local price chain.** Suppress the block index. Write

$$
h_0=2T+3s,\qquad
h_1=\frac{2T+5s}{3},\qquad
h_2=\frac{T+3s}{2},\qquad
h_3=\frac{3s}{4}.
$$

These numbers are strictly decreasing and positive: $h_0-h_1=(4T+4s)/3$, $h_1-h_2=(T+s)/6$, and $h_2-h_3=(2T+3s)/4$. The following nested committees are priceable throughout the listed intervals:

| Committee | Sufficient price interval |
|---|---|
| $\varnothing$ | $[h_0,\infty)$ |
| $d$ | $[h_1,h_0]$ |
| $ad$ | $[h_2,h_1]$ |
| $abd$ | $[h_3,h_2]$ |
| $abcd$ | $(0,h_3]$ |

Here are full witnesses and checks for the table.

* **Empty committee.** With no spending, every loser has at most $2T+3s=h_0$ supporters; $d$ has that maximum support. Thus PS holds at any $p\geq h_0$.
* **Committee $d$.** At $p=h_1$, let type $acd$ pay $s/3$, type $ad$ pay $T/3$, and type $bd$ pay $(T+4s)/3$, all to $d$. All other payments vanish. The total is $h_1$. Budget feasibility follows from $(T+4s)/3\leq T+2s$ and the other displayed bounds. The supporters of losing $a$ and $b$ each retain exactly $h_1$; those of $c$ retain $8s/3\leq h_1$, since $T\geq4s$. At $p=h_0$, every approver of $d$ pays one per voter to $d$. The reserves supporting $a,b,c$ are then $s,s,2s$, each at most $h_0$. Convex interpolation of these two payment vectors, with the same interpolation of $p$, proves every intermediate price: budgets, winner receipts and loser inequalities are all linear.
* **Committee $ad$.** For any $p\in[h_2,T+2s]$, have each $a$-approver spend the fraction $p/(T+2s)$ of her unit budget on $a$, and fund $d$ exclusively from the $T+2s$ voters of type $bd$, each paying the same fraction. Winner receipts are both $p$; budgets hold. Supporters of losing $b$ retain $T+3s-p\leq p$. Supporters of losing $c$ retain $3s-2sp/(T+2s)$; this is at most $p$ whenever $p\geq3s(T+2s)/(T+4s)$. The lower bound $h_2$ suffices, because $(T+3s)(T+4s)-6s(T+2s)=T^2+Ts\geq0$. Finally $h_2<h_1\leq T+2s$, so the required interval is included.
* **Committee $abd$.** At $p=h_3$, types $ac,acd,bc$ each pay $h_3$, respectively to $a,d,b$; every other payment is zero. Type budgets hold because $h_3\leq s$. The only loser $c$ has reserve $3s-3h_3=h_3$. At $p=h_1$, type $ac$ pays $s$ to $a$, type $bc$ pays $s$ to $b$, and type $acd$ pays $s$ to $d$. Type $ad$ pays $(2T+2s)/3$ to $a$ and $(T-2s)/3$ to $d$. Type $bd$ pays $(2T+2s)/3$ to $b$ and $(T+4s)/3$ to $d$. These are nonnegative; the respective type totals are exactly their capacities. Every winner receives $h_1$, and all reserves are zero. Interpolation proves $[h_3,h_1]$, which includes $[h_3,h_2]$.
* **Committee $abcd$.** Start with the $abd$ witness at $h_3$ and let each of types $ac,acd,bc$ additionally pay its reserve $s/4$ to $c$. Candidate $c$ now also receives $3s/4=h_3$; budgets hold and there are no losers. Scaling all payments by $p/h_3$ proves every $0<p\leq h_3$.

These arguments include the individual approval restrictions, exact common receipts, budget bounds, and every losing candidate.

**Combining blocks at one common price.** Start above all thresholds with the empty committee in every block. Sweep $p$ down, adding the next candidate of the chain whenever a block reaches $h_0,h_1,h_2,h_3$. Each transition adds exactly one seat. At a tied threshold, either adjacent state is feasible, independently in each tied block. Consequently every integer cardinality from zero to $4r$ is attained at a common positive price. Voter and candidate disjointness mean the union of the local witnesses satisfies every global PS constraint.

**Pareto optimality.** A block in chain state $d$ requires at least one local candidate to preserve its utilities; with exactly one candidate it requires $d$, because both $ad$ and $bd$ voters need an approval. State $ad$ requires both $a,d$ because its $ad$ voters have utility two. State $abd$ requires $a,b,d$ because its $ad$ and $bd$ voters have utility two. State $abcd$ requires all four, using the positive-count pair ballots $ac,ad,bc,bd$. An empty block requires zero.

Therefore a global weak dominator cannot reduce the seat count in any block. With the same global cardinality, each block must keep its count. The preceding requirements then force exactly the original local chain committee in every block, including empty blocks. The global committee is unchanged, so strict improvement is impossible. This proves PO and the theorem. $\square$

[chain.py](chain.py) implements the formulas. [check_chain.py](check_chain.py), which imports no constructor or LP solver, checked all budgets, receipts and loser reserves and enumerated all alternative committees for 36 constructed witnesses on four two-block profiles. These include tied thresholds, unequal scales, and parameters not of the form integer multiples of the unscaled $t$. [chain.log](chain.log). This is a check of formulas, not the general proof.

## 2. Both original escapes can be blocked—but another survives

**Proposition S (V).** Take one unit-scale trap with parameter $t$ and a second with parameter $u$, identifying the second trap's popular candidate $d_2$ with the first trap's row candidate $a$. Rename the second block's other candidates $e,f,g$. For integers $u\geq4$ and $t>2u+3$, and committee size three, both mapped old escapes $ade$ and $adf$ are PO but nonpriceable. Nevertheless $abd$ is PO and priceable.

**Proof.** The complete profile is:

| Ballot | Count |
|---|---:|
| $ac$ | 1 |
| $acd$ | 1 |
| $ad$ | $t$ |
| $bc$ | 1 |
| $bd$ | $t+2$ |
| $eg$ | 1 |
| $aeg$ | 1 |
| $ae$ | $u$ |
| $fg$ | 1 |
| $af$ | $u+2$ |

In either old escape, $b$ is a loser. Its $t+3$ supporters can pay only to winner $d$, so they retain at least $t+3-p$ and PS requires $p\geq(t+3)/2$. In $ade$, winner $e$ has only $u+2$ supporters; in $adf$, winner $f$ has only $u+3$. Thus either committee requires $p\leq u+3$, contradicting $t>2u+3$. These are exact algebraic infeasibility certificates. Each escape is PO: the positive-count $ad$ type forces $a,d$, and the $ae$ or $af$ type forces the third candidate.

For the replacement $abd$, put $P=(2u+5)/3$. Have the second-block types $aeg,ae,af$ pay respectively $1/3,u/3,(u+4)/3$ to $a$, totaling $P$. Fund $b$ from the first block's $bd$ voters and $d$ from its $ad$ voters, in each case with aggregate payment $P$, spread equally within the type. All other payments are zero. Each type respects its capacity: the second-block bound $(u+4)/3\leq u+2$ is immediate; $P<t<t+2$ follows from the stated parameter bounds.

The losing candidates are $c,e,f,g$. Their supporters' reserves are respectively $3,P,P,8/3$, all at most $P$ since $u\geq4$. Every winner receives exactly $P$. Thus PS holds. Finally the first-block $ad$ and $bd$ voters each have utility two, forcing all of $a,b,d$ in any weakly dominating size-three committee. Hence $abd$ is PO. $\square$

At **$t=12,u=4$**, the election has 42 voters and seven candidates. The mapped escapes $ade,adf$ require $p\geq15/2$ but have respective price caps 6 and 7. The replacement admits $p=13/3$. A complete independent classification of **all 35 size-three committees** finds that $abd$ is its **unique** priceable PO committee: [exact certificates](retained_share_a_d_k3.json). Uniqueness here is a finite result; Proposition S claims existence of the replacement throughout the parameter regime, not uniqueness there.

This is genuine escape elimination, but not a counterexample to the main question. The local representation pattern changes from two winners in each block to three in the first and one in the second, with the shared winner counted once. Enforcing two seats per trap would discard that valid global outcome.

## 3. Bounded overlapping search and final three-trap continuation

[couple.py](couple.py) tested **23 candidate-identification patterns**: disjoint blocks, every one-candidate identification, and six specified two-candidate identifications. Each used $k=3,4$ and four chosen scale/shape vectors, for **184 heuristic profiles** and **5,316 floating LP calls**. All had a numerical survivor. Six representative cases were retained and completely certified; floating discovery statuses alone are not asserted as results. [discovery.jsonl](discovery.jsonl), [discovery-summary.jsonl](discovery-summary.jsonl).

The strongest one-candidate example is the certified 42-voter election above. A literal two-way popular/row cycle and two shared-row patterns also retained PO priceable outcomes. Their full classifications are in the retained JSON files.

[adaptive.py](adaptive.py) then targeted four supports: the two orientations of the successful one-candidate coupling, shared rows, and a two-way popular/row cycle. Parameters were integers $1\leq s_1,s_2\leq32$ and $4s_i\leq T_i\leq16s_i$. Eleven adversarial probes per support extracted exact necessary inequalities in voter-type counts. Two rounds of maximum-exclusion MILP per support sought to reject as many PO committees as possible, with a four-second solver limit per round. All eight returned numerical optima; the certified incumbents left respectively one survivor among 32, 32, 14, and 20 PO committees. Numerical optimality applies only to the current ray pool and model, not to all certificates or all profiles.

All eight incumbents were fully enumerated and independently certified. The **349** saved dual inequalities were independently replayed using the existing checker logic with only the metadata filename changed: [check_duals.py](check_duals.py), [dual-replay.log](dual-replay.log). [adaptive.jsonl](adaptive.jsonl) records the models, counts, statuses and actual survivors.

Finally [third.py](third.py) coupled a third block to the replacement committee. It used exactly two maps, two asymmetry vectors, and $k=3,4$: **eight explicit profiles**, each with nine candidates and 55 voters. The maps are:

* first block $(a,b,c,d)=(0,1,2,3)$ and second $(4,5,6,0)$ in both constructions;
* closed cycle: third block $(3,7,8,4)$;
* fork: third block $(4,7,8,1)$.

The block shape vectors were $(t_1,t_2,t_3)=(12,4,4)$ and $(4,12,4)$, at unit scales. Every committee in all eight profiles was rationally certified and independently checked: **840 committee classifications**. All eight retained a jointly acceptable committee. [third.jsonl](third.jsonl). No larger cycle, new brute-force domain, random sampling round, or further search followed.

## 4. Certificate accounting, limits, and next step

Across the retained two- and three-block cases there are **22 certificate files representing 18 distinct labelled profiles**. Independent replay covers **1,221 committee records**: **58 payment witnesses and 1,163 Farkas certificates**. After removing repeated adaptive incumbents, there are **1,116 distinct profile/committee pairs**. Complete dominance lists are independently recomputed. [replay.log](replay.log), [audit.json](audit.json).

The producer and independent checker are the unchanged scripts from 30 November. The checker uses only arbitrary-precision rational arithmetic and the Python standard library. It reconstructs each negative certificate as a nonnegative combination of the actual PS inequalities, with nonnegative variable coefficients and a strictly negative right side. It checks positive payments directly. No floating infeasibility or optimality status is accepted as a proof.

The pre-continuation report is not reproduced here; the 30 November report is in ../ATTEMPT.md.

Theorems D and S are general mathematical results within their stated construction classes. The search nonmatches establish no broader existence theorem. In particular:

* disjointness is essential to the proof of Theorem D; it does not cover candidate-sharing couplings;
* Proposition S does not classify every parameter of its shared-candidate family;
* the exact nine-candidate checks do not rule out other three-block couplings;
* Lindahl priceability, core+ and priceable completion play no role in these certificates.

**Decision:** stop this bounded attempt. Disjoint gluing is ruled out for this trap family, and the specific coupling that kills the old escapes has an explicit replacement in its intended asymmetry regime. The next useful construction would need to block **variable seat allocation across blocks**, rather than only the two local size-two choices. One possible next step is a small overlap of voter types across blocks, so the same unit budgets must fund both local structures; such an overlap invalidates the disjoint-chain argument. Its PO set must be recomputed first, because added approvals can protect a replacement committee by giving some voters utility two. That direction has not been searched here (N).

### Reproduction and cost

From this directory:

~~~
OPENBLAS_NUM_THREADS=1 python3 couple.py > discovery-summary.jsonl 2> discovery.stderr
OPENBLAS_NUM_THREADS=1 python3 adaptive.py > adaptive.jsonl 2> adaptive.stderr
python3 check_duals.py > dual-replay.log
python3 chain.py > chain.log
python3 check_chain.py >> chain.log
OPENBLAS_NUM_THREADS=1 python3 third.py > third.jsonl 2> third.stderr
python3 audit.py > replay.log
~~~

The two search drivers append discovery metadata, so reruns should use a clean output directory or preserve/rename the existing JSONL logs first. Exact replays do not require search reruns. The copied dual checker differs from its earlier version only in its metadata filename. The runtime is Python 3.9.6 / SciPy 1.13.1.

Recorded wall time: initial discovery and retained certification **2.370 s**; adaptive synthesis and certification **3.061 s**; final three-trap exact analysis **4.770 s**. Construction/replay costs are additional and small; CPU, token and monetary totals were not metered. The session wall time is in PROJECT_LOG.md. One accounting command initially matched a ray-list JSON as though it were a profile; the final audit explicitly selects only objects containing committee records. No mathematical candidate was rejected or accepted on that failed accounting command.
