---
qualia: writeup
---

# Constructing JR rules under support monotonicity

The existence of a nonempty justified-representation (JR) rule satisfying both support-monotonicity clauses on unrestricted profiles remains unresolved here. A topological construction computes the greatest JR correspondence satisfying EVERY for any fixed finite electorate, candidate set and committee size. Whether it always has nonempty outputs and satisfies SOME remains unproved. The exact domains checked support both properties only on those domains. [[claim:C-c6b52ee95e6f]]

## Setting

There are $$n>0$$ voters, $$m$$ candidates and a committee of size $$1\le k\le m$$. Each voter approves any subset of candidates. A committee satisfies JR when, for each candidate, fewer than $$n/k$$ of that candidate's approvers are unrepresented by the committee. This is equivalent to the usual cohesive-group formulation. Write $$J(A)$$ for all JR committees at profile $$A$$.

In a book-style support event, voter $$i$$ changes ballot $$B$$ to $$B\cup X$$ for nonempty $$X$$, possibly overlapping $$B$$. SOME says that if an old winner contains $$X$$, a new winner contains $$X$$. EVERY says that if every old winner contains $$X$$, every new winner contains $$X$$. Events with $$|X|>k$$ cannot have a true antecedent for a nonempty rule, and events with $$X\subseteq B$$ are identities. A rule is required to have at least one winner at every profile.

## Greatest EVERY-only rule by a topological sweep

Fix $$n,m,k$$ and all labelled profiles. For each nonidentity event $$P\to A$$, the total number of approvals strictly increases. Consequently the event graph is acyclic. Process profiles in any order of increasing total approvals. For each profile $$A$$, after every predecessor has been processed, set

$$
R(A) = \{W\in J(A): X\subseteq W\text{ for every incoming event }(P,A,X)\text{ for which }X\subseteq\bigcap R(P)\}.
$$

If any $$R(A)$$ is empty, stop and declare that no nonempty JR rule on the whole domain can satisfy EVERY. If no output is empty, the resulting $$R$$ is the greatest such rule, under pointwise containment.

**Proof.** Inductively suppose any nonempty JR rule $$F$$ satisfying EVERY has $$F(P)\subseteq R(P)$$ at all predecessors. If an incoming $$X$$ lies in every $$R(P)$$-winner, it lies in every $$F(P)$$-winner, so EVERY requires all $$F(A)$$-winners to contain $$X$$. JR gives $$F(A)\subseteq J(A)$$, hence $$F(A)\subseteq R(A)$$. An empty $$R(A)$$ therefore rules out nonempty $$F(A)$$. If no output is empty, every incoming EVERY requirement was imposed when its target was computed, so $$R$$ itself satisfies JR and EVERY. Identity events are tautologies. Thus $$R$$ is valid for the EVERY-only problem and contains every other valid rule. □

The construction and its limits are recorded in the [[claim:C-0b3645f336a7:EVERY-only finding]]. This is a finite, exact decision procedure for JR plus EVERY, not a proof that its outputs are nonempty for arbitrary parameters. It also does not impose SOME. The finite checks below test that remaining condition separately. An independently constructed artificial eligibility correspondence preserves eligible committees under support additions but its greatest EVERY-only correspondence fails SOME, so JR's forward-persistence property alone cannot prove the missing implication. The artificial example is not a JR counterexample. [[claim:C-3eaed199dff0]]

## Same-winner preservation fails

The all-JR correspondence preserves a JR committee when a voter adds approvals only to members of that committee. [[claim:C-cea363ba0ea0]] This stronger property does not survive EVERY closure, even where SOME still holds.

Let $$n=2,m=4,k=2$$, with candidates $$a,b,c,d$$. At the source profile $$(\varnothing,\{a,b\})$$ the EVERY-only construction admits $$W=\{b,c\}$$. At the target $$(\{b\},\{a,b\})$$, reached when the empty voter adds $$X=\{b\}$$, the construction excludes $$\{b,c\}$$ and retains $$\{a,b\}$$. The target must contain $$\{a,b\}$$ because the earlier profile $$(\{a\},\{b\})$$ has the unique JR committee $$\{a,b\}$$, and changing its first ballot by $$X=\{a,b\}$$ reaches the target. At the source, its only strict predecessors are obtained by shrinking its nonempty ballot; none can trigger an incoming EVERY requirement involving a newly added candidate. Therefore all its JR committees survive, including $$\{b,c\}$$. The replacement $$\{a,b\}$$ witnesses SOME. An independently written labelled-profile implementation confirms the source and target sets and matches the full computed correspondence in both independently checked domains. [[claim:C-7f08aa34cf83]]

A single unpropagated generation of predecessor obligations is also insufficient: at $$n=3,m=4,k=3$$, profile $$(\varnothing,\{a\},\{a,b\})$$ acquires a forced $$b$$ from predecessor $$(\varnothing,\{a\},\{b\})$$, but the one-generation construction imposes no forced candidate at $$(\varnothing,\{a,b\},\{a,b\})$$. Adding $$X=\{b\}$$ to the singleton ballot therefore violates EVERY. [[claim:C-91206ad4afd2]] Recursive propagation through the profile DAG is necessary for that construction.

## Exact finite tests

The C++ implementation enumerates anonymous profiles with labelled candidates, initializes all JR committees and iterates EVERY deletion to a fixed point. For each support addition it checks the maximal admissible support set for each old committee; satisfying SOME for the maximal set implies it for all smaller sets that produce the same ballot change. All seven tested domains had nonempty EVERY-only outputs and no SOME violations. Some original winners nevertheless disappeared, as described above. [[claim:C-c6b52ee95e6f]] These checks do not establish an unrestricted theorem.

An independent Python verifier uses ordered voter profiles, the group-based JR definition, literal enumeration of all book support sets, and a forward topological sweep. It compares every winner set with the C++ implementation on $$(n,m,k)=(2,4,2)$$ and $$(3,4,3)$$, then directly checks both monotonicity clauses. [[claim:C-7f08aa34cf83]] The programs can be run from the workspace root:

```sh
python s5/constructive/run_every.py
python s5/constructive/verify_every.py
python s5/constructive/check_core.py
```

The C++ program uses a 32-bit committee mask and validates its own restricted input range; the documented results require no assumption beyond the domains actually enumerated. Reproduction needs Python, a C++17 compiler, `tqdm`, and the Qualia runtime client for table capture.

## A positive infinite restricted domain

Suppose the nonempty ballots in a profile have a candidate in common. Let the rule choose all size-$$k$$ committees maximizing approval score. Every winner includes a candidate approved by every nonempty voter: such a candidate has the maximum possible score, namely the number of nonempty ballots, and a maximizing committee must contain some candidate of maximum score. Thus every nonempty voter is represented and JR holds. If every ballot is empty, JR is automatic.

For an arbitrary support event, let an old approval-score maximizing committee $$W$$ contain $$X$$, and let $$g=|X\setminus B|$$. Its approval score rises by $$g$$, the largest possible increase for any committee. Therefore $$W$$ remains a winner, and every new winner was also an old winner. This proves SOME and EVERY, including overlapping support sets. It applies to the restricted domain of profiles with a common candidate among nonempty ballots, for events whose endpoints both lie in that domain; it also holds for any event when ignoring the JR requirement. The domain allows nonidentity overlapping events, for example $$(\{a\},\{a,b\})\to(\{a,b\},\{a,b\})$$ with $$X=\{a,b\}$$. [[claim:C-cffe4455f0d0]] It does not prove compatibility on profiles lacking a common candidate.

For the unrestricted special cases $$k=1$$ and $$n=1$$, the same approval-score rule satisfies JR and both clauses: for $$k=1$$ a JR demand exists only when all voters share an approved candidate, and for $$n=1$$ every profile belongs to the common-candidate domain or has no nonempty ballot. No novelty claim is made for these elementary boundaries.
