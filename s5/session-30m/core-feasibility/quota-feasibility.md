---
qualia: writeup
---

# Quota certificates for forced JR candidates

A coverage bound guarantees that a required candidate set can be extended to a justified-representation (JR) committee, and that the mandatory-candidate intersection retains the bound when there is at least one candidate outside any committee. [[claim:C-f760f89d2dfa]] A quota-matching certificate provides another such sufficient condition. [[claim:C-3b19d11c6302]] A separate argument shows that all one-generation EVERY requirements obtained from singleton-coalition forces jointly have such certificates. [[claim:C-ce1c9b21b5c3]] These results do not establish nonemptiness of the recursively propagated EVERY-only rule: incoming requirements from different predecessors need not preserve the certificate under local assumptions alone. [[claim:C-74dcb6138999]]

## Definitions

Fix $$n>0$$ voters, $$m$$ candidates and committee size $$1\le k\le m$$. Write $$q=\lceil n/k\rceil$$. A voter is represented by a candidate set if the voter approves at least one member. A size-$$k$$ committee is JR exactly when each candidate has fewer than $$q$$ approvers who are unrepresented.

A set $$F$$ of candidates is **quota-matchable** if, for each $$c\in F$$, one can choose $$q$$ distinct approvers of $$c$$ so that the chosen voter blocks are disjoint across candidates. Equivalently, every subset $$S\subseteq F$$ has at least $$q|S|$$ distinct voters approving at least one member of $$S$$, by the capacitated form of Hall's theorem. Let $$J_F(P)$$ be the JR committees at profile $$P$$ containing $$F$$.

## JR completion and mandatory-candidate lemma

**Coverage criterion.** Let a required candidate set $$F$$ have $$|F|\le k$$, let $$u$$ be the number of voters it leaves unrepresented, and let $$r=k-|F|$$. If $$u<q(r+1)$$, at least one size-$$k$$ JR committee contains $$F$$.

**Proof.** Starting from $$F$$, repeatedly select a candidate with at least $$q$$ currently unrepresented approvers while such a candidate exists and a seat remains. Each selection represents at least $$q$$ fresh voters. If this process stops before filling the $$r$$ remaining seats, no candidate has a JR-violating unrepresented group, and arbitrary fillers preserve JR. If it takes all $$r$$ selections, the number of voters still unrepresented is at most $$u-qr<q$$, so again no violation is possible. □

Thus failure of JR completion requires $$u\ge q(k-|F|+1)$$. When $$n=qk$$, an infeasible $$F$$ must represent at most $$q(|F|-1)$$ voters; in particular, any individual candidate with at least one approver can be included in a JR committee. Unlike quota matching, this test can succeed for a set whose supporter blocks overlap.

The strict inequality cannot generally be replaced by equality. For $$n=4,k=2$$ and ballots $$(a,a,b,b)$$, the required set $$F=\{c\}$$ leaves $$u=4=q(r+1)$$ voters unrepresented, but every committee containing $$c$$ omits either $$a$$ or $$b$$ and violates JR. Exhaustive checks also found quota-unmatchable sets certified by the coverage criterion. [[claim:C-f760f89d2dfa]]

**Coverage-core theorem.** Suppose $$m>k$$ and $$F$$ satisfies the coverage criterion. Every $$c\in I\setminus F$$, where $$I=\bigcap J_F(P)$$, has at least $$q$$ approvers unrepresented by $$F$$; moreover $$I$$ itself satisfies the coverage criterion.

**Proof.** If $$c$$ has fewer than $$q$$ unrepresented approvers, it can never be chosen by the greedy procedure in the coverage criterion, because its unrepresented approver count cannot increase. If the procedure fills all available seats, the resulting committee is JR. If it stops earlier, fill the remaining seats while avoiding $$c$$, which is possible since $$m>k$$. The result is a JR committee containing $$F$$ and omitting $$c$$, contrary to $$c\in I$$.

Add the candidates in $$I\setminus F$$ one at a time. Every enlarged set remains a subset of $$I$$, so its JR completion set remains $$J_F(P)$$. The preceding argument shows that each added candidate represents at least $$q$$ previously unrepresented voters. Every addition reduces the number of remaining seats by one and the unrepresented-voter count by at least $$q$$, preserving the strict inequality in the coverage criterion. □

**Theorem.** At any approval profile, if $$F$$ is quota-matchable, then $$J_F(P)$$ is nonempty. If additionally $$m>k$$, the intersection $$I=\bigcap J_F(P)$$ is quota-matchable. More precisely, for every $$c\in I\setminus F$$, at least $$q$$ voters approve $$c$$ and approve no member of $$F$$.

**Proof.** The quota blocks show that $$F$$ represents at least $$q|F|$$ voters and imply $$|F|\le k$$ because $$qk\ge n$$. Begin with $$F$$ and, while there is a candidate approved by at least $$q$$ unrepresented voters, add such a candidate. Each addition represents at least $$q$$ new voters. At most $$k-|F|$$ additions are needed: after that many, at least $$qk\ge n$$ voters would be represented. If the process stops earlier, fill arbitrary remaining seats; representation can only increase. Thus a JR completion containing $$F$$ exists.

Now let $$m>k$$, and suppose $$c\notin F$$ has fewer than $$q$$ approvers outside the voters represented by $$F$$. The count of unrepresented approvers of $$c$$ can only decrease as candidates are added. In the same greedy procedure, $$c$$ can therefore never be a candidate whose unrepresented approver count reaches $$q$$. Once the process stops, fill the committee to size $$k$$ without using $$c$$; this is possible because $$m-1\ge k$$. The result is a JR committee containing $$F$$ but omitting $$c$$. Hence every $$c\in I\setminus F$$ has at least $$q$$ approvers unrepresented by $$F$$.

Finally add the members of $$I\setminus F$$ in any order. At each step the enlarged required set remains a subset of $$I$$, so the JR committees containing it are exactly $$J_F(P)$$. Applying the preceding paragraph to the enlarged set supplies $$q$$ approvers outside its previously represented voters. Allocate those voters to the new candidate, preserving all earlier disjoint blocks. Induction gives quota blocks for all of $$I$$. □

The restriction $$m>k$$ is necessary for the intersection conclusion: if $$m=k$$, the unique size-$$k$$ committee contains every candidate even when nobody approves anyone. Nonemptiness itself is trivial in that case, since the unique committee represents every voter who has a nonempty ballot.

This theorem gives a sufficient certificate for an individual propagation step. If the union $$F(P)$$ of all incoming EVERY requirements at a profile is quota-matchable, then a JR committee containing those requirements exists, and its complete forced intersection remains quota-matchable. Proving that the union is quota-matchable at every profile, or finding a weaker invariant that guarantees completion, remains a separate problem. The finite-domain EVERY-only propagation theorem supplies the exact meaning of the incoming requirements. [[claim:C-5dafa5722f71]]

## One-generation singleton forces cannot conflict

At a profile $$P$$ define its singleton core $$S(P)$$ as the candidates with at least $$q$$ voters whose entire ballot is exactly that candidate. JR requires each member of $$S(P)$$. For each nonidentity book support event $$P\to Q$$ with changed ballot $$B\to B\cup Y$$, where $$Y\ne\varnothing$$ and $$Y\subseteq S(P)$$, impose the requirement $$S(P)\cap(B\cup Y)$$ at $$Q$$. Let $$F_1(Q)$$ be the union of these requirements over all one-voter predecessors; no recursively propagated or other JR-core forces are used here.

**Theorem.** For every target profile $$Q$$, the set $$F_1(Q)$$ is quota-matchable. Consequently at least one JR committee at $$Q$$ contains all these one-generation singleton requirements.

**Proof.** Call a candidate an anchor when $$Q$$ has at least $$q$$ singleton ballots for that candidate. For each anchor in $$F_1(Q)$$ allocate $$q$$ of its singleton voters. The blocks for distinct anchors are disjoint.

Now take a non-anchor $$c\in F_1(Q)$$, and select one incoming event that forces it. The predecessor has at least $$q$$ singleton-$$c$$ voters, while $$Q$$ has fewer. Hence the changed predecessor ballot must be exactly $$\{c\}$$, and $$Q$$ has exactly $$q-1$$ singleton-$$c$$ voters. The changed voter has a non-singleton target ballot containing $$c$$. Every other candidate on that ballot is genuinely added, belongs to the predecessor singleton core, and consequently already has $$q$$ singleton supporters among the unchanged voters at $$Q$$. Those other candidates are therefore anchors.

Allocate the $$q-1$$ singleton-$$c$$ voters and the changed voter to $$c$$. For two distinct non-anchors, their chosen changed voters are distinct: a changed voter for one has no other non-anchor on the target ballot. None of these changed voters has a singleton target ballot, so these voters do not overlap any allocated singleton block. Thus the blocks are pairwise disjoint for all of $$F_1(Q)$$. The completion lemma proves the JR conclusion. □

This covers any number of overlapping book support sets, but only when the source antecedents are justified directly by singleton voters. It does not include candidates that become mandatory after previous EVERY propagations, or JR-core candidates whose forcing does not follow from singleton groups.

## Why local quota matching does not settle reconvergence

Consider $$n=3,m=3,k=2,q=2$$ and candidates $$a,b,c$$. Use the three labelled profiles $$(b,ab,ab)$$, $$(a,ab,ab)$$ and $$(ab,ab,ab)$$, where concatenation denotes a ballot's approved set. Assign source winner sets $$\{ab,ac\}$$ and $$\{ab,bc\}$$, respectively, and target winner set $$\{ab\}$$. All listed committees are JR. The only nonidentity book-EVERY antecedents on this restricted graph force $$a$$ along the first edge and $$b$$ along the second; the target satisfies both. Each source intersection is quota-matchable, but the target intersection $$\{a,b\}$$ has only three supporting voters for four required quota slots. An independent group-based JR check and literal enumeration of all book events also verify that the restricted rule satisfies SOME. [[claim:C-586ae472b58c]]

The source restrictions in this example are chosen locally; they have not been shown to be the greatest EVERY-only correspondence on the full domain. The example refutes an induction using only quota-matchability of arbitrary incoming source cores, not the proposed full-domain invariant. It is also not a JR impossibility: the target committee $$ab$$ exists and is JR.

The weaker coverage criterion is not automatically preserved at reconvergence either. Take $$n=4,m=4,k=2$$ and the labelled sources $$(b,ab,c,c)$$ and $$(a,ab,c,c)$$ with target $$(ab,ab,c,c)$$. If the first source is additionally required to contain $$a$$ and the second to contain $$b$$, each source requirement satisfies the coverage criterion; their unique JR committees are respectively $$ac$$ and $$bc$$. EVERY would then require $$a$$ and $$b$$ at the target, but $$ab$$ violates JR for the two singleton-$$c$$ voters. These extra source requirements are conditional hypotheses, not consequences proved for every rule. In fact the constant $$ac$$ rule satisfies JR and both support clauses on the three-profile graph. [[claim:C-d0475c729fd1]]

## Finite checks and reproduction

A topological sweep of anonymous profiles computes source intersections and the union of incoming book-EVERY requirements. In six complete domains, the resulting greatest EVERY-only JR core satisfies Hall's condition throughout; the largest domain has 2,324,784 anonymous profiles at $$(n,m,k)=(6,5,3)$$. [[claim:C-35389af1c692]] The computed cores match literal-event EVERY deletion profile by profile in the $$(3,4,2)$$ and $$(4,4,2)$$ domains. [[claim:C-5d0ef179d3e9]] Direct enumeration of quota-matchable forced sets also tests the conditional-core lemma; its larger $$(6,5,3)$$ row is explicitly incomplete. [[claim:C-d8e6e858c8c2]] Separate complete enumerations of forced sets check the coverage criterion, preservation by the full JR core and the strict boundary. [[claim:C-699b003eecbd]] None of the enumerations substitutes for the proofs or proves full-domain nonemptiness outside its completed parameter cases.

From the workspace root, run `python s5/session-30m/core-feasibility/reconvergence_both.py` to reproduce the independent literal three-profile check, and `python s5/session-30m/core-feasibility/coverage_reconvergence.py` to check the conditional conflict. Run `python s5/session-30m/core-feasibility/quota_check.py 4 5 2`, `python s5/session-30m/core-feasibility/conditional_hall.py 4 5 2`, `python s5/session-30m/core-feasibility/coverage_check.py 4 5 2`, or `python s5/session-30m/core-feasibility/crosscheck.py` for example enumerations. Add `--record` to those latter scripts only to write evidence; repeated recording of table rows with the same parameter IDs is refused.
