# S4.6c–e: union, relabelling, and finite deletion

Date: 2026-11-30. Scope: these three structural claims only. No novelty claim or literature search. No pilot or counterexample search was run. `audit-checks/sm.cpp` was read, not edited or executed.

## 1. Setting and precise axioms

Fix finite labelled voter and candidate sets N and C, |N|=n>0, |C|=m, and 1≤k≤m. A ballot is any subset of C, including the empty set; a profile is an N-indexed tuple of ballots. The domain here is **all** such profiles, with fixed n,m,k. A committee is a subset W⊆C of cardinality exactly k. A rule F assigns a **nonempty** set of committees to every profile. Rules may be irresolute; there is no bound on their number of winners.

JR means: every group H⊆N with k|H|≥n and a common approved candidate has at least one voter approving at least one member of W. A rule satisfies JR if **each** of its winning committees satisfies JR. Thus JR is a pointwise restriction, independent of the number of winners.

Fix a voter i, write B=A_i, and let A' replace B by B∪S, leaving other ballots unchanged. Define two distinct collections of admissible events (A,A',S):

* **2019:** ∅≠S=G⊆C, |G|≤k, and G∩B=∅.
* **Book:** ∅≠S=X⊆C, |X|≤k; overlap with B is permitted.

For each admissible event require **both**:

* **SOME:** if ∃W∈F(A) with S⊆W, then ∃V∈F(A') with S⊆V.
* **EVERY:** if ∀W∈F(A), S⊆W, then ∀V∈F(A'), S⊆V.

Allowing empty X in the book version adds only tautologies. Allowing |X|>k also adds no requirements on a nonempty rule: neither antecedent can hold. Events with X⊆B have A'=A and are tautologies, including during deletion. We therefore use the displayed bounded, nonempty formulation without changing the class of rules.

The statements below hold with SOME alone, EVERY alone, or their conjunction. We prove the conjunction requested here. The two versions are treated as different event relations; **no equivalence between them is asserted**.

For a restricted domain D, impose all event constraints whose endpoints lie in D. Relabelling arguments require D to be invariant under the relabellings in question. Claims about an empty output concern existence on that fixed domain, or a domain containing it with those constraints. They do not establish nonexistence at unrelated n,m,k. No consistency between different committee sizes or population sizes is assumed.

## 2. S4.6c — union closure (both definitions)

Let F and H satisfy JR and both parts of the chosen monotonicity definition, and put U(A)=F(A)∪H(A).

Nonemptiness follows from that of F. Every U-winner belongs to one constituent, hence is JR.

For SOME, a U-winner containing S belongs to F or H. Apply SOME in that constituent; its target witness also belongs to U.

For EVERY, if every U-winner at A contains S, every F-winner and every H-winner there contains S. Apply EVERY in each constituent. Every target U-winner therefore contains S.

This proof works for every admissible **2019** event with disjoint G. Separately, it works for every admissible **book** event with possibly overlapping X: no step uses disjointness. The same proof gives unions of any nonempty family of valid rules. Empty correspondences are permitted only in the auxiliary algebra below, where the EVERY antecedent has its usual vacuous interpretation.

**Conclusion:** (a) holds for each definition; there is no failed claim requiring a counterexample.

## 3. S4.6d — anonymity and neutrality (both definitions)

Let Γ=Sym(N)×Sym(C). For g=(π,σ), relabel profiles by permuting voter positions and candidate names, and committees by σ. Transport F by

F^g(A)=σ⁻¹[F(gA)].

The direction of transport is conventional; Γ contains inverses. JR is invariant: transport a witnessing voter group and its common candidate in either direction; group sizes and intersections are preserved. Each 2019 event maps to a 2019 event, preserving nonemptiness, cardinality and disjointness. Each book event maps to a book event, preserving its conditions without requiring disjointness. Containment of the support set in a committee is preserved in both cases. Thus each transported rule satisfies the same version of JR + SOME + EVERY.

Take U=⋃_{g∈Γ}F^g pointwise. Identity transport supplies nonemptiness, and union closure supplies the axioms. Composing the transport index with any fixed h∈Γ permutes Γ, giving U(hA)=hU(A). Voter permutations yield anonymity; candidate permutations yield neutrality. This is a union of winner sets, with no averaging or selection of representatives.

The proof applies separately to each event relation. It also shows that, whenever a largest valid rule exists, it is itself anonymous and neutral: transporting it produces another valid rule, so maximality in both directions forces equality.

**Conclusion:** (b) holds on the stated full domain for each definition. Relabelling closure is an explicit assumption for restricted domains.

## 4. S4.6e — exact deletion and largest rule (both definitions)

Let J(A) be all JR committees at A. Initially R₀(A)=J(A). Intermediate R may have empty outputs. With the chosen event relation, define T(R) by retaining (A,W)∈R exactly when:

1. for every outgoing event (A,B,S), if S⊆W, there exists V∈R(B) containing S;
2. for every incoming event (B,A,S), if every V∈R(B) contains S, then S⊆W.

The first condition removes an unsupported source winner (SOME). The second removes a forbidden target winner (EVERY). Deleting only unsupported source winners would not implement the full axiom.

**Monotonicity.** If R⊆Q pointwise, then T(R)⊆T(Q). A witness in R is a witness in Q. If all Q-winners at a source contain S, all R-winners do too, so the incoming requirement for R implies that for Q. Also T(R)⊆R.

**Survival invariant.** If F is any valid rule and F⊆R, then F⊆T(R). Its SOME witnesses remain available in R. If all R-winners at a source contain S, all F-winners do, so EVERY protects F's target winners. Initially F⊆J by JR, hence F survives every iteration.

**Termination.** The finite universe of pairs (profile,committee) has at most 2^(mn)·binom(m,k) elements. Each strict iteration deletes at least one pair. Consequently R_{t+1}=T(R_t) stabilises after at most |R₀| strict deletions. Call the stable correspondence R*.

**Correctness and largestness.** R*⊆J. At a fixed point its outgoing and incoming conditions are exactly SOME and EVERY. If every R*(A) is nonempty, R* is a valid rule and contains every valid rule by the survival invariant. If any R*(A) is empty, a valid nonempty rule cannot be contained in R*, so none exists on this domain. Conversely, if no profile is empty, R* itself witnesses existence. The same argument detects impossibility as soon as a profile becomes empty, before convergence.

A fair in-place deletion schedule has the same result: each individual deletion preserves every valid rule, and a completed pass with no changes satisfies all constraints. More strongly, every fixed correspondence (including partial ones satisfying the auxiliary conditions) survives; thus every fair schedule reaching a fixed point gives the same greatest correspondence. Early termination at emptiness certifies impossibility but need not compute that final correspondence.

Nothing in this argument depends on disjointness. Instantiating T with **2019 events** proves (c) for 2019; instantiating it with **book events** proves (c) for the book. These are separate computations and potentially different greatest rules.

**Conclusion:** (c) holds with both deletion clauses and the stated finite-domain assumptions. “An empty profile” means an empty set of surviving committees at a profile; it does not mean an electorate with zero voters.

## 5. Static audit of `audit-checks/sm.cpp`

Line numbers refer to the unchanged 42-line file, byte-identical to the cited source (not in this repository) (SHA-256 `87a1a8dbfde837c3b06f4a612bdfdefc1fe0c7838cc0d43e2d44feca78b3d9bd`). The audit below concerns `ax=1` (JR); the other proportionality branches are outside this task.

| Code | Assessment against the theorem |
|---|---|
| 15–22, `good`, `ax=1` | For each candidate c it counts voters approving c but approving no member of W, and rejects when count·k≥n. This is exactly JR: a violating cohesive unrepresented group exists iff such a candidate has sufficiently many unrepresented approvers. Assumes n>0 and valid k. |
| 24, 28 | Enumerates size-k committees; initialises all JR winners, as required. |
| 25, 27 | Enumerates sorted multisets of n ballots, retaining multiplicities and all candidate labels. This imposes anonymity, not neutrality. It is sufficient: an anonymous labelled rule is exactly a rule on these multisets; replacing one occurrence and sorting implements every labelled ballot-change constraint. Conversely any valid labelled rule can be symmetrised by voter permutations, so existence is unchanged. The greatest labelled correspondence is anonymous, so the quotient also recovers its exact values. |
| 36 | Skipping repeated equal ballots loses no constraint: changing any one copy yields the same source multiset, target multiset and support requirements. |
| 37, nonempty `Y⊆C\B` | Enumerates genuinely new approvals, excluding identity changes. For 2019, Y is exactly G. For book X, Y=X\B; Y=∅ gives only an identity tautology. |
| 37, `popcount(Y)>k` | Sound skip for both definitions. Any triggering support set contains Y, and no size-k source committee contains Y. SOME's antecedent is false; EVERY's is false when the source has a winner. Even for an empty intermediate source, the algorithm may stop with impossibility, so this skip cannot produce a false compatibility certificate if initial emptiness is excluded or detected. |
| 38, `ver=0` | Removes a source winner W containing Y if no target winner contains Y. Exactly the SOME deletion for 2019. |
| 38, `ver!=0` | For fixed B,Y,W with Y⊆W, all book sets X producing this target and triggering W satisfy X=Y∪Z with Z⊆B∩W. It suffices and is necessary to test the maximal set X_max=Y∪(B∩W). It has size≤k and is itself an admissible book event. A witness containing X_max serves every smaller X; conversely the axiom requires a witness for X_max. |
| 39 | Correct early impossibility certificate when source winners have just been exhausted. |
| 31, 40, `ver=0` | `I` is the intersection of current source winners. If Y⊆I, EVERY demands removal of each target winner missing Y, exactly as implemented. |
| 40, `ver!=0` | Book sets triggering EVERY have old portion Z⊆I∩B. The maximal requirement Y∪(I∩B) is admissible and contains all smaller requirements. This gives exactly the target mask in the code. Nonempty source ensures this set has size≤k. |
| 35–41 | In-place updates are sound; SOME tests may become stale after later deletions, and EVERY antecedents may become newly true, but `ch` repeats full passes until no deletion occurs. Finite descent gives termination. Early exit at an empty output gives impossibility rather than the complete greatest correspondence. |
| 29, 33, 42 | **Robustness gap:** `empt0` is counted but never used to set `dead`. Therefore the program is not a general implementation accepting arbitrary possibly empty initial constraints. For the intended full-domain JR setting (n>0, 1≤k≤m), JR committees exist at every profile, so `empt0=0`; this gap does not invalidate that restricted mathematical correspondence. The program has no input validation. No claim is made here for other `ax` modes or invalid parameters. |
| 42 | On a compatible run the fixed point remains in `A`; only a summary is printed. There is no exported rule or independently checkable deletion certificate. The Lean proof does not verify C++ machine execution. |

**Why JR initial sets are nonempty.** Repeatedly choose a candidate approved by at least n/k currently unrepresented voters and mark all its approvers represented. Each round represents at least n/k fresh voters; after k rounds all voters are represented, or the process stops earlier. Fewer than k choices can be extended to a size-k committee. At termination no candidate has n/k unrepresented approvers. Hence the resulting committee is JR. This uses exact threshold count·k≥n and does not assume n/k is integral.

**Machine representation preconditions.** In addition to valid mathematical inputs, correctness requires all storage and arithmetic to fit. On a machine with 32-bit `int`/`unsigned`, sufficient restrictions include m≤8 (ballots use `unsigned char`), binom(m,k)≤32 (winner masks use `1u<<w`), mn≤64 (base-2^m profile keys in `u64` are then injective), profile/committee/vector sizes and loop indices fitting `int`, all signed threshold products fitting `int`, and adequate memory. m≤8 also keeps `1<<m` safe. Shift counts must remain below the width of their operands. Overflow of the profile key can silently merge distinct profiles: `id[key(q)]` would then retrieve an incorrect index. The source does not check these preconditions. This is a mathematical static audit, with no compilation or experimental rerun of `sm.cpp`.

## 6. Lean formalisation and reproduction

See `lean/Candidate6.lean` and `lean/lean-toolchain`. The development imports only Lean's bundled `Std`; no Mathlib or downloaded packages are required. It defines a relational problem with pointwise JR eligibility, admissible support events, and containment, proves union closure, constructs transport and symmetrisation under all signature automorphisms, proves finite filter deletion terminates and returns the greatest sound correspondence, and proves the nonempty-output/existence equivalence and empty-output obstruction.

The concrete ABC layer defines finite Boolean ballots, labelled profiles, size-k committee subtypes, group-based JR, and **separate** 2019/book event relations. It proves cardinality invariance under every finite voter/candidate bijection, preservation of JR and events, and the concrete anonymity/neutrality theorem. The generic finite deletion theorem takes an explicit complete list of initial JR pairs. The concrete layer constructs exhaustive lists of ballots, profiles and size-k committees, filters all JR pairs, proves completeness, and instantiates the theorem as `abc_decision` without an enumeration or rule-existence assumption. The C++ enumeration and bit operations are not part of the Lean proof.

Run from the repository root:

```sh
cd lean
lean Candidate6.lean
```

The toolchain is pinned to the already installed Lean 4.37.0-rc1. The final compiler log is saved as `lean/check.log`; `#print axioms` is included for the principal theorems. Standard foundational axioms (`propext`, `Classical.choice`, `Quot.sound`) may appear; there are no new axiom declarations or proof placeholders. The formal development is classical and the list pruning definition uses classical decisions; it is a proof of the algorithm, not a compiled efficient solver.
