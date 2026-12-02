# Q13 literature check: support monotonicity and proportionality

**Search date:** 2026-11-30 (Europe/London). **Scope:** literature only. No proof, code, S5 work, or S2 work was done. No identifying information or project-file content was put into queries. This is a coverage record, not a novelty assessment.

## Question and verdicts

The question is whether an **irresolute approval-based committee rule** can satisfy both a justified-representation axiom and support monotonicity without additional voters. These are two distinct formulations.

| Formulation | Definition being checked | Verdict |
|---|---|---|
| Sánchez-Fernández–Fisteus (2019) | Their strong support monotonicity without population increase (SMWOPI); the added set is disjoint from the affected voter's ballot. Proportionality target in their open question is PJR/EJR. | **UNCLEAR** for arbitrary irresolute rules. The source poses compatibility/design questions and the searched later work did not exhibit a resolution. The evidence is insufficient to say “not found” with high coverage because citation-index access was partial. |
| Lackner–Skowron (book, Def. 3.3) | Support monotonicity without additional voters, with the modified set allowed to overlap the affected ballot. Q13 asks for proportionality as weak as JR. | **NOT FOUND (coverage-limited)**: the book explicitly says AV and SAV are the only known rules and neither is proportional; later searched citations repeat that Q13 remains open. This reports the searched literature only, not novelty. |

**Do not conflate the two.** In the 2019 model, an event adds a set disjoint from the ballot. In book Def. 3.3 overlap is permitted. A result under resignation monotonicity, committee-size monotonicity, candidate monotonicity, or support monotonicity *with* additional voters does not answer either question.

## Exact statements read

1. **Sánchez-Fernández & Fisteus (arXiv:1710.04246v3, 2019), conclusion/open questions.** Their exact statement: “Therefore, it would be interesting to define an additional support monotonicity axiom that fits well in this scenario and is compatible with EJR (which is oriented to this type of proportional representation).” They also write: “First of all, the only rule that we have found that satisfies EJR (or PJR) and strong SMWPI is PAV.” Here SMWPI is with population increase; this is **not** the target axiom. [Full proceedings PDF](https://arxiv.org/abs/1710.04246) (full text read, with targeted checks of definitions/conclusion).

2. **Lackner & Skowron, *Approval-Based Committee Voting* (2023), §7, Q13.** Exact statement: “Is there an ABC rules that is proportional (even in a very weak sense, e.g., satisfying JR) and satisfies support monotonicity without additional voters (Definition 3.3)? As of now, AV and SAV are the only rules known to satisfy this property and both are not proportional.” [Book chapter / §7](https://link.springer.com/chapter/10.1007/978-3-031-09016-5_7) (full chapter text was available through an author-hosted PDF; Q13 and Def. 3.3 read; not every chapter section reread).

3. **Kehne, Schmidt-Kraepelin & Sornat (2025), “Robust Committee Voting, or The Other Side of Representation.”** Exact statement in the related-work discussion: “The deterministic compatibility of support monotonicity with EJR(+) remains open [Lackner and Skowron, 2023, Q13].” This is an explicit later status report, but it concerns EJR(+), and does not itself establish anything for JR or the disjoint 2019 event. [arXiv:2506.18643](https://arxiv.org/abs/2506.18643) (abstract and relevant passage/full-text search output read; full proof sections not read). The EC 2025 proceedings version is [DOI 10.1145/3736252.3742676](https://doi.org/10.1145/3736252.3742676).

4. **Oh & Peters (2026), “Candidate Resignation Monotonicity in Approval-Based Committee Elections.”** Exact abstract statement: “the justified representation (JR) axiom is incompatible with resignation monotonicity.” This is a different change to the candidate set after a winner resigns; it is **not** support monotonicity after a voter adds approvals. It therefore does not answer Q13. [arXiv:2608.06156](https://arxiv.org/abs/2608.06156) (abstract read; not the full paper).

5. **Lackner–Skowron book, definition scope.** The 2019 event is weaker, since it restricts X to be disjoint from B: for changed set G, 2019 requires G ∩ A_i = ∅; book Def. 3.3 does not impose that. The book’s own Q13 must be interpreted with its own definition, rather than retroactively importing the 2019 restriction. [2019 PDF](https://arxiv.org/abs/1710.04246), [book chapter](https://link.springer.com/chapter/10.1007/978-3-031-09016-5_7).

## Search log (all searches dated 2026-11-30)

Search-engine result counts are not exposed consistently by the available interface. “Hits” below means returned, inspected results where countable; it does not imply exhaustive database coverage. Queries contain only public paper titles, axiom terms, and mathematical expressions.

| Query / source | Hits and what was read | Failures / limits |
|---|---|---|
| Web search: `"support monotonicity" "JR" committee rule additional voters`; `"Q13" "support monotonicity" EJR approval`; `Sanchez-Fernandez Fisteus 2019 support monotonicity forward citations`; `"union closure" monotonicity irresolute voting rule` | 4 queries; 4 returned result groups. Read the 2019 PDF (full text through search extraction), book chapter Q13 excerpt, 2023 Phragmén paper abstract/conclusion, and irrelevant union-closure result for screening. Relevant result: Q13 and 2019 source; no union-closure treatment surfaced. | Search UI does not provide reproducible total hit counts. The general union-closure query was noisy. |
| Web search: `"without additional voters" "EJR" support monotonicity`; `"Q13" "EJR(+)" support monotonicity`; `"iterated deletion" "JR" support monotonicity approval-based committee`; `"max(0, 1-2/k-1/n" EF1 PROPf1` | 4 queries; book, ResearchGate copy, and Kehne et al. surfaced. Read book passage and Kehne paper’s relevant discussion. No direct SAT/fixpoint paper surfaced. | Exact formula query returned no relevant hit. Search engines may tokenize math badly. |
| Index-focused searches: `site:semanticscholar.org "Monotonicity Axioms in Approval-based Multi-winner Voting Rules"`; `site:openalex.org ...`; `site:dblp.org "2506.18643"`; equal-size / flip phrasing | 4 queries. DBLP surfaced the 2506.18643 record. Search returned the 2025 *Teams formation: Efficiency and approximate fairness* source for equal-size up-to-one-flip results. | Google Scholar’s result/citation page could not be extracted by web search; its link is present on arXiv records. OpenAlex and Semantic Scholar API endpoints returned inaccessible errors in the web tool. |
| Forward-citation search: `"Monotonicity Axioms in Approval-based Multi-winner Voting Rules" cited by`; `"Robust Committee Voting, or The Other Side of Representation" cited by`; `"2608.06156" "Q13"`; `"1-2/k-1/n" PROPf1` | 4 queries. Read 2019 full text, Kehne et al. citation/status passage, DBLP record, Oh–Peters arXiv metadata and abstract. Search found the latter states JR incompatibility with resignation monotonicity, a distinct axiom. | No complete forward-citation lists obtained. Google Scholar and Semantic Scholar citation interfaces not opened successfully; OpenAlex query failed; DBLP is metadata and does not supply a dependable citing-work list. |
| Web search: `"PROP f1" "EF1" "balanced" allocation 1-2/k`; `"EF1" "PROP f1" "1 − 2/k"`; `"equal-size" "flip" fairness allocation EF1`; `"equal-sized" "up to one flip" proportionality` | 4 queries. Read the surfaced *Teams formation: Efficiency and approximate fairness* text for definitions and propositions, including its stated EFf1 ⇒ 1/2-PROPf1 result and equal-size constraint. | Formula-specific threshold not found. Search output did not expose reliable global counts. |
| Direct arXiv pages: `2608.06156`, `2608.06325`; direct OpenAlex API and Semantic Scholar API requests | Read full arXiv landing-page metadata/abstracts for both papers. API requests to `api.openalex.org` and `api.semanticscholar.org` failed in the web client. | API endpoints were inaccessible; no retries or account-based access attempted. |

### Requested indexes and coverage

- **Google Scholar:** attempted through Google Scholar links on arXiv/DBLP metadata and title-specific web queries; citation lists did not load/extract. **Failure:** no verifiable citing-work enumeration.
- **OpenAlex:** title/domain query and API URL attempted. Search produced a topical keyword record, not a citing-work list; API URL inaccessible. **Failure:** no citation list.
- **Semantic Scholar:** title/domain query and API URL attempted. API URL inaccessible. **Failure:** no citation list.
- **DBLP:** records found for Sánchez-Fernández & Fisteus and Kehne et al.; entries establish bibliographic identity, not complete forward citations. [2019 DBLP record](https://dblp.org/rec/conf/atal/FernandezF19), [Kehne DBLP record](https://dblp.org/rec/conf/sigecom/KehneSS25.html).
- **arXiv:** directly inspected the landing pages and text/searchable full text for 2506.18643 and 2608.06156; inspected 2608.06325 metadata/abstract as a neighboring fair-division lead. ArXiv references/citations widgets rely on external services and did not produce a complete citing list.

## Related requested searches

### Union closure, maximal rules, deletion, SAT/fixpoint

Queries included union closure with irresolute rules; iterated deletion with JR/support monotonicity; SAT/fixpoint formulations. Results were mostly unrelated uses of “union-closed.” No searched source was found that explicitly states the general closure theorem, greatest-rule construction, or a SAT/fixpoint method for JR plus support monotonicity. **Verdict: NOT FOUND (coverage-limited)** for explicit prior-art matches. This is not a claim that the method or result is novel: generic correspondence-valued rules, finite domains, and deletion algorithms may be described under other terms, and the citation databases were only partially accessible.

### EF1 ⇒ PROPf1 threshold and equal-size “up to one flip”

Exact query for `max(0, 1-2/k-1/n, 1-2/n-1/k)` and equivalent typographic forms did not retrieve a matching source. The related 2025 paper *Teams formation: Efficiency and approximate fairness* studies balanced allocations and introduces PROPf1 / EFf1 based on a one-item exchange (“flip”). Its Proposition 1 states that **EFf1 implies 1/2-PROPf1**, with tightness for its setting; its abstract says the results concern balanced allocations and additive valuations. [Publisher DOI](https://doi.org/10.1016/j.geb.2025.09.002). I read the available paper text around definitions and Proposition 1, but did not verify every proof detail. This is related terminology, not a match to the searched k,n-dependent threshold. **Verdict for exact threshold: NOT FOUND (coverage-limited). Verdict for equal-size up-to-one-flip literature: KNOWN (cite), at least for the cited paper’s stated setting.**

## Overall assessment

For the book definition, the best directly relevant published status statement remains Q13 itself, reinforced by Kehne et al.’s 2025 statement that deterministic support monotonicity with EJR(+) remains open. No located source reports a positive or impossibility answer for an arbitrary irresolute rule. For the stricter 2019 disjoint-addition definition, the original paper supplies related open design questions, but the later citation trail was not complete enough for a confident status claim. Treat the first as **NOT FOUND (coverage-limited)** and the second as **UNCLEAR**; neither verdict is “novel.”

## Sources actually read

- Sánchez-Fernández & Fisteus, 2019: full proceedings paper text/searchable PDF; targeted definitions and conclusion.
- Lackner & Skowron, 2023: book chapter full text available; Def. 3.3 and Q13 read, surrounding §7 context checked.
- Kehne, Schmidt-Kraepelin & Sornat, 2025: abstract and relevant related-work passage; not all proofs.
- Oh & Peters, 2026: arXiv abstract and metadata only.
- Cookson, Shah & Verma, 2026: arXiv abstract/metadata only; neighboring work, not the flip threshold source.
- *Teams formation: Efficiency and approximate fairness*, 2025: definitions and Proposition 1 text read; full proof not independently checked.

