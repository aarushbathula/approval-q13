---
qualia: writeup
---

# A forced-committee gadget for book support monotonicity

## Result and scope

For every pair of integers $$q\geq1$$ and $$k\geq2$$, there is a profile with $$n=qk$$ voters and $$k+1$$ candidates at which justified representation (JR) permits $$k$$ committees, but every nonempty JR rule satisfying the book's EVERY clause must select one particular committee. The construction is feasible: that committee is JR, so this does not prove an impossibility. [[claim:C-78381e37320d]] Five small instances were enumerated as a check. [[claim:C-786dcca13a66]]

A size-$$k$$ committee satisfies JR if, for every candidate, fewer than $$n/k$$ voters who approve that candidate approve no committee member. The book EVERY clause says that when one voter adds approval of every candidate in a nonempty set $$X$$, and every source winner contains $$X$$, every target winner must contain $$X$$. The set $$X$$ may include candidates already approved by the changing voter. The 2019 disjoint-addition version requires $$X$$ to be disjoint from that voter's original ballot.

## Construction and proof

The candidates are $$a,c_1,\ldots,c_{k-1},z$$, where $$z$$ is unapproved. There are $$q$$ voters with ballot $$\{a\}$$; for each $$i=1,\ldots,k-1$$, there are $$q-1$$ voters with ballot $$\{c_i\}$$ and one voter with ballot $$\{a,c_i\}$$. Thus there are exactly $$qk$$ voters, and the JR threshold is $$q$$.

Fix an index $$i$$ and form a predecessor by replacing the single ballot $$\{a,c_i\}$$ with $$\{c_i\}$$. In this predecessor, the $$q$$ voters with ballot $$\{a\}$$ witness a JR violation if a committee omits $$a$$; the $$q$$ voters with ballot $$\{c_i\}$$ witness a JR violation if it omits $$c_i$$. Therefore every winner of any nonempty JR rule contains both $$a$$ and $$c_i$$. Take the book support set $$X=\{a,c_i\}$$ and restore the changed ballot by adding $$X$$. EVERY then requires every winner at the target to contain both candidates. Repeat this argument for each $$i$$: every target winner must be $$W^*=\{a,c_1,\ldots,c_{k-1}\}$$, because the committee has only $$k$$ seats.

The committee $$W^*$$ represents every voter and hence satisfies JR. More generally, target JR holds exactly for size-$$k$$ committees containing $$a$$: omitting $$a$$ leaves the $$q$$ singleton-$$a$$ voters unrepresented, whereas a committee containing $$a$$ can omit at most one $$c_i$$ and leaves only the $$q-1$$ singleton-$$c_i$$ voters unrepresented. There are $$k$$ such committees, one for each choice of an omitted candidate other than $$a$$. Thus the EVERY consequences are jointly satisfiable at the target, despite removing all but one of its JR committees.

The forcing event uses $$c_i$$ both in $$X$$ and on the voter's predecessor ballot, so it is not a valid 2019 disjoint-addition event. The proof establishes no comparable 2019 conclusion. It assumes no resoluteness, anonymity, neutrality, or SOME clause; it uses only nonemptiness, JR, and book EVERY.

## Search for conflicting forces

A separate bounded search explored backward approval-deletion predecessors of selected $$n=8,k=4$$ profiles with $$m=6$$ or $$7$$. For each predecessor it enumerated JR committees, intersected their surviving candidates, and propagated support sets whose EVERY antecedent was forced. Recursion depths one and two cover a bounded ancestor cone, not the entire domain. None of the eight biased search runs emptied an ancestor or target; the results table records the definition, depth, seed and number of profiles checked in each run. [[claim:C-6744473c3adb]]

At the pre-existing six-candidate seed, an independent Python replay exhaustively checked its predecessor cones through depth two. Both definitions retain at least one committee; the book version's overlapping support removes more target committees than the 2019 version in this example. [[claim:C-577066aa912a]] The complete single-edge certificate lists all size-four committees and explicit JR-violation witnesses. [[claim:C-a1c1e7cbbdf9]] s5/obstruction/seed-certificate.txt

The search is local and selection-biased, not an exhaustive domain check. A nonempty bounded-depth result does not establish a rule on the full domain or the SOME clause. An empty intermediate predecessor would establish failure of the necessary JR+EVERY conditions there, but no such obstruction is asserted without a separate replayable certificate.

## Reproduction

Run `python s5/obstruction/anchor_gadget.py` to enumerate the five construction checks. Run `python s5/obstruction/check_seed.py` to regenerate the seed certificate, and `python s5/obstruction/verify_target.py` for the independent predecessor replay. Compile the search binaries using `g++ -O3 -std=c++17 s5/obstruction/force_search.cpp -o s5/obstruction/force_search` and `g++ -O3 -std=c++17 s5/obstruction/force_gain_search.cpp -o s5/obstruction/force_gain_search`; run the corresponding `run_search.py` and `run_gain_search.py` scripts. Time-limited iteration counts vary. Replays omit the optional `--record` flag so they do not overwrite the original observations.
