---
qualia: writeup
---

# JR and support monotonicity: research results

## Question and status

The question is whether an approval-based committee rule can always return at least one size-$$k$$ committee, make every returned committee satisfy justified representation (JR), and satisfy both support-monotonicity clauses without adding voters. In the book's definition, the set $$X$$ whose support is increased may overlap the voter's existing ballot. SOME requires a new winner containing $$X$$ whenever an old winner contains it; EVERY requires all new winners to contain $$X$$ whenever all old winners do. [[claim:C-a8f4bd96ef73]]

**The general question is not resolved by this work.** No JR impossibility was found on the selected profile graphs, and the positive results below do not provide a rule on every profile. The present literature check is not exhaustive, so the results are not claimed as novel. [[claim:C-8de392efe711]] [[claim:C-0663cbc50c3b]]

## A structural reduction

For fixed voters, candidates and committee size, initialize each profile with all its JR committees. For EVERY alone, each deletion is equivalent to forcing particular candidates into every remaining committee. If a voter changes ballot $$B$$ by adding the genuinely new set $$Y$$, and the intersection $$I$$ of the source winners contains $$Y$$, the strongest book support set producing that same change is $$Y\cup(B\cap I)$$. Requiring this set at the target enforces all triggered EVERY conditions for the change. An empty target proves that no nonempty JR + EVERY rule exists on the selected graph. [[claim:C-8607cb2538dd]]

Nonidentity additions strictly increase the number of approvals. Thus the graph is acyclic, and a forward sweep constructs the greatest EVERY-only correspondence or detects an empty output. [[claim:C-0b3645f336a7]] The proposed shortcut of proving that this greatest correspondence always satisfies SOME is now ruled out: a complete predecessor downset for six voters, six candidates and three seats has a nonempty EVERY-only correspondence that violates SOME, although a smaller correspondence satisfies both clauses on that downset. [[claim:C-75552341dbd8]] The full-domain EVERY-only construction must either become empty somewhere or fail SOME. Emptiness would rule out any full-domain JR + EVERY rule, whereas if the correspondence stays nonempty and fails SOME, a smaller full-domain solution may still exist. [[claim:C-75552341dbd8]] [[claim:C-0b3645f336a7]]

The forced-set procedure agreed with explicit EVERY deletion on four complete anonymous JR domains and on artificial eligibility controls, including controls that deliberately make the rule impossible. [[claim:C-c673a8eac2da]] [[claim:C-5f7701779957]] The proof and a replayable implementation are in s5/analysis/forced-core-theorem.md.

A separate sufficient condition addresses JR completion: if a forced set $$F$$ leaves $$u<\lceil n/k\rceil(k-|F|+1)$$ voters unrepresented, some JR committee contains $$F$$; with more candidates than seats, adding JR-mandatory candidates preserves this bound. [[claim:C-f760f89d2dfa]] However, the six-candidate SOME counterexample satisfies this certificate throughout its complete downset, so the bound alone cannot establish both clauses. [[claim:C-f747c2d3f698]]

## Forcing and constructive boundaries

A family of profiles with $$n=qk$$ voters and $$k+1$$ candidates has $$k$$ JR committees, yet JR plus book EVERY forces one of them. The forced committee itself represents every voter, so the construction is a forcing gadget rather than an impossibility. Its argument uses the book's overlapping-support events and does not transfer automatically to the 2019 disjoint-addition axiom. [[claim:C-78381e37320d]] The full construction is in s5/obstruction/forcing-note.md.

For two seats and arbitrary voters and candidates, the rule returning all approval-score-maximizing committees that satisfy JR is nonempty and satisfies EJR and both book-style support clauses. [[claim:C-e23fb3450d98]] The nonemptiness part was already established by Aziz et al.; the novelty of the monotonicity argument remains unchecked. [[claim:C-63a8ea48bb38]] The proof is in s5/session-30m/two-seat/TWO-SEAT-PROOF.md.

This particular construction does not extend unchanged: maximizing approval score among JR committees violates SOME and EVERY for every committee size of at least three, via separate infinite families. [[claim:C-2cae689cf593]] Ordinary approval voting still works on the restricted domain where all nonempty ballots share a candidate, as do the single-seat and single-voter cases on their full domains. [[claim:C-cffe4455f0d0]] [[claim:C-7858aba8dcb9]]

A tempting positive proof would use the fact that adding support only to members of a JR committee leaves that committee JR. This fact is insufficient by itself: an artificial eligibility system with the same forward-persistence property has a greatest EVERY-only correspondence that fails SOME. [[claim:C-3eaed199dff0]] In actual JR examples, EVERY closure can eliminate the original committee while retaining another committee that witnesses SOME. [[claim:C-c6b52ee95e6f]] A proof therefore needs an argument for replacement witnesses using more than generic persistence.

## Exact search

Conflict-directed and witness-directed searches used selected labelled profile graphs near a known difficult example. The largest saved graph has 1,500 profiles; its full JR + SOME + EVERY instance is satisfiable, as are the other selected and expanded graphs. These results are restricted to the selected graphs and are not a full-domain existence theorem. [[claim:C-8de392efe711]] [[claim:C-0663cbc50c3b]] The procedures use explicit book events, exact JR checks and independent SAT verification; their artificial positive and negative controls test the encoding and replay. [[claim:C-5921535bca91]]

A four-profile *artificial*, non-JR system admits SOME-only and EVERY-only rules but no rule satisfying both, even though eligible committees satisfy forward persistence on every event. [[claim:C-e74fa22009ee]] It shows that persistence alone cannot prove compatibility; it is not an election counterexample. s5/lift/REPORT.md

A stronger restriction applies to actual JR: if a fixed committee represents every voter whose ballot changes at both endpoints, that committee has the same JR status at the two profiles. Any group witnessing a JR violation must consist entirely of unrepresented voters, so it cannot contain a changed voter. The artificial pattern violates this invariance and cannot be realized exactly with a fixed background; even with several changed voters, an exact lift requires at least one changed voter to be unrepresented at an endpoint. [[claim:C-085c46bfd1d6]]

Symbolic and exhaustive searches then tested four-profile graphs formed by independent additions by two voters. Every graph in the completed parameter cases admitted a joint rule on its four profiles; two larger searches timed out and are undecided. These restricted graphs omit other profiles and cannot establish full-domain compatibility. [[claim:C-0747f744e0de]] The search design, controls and exact scopes are in s5/jr-synthesis/REPORT.md.

A subsequent search used eight-profile graphs in which one voter's ballot branches into incomparable additions and another voter's ballot changes along a chain. All graphs in two small complete families were compatible, as were 90 targeted graphs based on the known difficult profile; two larger symbolic searches reached their time limits without resolving their graph families. [[claim:C-b7fcf6b4ab44]] [[claim:C-83f7a1760030]] [[claim:C-fb1ca2803919]] The targeted graphs imposed competing support obligations at different target profiles, which can have different winners, so these obligations did not themselves yield a contradiction. s5/branching/REPORT.md

## What would settle the question

A negative result needs a finite family of actual approval profiles together with a replayable argument that every nonempty JR rule violates at least one support clause. A positive result needs a general nonempty rule and proofs of JR, SOME and EVERY for all finite profiles. The most targeted outstanding directions are to analyze the full two-clause deletion process, including how deleting source winners changes EVERY obligations, or to build a genuine JR gadget whose forced outcomes conflict. Any candidate proof or claimed novelty requires independent checking and a fresh primary-literature review.
