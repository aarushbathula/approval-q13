---
qualia: writeup
---

# A persistent artificial SOME–EVERY obstruction and its JR limitation

## Result

There is a four-profile artificial eligibility system in which eligible committees persist under every applicable support addition, separate SOME-only and EVERY-only rules exist, but no nonempty rule satisfies both clauses. Independent exhaustive enumeration verifies the example. The system is not a justified-representation (JR) election. [[claim:C-e74fa22009ee]]

An exact lift to JR with a shared fixed background is impossible for this particular eligibility pattern: it would change the JR status of a committee even though the voter whose ballot changes is represented by that committee at both profiles. [[claim:C-dc46f82ba27f]] Exhaustive bounded searches using actual JR eligibility on the same four ballot profiles found no combined-rule obstruction, including a search with an extra candidate. [[claim:C-e7216d37a0e0]] These results do not settle whether a JR rule satisfying both clauses exists on a full election domain.

## The artificial system

Take one voter, four candidates $$a,b,c,d$$, and size-two committees. For each listed ballot, a rule must choose a nonempty subset of the permitted committees. A support event changes the ballot from $$B$$ to $$B\cup X$$, with nonempty $$X$$ of size at most two; $$X$$ may overlap $$B$$. SOME requires a new winner containing $$X$$ if any old winner contains $$X$$. EVERY requires all new winners to contain $$X$$ if all old winners contain $$X$$.

| Ballot | Permitted committees |
|---|---|
| $$abcd$$ | $$ac,bc$$ |
| $$ad$$ | $$bc,bd$$ |
| $$bd$$ | $$ac$$ |
| $$abd$$ | $$ab,ac,bc,bd$$ |

Table: The minimized artificial eligibility family; the row order is used in the verifier. [[claim:C-b3b6c4f32397]]

For each of the 12 nonidentity book events between these profiles, every permitted old committee containing the support set is also permitted at the new profile. An independent standard-library verifier enumerates all nonempty rule outputs: it finds 26 SOME-only rules, one EVERY-only rule, and no combined rule. Deleting any one of the four profiles permits a combined rule. [[claim:C-a9500814db7d]]

The contradiction can also be followed directly. At ballot $$ad$$ all permitted winners contain $$b$$; EVERY for the addition of $$b$$ therefore forces all winners at $$abd$$ to contain $$b$$. At ballot $$bd$$ the only permitted winner is $$ac$$; EVERY for adding $$a$$ forces all winners at $$abd$$ to contain $$a$$. Consequently $$ab$$ is the sole possible winner at $$abd$$. EVERY for adding $$ac$$ to $$bd$$ forces every winner at $$abcd$$ to contain $$ac$$, so its only possible winner is $$ac$$. If $$bc$$ is a winner at $$ad$$, SOME for adding $$bc$$ to $$ad$$ requires a $$bc$$-containing winner at $$abcd$$, which is impossible. If $$bd$$ is a winner at $$ad$$, SOME for adding $$bd$$ requires a $$bd$$-containing winner at $$abd$$, also impossible. No winner remains possible at $$ad$$. [[claim:C-b3b6c4f32397]] [[claim:C-a9500814db7d]]

The independent verifier also checks that the eligibility system is not JR for its one-voter election: at ballot $$bd$$ the permitted committee $$ac$$ does not represent the voter. [[claim:C-a9500814db7d]]

## Why the exact family cannot be lifted

Fix all ballots except one, and fix a committee $$W$$ that represents the varied voter both before and after the ballot change. Any voter group witnessing a JR violation by $$W$$ must consist entirely of voters not represented by $$W$$. It therefore cannot contain the varied voter. All such groups and their approvals remain unchanged, so $$W$$ is JR in one profile exactly when it is JR in the other. This is valid for any committee size and any number of fixed voters or candidates. [[claim:C-c9d0dfc92cdb]]

In the artificial system, $$bd$$ is permitted at ballot $$ad$$ but forbidden at ballot $$bd$$. The changed voter approves $$d$$ in both ballots and is represented by $$bd$$ in both. Thus the exact pattern contradicts the invariant regardless of the common background. Adding fixed voters or candidates cannot fix it. The invariant does not exclude a different gadget, a different mapping of profiles, or a construction that changes more than one voter. [[claim:C-dc46f82ba27f]]

## Search and verification scope

The search exhaustively checked all nonempty artificial eligibility families for one voter, three candidates and two seats on each selected two-, three-, or four-profile graph having at least one event, filtering for event-wise persistence. No separate-SOME/separate-EVERY interaction obstruction was found there. It then sampled persistence-closed artificial systems with one voter, four candidates and two seats, found an obstruction, and searched all profile subsets of that witness before greedily removing eligible committees. The resulting four profiles are minimal among subsets of that sampled witness, not proven globally minimal among all four-candidate systems. [[claim:C-e2c46de0944b]] [[claim:C-b3b6c4f32397]]

For JR, the four varying ballots were $$abcd,ad,bd,abd$$. All multisets of shared background ballots were enumerated for $$k=2$$, with four candidates and up to six background voters, and five candidates and up to four background voters. The verifier computes the full JR-eligible set of every size-two committee, then applies both clauses to every book event; no potentially winning committee is excluded by an artificial restriction. The greatest EVERY-only correspondence remained nonempty and already satisfied SOME in every tested case, so each gives a combined rule on these four profiles. [[claim:C-ea802306f94c]] The analogous search on the earlier artificial gadget's $$a,b,ab,ac$$ ballot pattern with three or four candidates and up to five background voters also found no obstruction. [[claim:C-4009f0aa0009]]

The JR checks use the equivalent candidate-wise test for JR. For the first background in each parameter group, a second implementation enumerates all voter groups to cross-check eligibility, and an explicit SAT encoding checks the combined-closure result. The search asserts the represented-voter invariance for all examined backgrounds. The previous artificial obstruction serves as a negative control for the persistence filter; unrestricted eligible sets serve as a positive control. The minimized persistent witness is separately checked by direct enumeration, without the SAT or closure implementations. [[claim:C-a9500814db7d]] [[claim:C-e2c46de0944b]] [[claim:C-ea802306f94c]]

From the workspace root, with `python-sat`, `qualia` and `tqdm` available:

```sh
python s5/lift/search.py --trials 5000
python s5/lift/minimize.py
python s5/lift/replay.py
python s5/lift/jr_background.py --max-background 5
python s5/lift/jr_gadget.py
```

The scripts save the found witness and aggregate results as JSON under `s5/lift/`. The bounded JR searches prove compatibility only on their selected four-profile graphs; a rule satisfying those graphs need not extend to all profiles.
