---
qualia: writeup
---

# Replacement witnesses for justified representation

## Result and scope

The greatest JR correspondence satisfying EVERY cannot itself provide a full-domain solution: at six voters, six candidates and three seats, its restriction to a complete predecessor downset is nonempty but fails SOME. If the full-domain EVERY sweep is nonempty, the same failure survives; if it empties elsewhere, the construction also fails to provide a rule. [[claim:C-75552341dbd8]] This does not rule out a smaller correspondence satisfying both clauses.

A six-voter, five-candidate example shows that even where the EVERY-only correspondence satisfies SOME, its replacement witness need not preserve all voters represented by the old winner. [[claim:C-601950245ab5]] A hitting-set reduction characterizes when such a stronger witness exists. The existence of a nonempty JR rule satisfying SOME and EVERY on all profiles remains unresolved for arbitrary committee size; the separate two-seat construction is a positive unrestricted boundary. [[claim:C-e23fb3450d98]]

## Definitions

There are $$n>0$$ voters, $$m\ge k\ge1$$ candidates and size-$$k$$ committees. A voter is represented if the committee intersects their approval ballot. Set $$q=\lceil n/k\rceil$$. Justified representation (JR) requires that no candidate have $$q$$ unrepresented approvers. A book-style support event changes one ballot $$B$$ to $$B\cup X$$, for a nonempty set $$X$$ that may overlap $$B$$. SOME requires a new winner containing $$X$$ if an old winner contains $$X$$; EVERY requires every new winner to contain $$X$$ if every old winner does.

For a fixed finite domain of labelled profiles, process events in increasing number of approvals, and at each target retain exactly the JR committees containing all requirements inherited from predecessor outputs under EVERY. Provided the outputs are nonempty, call this the greatest EVERY-only correspondence $$R$$. If $$F(A)$$ denotes the intersection of $$R(A)$$, then $$R(A)$$ consists exactly of all JR committees at $$A$$ containing $$F(A)$$: the inherited forced set is contained in $$F(A)$$, and imposing the latter cannot remove any surviving committee. [[claim:C-0b3645f336a7]] [[claim:C-c0a6d914f4df]]

## A SOME failure on a complete predecessor downset

Let $$n=6$$, $$m=6$$, $$k=3$$, with candidates $$a,b,c,d,e,f$$ and quota $$q=2$$. The source profile and target profile are

$$
P=(\{b\},\{a,d\},\{b,d\},\{d\},\{c,d\},\varnothing),\qquad
A=(\{b\},\{a,d\},\{b,d\},\{d\},\{c,d\},\{d,e,f\}).
$$

Voter 6 adds $$X=\{d,e,f\}$$. On the complete predecessor downset of $$A$$, the greatest EVERY-only JR correspondence has $$W=\{d,e,f\}$$ at $$P$$, but its winners at $$A$$ are exactly $$\{a,b,d\},\{b,c,d\},\{b,d,e\},\{b,d,f\}$$. Hence SOME fails: the old winner contains $$X$$ but no target winner does. The downset contains $$2^{11}=2{,}048$$ labelled profiles. A literal replay using the two-voter-group definition of JR and all book support sets verifies nonemptiness at every downset profile and the stated winner sets. [[claim:C-6f9111331e33]]

The target requirement $$\{b,d\}$$ has a short explanation. At the predecessor $$(\{b\},\{a,d\},\{b\},\{d\},\{c,d\},\{d,e,f\})$$, two singleton-$$b$$ voters force $$b$$ by JR. If a committee omitted $$d$$, it would need to represent at least three of the four voters approving $$d$$. One is a singleton-$$d$$ voter and is necessarily unrepresented; after selecting $$b$$, the other two seats cannot represent all three remaining voters, whose alternatives are $$a$$, $$c$$, and $$e$$ or $$f$$ respectively. Thus JR also forces $$d$$. Adding $$\{b,d\}$$ to the third ballot reaches $$A$$ and EVERY forces both candidates there. The source inclusion of $$W$$ is checked by the complete literal sweep. [[claim:C-6f9111331e33]]

Every predecessor of $$A$$ lies in this downset. Thus, if the full-domain EVERY-only sweep is nonempty everywhere, it has the same source and target outputs and fails SOME; otherwise it does not define a nonempty rule. This refutes the proposed greatest-EVERY-only construction as a full answer, without proving that all rules fail. Indeed, independently applying both SOME and EVERY deletions to this downset yields a nonempty valid correspondence, which removes $$W$$ at the source. [[claim:C-67e9d4d61455]]

## An exact hitting-set reduction

Fix a nonidentity event $$P\to A$$ with support set $$X$$, and let $$W\in R(P)$$ contain $$X$$. Write $$F=F(A)$$ and $$S=F\cup X$$. Let $$T$$ be the voters represented by $$W$$ at $$P$$, and let $$\mathcal B$$ contain the ballots at $$A$$ of voters in $$T$$ not already represented by $$S$$. Write $$\tau(\mathcal B)$$ for the minimum number of candidates intersecting every ballot in $$\mathcal B$$, with $$\tau(\varnothing)=0$$. A target winner containing $$X$$ and representing all voters in $$T$$ exists if and only if

$$
|S|\le k\quad\text{and}\quad \tau(\mathcal B)\le k-|S|.
$$

**Proof.** Any such winner contains $$S$$, so its candidates outside $$S$$ hit every ballot in $$\mathcal B$$. Conversely, add a hitting set of at most $$k-|S|$$ candidates to $$S$$ and fill to size $$k$$. The resulting committee represents every voter in $$T$$. It also represents the changed voter because it contains the nonempty $$X$$, which lies in that voter's new ballot. Thus any voter unrepresented at the target was unrepresented by $$W$$ at the source, is not the changed voter, and has the same ballot as before. No candidate can have gained $$q$$ such approvers because $$W$$ was JR. The completion is therefore JR, contains $$F$$, and belongs to $$R(A)$$. □

This reduction uses the set of represented voters, not merely persistence of the same committee. It gives the sufficient bound $$|\mathcal B|\le k-|S|$$, but that bound is not necessary: a single candidate can represent several voters. On five fully enumerated small domains, the exact hitting-set condition agreed with direct target-winner enumeration on every tested old-winner event; the simpler voter-count bound failed on some events where a valid replacement still existed. [[claim:C-a364210d2c92]]

More generally, SOME itself has an exact JR hitting-set test that does not require preserving old voters. At the target, for each group of exactly $$q$$ voters sharing an approved candidate, form the union of their ballots. Remove any such union already intersecting $$S$$. A JR target winner containing $$X$$ exists if and only if $$|S|\le k$$ and the remaining unions have a hitting set of size at most $$k-|S|$$. This follows because JR requires each cohesive group to contain a represented voter. The preceding example shows that the required hitting set need not exist for the greatest EVERY-only correspondence. A full solution therefore needs a different selection of source winners or a different construction. [[claim:C-75552341dbd8]]

## A low-support forced-core lemma

Suppose $$m>k$$, $$q\ge2$$, and the forward EVERY-only outputs are nonempty on the predecessor downset of a profile $$P$$. If a candidate $$c$$ has at most one approver at $$P$$, then $$c\notin\bigcap R(P)$$. More strongly, no incoming EVERY requirement at $$P$$ can contain $$c$$.

**Proof.** Induct in approval-count order. Every predecessor also has at most one $$c$$-approver, so the induction hypothesis prevents an incoming requirement from containing $$c$$. If a current winner omits $$c$$, the claim follows. Otherwise remove $$c$$ from a current winner and replace it by a candidate outside the committee, which exists because $$m>k$$. If the unique $$c$$-approver is not represented by the remaining committee and approves another candidate, choose such an alternative for the replacement; all previously represented voters remain represented. If that voter's ballot is exactly $$\{c\}$$, they cannot belong to a cohesive group of size at least two, because no other voter approves $$c$$, so removing $$c$$ creates no JR violation. If $$c$$ has no approver, any replacement preserves representation. In every case the replacement remains JR and contains all inherited requirements, which exclude $$c$$. Hence it is another winner omitting $$c$$. □

## Coverage preservation fails even after all predecessors are included

Use candidates $$a,b,c,d,e$$, $$n=6$$ and $$k=3$$, hence $$q=2$$. For the following source and target profiles, only voter 4 changes, by adding $$X=\{b\}$$:

$$
P=(\{b\},\{d\},\{b,e\},\varnothing,\{c\},\{e\}),\qquad
A=(\{b\},\{d\},\{b,e\},\{b\},\{c\},\{e\}).
$$

Consider the complete predecessor downset of $$T=(\{b\},\{a,d\},\{b,e\},\{b\},\{c,d\},\{e\})$$: it contains every labelled profile whose individual ballots are subsets of the corresponding ballots in $$T$$. The downset contains 512 profiles. The forward EVERY-only sweep is nonempty throughout it; it admits $$W=\{b,c,d\}$$ at $$P$$ and gives exactly $$\{a,b,e\},\{b,c,e\},\{b,d,e\}$$ at $$A$$. [[claim:C-97bf32f1635d]] An independent replay using literal voter-group JR, all book support sets and iterative EVERY deletion confirms the same witness and nonempty outputs. [[claim:C-0125767ecc8d]]

The source-winner survival also follows from the low-support lemma, given the verified nonempty predecessor outputs. No predecessor can force $$a$$, which has no approvers. To force $$e$$ in an incoming event, either the predecessor has at most one $$e$$-approver, or the changing ballot was $$\{e\}$$ and adds $$b$$, in which case the predecessor has only one $$b$$-approver. The required new support therefore cannot be unanimous in either case. All inherited requirements at $$P$$ consequently lie in $$\{b,c,d\}$$. This committee is JR, because only the singleton-$$e$$ voter is unrepresented, so it survives. [[claim:C-b3a0fef3df50]] [[claim:C-0125767ecc8d]]

The old winner represents voters 1, 2, 3 and 5. A target winner containing both the $$d$$-only and $$c$$-only voters would need $$b,c,d,e$$: every target winner contains $$b,e$$, leaving only one seat for $$c,d$$. Consequently no target winner preserves all old represented voters. Nevertheless every target winner contains $$X=\{b\}$$, so SOME holds on this event. The $$b,e$$ core is also visible without computation: at predecessor $$(\{b\},\{d\},\{e\},\{b\},\{c\},\{e\})$$, singleton groups of size two force both $$b$$ and $$e$$ in every JR winner, and changing the third ballot to $$\{b,e\}$$ with support set $$\{b,e\}$$ forces both at $$A$$ under EVERY.

Every predecessor of a profile in this downset also lies in it, so the downset sweep uses exactly the same predecessors as the full-domain forward sweep at these profiles. A complete anonymous-profile sweep for $$(n,m,k)=(6,5,3)$$ verifies that the greatest EVERY-only correspondence is nonempty on all 2,324,784 anonymous profiles and has no SOME violation, checking the maximal support set for each source winner and ballot change. [[claim:C-ec580b319d1f]] The construction is invariant to voter relabelling, so the same conclusion covers labelled profiles. The example refutes coverage preservation as a general proof invariant, not SOME itself. A separate four-profile star also shows that even when a coverage-preserving target winner exists, it may need a candidate outside the old winner and target core. [[claim:C-9aa5458c1d52]]

## A restricted positive domain

On profiles with at most $$k$$ candidates whose total approval score is at least $$q$$, ordinary approval voting satisfies JR and both support-monotonicity clauses, for events whose source and target both lie in this domain. Indeed, every approval-score-maximizing size-$$k$$ committee contains every candidate with score at least $$q$$, since all other candidates have lower scores and there are at most $$k$$ such candidates. Any JR violation would require an unelected candidate with at least $$q$$ total approvers, which is impossible. For an old winning committee containing $$X$$, adding $$X$$ raises its approval score by the largest possible amount; it remains a winner, and every new winner was already an old winner. This proves SOME and EVERY, including overlap. [[claim:C-5c45157e3014]]

The condition permits profiles without a common approved candidate. For example, take $$n=3q$$, $$k=3$$, and $$q$$ voters with each of the singleton ballots $$\{a\},\{b\},\{c\}$$; changing one $$\{a\}$$ ballot to $$\{a,b\}$$ is an overlapping support event with both profiles in the domain. The statement concerns this restricted profile domain and does not prove compatibility on all profiles.

## Why JR-constrained approval scoring does not extend unchanged

For every $$k\ge3$$ and integer $$q\ge1$$, let $$n=qk$$, let the candidate set be $$\{a,b,c,d,e_1,\ldots,e_{k-3}\}$$, and give $$q$$ voters each singleton ballot $$\{e_j\}$$. These dummy candidates are mandatory by JR.

For a SOME failure, the remaining voters comprise $$q$$ copies of $$\{a\}$$ and $$2q$$ copies of $$\{b,c,d\}$$. Initially, JR and score maximization select $$a$$, every dummy candidate and any two of $$b,c,d$$; some winner contains $$X=\{a,b\}$$. Change one $$\{a\}$$ ballot to $$\{a,b\}$$. The committee containing all dummies and $$b,c,d$$ now satisfies JR, because the only voters it leaves unrepresented are $$q-1$$ singleton-$$a$$ voters. It uniquely maximizes approval score among JR committees, and omits $$a$$. Thus no new winner contains $$X$$. [[claim:C-2cae689cf593]]

For an EVERY failure, use instead $$q$$ copies each of $$\{a\},\{b\},\{c,d\}$$ plus the dummy blocks. Initially every JR winner contains $$a,b$$ and every score-maximizer chooses one of $$c,d$$ for the last available seat. After the same ballot change and support set $$X=\{a,b\}$$, the JR committee of all dummies and $$b,c,d$$ is a score-maximizer, but omits $$a$$. Thus EVERY fails. Exact tests cover $$3\le k\le8$$ and $$1\le q\le4$$ for both families. [[claim:C-05b4f8e5c187]] These examples concern JR-constrained approval scoring, not every possible rule, and do not contradict the two-seat result. [[claim:C-e23fb3450d98]]

## Reproduction and limits

Run from the workspace root with Python, a C++17 compiler, `python-sat`, `z3-solver`, `tqdm` and the Qualia client available:

```sh
python s5/session-30m/some-witness/some_failure_replay.py
python s5/session-30m/some-witness/some_failure_combined.py
python s5/session-30m/some-witness/targeted_m6.py --cases 100 --seconds 120 --seed 71
python s5/session-30m/some-witness/downset_check.py
python s5/session-30m/some-witness/downset_replay.py
python s5/session-30m/some-witness/coverage_search.py
python s5/session-30m/some-witness/cover_reduction.py
python s5/session-30m/some-witness/union_repair.py
python s5/session-30m/some-witness/graph_replay.py
python s5/session-30m/some-witness/union_graph_replay.py
python s5/session-30m/some-witness/score_family.py
python s5/session-30m/some-witness/score_family_replay.py
python s5/session-30m/some-witness/star_search.py --n 6 --m 5 --k 3 --seconds 90
g++ -O3 -std=c++17 s5/constructive/every_fixed.cpp -o /tmp/jr-every
/tmp/jr-every 6 5 3
```

A separate seeded search tested 100 randomly selected complete predecessor downsets at $$(n,m,k)=(6,5,3)$$, each with 8–11 approvals in its top profile. All had nonempty EVERY-only outputs and satisfied SOME. [[claim:C-76bfce2c791d]] The first sampler version traversed only a subset chain rather than the full downset; its results were discarded, and the corrected run asserts that each downset contains exactly $$2^{\text{approvals}}$$ profiles. [[claim:C-9e740404c07a]] Reproduce the corrected sample with `python s5/session-30m/some-witness/sample_downsets.py --cases 100 --seconds 120 --seed 37`.

The full-domain sweeps use the existing `s5/constructive/every_fixed.cpp` implementation, while the downset replay uses independent literal JR and EVERY calculations. The star search originally replayed its witness through a combined SOME–EVERY deletion routine; it was corrected to use EVERY-only deletion and reproduced the same witness. [[claim:C-e904146827eb]] The saved larger graphs are restricted selected graphs; their behavior alone does not extend to the full profile domain. The general hitting-set and restricted-domain claims are proved above, not inferred from finite enumeration. No novelty claim is made.
