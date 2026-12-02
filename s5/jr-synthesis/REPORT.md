---
qualia: writeup
---

# Two-voter synthesis of JR and support monotonicity

## Question and result

The question is whether an approval-based committee rule can always satisfy justified representation (JR), SOME, and EVERY under the book's support-monotonicity definition. JR requires each group of at least $$\lceil n/k\rceil$$ voters with a common approved candidate to have some member represented by the size-$$k$$ committee. For a support event adding a nonempty set $$X$$ to one ballot, SOME requires a new winner containing $$X$$ whenever an old winner contains $$X$$; EVERY requires all new winners to contain $$X$$ whenever all old winners contain $$X$$. The set $$X$$ may overlap the old ballot.

A symbolic search over four-profile graphs in which two voters independently add approvals found a nonempty JR, SOME, and EVERY rule for each graph in the completed parameter cases. The larger two runs ended at their 90-second solver limits without finding a contradiction. These results concern restricted graphs and do not settle the existence of a rule on a full domain. [[claim:C-0747f744e0de]]

A separate structural argument shows that changing several voters cannot reverse a committee's JR eligibility if every changed voter is represented by that committee both before and after the changes. Applied to the previously found artificial obstruction, any actual JR realization of its particular eligibility reversal must have at least one changed voter unrepresented at one endpoint. This does not rule out different realizations or gadgets. [[claim:C-085c46bfd1d6]]

## Search domain

For two distinguished voters, choose ballots $$A_0\subsetneq A_1$$ and $$B_0\subsetneq B_1$$, with each difference containing at most $$k$$ candidates. Fix all remaining labelled voter ballots. The four profiles are $$(A_0,B_0),(A_1,B_0),(A_0,B_1),(A_1,B_1)$$ with that common background. For each graph, all size-$$k$$ committees are tested for JR and all book support events between its vertices are enforced, including overlapping $$X$$. Strict changes ensure each vertex is distinct and the only nonidentity events are along square edges. The graph does not include intermediate additions, other profiles, or rules required to extend beyond its four vertices.

## Results

| Method | $$(n,m,k)$$ | Candidate graphs or rules examined | Result |
|---|---|---:|---|
| Exhaustive | (2,2,1) | 16 graphs | All compatible |
| Symbolic | (2,2,1) | 9 rules | All compatible |
| Exhaustive | (3,3,2) | 2,592 graphs | All compatible |
| Symbolic | (3,3,2) | 22 rules | All compatible |
| Exhaustive | (3,4,2) | 50,176 graphs | All compatible |
| Symbolic | (3,4,2) | 113 rules | All compatible |
| Symbolic | (4,4,2) | 128 rules | All compatible |
| Symbolic | (6,5,3) | 111 rules | All compatible |
| Symbolic | (8,6,4) | 363 rules | Solver unknown at time limit |
| Symbolic | (8,7,4) | 988 rules | Solver unknown at time limit |

Table: Completed exhaustive graph counts and symbolic counterexample-guided rule counts. Counts refer to different objects and are not directly comparable. The results cover only the strict square family defined above. [[claim:C-a0c115295e6d]]

## Method and validation

The symbolic solver uses shared Boolean approval variables for the two old/new ballots and fixed background ballots. For each profile and size-$$k$$ committee, the JR formula requires fewer than $$\lceil n/k\rceil$$ unrepresented approvers for every candidate. The solver proposes a square; direct fixed-point deletion constructs a nonempty rule satisfying both clauses if one exists, or a separate explicit-event SAT check verifies a claimed obstruction. The proposed rule is then excluded symbolically everywhere that it is JR-eligible and satisfies every event. If the symbolic solver finally reports UNSAT, every allowed square is covered by at least one of these valid rules. This conclusion relies on the solver and encoding; no independent proof certificate was emitted. A timeout or `unknown` is not an UNSAT result.

The symbolic validity expression was checked against direct group-JR and full-event rule evaluation for all 1,296 rule–square combinations in the smallest square family, and the explicit SAT checker detected the known artificial non-JR obstruction. Exhaustive graph enumeration independently recomputed JR via all voter groups and agreed with the completed symbolic results in the three overlapping parameter cases. [[claim:C-449c0f31cda8]] [[claim:C-a0c115295e6d]]

The general structural proof and its one-ballot directional refinement are in s5/jr-synthesis/represented-cut.md. An exhaustive check at $$(n,m,k)=(3,3,2)$$ verified the multi-voter invariant and the three monotone-addition directions against the group definition of JR. [[claim:C-c26c1153d8fc]] [[claim:C-2f15d0f9d72c]] [[claim:C-a69f99a6d840]]

## Reproduction and limitations

From the workspace root with `z3-solver`, `python-sat`, `tqdm`, and `qualia` installed:

```sh
python s5/jr-synthesis/square_search.py controls --label controls
python s5/jr-synthesis/square_search.py exhaustive --n 3 --m 4 --k 2 --label exhaustive-342
python s5/jr-synthesis/square_search.py cegis --n 6 --m 5 --k 3 --seconds 90 --label cegis-653
python s5/jr-synthesis/verify_cut.py
```

Results are saved under `s5/jr-synthesis/`; add `--record` only for a new label when writing another observation to the workspace table. Each larger bounded search can end at a different point under a wall-clock limit. The `cases` field counts rules blocked in symbolic runs and graphs in exhaustive runs, not the full number of ballot assignments in a symbolic run.

The search does not cover three or more varying voters, graphs with more than two nested ballot states per voter, or a collection of overlapping squares required to share one rule. The artificial obstruction is a control rather than a JR counterexample. A useful next direction is to synthesize richer shared-state graphs that can contain multiple alternative additions by the same voter, while enforcing the represented-voter cut; no claim of novelty has been checked.
