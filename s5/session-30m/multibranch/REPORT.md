---
qualia: writeup
---

# Converging support obligations under JR

## Result

A three-profile election domain with eight voters, six candidates and four seats shows that the greatest justified-representation (JR) rule satisfying the book's EVERY clause can violate SOME, even though the domain admits a nonempty rule satisfying JR, SOME and EVERY. This is an actual JR example, not an artificially restricted eligibility system. The example does not establish an impossibility for the full profile domain: deleting profiles removes constraints, and adding them can remove the witness. [[claim:C-537fd08adb28]]

The same interaction occurred in 100 selected three-profile graphs and in their expansions by all specified single-voter predecessors of the endangered source. All 100 expanded graphs admitted a combined rule. When the lower vertex of each original two-voter square was instead included, EVERY removed the endangered source witness in all 100 sampled squares. [[claim:C-268eb69e6e69]] [[claim:C-539227b14382]]

## Question and definitions

A voter approves a subset of the candidates; a committee has exactly $$k$$ members. A committee is JR if no group of at least $$\lceil n/k\rceil$$ voters has a common approved candidate while every voter in the group is unrepresented. A support event replaces one ballot $$B$$ by $$B\cup X$$ for a nonempty set $$X$$ of at most $$k$$ candidates. The book's formulation permits $$X$$ to overlap $$B$$.

SOME requires the target rule to have a winner containing $$X$$ whenever a source winner contains $$X$$. EVERY requires all target winners to contain $$X$$ whenever all source winners contain $$X$$. A restricted profile graph includes a specified finite set of profiles and every applicable support event between them. A rule valid on that graph need not extend to a rule on every profile.

## A concrete interaction

Use candidates $$a,b,c,d,e,f$$, four seats and eight voters. Profiles $$P$$, $$Q$$ and $$T$$ have respective ordered ballots

- $$P=(abc,bd,c,b,ce,cf,b,cd)$$;
- $$Q=(ac,bdef,c,b,ce,cf,b,cd)$$;
- $$T=(abc,bdef,c,b,ce,cf,b,cd)$$.

The event $$P\to T$$ has support $$X=def$$, while $$Q\to T$$ has support $$Y=bc$$. Every JR committee at $$Q$$ contains $$bc$$; EVERY therefore removes $$bdef$$ from the target. The greatest EVERY-only rule still selects $$bdef$$ at $$P$$, where it witnesses SOME for $$def$$, but the remaining target winners cannot contain $$def$$. The constant rule selecting all six size-four committees containing $$bc$$ is JR at each profile and satisfies both support clauses for every included event. The complete hand proof and executable verification are in s5/session-30m/multibranch/jr-triple-example.md. [[claim:C-ddeae6e88026]]

The support sets overlap the changed voters' previous ballots. This example does not establish the same result for a definition requiring disjoint additions. [[claim:C-ddeae6e88026]]

## Search and results

The symbolic search considers two shapes. A three-voter cube independently varies three ballots between strictly nested states, with all other labelled ballots fixed. A two-diamond graph varies each of two ballots over a lower state, two incomparable intermediate states, and their union, again with a fixed labelled background. Changes along each generating edge add at most $$k$$ candidates; direct jumps and every other applicable event among included profiles are also checked. All size-$$k$$ committees are available subject only to actual JR.

| Graph family | $$(n,m,k)$$ | Valid-rule exclusions checked | Result |
|---|---:|---:|---|
| Three-voter cube | (3,3,2) | 46 | Entire specified family compatible |
| Three-voter cube | (4,4,2) | 426 | Entire specified family compatible |
| Three-voter cube | (6,5,3) | 477 | Entire specified family compatible |
| Three-voter cube | (8,6,4) | 477 | Solver returned unknown at 150 s |
| Two diamonds | (3,3,2) | 92 | Entire specified family compatible |
| Two diamonds | (4,4,2) | 2,929 | Time limit at 120 s |
| Two diamonds | (8,6,4) | 893 | Time limit at 150 s |

Table: Each complete result concerns its stated graph family, not the full profile domain. Exclusions count rules used in counterexample-guided synthesis, not the number of graphs in a family; counts across different shapes do not measure comparable coverage. [[claim:C-5f4a8cec11e2]]

At each step the symbolic solver proposes a graph. The concrete checker computes its full JR eligibility and a combined-rule closure, while an independent explicit-event SAT encoding checks whether a combined rule exists. The search verifies that the closure is a rule on the proposed graph and blocks every graph where that particular rule would work. If the outer solver reports UNSAT, the blocked rules cover the specified graph family. The JR literals and all symbolic event literals are compared with direct enumeration on every proposed graph. Timeouts remain unknown; they are not evidence of family-wide compatibility. [[claim:C-5f4a8cec11e2]]

A separate anchored family starts from a construction where three incoming EVERY obligations force a particular size-four committee, then adds a fourth varying voter. All 30 tested fourth-voter additions yielded compatible 16-profile graphs. This is exhaustive only for that anchored family. [[claim:C-5f4a8cec11e2]]

For a directed two-voter square, a solver tested whether two JR-unanimous predecessor support sets whose union exceeds $$k$$ can both point into the same target. At $$(8,6,4)$$ it returned UNSAT for this exact direct condition; no independent solver proof certificate was produced. A related SOME–EVERY query found 100 distinct squares in which a source JR committee contains $$X$$, all JR committees at another source contain $$Y$$, and $$|X\cup Y|>k$$. All those squares admit a combined rule. [[claim:C-5f4a8cec11e2]] [[claim:C-539227b14382]]

A stronger symbolic query asks whether any nonempty EVERY-only JR rule on the complete square can retain such an $$X$$-containing source winner. It returned UNSAT over all strict squares for $$(6,5,3)$$ and $$(8,6,4)$$, so this particular direct mechanism cannot survive inclusion of the lower vertex in those families. This result does not cover conflicts in which the second source's $$Y$$ requirement arises only after earlier rule-level deletions, and no independent solver proof certificate was produced. The query was cross-checked against direct EVERY closure on 324 small squares and the 100 sampled larger squares, and it accepts a planted artificial positive control. [[claim:C-963e0a8c86b4]] [[claim:C-1e2a32667216]] [[claim:C-1f569d0d90af]]

The greatest-rule qualification matters: two other complete squares have EVERY-only JR subrules that fail SOME even though their greatest EVERY-only correspondences satisfy SOME. Merely producing an EVERY-valid rule therefore does not imply SOME. [[claim:C-e71c575a1801]]

## Represented-voter constraint

Suppose $$P\to T$$ adds $$X$$, $$Q\to T$$ adds $$Y$$, every JR committee at $$Q$$ contains $$Y$$, and a JR committee $$W$$ at $$P$$ contains $$X$$ with $$|X\cup Y|>k$$. Then $$W$$ is JR at $$T$$ by support-event persistence but is not JR at $$Q$$. The changed voter in $$Q\to T$$ must therefore be unrepresented by $$W$$ at $$Q$$ and newly represented at $$T$$. If that voter were represented at both profiles, JR eligibility would be invariant; if unrepresented at both, adding approvals could not repair an existing JR violation. This necessary cut is realized by the selected examples and is not an impossibility by itself. The proof is in s5/session-30m/multibranch/represented-cut.md. [[claim:C-f61954d8874d]]

## Verification and reproduction

Each checked graph uses both candidate-count JR and an independent JR check enumerating voter groups, as well as explicit book events and a SAT check of both clauses. The triple replay additionally checks SAT assumptions for every committee. Symbolic controls compare all 6,561 possible nonempty correspondences on one small cube. [[claim:C-0dd4b12ece41]] Direct-query controls compare both direct predicates on all 324 small two-voter squares and include a planted artificial impossibility and a real positive SOME–EVERY case. [[claim:C-ee79c2065b86]]

From the workspace root, with `z3-solver`, `python-sat`, `tqdm`, and `qualia` installed:

```sh
python s5/session-30m/multibranch/search.py controls --label controls-replay
python s5/session-30m/multibranch/direct_control.py
python s5/session-30m/multibranch/triples.py
python s5/session-30m/multibranch/example.py
python s5/session-30m/multibranch/search.py cegis --shape cube3 --n 6 --m 5 --k 3 --seconds 120 --label cube-653-replay
python s5/session-30m/multibranch/direct.py --n 8 --m 6 --k 4 --kind both-every --seconds 120 --label both-864-replay
```

The replay input is s5/session-30m/multibranch/direct-some-864.json. Replays omit `--record` so they do not duplicate result-table rows. The computations use the shared workspace CPU. Solver calls have internal time limits and the original commands also had external deadlines; no novelty claim or external communication is made.
