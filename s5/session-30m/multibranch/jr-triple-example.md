---
qualia: writeup
---

# An actual JR example where EVERY-only violates SOME

## Result

There is a three-profile restricted election domain in which the greatest justified-representation (JR) correspondence satisfying the book-style EVERY clause violates SOME, although a nonempty JR correspondence satisfies both clauses. This is a counterexample to the proposed implication on arbitrary restricted domains, not an impossibility for the full domain. [[claim:C-537fd08adb28]]

## Profiles and JR committees

Let the candidates be $$a,b,c,d,e,f$$, with four seats and eight labelled voters. The ordered ballots are below, with concatenated letters denoting sets. A committee satisfies JR when fewer than two voters who approve any given candidate are unrepresented by the committee.

| Profile | Ordered ballots |
|---|---|
| $$P$$ | $$abc,bd,c,b,ce,cf,b,cd$$ |
| $$Q$$ | $$ac,bdef,c,b,ce,cf,b,cd$$ |
| $$T$$ | $$abc,bdef,c,b,ce,cf,b,cd$$ |

Table: Three profiles and all size-four JR committees are verified using voter-group JR and an independent full-event SAT encoding. [[claim:C-ddeae6e88026]]

The six four-member committees containing both $$b$$ and $$c$$ are JR at all three profiles, because they represent every voter. Every JR committee must contain $$b$$, since two voters approve only $$b$$. If a committee contains $$b$$ but omits $$c$$, then JR forces it to contain each of $$d,e,f$$: otherwise the singleton-$$c$$ voter and a voter approving $$c$$ together with an omitted member of $$\{d,e,f\}$$ would be unrepresented. The sole remaining possibility is therefore $$W=bdef$$. It is JR at $$P$$ and $$T$$, where only the singleton-$$c$$ voter is unrepresented. It is not JR at $$Q$$, where the voters with ballots $$ac$$ and $$c$$ are both unrepresented and share $$c$$. Consequently $$P$$ and $$T$$ have those six committees plus $$bdef$$, whereas $$Q$$ has only those six. [[claim:C-ddeae6e88026]]

## Conflicting support obligations

The event $$P\to T$$ changes the second ballot from $$bd$$ to $$bdef$$. It is a book support event for $$X=def$$, which overlaps the old ballot in $$d$$. The event $$Q\to T$$ changes the first ballot from $$ac$$ to $$abc$$ and is a book support event for $$Y=bc$$, overlapping the old ballot in $$c$$. Both events belong to the complete set of support events among the three profiles. [[claim:C-ddeae6e88026]]

Every JR committee at $$Q$$ contains $$bc$$, so EVERY requires every winner at $$T$$ to contain $$bc$$. The greatest EVERY-only correspondence keeps all seven JR committees at $$P$$ and the six containing $$bc$$ at $$Q$$ and $$T$$. Its $$P$$-winner $$bdef$$ contains $$def$$, but no $$T$$-winner contains $$def$$: containing both $$bc$$ and $$def$$ would require five seats. Thus SOME fails for $$P\to T$$. [[claim:C-ddeae6e88026]] [[claim:C-5dafa5722f71]]

A combined rule nevertheless exists: at each of the three profiles choose all six size-four committees containing $$bc$$. They are JR at each profile, and the same nonempty output at every profile satisfies both SOME and EVERY for every support event within this restricted domain. An independent SAT solver checks the complete event set and confirms the greatest combined correspondence. [[claim:C-ddeae6e88026]]

The same construction was found in 100 directed samples after removing the lower vertex of their two-voter squares. All 100 triples exhibit an EVERY-only SOME violation and admit a combined rule. Restoring the lower vertex causes the greatest EVERY-only correspondence to remove the endangered source witness in all 100 corresponding squares. These are selected examples, not frequencies in the space of all profiles. [[claim:C-a184c33f1d09]] [[claim:C-539227b14382]]

## Reproduction

Run `python s5/session-30m/multibranch/triples.py` to rebuild the triple checks, and `python s5/session-30m/multibranch/example.py` to independently check the displayed profile and constant rule. Input samples and all events for the first example are in s5/session-30m/multibranch/direct-some-864.json and s5/session-30m/multibranch/triples-864.json. Both support sets above use the book definition allowing overlap with the old ballot; no conclusion for a disjoint-addition variant is implied.
