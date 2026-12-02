---
qualia: writeup
---

# Branching profile graphs for JR and support monotonicity

## Result

We tested whether finite families of approval profiles admit a nonempty, possibly irresolute committee rule satisfying justified representation (JR) and both book-style support-monotonicity clauses. Every graph in the complete small families at $$(n,m,k)=(2,2,1)$$ and $$(3,3,2)$$ was compatible. The larger symbolic searches at $$(4,4,2)$$ and $$(8,6,4)$$ reached their 60-second limits without resolving their entire families. These are restricted-graph results, not an existence theorem or an impossibility for all profiles. [[claim:C-b7fcf6b4ab44]] [[claim:C-fb1ca2803919]]

A targeted family embeds a known JR example in which EVERY removes an otherwise eligible committee. All 90 such graphs were compatible, and the greatest EVERY-only rule already satisfied SOME in each. Forty-two graphs had outgoing SOME obligations for two support sets whose union has more than $$k$$ candidates, so no single committee could contain both sets. These obligations have distinct target profiles and can be met by different winners; they do not alone imply a contradiction. [[claim:C-83f7a1760030]]

## Graphs and axioms

An election has $$n$$ labelled voters, $$m$$ candidates, and size-$$k$$ committees. JR excludes a committee when at least $$\lceil n/k\rceil$$ voters share an approved candidate and none is represented by the committee. A support event replaces one voter's ballot $$B$$ by $$B\cup X$$ for a nonempty $$X$$ of at most $$k$$ candidates. SOME requires a target winner containing $$X$$ if any source winner contains it; EVERY requires all target winners to contain $$X$$ if all source winners contain it. The book formulation permits $$X$$ to overlap $$B$$.

Each tested graph has eight profiles. One voter has ballots $$A,B,C,B\cup C$$, with $$A\subsetneq B,C$$ and $$B,C$$ incomparable. The second voter has two strictly nested ballots; all other labelled ballots are held fixed. Cartesian products of the two voters' states form the eight vertices. Each branch from $$A$$ adds at most $$k$$ candidates, as does the second voter's change. Branches can have overlapping additions, and the direct $$A\to B\cup C$$ event is included whenever its addition fits in a support set. Every valid single-voter event between included vertices is enumerated, including overlapping support sets. Identity events are omitted because both clauses are tautologies for them. The graph excludes all other profiles; even a compatible rule on it need not extend to a rule on the full domain.

## Results

| Method | $$(n,m,k)$$ | Objects examined | Result |
|---|---|---:|---|
| Exhaustive graph enumeration | (2,2,1) | 8 graphs | Compatible on the entire graph family |
| Exhaustive graph enumeration | (3,3,2) | 3,456 graphs | Compatible on the entire graph family |
| Symbolic counterexample-guided search | (2,2,1) | 8 rules | Compatible on the entire graph family |
| Symbolic counterexample-guided search | (3,3,2) | 50 rules | Compatible on the entire graph family |
| Symbolic counterexample-guided search | (4,4,2) | 1,186 rules | Unknown after 60 s |
| Anchored graph enumeration | (8,6,4) | 90 graphs | Compatible on the anchored family |
| Symbolic counterexample-guided search | (8,6,4) | 917 rules | Unknown after 60 s |

Table: Complete graph counts and symbolic blocking-rule counts cover different objects and should not be compared as a measure of coverage or runtime. [live] [[claim:C-de4e991aa43c]]

The anchored family uses candidates $$x,c,y,u,v,w$$ and the known profile with ballots $$(x,x,c,c,y,uy,vy,wy)$$. In each graph the first varying voter starts at $$c$$ and can add either $$\{x,y\}$$ or one of $$u,v,w$$; the second varying voter starts at $$x$$ and adds a nonempty subset of the five other candidates of size at most four. The other six ballots match the known profile. For every graph, JR forces $$x,y$$ in all source committees, while at least one target JR committee lacks them. EVERY therefore causes a nontrivial deletion. [[claim:C-187abc686f22]]

## Verification and limits

For each concrete graph, candidate-count JR was checked against the definition enumerating voter groups. Full SOME–EVERY deletion and an independently encoded SAT instance agreed on satisfiability. The SAT checker encodes nonempty subsets of JR committees and verifies its returned model against each explicitly enumerated event. The symbolic search represents ballots as Boolean variables, proposes a graph, constructs a valid concrete rule if one exists, and excludes that rule on every graph where it is valid. Solver UNSAT after such exclusions covers the specified graph family; no independent solver proof certificate was produced. On the two small families that result agrees with separate exhaustive graph enumeration. [[claim:C-de4e991aa43c]]

Controls compared the symbolic and explicit event sets on all eight smallest graphs, checked all 6,561 nonempty correspondences on one of them, and checked a $$k=2$$ graph with a direct jump and an overlapping support set. The independent SAT checker also rejected a previously constructed artificial non-JR impossibility control. [[claim:C-a727bab7270a]] The symbolic model's event set and every JR literal were checked against direct enumeration on each sampled symbolic graph. A timeout is reported as unknown, not evidence that the full family is compatible. No real JR incompatibility was found to minimize or replay, and no novelty claim is made.

## Reproduction

From the workspace root, with `z3-solver`, `python-sat`, `tqdm`, and `qualia` installed:

```sh
python s5/branching/branch_search.py control --label control-replay
python s5/branching/branch_search.py exhaustive --n 3 --m 3 --k 2 --label exhaustive-332-replay
python s5/branching/branch_search.py cegis --n 8 --m 6 --k 4 --seconds 60 --label cegis-864-replay
python s5/branching/targeted.py
```

Results and per-graph anchored diagnostics are saved in s5/branching/targeted-864.json, with the source in s5/branching/branch_search.py and s5/branching/targeted.py. A wall-clock bound is checked before each symbolic solver call; concrete checking and formula construction can add a small amount beyond it. The shared workspace CPU was used. The two large symbolic runs each used approximately 60 seconds of wall time; the short anchored run overlapped one of them, and monetary and token costs were not metered. No external communication occurred.
