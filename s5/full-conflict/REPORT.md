---
qualia: writeup
---

# Testing the interaction of SOME and EVERY

## Result and scope

The saved restricted justified-representation (JR) profile graphs have nonempty greatest EVERY-only correspondences that already satisfy SOME. Independent satisfiability (SAT) checks of both clauses agree on those graphs. Two further expansions selected for competing SOME witness requirements also remained satisfiable. These are selected finite graphs, not the complete profile domains, so they do not settle whether a JR rule satisfying both clauses exists in general. [[claim:C-8de392efe711]] [[claim:C-0663cbc50c3b]]

An artificial eligibility system on four profiles shows that the interaction can itself cause impossibility: separate SOME-only and EVERY-only rules exist but no combined rule does, and removing any one profile restores compatibility. This control is not a JR example. [[claim:C-b521377d6e2c]]

## Constraints and independent checks

Fix labelled voters and candidates, committee size $$k$$, and a finite set of profiles. Each profile has a nonempty set of winning size-$$k$$ committees. JR is imposed on every winning committee. For an event, a single voter adds a nonempty support set $$X$$, which can overlap the voter's existing ballot. SOME requires a target winner containing $$X$$ whenever a source winner contains $$X$$. EVERY requires every target winner to contain $$X$$ whenever every source winner contains $$X$$. Identity events are tautologies and support sets larger than $$k$$ cannot trigger either clause for a nonempty rule.

The SAT encoding uses a Boolean variable for each profile–committee pair, a nonempty-output clause for each profile, and unit clauses excluding ineligible committees. For every explicitly enumerated event and eligible source winner containing $$X$$, it adds a SOME implication to the disjunction of target winners containing $$X$$. For EVERY, each eligible target winner missing $$X$$ implies that at least one eligible source winner misses $$X$$. Thus a satisfying assignment may select multiple winners and is directly checked against every enumerated event. JR eligibility is evaluated independently by enumerating voter groups, as in the predecessor verifier.

A separate set-deletion implementation repeatedly removes unsupported SOME source winners and forbidden EVERY target winners. Its greatest nonempty fixed point is an exact rule on the selected graph; if a profile becomes empty, the deletion survival argument proves that no rule exists on that graph. [[claim:C-9f294f440e80]] A contradiction on a selected graph would also contradict a rule on the full domain containing it. A satisfying restricted rule does not extend automatically to omitted profiles.

The implementations were compared with direct enumeration of every nonempty rule for every nonempty eligibility family on the complete one-voter domain with two candidates and $$k=1$$. All 81 eligibility families agreed on existence; 416 SAT assumptions on the 52 satisfiable families also agreed with the greatest deletion result. Separate non-JR controls test an EVERY-only deletion, a SOME violation in a nonempty EVERY-only closure, and an unsatisfiable instance. [[claim:C-5921535bca91]]

## Existing and expanded JR graphs

The table reports all saved graphs from the predecessor's directed and breadth-first searches, followed by the new witness-directed expansions. An event means a source, target, voter and book-admissible support set. Counts of SOME violations are computed on the greatest EVERY-only closure; SAT encodes both axioms from the initial JR-eligible committees. [[claim:C-b87f464ce89c]] [[claim:C-f3d57c6858bb]]

| Selected graph | $$(n,m,k)$$ | Profiles | Book events | SOME violations of EVERY closure | Full SAT |
|---|---|---:|---:|---:|---|
| Initial smoke | (8, 6, 4) | 25 | 183 | 0 | yes |
| Directed smoke | (8, 6, 4) | 100 | 720 | 0 | yes |
| Breadth-first | (8, 6, 4) | 500 | 2,842 | 0 | yes |
| Directed, seed 7 | (8, 6, 4) | 500 | 6,200 | 0 | yes |
| Directed, seed 23 | (8, 6, 4) | 500 | 6,184 | 0 | yes |
| Directed, seed 41 | (8, 6, 4) | 500 | 6,294 | 0 | yes |
| Directed, seven candidates | (8, 7, 4) | 500 | 5,536 | 0 | yes |
| Directed, largest saved graph | (8, 6, 4) | 1,500 | 23,670 | 0 | yes |
| Witness-directed expansion | (8, 6, 4) | 700 | 9,811 | 0 | yes |
| Witness-directed expansion | (8, 7, 4) | 600 | 7,699 | 0 | yes |

Table: Results on selected labelled profile graphs. [[claim:C-b87f464ce89c]] [[claim:C-f3d57c6858bb]]

The expansions start from the corresponding 500-profile directed graphs. In each batch the algorithm samples up to 2,000 neighboring profiles and evaluates the SOME support obligations imposed by existing predecessor winners, after accounting for EVERY requirements they force at the candidate target. It prioritizes unsupported obligations and pairs that cannot share a target witness; the seven-candidate expansion prioritizes pairs with at most two eligible target witnesses per obligation. Twenty profiles are added per batch and the EVERY closure is recomputed. A pair requiring different witnesses is not itself a contradiction: irresolute rules can choose both. The scoring is a heuristic and does not certify that all candidate neighbors were examined. [[claim:C-f3d57c6858bb]]

## An explicit non-JR interaction control

Use one voter, candidates $$a,b,c$$ and committee size $$k=2$$. Give the four single-ballot profiles the following *artificial* permitted committees, with each rule required to choose a nonempty subset of them. [[claim:C-6d433ef95130]]

| Ballot | Permitted committees |
|---|---|
| $$a$$ | $$ac,bc$$ |
| $$b$$ | $$ac$$ |
| $$ab$$ | $$ac,bc$$ |
| $$ac$$ | $$bc$$ |

Table: Artificial eligibility family for the interaction control. [[claim:C-6d433ef95130]]

At ballot $$a$$, the rule must include $$bc$$: otherwise $$ac$$ is its only winner and EVERY for adding the overlapping support set $$ac$$ would require the $$ac$$-ballot's winner $$bc$$ to contain $$ac$$. At ballot $$b$$, the only permitted winner is $$ac$$, so EVERY for adding $$a$$ forces all winners at ballot $$ab$$ to contain $$a$$; its only possible winner is then $$ac$$. But the $$bc$$ winner at ballot $$a$$ triggers SOME for adding $$b$$, requiring an $$ab$$-ballot winner containing $$b$$, which $$ac$$ does not. [[claim:C-6d433ef95130]]

The standalone verifier explicitly enumerates the six book events and all allowed nonempty correspondences. It finds a SOME-only rule, an EVERY-only rule, and no combined rule; after deleting each profile in turn, a combined rule exists. The family is not JR: at ballot $$b$$ the only permitted committee $$ac$$ fails to represent its sole voter. Thus this proves only that arbitrary eligibility families can exhibit the interaction, not that JR can. [[claim:C-6d433ef95130]]

## Reproduction

From the workspace root with `python-sat` installed:

```sh
python s5/full-conflict/check_full.py controls --output s5/full-conflict/controls.json
python s5/full-conflict/check_full.py audit s5/conflict/smoke.json s5/conflict/directed-smoke.json s5/conflict/bfs-7.json s5/conflict/targeted-7.json s5/conflict/targeted-23.json s5/conflict/targeted-41.json s5/conflict/targeted-m7.json s5/conflict/targeted-1500.json --output s5/full-conflict/existing-graphs.json
python s5/full-conflict/witness_search.py --source s5/conflict/targeted-7.json --cap 700 --seed 341 --score-mode all-pairs --output s5/full-conflict/reproduced-700.json
python s5/full-conflict/witness_search.py --source s5/conflict/targeted-m7.json --cap 600 --seed 343 --score-mode tight-pairs --output s5/full-conflict/reproduced-m7-600.json
python s5/full-conflict/find_control.py
python s5/full-conflict/verify_interaction_control.py
```

The interaction-control verifier above is the only standalone check of this file; the standalone script was removed because it does not test JR.
