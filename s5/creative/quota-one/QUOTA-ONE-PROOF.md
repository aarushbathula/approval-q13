---
qualia: writeup
---

# Support monotonicity when the JR quota is one

## Theorem and rule

For any integers $$1\le n\le k\le m$$, there is a nonempty committee correspondence on **all** approval profiles that satisfies justified representation (JR) and both book-style support-monotonicity clauses, SOME and EVERY. [[claim:C-6c61079b0948]] This result covers arbitrary committee and candidate-set sizes in the quota-one regime. It does not resolve the general regime $$n>k$$, and no novelty claim is made.

Let $$N$$ be the $$n$$ voters, $$C$$ the $$m$$ candidates, and $$B_i\subseteq C$$ voter $$i$$'s ballot. A committee has size $$k$$. Since $$\lceil n/k\rceil=1$$, JR is equivalent to representing every voter whose ballot is nonempty: a committee $$W$$ represents voter $$i$$ when $$W\cap B_i\ne\varnothing$$.

Call a candidate set $$S\subseteq C$$ **closed-matchable** at a profile when there is an injective map $$f:S\to N$$ such that, for every $$c\in S$$, the matched voter approves $$c$$ and has no approval outside $$S$$:

$$
c\in B_{f(c)}\subseteq S.
$$

The empty set is closed-matchable. Define $$F$$ as the union of all closed-matchable candidate sets. The rule outputs every size-$$k$$ committee that contains $$F$$ and represents every nonempty ballot. A voter can be matched at most once, and the matching is allowed to leave other voters unmatched.

For example, if the only nonempty ballots are $$\{a,b\},\{a,b\}$$, then $$\{a,b\}$$ is closed-matchable: assign one candidate to each voter. Both $$a$$ and $$b$$ must be in every output, even when $$k>2$$. In contrast, one voter with ballot $$\{a,b\}$$ cannot match both candidates, and neither singleton is closed-matchable.

## The union and completion lemmas

**Union lemma.** The union of two closed-matchable sets is closed-matchable. Thus $$F$$ itself is closed-matchable and $$|F|\le n$$.

**Proof.** Match every candidate in $$S_1$$ using a certificate for $$S_1$$. Match every candidate in $$S_2\setminus S_1$$ using the certificate for $$S_2$$. The second group uses no voter already used by the first: each voter used by the first has a ballot contained in $$S_1$$ and therefore cannot approve a candidate outside $$S_1$$. The combined map is injective, and each matched ballot is contained in $$S_1\cup S_2$$. Iterating over the finite family establishes the assertion for $$F$$. □

**Completion and core lemma.** The rule is nonempty and satisfies JR. When $$m>k$$, the intersection of all output committees is exactly $$F$$.

**Proof.** Fix a certificate matching each member of $$F$$ to a distinct voter. The matched voters already have their ballots hit by $$F$$. For each unmatched voter whose nonempty ballot is not hit by $$F$$, choose one approved candidate. The resulting set has at most $$|F|+(n-|F|)=n\le k$$ candidates. Fill to $$k$$ using arbitrary candidates. This is a rule output and is JR.

For the intersection, each output contains $$F$$. Take any candidate $$c\notin F$$. No voter outside the certificate whose ballot is unrepresented by $$F$$ can have ballot exactly $$\{c\}$$: matching $$c$$ to that voter and retaining the certificate for $$F$$ would make $$F\cup\{c\}$$ closed-matchable, contradicting the definition of $$F$$. Every such voter therefore has an approved alternative to $$c$$. Choose one for each such voter. At most $$n$$ candidates have been selected, and none equals $$c$$. Because $$m>k$$, there are at least $$k$$ other candidates, so fill to a size-$$k$$ output avoiding $$c$$. Hence no candidate outside $$F$$ belongs to every output. □

## Proof of both support clauses

A support event changes one ballot $$B$$ to $$B'=B\cup X$$ for a nonempty set $$X$$, which may overlap $$B$$. SOME requires a target winner containing $$X$$ whenever a source winner contains $$X$$. EVERY requires every target winner to contain $$X$$ whenever every source winner contains $$X$$. Identity events are tautological. Write $$F$$ and $$F'$$ for the source and target closed-matchable unions.

**EVERY.** Assume $$m>k$$ and every source winner contains $$X$$. The core lemma gives $$X\subseteq F$$. A certificate for $$F$$ at the source is still a certificate at the target. If the changed voter is unmatched, nothing changes for the certificate. If the changed voter is matched, their old ballot is contained in $$F$$ and their new ballot $$B\cup X$$ is also contained in $$F$$; the voter still approves the matched candidate. Thus $$F$$ is closed-matchable at the target, $$F\subseteq F'$$, and every target winner contains $$X$$.

**SOME.** Assume some source winner $$W$$ contains $$X$$. Fix any certificate for $$F'$$ at the target. If the changed voter is unmatched in that certificate, the same certificate works at the source, so $$F'\subseteq F\subseteq W$$. The old committee $$W$$ still represents every nonempty target ballot: unchanged ballots stay represented, and the changed ballot contains the nonempty set $$X\subseteq W$$. Hence $$W$$ is a target winner containing $$X$$. If the changed voter is matched in the target certificate, their target ballot is contained in $$F'$$, so $$X\subseteq F'$$. Every target winner then contains $$X$$, and at least one exists by the completion lemma. This covers support sets overlapping the old ballot.

If $$m=k$$, the only size-$$k$$ committee is $$C$$. It represents all nonempty ballots and satisfies both clauses directly. Therefore the rule works for every $$1\le n\le k\le m$$. □

## Finite checks and scope

The verifier in s5/creative/quota-one/check_quota_one.py independently constructs closed-matchable sets using exhaustive candidate subsets and a voter assignment search. It enumerates all labelled profiles in three small domains and directly tests all nonidentity one-voter support events, including all possible overlaps of $$X$$ with the old ballot. It checks nonemptiness, JR, and the claimed intersection for each profile. [[claim:C-50b4c0ce5132]] These checks help catch implementation and edge-case mistakes; the unrestricted theorem rests on the proof above.

Run from the workspace root:

```sh
OMP_NUM_THREADS=1 python s5/creative/quota-one/check_quota_one.py
```

The script requires `tqdm` and the Qualia Python client. The optional `--record` flag records its results to a named workspace table. The theorem concerns the existence of an irresolute correspondence; it does not claim that arbitrary deterministic tie-breaking retains the clauses. It does not settle the general $$n>k$$ regime and makes no claim about prior publication.
