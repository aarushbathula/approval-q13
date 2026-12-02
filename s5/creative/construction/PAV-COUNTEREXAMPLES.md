---
qualia: writeup
---

# Proportional approval voting fails both book support clauses

The following constructions show that ordinary proportional approval voting (PAV) cannot serve as the unrestricted rule sought here. For every committee size at least three, PAV violates SOME on profiles with any positive integer quota and violates EVERY on another profile. All PAV winners in the examples satisfy justified representation (JR), so discarding non-JR PAV winners does not repair these instances. [[claim:C-e177bbd1841d]] Finite rational-arithmetic and voter-group checks cover the parameter values stated below. [[claim:C-cfaa4f5226c2]] The construction does not rule out other rules and makes no novelty claim.

A ballot is a set of approved candidates; a committee has size $$k$$. PAV scores committee $$W$$ by summing the harmonic number $$H_{|A_i\cap W|}=1+1/2+\cdots+1/|A_i\cap W|$$ over voters, with $$H_0=0$$, and returns all maximum-score committees. JR requires every group of at least $$n/k$$ voters sharing an approved candidate to have a member represented by the committee. The book support event changes one ballot $$B$$ to $$B\cup X$$. SOME requires a new winner containing $$X$$ if an old winner contains $$X$$; EVERY requires every new winner to contain $$X$$ if every old winner does. The set $$X$$ may overlap $$B$$.

## SOME fails for every integer quota

Fix integers $$k\ge3$$ and $$q\ge1$$. Set $$n=kq$$, with candidates $$a,b,c,d,e_1,\ldots,e_{k-3}$$, so there are $$k+1$$ candidates. The electorate consists of $$q$$ empty ballots, $$q$$ ballots $$\{a,b\}$$, $$q$$ ballots $$\{c,d\}$$, and, for each $$j$$, $$q$$ ballots $$\{e_j\}$$. The quota is $$n/k=q$$. Each size-$$k$$ committee omits exactly one candidate.

Initially, each committee omitting one of $$a,b,c,d$$ has score $$T=q(k-1/2)$$: it elects all dummy candidates and gives one two-approved-candidate group value $$3/2$$ and the other value $$1$$ per voter. A committee omitting a dummy has score $$q(k-1)=T-q/2$$. Thus the four winners omit a candidate among $$a,b,c,d$$. In particular $$W=\{a,b,c,e_1,\ldots,e_{k-3}\}$$ is a winner containing $$X=\{a,b,c\}$$.

Change one $$\{a,b\}$$ ballot to $$\{a,b,c\}$$ using support set $$X$$. Relative to $$T$$, a committee omitting $$a$$ or $$b$$ gains $$1/2$$, the committee omitting $$d$$ gains $$1/3$$, and the committee omitting $$c$$ gains zero. A committee omitting a dummy gains $$1/3$$ on its smaller old score. Therefore the only new winners omit $$a$$ or $$b$$, and neither contains $$X$$. SOME fails. Every old and new winner includes each dummy and hits both nonempty base-group ballots, so every voter with a nonempty ballot is represented; JR follows directly. The overlap $$\{a,b\}\subset X$$ is essential to this stated event.

## EVERY fails for every committee size

Fix $$k\ge3$$ and set $$n=k$$. Use candidates $$a,b,c,d,e_1,\ldots,e_{k-3}$$ and ballots $$\{a\},\{b\},\{c,d\}$$ and each singleton $$\{e_j\}$$. The two PAV winners omit $$c$$ or $$d$$; their score is $$k$$, while a committee omitting any other candidate scores $$k-1/2$$. Thus every old winner contains $$X=\{a,b\}$$.

Change $$\{a\}$$ to $$\{a,b\}$$ using $$X$$. The three new winners omit $$a$$, $$c$$ or $$d$$ and each has score $$k+1/2$$; each other committee has smaller score. The winner omitting $$a$$ contradicts EVERY. Again every old and new winner represents every voter, so all are JR. This event also uses an overlapping support set.

## Finite cross-checks

The independent verifier s5/creative/construction/check_pav_families.py enumerates all size-$$k$$ committees using exact fractions, computes PAV winners without a JR restriction, tests JR by explicitly examining voter groups, and checks the stated support violation. It verified the SOME family for $$3\le k\le8$$ and $$1\le q\le4$$, and the EVERY family for $$3\le k\le8$$ and $$q=1$$. [[claim:C-cfaa4f5226c2]] These checks exercise the formulas; the proofs above cover their stated infinite parameter ranges.

A separate exhaustive small-profile search found that JR-constrained leximin voter satisfaction and JR-constrained maximum coverage with approval-score tie-breaking also fail both clauses on selected three-voter, four-candidate, three-seat instances; the table gives their profiles and exact winner sets. [[claim:C-1cd5390cb10c]]

```sh
python s5/creative/construction/check_pav_families.py
python s5/creative/construction/check_rules.py
```
