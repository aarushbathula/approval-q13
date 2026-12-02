---
qualia: writeup
---

# Coverage bounds for EVERY-only JR cores

## Answer

The coverage certificate is not valid for every parameter choice: when every candidate is elected, empty ballots can make the certificate fail even though the unique committee is justified-representative (JR). For more candidates than seats, the certificate holds for every nonempty core of size at most one, but its validity for larger cores remains open. [[claim:C-4617eaadd2b1]] [[claim:C-504dbacb7d54]]

The certificate held throughout 1,440 sampled complete labelled predecessor downsets with more candidates than seats, as well as 20 deliberately structured downsets. These are finite checks, with substantial overlap between downsets; they do not establish the invariant in general. [[claim:C-8902ad4b711e]] [[claim:C-e91e7949084c]] Even if the invariant were proved, it would address only nonemptiness of the EVERY-only construction: a separate complete downset satisfies the certificate everywhere while that construction violates SOME. [[claim:C-f747c2d3f698]]

## Definitions and exact boundary

There are $$n>0$$ voters, $$m$$ candidates, and $$k\le m$$ seats. A voter is represented by a candidate set if their approval ballot intersects it. Write $$q=\lceil n/k\rceil$$. A size-$$k$$ committee is JR if no candidate has $$q$$ unrepresented approvers. A support event adds a nonempty set $$X$$ of candidates to one voter's ballot, and $$X$$ may overlap that ballot. EVERY requires all target winners to contain $$X$$ when all source winners contain $$X$$; SOME requires a target winner containing $$X$$ whenever a source winner contains $$X$$. The **core** at a profile is the intersection of the surviving committees in the greatest nonempty JR correspondence satisfying EVERY on the predecessor downset. The coverage certificate for a core $$F$$ with $$u$$ unrepresented voters is

$$
u<q(k-|F|+1).
$$

This inequality is sufficient for a JR completion, not necessary. [[claim:C-aac68d3ffb8a]]

When $$m=k$$, the only committee contains every candidate and is JR, and the core is the full candidate set. The unrepresented voters are exactly those with empty ballots, so the strict inequality holds exactly when fewer than $$q$$ ballots are empty. For example, with $$n=4$$, $$m=k=2$$ and all ballots empty, $$q=2$$ and $$u=4$$, so the certificate fails although the unique committee is JR and satisfies EVERY. [[claim:C-a76e1fd377a8]]

At the opposite boundary, if $$k=1<m$$, all JR committees already satisfy EVERY, so they form the greatest EVERY-only correspondence. Its nonempty core can only be the unique candidate approved by all voters; otherwise the core is empty. In either case the coverage inequality holds. [[claim:C-912a909261f6]] The full proofs are in s5/session-30m/core-boundary/boundary-proofs.md.

## Reducing a possible failure with extra candidates

For $$m>k$$, an unapproved candidate cannot belong to a nonempty EVERY-only core. Such a candidate cannot be an incoming EVERY requirement, because each required candidate lies on the changed voter's target ballot. Replacing it in any surviving committee by an unelected candidate leaves the inherited requirements in place and cannot reduce represented voters, so the replacement remains JR. [[claim:C-b0440bc0f8c5]]

Therefore an empty core has $$u\le n<q(k+1)$$, and a one-candidate core has an approver and $$u\le n-1<qk$$. Both satisfy the certificate. Moreover, the coverage-core theorem shows that if the union of incoming EVERY requirements satisfies the certificate, it has a JR completion and its resulting core satisfies the same inequality. Thus any empty output or failure of the core bound requires the incoming union itself to fail the bound; controlling reconvergence of incoming requirements remains the unresolved step. [[claim:C-504dbacb7d54]]

## Checks on complete predecessor downsets

For a labelled profile top, the predecessor downset includes every profile obtained by independently deleting any subset of its approvals. The checker processes these profiles in increasing total approvals. At each profile it enumerates JR committees, applies all inherited EVERY requirements, intersects the surviving committees to form the core, checks the strict coverage inequality and the quota-matching condition, and propagates requirements to all successor profiles on the downset. A sampled top with 17 approvals therefore contributes exactly $$2^{17}$$ profile occurrences. Distinct sampled downsets can share the same profiles.

The random campaign used 160 sampled tops for each of nine parameter triples with $$m>k$$, for 1,440 downsets and 188,743,680 profile occurrences including repetitions. Every downset completed with nonempty outputs and no coverage-bound failure; its auxiliary quota-matching checks also found no failure. [[claim:C-8902ad4b711e]] [[claim:C-e91e7949084c]] [[claim:C-9e354e78d492]] [[claim:C-f5eefa123f58]] The second campaign checked 20 structured tops built around near-quota singleton supporters and denser ballots, with the same coverage and nonemptiness outcome. [[claim:C-8902ad4b711e]]

An independent implementation using literal voter-group JR and explicit support sets with overlap matched every surviving committee in five smaller downsets. The controls included the previous conditional reconvergence example, where the full predecessor closure avoids the artificially imposed conflict, and a singleton-anchor gadget whose EVERY closure forces a full committee. [[claim:C-3443ccdab833]]

The checker also examined the complete 2,048-profile downset containing the independently verified six-voter, six-candidate, three-seat SOME counterexample. Every core in that downset satisfied both coverage and quota matching, despite the SOME failure. [[claim:C-f747c2d3f698]] At the target itself, the core is $$\{b,d\}$$ and represents all six voters, so its coverage inequality has slack: $$0<4$$. [[claim:C-d9dd0fcbb49d]] [[claim:C-b7047bf6ee4d]] This does not rule out a smaller correspondence satisfying both clauses, and the cited counterexample in fact has one on that downset. [[claim:C-75552341dbd8]]

## Reproduction

From the workspace root, compile with `g++ -O3 -std=c++17 s5/session-30m/core-boundary/downset.cpp -o s5/session-30m/core-boundary/downset` and run `python s5/session-30m/core-boundary/replay.py` for the independent small controls. The parameterized random and anchored campaigns are in s5/session-30m/core-boundary/campaign.py and s5/session-30m/core-boundary/structured.py; their saved results are s5/session-30m/core-boundary/campaign-results.jsonl and s5/session-30m/core-boundary/structured-results.jsonl. They write to the shared evidence table with fixed row IDs, so repeating them unchanged will conflict with existing recorded rows. The targeted SOME-failure test is s5/session-30m/core-boundary/check_some_failure.py.
