---
qualia: writeup
---

# Quota-closed blocks yield JR and SOME

The closed-matching construction for quota one admits a direct extension to any quota: it always returns a nonempty justified-representation (JR) correspondence and satisfies the book SOME clause. The extension also preserves EVERY when the triggering support set lies in its closed-block core. [[claim:C-401d1606165d]] It does not satisfy EVERY in general: a six-voter, five-candidate counterexample is given below. [[claim:C-6e509a0d7a98]] The unrestricted existence question remains open in this analysis, and no novelty claim is made.

## Construction

Fix $$n>0$$, $$1\le k\le m$$, and a profile $$A=(A_i)_{i\in N}$$. Put $$q=\lceil n/k\rceil$$. A voter is represented by $$W$$ if their ballot intersects $$W$$. A committee satisfies JR if no candidate is approved by $$q$$ or more unrepresented voters.

Call a candidate set $$S$$ **quota-closed-matchable** when each candidate $$c\in S$$ has an assigned block of $$q$$ distinct voters, all blocks are disjoint, every voter in the block for $$c$$ approves $$c$$, and each such voter's entire ballot is contained in $$S$$. The empty set is quota-closed-matchable. Let $$F(A)$$ be the union of all quota-closed-matchable sets. The proposed rule returns every JR size-$$k$$ committee containing $$F(A)$$.

The book support event changes one ballot $$B$$ to $$B\cup X$$, where $$X$$ is nonempty and may overlap $$B$$. SOME requires a new winner containing $$X$$ if an old winner contains $$X$$. EVERY requires every new winner to contain $$X$$ if every old winner does.

## The union and completion lemmas

**Union lemma.** The union of two quota-closed-matchable sets is quota-closed-matchable. Consequently $$F(A)$$ is quota-closed-matchable, and $$q|F(A)|\le n$$.

**Proof.** Retain all blocks in a certificate for $$S_1$$, and retain from a certificate for $$S_2$$ only the blocks assigned to candidates in $$S_2\setminus S_1$$. A voter in a retained $$S_1$$ block has a ballot contained in $$S_1$$, and cannot approve any candidate in $$S_2\setminus S_1$$, so cannot occur in either group of blocks. The combined blocks are disjoint; their voters' ballots lie in $$S_1\cup S_2$$. The finite union of all quota-closed-matchable sets has a certificate by induction. □

**Completion lemma.** Every quota-closed-matchable set $$F$$ has a size-$$k$$ JR completion.

**Proof.** Its certificate has $$q|F|$$ distinct voters, all represented by $$F$$. While some candidate has at least $$q$$ unrepresented approvers, add that candidate. Each addition represents at least $$q$$ new voters. Once $$k-|F|$$ candidates have been added, at least $$qk\ge n$$ voters have been represented, so the procedure stops by then. If it stops earlier, fill the remaining seats arbitrarily. Representation cannot decrease, so the resulting committee is JR. In particular the rule is nonempty at every profile. □

## SOME and the part of EVERY certified by the closed core

**Theorem.** The quota-closed-block rule satisfies JR and SOME for every finite electorate, candidate set, and valid committee size. It also satisfies EVERY for every support event whose support set is contained in the old closed core $$F(A)$$.

**Proof.** JR and nonemptiness are the completion lemma. For SOME, let an old winning committee $$W$$ contain $$X$$ and write $$F'$$ for the target core. Fix a certificate of $$F'$$ at the target. If the changed voter is used in the certificate, their new ballot lies in $$F'$$, so $$X\subseteq F'$$ and every target winner contains $$X$$. If the changed voter is not used, all blocks in that certificate also work at the source; thus $$F'\subseteq F(A)\subseteq W$$. The committee $$W$$ remains JR at the target: the changed voter is represented by $$X\subseteq W$$, and all other ballots are unchanged. Therefore $$W$$ is a target winner containing $$X$$. This proof covers overlapping support sets.

For the stated part of EVERY, suppose $$X\subseteq F(A)$$. Every old certificate block remains valid after the support event. If the changed voter belongs to one, their old ballot and $$X$$ both lie in $$F(A)$$, so their new ballot does too; their approval of the assigned candidate is unchanged. The old core is therefore quota-closed-matchable at the target, hence $$F(A)\subseteq F'$$. Every target winner contains $$X$$. □

The missing step for full EVERY would be to prove that the intersection of all old rule winners is contained in $$F(A)$$. This is false for quota greater than one, as the next example shows. The analogous equality does hold for the separately proved quota-one construction when $$m>k$$. [[claim:C-68b7b825bc65]]

## EVERY counterexample on five candidates

Let $$n=6$$, $$k=3$$, $$q=2$$, and $$C=\{a,b,c,d,e\}$$. The source and target ballots are

$$
(b,ad,b,d,cd,de)\quad\longrightarrow\quad(b,ad,bd,d,cd,de),
$$

where the third voter adds $$X=\{b,d\}$$, overlapping their old ballot. At the source, $$a,c,e$$ each have only one approver, so no quota-closed-matchable set contains them. The set $$\{b\}$$ is closed-matchable by the two singleton-$$b$$ voters. The set $$\{b,d\}$$ is not: among its supporters whose ballots lie inside it, only the singleton-$$d$$ voter is available for $$d$$. Thus the source closed core is $$F=\{b\}$$.

Every source winner contains $$b$$. Every JR source committee containing $$b$$ also contains $$d$$: if it omits $$d$$, the singleton-$$d$$ voter is unrepresented and JR requires each of the voters with ballots $$ad,cd,de$$ to be represented, which would require all three remaining alternatives $$a,c,e$$ with only two seats available. The actual source winners are $$abd,bcd,bde$$. Thus EVERY is triggered by $$X=\{b,d\}$$. [[claim:C-6e509a0d7a98]]

At the target, $$a,c,e$$ still have only one approver, so a quota-closed-matchable set lies inside $$\{b,d\}$$. Neither singleton set qualifies: there is only one singleton-$$b$$ and one singleton-$$d$$ voter. The two-candidate set fails as well: assigning two voters to $$b$$ requires the voters $$b,bd$$, whereas assigning two to $$d$$ requires $$d,bd$$; these blocks overlap. The target closed core is therefore empty. The committee $$ade$$ is JR because it represents everyone except the single $$b$$-only voter. It is a target rule winner but omits $$b$$, violating EVERY. The example also shows that the source winner intersection $$\{b,d\}$$ strictly contains its closed core. [[claim:C-6e509a0d7a98]]

An exhaustive search checked all book events on eight smaller anonymous domains with $$n\le5$$ and $$m\le4$$, and found no violation there. [[claim:C-371d64f0f632]] A further targeted exhaustive check of all 376,992 anonymous profiles with $$(n,m,k)=(5,5,3)$$ found that the winner intersection equals the closed core in every profile. [[claim:C-657199730911]] These checks do not establish global minimality: they do not cover every smaller parameter combination.

## Regimes where the closed core equals the winner intersection

Suppose $$m>k$$ and the closed core $$F$$ already satisfies the JR inequality as a partial set: every candidate has fewer than $$q$$ approvers unrepresented by $$F$$. Then every size-$$k$$ superset of $$F$$ is JR, so the rule returns exactly those supersets. Their intersection is $$F$$, because any candidate outside $$F$$ can be omitted when $$m>k$$. The same conclusion is automatic when $$|F|=k$$. Consequently full EVERY holds for any event whose source has either property, including arbitrary target profiles.

In particular, on a profile where every ballot is empty or a singleton, $$F$$ consists exactly of the candidates with at least $$q$$ singleton approvers. Any candidate outside $$F$$ has fewer than $$q$$ approvers, so $$F$$ satisfies the partial JR inequality. This gives another proof that the winner intersection is $$F$$ when $$m>k$$. The result permits events from such a source to arbitrary target ballots, not only events whose target also has singleton ballots.

Core equality can fail even when $$n<2k$$. For any $$k\ge3$$, take $$n=2k-1$$ voters, $$m=2k$$ candidates $$c,a_1,\ldots,a_n$$, and ballot $$\{c,a_i\}$$ for voter $$i$$. The quota is two. Every $$a_i$$ has only one approver, and no ballot is contained in $$\{c\}$$, so the closed core is empty. A committee omitting $$c$$ represents at most $$k$$ of these voters, leaving at least $$k-1\ge2$$ unrepresented voters who share $$c$$; it violates JR. Every committee containing $$c$$ is JR, so the winner intersection is $$\{c\}$$. This is an equality counterexample, not an EVERY counterexample: every voter already approves the only universally elected candidate $$c$$.

This example is an equality case only; it does not show that equality can be dropped. For example, with $$k=1$$, $$n=2$$, $$m=3$$ and ballots $$ab,ac$$, the closed core is empty and, by brute force, the JR winners are $$a$$, $$b$$ and $$c$$ (the note earlier misstated the winner set as $$a$$ alone). The profile does not refute EVERY. [[claim:C-103868e47c98]]

## Reproduction

```sh
python s5/creative/construction/reduce_closed_witness.py
python s5/creative/construction/search_small_closed_quota.py
python s5/creative/construction/check_closed_quota.py
python s5/creative/construction/search_targeted_every.py 5 5 3
```

The anonymous search tests every support set of size at most $$k$$, including overlapping sets. The downset search additionally covers every labelled predecessor of its specified six-candidate top profile. The scripts require Python, `tqdm`, and the Qualia runtime client. The formal statements above are established by their proofs rather than by these finite checks.
