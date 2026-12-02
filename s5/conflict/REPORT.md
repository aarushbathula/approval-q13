---
qualia: writeup
---

# Restricted-profile search for JR and support monotonicity

## Result

A conflict-directed exact search found no JR + EVERY obstruction in the selected profile graphs. The largest six-candidate graph contains 1,500 labelled profiles, and a separate seven-candidate graph contains 500; independently encoded SAT instances for both graphs are satisfiable. This does not establish compatibility on the full profile domain, and it does not test the SOME clause. [[claim:C-2f5ef1cb008e]]

The search targets Lackner and Skowron's book formulation: for a support set $$X$$ added to one ballot, if every winning committee at the original profile contains $$X$$, then every winning committee at the resulting profile must contain $$X$$. The book permits $$X$$ to overlap the original ballot. Committees must have size $$k$$ and satisfy justified representation (JR). A full-domain rule must have at least one winning committee at every profile.

## Exact restricted-graph test

Fix labelled voters and candidates. A graph consists of a finite set of their profiles and all permitted single-voter approval-addition events between included profiles. Omitting profiles cannot invalidate a full-domain rule's restriction. Consequently, a contradiction on this graph would disprove a full-domain JR + EVERY rule for the same $$(n,m,k)$$, and hence disprove JR + SOME + EVERY there. A nonempty fixed point establishes only a restricted-graph EVERY witness.

Start with all JR committees at each included profile and repeatedly remove a target committee excluded by EVERY. The event's source and target and the deleted committees are stored for replay. At a nonempty fixed point the remaining correspondence satisfies all included EVERY events. If a profile becomes empty, the deletions constitute an impossibility certificate because every nonempty valid rule survives each deletion. This is an EVERY-only specialization of the finite-deletion argument. [[claim:C-9f294f440e80]]

For an edge that changes ballot $$B$$ to $$B\cup Y$$, let $$I$$ be the intersection of current source committees. Only $$Y\subseteq I$$ can trigger EVERY. When it does, the strongest triggering book support set is $$X_{\max}=Y\cup(B\cap I)$$: it is contained in each source committee, has size at most $$k$$, and contains every other triggering support set inducing the same edge. Removing target committees missing $$X_{\max}$$ therefore enforces all book events on this edge. Each update adds required candidates at the target, so its remaining committees are precisely its initial JR committees containing the accumulated forced set. The implementation stops as soon as an output is empty; the intersection argument assumes a nonempty source.

The generator starts at the labelled profile with ballots (using candidate bitmasks) `(1, 1, 2, 2, 4, 12, 20, 36)` and its known one-voter change. It expands the graph in batches of at most 40 profiles, ranking neighboring profiles by immediate JR-committee deletions and source-intersection size, with seeded tie-breaking. In each expansion, up to eight highly pruned/forced profiles and up to four randomly selected profiles generate candidate additions and deletions of approvals. All qualifying events between retained profiles are enforced, not only the events selected during expansion. The seven-candidate seed has the same ballots with an initially unapproved seventh candidate. A bounded breadth-first sampler provides a descriptive comparator; the two methods select different graphs, so their deletion counts do not estimate general search performance.

## Checks and results

| Graph | $$(n,m,k)$$ | Profiles | Directed ballot-change edges | JR committee deletions | Explicit book events | SAT |
|---|---|---:|---:|---:|---:|---|
| Directed, seed 7 | (8, 6, 4) | 500 | 1,595 | 4,794 | 6,200 | yes |
| Directed, seed 23 | (8, 6, 4) | 500 | 1,609 | 4,661 | 6,184 | yes |
| Directed, seed 41 | (8, 6, 4) | 500 | 1,647 | 4,675 | 6,294 | yes |
| Breadth-first, seed 7 | (8, 6, 4) | 500 | 815 | 58 | 2,842 | yes |
| Directed, seed 7 | (8, 6, 4) | 1,500 | 5,734 | 11,949 | 23,670 | yes |
| Directed, seed 7 | (8, 7, 4) | 500 | 1,457 | 9,092 | 5,536 | yes |

Table: EVERY-only results on the selected labelled profile graphs. Deletions count profile–committee pairs, not distinct committees. [live] [[claim:C-2f5ef1cb008e]]

The independent checker enumerates all ordered profile pairs, all admissible support sets, and all voter groups for the JR definition; it replays each claimed deletion and encodes EVERY and nonempty JR outputs as SAT clauses. It separately checks the SAT model against each explicit event. The 100-profile directed smoke test also checked all 1,500 profile–committee assumptions against the propagated surviving sets. [[claim:C-2f5ef1cb008e]]

Three artificial eligibility controls, which are not JR claims, exercise a planted contradiction, a satisfiable case, and an event whose required support set overlaps the old ballot. Propagation and explicit-event SAT agree on those controls. [[claim:C-a33d32365aa9]] The greedy profile minimizer reduced a planted contradiction from three profiles to two, and its reduced trace was independently replayed and SAT-checked. [[claim:C-4844ea191d0a]] No real JR obstruction was available to minimize. [[claim:C-2f5ef1cb008e]]

## Reproduction and scope

Python 3.12 with `python-sat` 1.9.dev25 was used. From the workspace root:

```sh
python s5/conflict/controls.py
python s5/conflict/minimize.py s5/conflict/planted-minimize-input.json --output s5/conflict/planted-minimized.json
python s5/conflict/verify.py s5/conflict/planted-minimized.json --output s5/conflict/planted-minimized-check.json
python s5/conflict/search.py --cap 500 --seed 7 --strategy targeted --output s5/conflict/reproduced.json
python s5/conflict/verify.py s5/conflict/reproduced.json --output s5/conflict/reproduced-check.json
```

The search input, survivors, and ordered trace for each case are retained in the corresponding JSON file. Reproduce the seven-candidate case with `--m 7 --cap 500 --seed 7 --root 1,1,2,2,4,12,20,36`. For the breadth-first control use `--strategy bfs`. The verifier's `--exhaustive` option checks every profile–committee SAT assumption and is intended for small cases. Search times in the evidence table exclude independent verification; total CPU and token costs were not metered. No claim of novelty is made.
