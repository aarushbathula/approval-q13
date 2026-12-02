---
qualia: writeup
---

# Prior-art check: two-seat and quota-one support monotonicity

**Search date: 2 December 2026.** This is a focused literature check, not an exhaustive citation search or a novelty opinion. The closest direct overlap is Aziz et al.'s existing theorem that, for two seats, an approval-score maximizer satisfying justified representation (JR) always exists when ties are resolved in its favor. The workspace's additional claim is about the full correspondence of such maximizers satisfying both book-style support-monotonicity clauses; the cited theorem alone does not supply those clauses. [[claim:C-13760eedc0ed]] The quota-one closed-matching construction is different from the perfect-representation matching condition checked here, but that distinction does not establish that the construction is new. [[claim:C-b63ea5cd6efe]] Neither restricted result settles the all-committee-size question.

## Objects being compared

A support event changes one voter's ballot $$A_i$$ to $$A_i\cup X$$. The book's **SOME** clause requires some target winner containing $$X$$ if some source winner contains $$X$$; **EVERY** requires every target winner to contain $$X$$ if every source winner contains $$X$$. The book permits $$X$$ to overlap the original ballot. Sánchez-Fernández and Fisteus's 2019 **strong** version has the same two winner quantifiers but requires the voter initially to approve none of the members of $$X$$. Their **weak** version has a different meaning: only at least one member of $$X$$ must survive. Therefore the workspace's SOME and EVERY are not the paper's weak and strong variants, respectively. [[claim:C-1c29171b53a6]] [[claim:C-004a9928a23c]]

The two workspace constructions are:

1. **Two seats:** return all maximum-approval-score committees that satisfy JR. The written proof additionally establishes EJR and both book clauses for every electorate and every candidate set with at least two candidates. [[claim:C-e23fb3450d98]] s5/session-30m/two-seat/TWO-SEAT-PROOF.md
2. **Quota one:** for $$1\le n\le k\le m$$, call $$S$$ closed-matchable if its candidates inject into distinct voters who approve their assigned candidate and whose entire ballots are contained in $$S$$. Form the union $$F$$ of all such sets and return all size-$$k$$ committees containing $$F$$ and hitting every nonempty ballot. The workspace proof establishes JR and both book clauses on this domain. [[claim:C-6c61079b0948]] s5/creative/quota-one/QUOTA-ONE-PROOF.md

Both are irresolute correspondences. A result for one selected tie-breaking order, or for a probability distribution over winners, is not automatically a result for the full correspondence.

## Closest primary literature

### Two-seat approval maximizers

Aziz, Brill, Conitzer, Elkind, Freeman and Walsh, [*Justified Representation in Approval-Based Committee Voting*](https://cgi.cse.unsw.edu.au/~tw/abcefwscw17.pdf), Theorem 3, pp. 9–10 of the saved PDF, prove that AV satisfies JR at $$k=2$$ when ties favor JR committees and that AV fails JR for $$k\ge3$$. Their proof shows existence of a JR approval maximizer, the nonemptiness step of the workspace rule. Cite this theorem for that component; do not present its existence statement as new. [[claim:C-63a8ea48bb38]]

The book's table credits AV itself with full support monotonicity, but ordinary AV includes all approval-maximizing committees, including non-JR ties. Filtering its winner set by JR changes the rule, so AV's published monotonicity does not by itself prove that the filtered correspondence retains EVERY. The workspace proof handles this, including support sets overlapping the changed ballot. [[claim:C-1ef8bdf4a922]] [[claim:C-3d9fba5bf63e]] The review did not locate a primary source stating the exact filtered-correspondence result, but that is a coverage-limited search outcome, not evidence of novelty.

### Matching, Monroe, and perfect representation

Sánchez-Fernández et al., [*Proportional Justified Representation*](https://arxiv.org/html/1611.09928v2), Section 3 and Theorem 3, define perfect representation (PR) using a balanced assignment of voters to elected candidates, and show that a perfectly represented committee satisfies PJR. The 2019 monotonicity paper defines the same conditional rule-level PR requirement: when any PR committee exists, every output must be PR. [[claim:C-118e028422d6]] [[claim:C-2a3aba0c7276]]

This is close in its use of matching but differs in the matched objects and the rule. PR assigns every voter to an approved member of the final committee, in balanced groups when $$k\mid n$$; the quota-one construction instead injects a subset of candidates into voters whose **whole ballots** stay inside the core, then admits every JR completion of that core. [[claim:C-b63ea5cd6efe]] For a concrete distinction, at $$n=k=3$$ with ballots $$\{a,x\},\{b,x\},\{c,x\}$$ and candidate set $$\{a,b,c,x,y,z\}$$, the closed-matchable core is empty: any eligible voter for a set containing $$x$$ brings a distinct private candidate with them, leaving fewer eligible voters than candidates. The new rule can output $$\{x,y,z\}$$ because it represents every voter, although that committee cannot perfectly represent voters; the PR committee $$\{a,b,c\}$$ exists. This example follows from the two definitions and does not assert that either rule is preferable. [[claim:C-118e028422d6]] [[claim:C-6c61079b0948]]

Monroe optimizes a balanced assignment score rather than computing this closed core. Brill, Freeman, Janson and Lackner's [*Phragmén's Voting Methods and Justified Representation*](https://arxiv.org/abs/2102.12305) study load-based rules, including PJR for the sequential rule and perfect representation for optimization variants. These results are related proportionality mechanisms, not a theorem that the workspace's core or its two support clauses are identical to theirs. The 2019 paper's Theorems 5.2–5.3 prove PR incompatible with strong support monotonicity **with population increase** and with committee monotonicity, not with the without-additional-voters property used here. [[claim:C-e68a55d2353e]] [[claim:C-f75c8a48d3ae]]

### Other nearby monotonicity claims

- Lackner and Skowron, [book Chapter 7, Q13](https://link.springer.com/chapter/10.1007/978-3-031-09016-5_7), ask for a rule with even JR and support monotonicity without additional voters. This is the book's unrestricted question, not a statement that every restricted domain is open. [[claim:C-0a284a3828e2]]
- Kehne, Schmidt-Kraepelin and Sornat, [*Robust Committee Voting, or The Other Side of Representation*](https://arxiv.org/html/2506.18643), discuss deterministic support monotonicity with EJR(+) as open and provide a randomized rule with ex-post EJR+ and ex-ante single-candidate probability monotonicity. Probability monotonicity and the book's two set-valued support clauses are different statements; their EJR(+) wording does not establish the status of the weaker JR question.
- Dong and J. Peters, [*An Axiomatic Analysis of Proportionality Notions in Approval-Based Multiwinner Voting*](https://arxiv.org/html/2605.04612), study monotonicity of an individual committee's proportionality eligibility under added support to its members. J. Peters, [*Candidate Monotonicity and Proportionality for Lotteries and Non-Resolute Rules*](https://arxiv.org/abs/2410.10095), proves an existential single-candidate property for all proportional committees in ranked elections. These are informative nearby preservation results, but neither is the full book EVERY clause for this approval-based correspondence.
- Papasotiropoulos, [*Reverse Sequential Proportional Approval Voting Rule*](https://arxiv.org/abs/2609.35331), Theorem 1, proves EJR when at most two candidates are eliminated. Its introduction uses the unqualified phrase “support monotonicity”; the book table classifies reverse sequential PAV as satisfying only candidate monotonicity for support changes **without** additional voters. Consequently the EJR restricted-domain theorem and that introductory phrase cannot be substituted for both full book support clauses. [[claim:C-6263aacd923f]] The paper assumes fixed candidate-priority tie-breaking, $$k<m$$, and at least one nonempty ballot. s5/creative/literature-revseq-2026.pdf

## Search record and limits

The following focused web queries were run on 2 December 2026, in addition to checking the cited PDFs, the workspace's PROJECT_LOG.md prior-art ledger, and the earlier lit/q13-search.md:

- `"support monotonicity" "justified representation" "two" approval voting committee`
- `approval voting "support monotonicity" "matching" representation quota committee`
- `"support monotonicity" "justified representation" committee voting rule compatibility 2025 2026`
- `"approval" committee "matching" "Hall" justified representation support monotonicity`
- `"approval voting" "justified representation" "two" "monotonicity" tie breaking`
- `"support monotonicity" "justified representation" "matching" voters seats`
- `"Lackner" "Skowron" "support monotonicity" "two" justified representation approval`
- `"Sánchez-Fernández" "Fisteus" matching support monotonicity perfect representation`
- `"Aziz" "Brill" "approval" "two" "monotonicity" "justified representation"`

Primary text read: book preprint Definition 3.3 and its table, published book Q13, Aziz et al. Theorem 3, Sánchez-Fernández–Fisteus 2019 Definitions 3.1–3.2 and Section 5, the PJR paper's PR definitions and theorem, and the 2026 reverse-sequential paper's definition and Theorem 1. The 2025 randomized and 2026 monotonicity papers were read through their accessible HTML sections, with extraction limited to the first 100,000 characters. The Springer Phragmén article redirected to an authorization page and the PMC copy returned a browser check; its author preprint and the available search abstract are identified above, but its complete proof was not read for this review. The archived full-book PDF `abcbook.pdf` was corrupt; the usable arXiv book preprint and separately archived published Chapter 7 supplied the definitions and Q13.

No comprehensive forward citation graph, specialist bibliography, full-text search over all citing papers, author confirmation, or publication record check was performed. The search did not find an exact published match for either complete construction, but neither nonmatch should be treated as an assertion of novelty or of the current status of the unrestricted problem. Further work would trace citations to the 2019 monotonicity paper, Aziz et al. Theorem 3, and matching-based representation, then check each claimed match for the exact tie semantics, overlap convention and quantifiers.
