---
qualia: writeup
---

# Two-seat justified representation and support monotonicity

## Result and setting

For every positive number of voters and every candidate set with at least two candidates, an irresolute rule for two seats can satisfy justified representation (JR) and both book-style support-monotonicity clauses. The rule returns **all approval-score-maximizing committees that satisfy JR**. The proof below also shows that its winners satisfy extended justified representation (EJR). [[claim:C-e23fb3450d98]] It does not settle the question for three or more seats, nor does it assert that this result is new.

Let $$N$$ be the set of $$n>0$$ voters, $$C$$ the set of $$m\ge2$$ candidates, and $$A_i\subseteq C$$ voter $$i$$'s approval ballot. There are two seats. For candidate $$c$$, let $$S(c)=\{i:c\in A_i\}$$ and $$s(c)=|S(c)|$$. A pair $$W$$ has approval score $$\sum_{c\in W}s(c)$$. Write $$\operatorname{AV}(A)$$ for *all* pairs with maximum score, and let

$$
F(A)=\{W\in\operatorname{AV}(A):W\text{ satisfies JR at }A\}.
$$

Set $$q=\lceil n/2\rceil$$. A pair violates JR exactly when there is a candidate $$d$$ and at least $$q$$ voters who approve $$d$$ and approve no member of the pair. The same condition is the usual cohesive-group formulation of JR.

In a book-style support event, one voter with ballot $$B$$ changes it to $$B\cup X$$ for a nonempty set $$X$$, which may overlap $$B$$. SOME requires a new winner containing $$X$$ whenever an old winner contains $$X$$. EVERY requires every new winner to contain $$X$$ whenever every old winner contains $$X$$. All outputs are nonempty. An event with $$|X|>2$$ has false antecedents for both clauses, and an event with $$X\subseteq B$$ changes no profile and is tautological.

## The approval-maximizer tie structure

**Lemma.** A two-candidate approval-score maximizer fails JR if and only if $$n=2q$$, the largest candidate score equals $$q$$, its two members have the same set $$S$$ of exactly $$q$$ approvers, and a third candidate is approved exactly by $$N\setminus S$$. Consequently every profile has an approval-score-maximizing JR pair. [[claim:C-9276e4bfe846]]

**Proof.** Suppose an approval-score-maximizing pair $$\{a,c\}$$ fails JR. Let $$T$$ be at least $$q$$ unrepresented voters with a common approved candidate $$d$$. Since every voter in $$T$$ approves neither $$a$$ nor $$c$$, candidate $$d$$ differs from both and $$S(a),S(c)\subseteq N\setminus T$$. Comparing the maximizing pair with $$\{a,d\}$$ and $$\{c,d\}$$ gives $$s(a),s(c)\ge s(d)\ge |T|\ge q$$. Also $$s(a),s(c)\le n-|T|\le n-q$$. Because $$q=\lceil n/2\rceil$$, these inequalities force $$n=2q$$ and $$|T|=s(a)=s(c)=s(d)=q$$. Since the supports of $$a,c$$ lie within the $$q$$ voters outside $$T$$, both are exactly $$N\setminus T$$; since $$T\subseteq S(d)$$ and $$s(d)=q$$, $$S(d)=T$$. A candidate with more than $$q$$ approvals would improve $$\{a,c\}$$ by replacing either member, so the maximum candidate score is exactly $$q$$.

Conversely, under the stated even-electorate condition, $$\{a,c\}$$ is a score maximizer because both have the maximum score $$q$$; the $$q$$ voters outside their common support approve the third candidate and have no representative, so the pair fails JR. In this case $$\{a,d\}$$ also maximizes approval score and represents every voter, hence satisfies JR. If no maximizing pair fails JR, any maximizing pair is a JR pair. Thus $$F(A)$$ is nonempty in every case. □

The lemma handles all score ties. If the maximum candidate score is below $$q$$, every pair is JR. If $$n$$ is odd and the maximum score is at least $$q$$, every maximizing pair contains a candidate with at least $$q$$ approvers and therefore leaves at most $$q-1$$ voters unrepresented. If $$n=2q$$ and the maximum score exceeds $$q$$, the same reasoning applies. At the remaining even-electorate boundary where the maximum is exactly $$q$$, the lemma describes precisely which maximizing pairs fail JR; all other maximizing pairs satisfy JR. In particular, if only one candidate has maximum score, there cannot be a non-JR maximizer. When $$m=2$$, there is only one committee, it contains every candidate, and it represents every voter with a nonempty ballot; the lemma's failure condition cannot occur because it requires a third candidate.

The existence of a JR approval maximizer for two seats is already established by Aziz, Brill, Conitzer, Elkind, Freeman and Walsh, Theorem 3, which states that AV satisfies JR for $$k=2$$ if ties are broken in favor of JR sets. [[claim:C-63a8ea48bb38]] Their theorem is about JR; the support-monotonicity argument below is a separate claim. No literature-wide novelty determination was made.

## Proof of SOME and EVERY

Consider a nonidentity support event from $$A$$ to $$A'$$, and write $$Y=X\setminus B$$ for its newly approved candidates. Suppose an old approval maximizer $$W$$ contains $$X$$. Its approval score increases by $$|Y|$$, while the score of any other pair increases by at most $$|Y|$$. Therefore $$W$$ remains an approval maximizer, and every new approval maximizer was already an old approval maximizer and contains all of $$Y$$: equality in both bounds is necessary to match $$W$$'s new score.

If $$W$$ also satisfies JR at $$A$$, it satisfies JR at $$A'$$. Only the changing voter can gain new approvals, and because $$Y\subseteq W$$, that voter is represented by $$W$$ after the change. Every other voter's ballot is unchanged, so no new group of unrepresented voters sharing a candidate can appear. Thus any old $$F$$-winner containing $$X$$ remains an $$F$$-winner. This proves SOME, including overlap between $$B$$ and $$X$$.

For EVERY, assume every old $$F$$-winner contains $$X$$. Nonemptiness supplies an old winner containing $$X$$, so the approval-maximizer observation applies. If $$|X|=1$$, its sole member is newly approved and therefore belongs to every new approval maximizer. If $$|X|=2$$ and both members are newly approved, both belong to every new approval maximizer. In either case EVERY follows.

It remains to handle the overlapping case $$X=\{a,b\}$$, where $$a\notin B$$ and $$b\in B$$, so $$Y=\{a\}$$. Since every old $$F$$-winner contains the two-member set $$X$$, the old output is exactly $$\{\{a,b\}\}$$. Suppose for contradiction a new $$F$$-winner omits $$b$$. It contains $$a$$, and has the form $$\{a,c\}$$ with $$c\notin\{a,b\}$$. It was an old approval maximizer. It could not have satisfied JR at the old profile, because it differs from the unique old $$F$$-winner. The lemma therefore gives $$S(a)=S(c)$$ and $$s(a)=s(c)$$ at the old profile. Replacing $$a$$ by $$c$$ in the old JR pair $$\{a,b\}$$ preserves both its approval score and the set of voters it represents. Hence $$\{b,c\}$$ is another old JR approval maximizer, contradicting the unique old output. EVERY follows in the overlapping case as well. □

This proof uses the full correspondence of JR approval maximizers. Selecting a single one by an arbitrary tie-breaking order is a different rule and is not justified by this argument.

## EJR and the limit of the construction

For two seats, the $$\ell=1$$ requirement of EJR is JR. For $$\ell=2$$, a cohesive group must contain all $$n$$ voters and have at least two candidates approved by every voter. In that situation at least two candidates have approval score $$n$$, so every approval-maximizing pair consists of unanimously approved candidates and each voter approves both winners. Therefore $$F$$ satisfies EJR as well as JR. This argument does not claim EJR+. [[claim:C-6a762306b470]]

The same definition of $$F$$ does not give a general-size solution. For three voters, four candidates and three seats, the old ballots $$a,b,cd$$ have JR approval-maximizing winners $$abc,abd$$. Changing ballot $$a$$ to $$ab$$ by adding the overlapping set $$X=\{a,b\}$$ gives ballots $$ab,b,cd$$ and adds $$bcd$$ to the JR approval-maximizing winners. Every old winner contains $$a,b$$, but the new winner $$bcd$$ does not; EVERY fails. This example agrees with the previously recorded three-seat counterexample. [[claim:C-949e9193bf1c]]

## Computational checks

The anonymous-profile verifier independently enumerates approval maximizers, tests JR through candidate approver sets, checks the lemma's exact tie characterization, and directly checks both book clauses for the filtered and unfiltered correspondences. For four candidates it covers all anonymous profiles and book events with $$n=1,\ldots,6$$, and it also checks all anonymous profiles and book events for four voters and five candidates. Additional three-candidate JR and tie checks cover $$n=7,9$$. The recorded table distinguishes domains where event checks were omitted. [[claim:C-57ae94726f09]]

A separate verifier uses labelled profiles, tests JR and EJR through voter-group enumeration, and enumerates overlapping and disjoint support sets directly; all of its selected finite domains passed. [[claim:C-3be4bf0506e1]] The finite checks test implementation and proof edge cases; they do not replace the unrestricted argument above.

```sh
python s5/session-30m/two-seat/check_av_boundary.py
python s5/session-30m/two-seat/check_independent.py
```

Both scripts require the Qualia Python client and `tqdm`; the optional `--record` flag captures their results in the workspace knowledge graph. The original source is [Aziz et al., *Justified Representation in Approval-Based Committee Voting*, Theorem 3, pp. 9–10](https://cgi.cse.unsw.edu.au/~tw/abcefwscw17.pdf).
