# Cheap proofs, expensive priors: a four-day AI-assisted research sprint

*Draft, 2 December 2026. Numbers come from the three repositories' READMEs, logs and commit timestamps, local Claude Code and Codex session logs, and the Codex and Qualia usage dashboards and export. Items marked **[FILL IN]** were not recorded and must come from the operator; nothing in them has been estimated. Drafted with Claude; not reviewed by a human mathematician.*

## Summary

Over four days (Sunday 29 November to Wednesday 2 December 2026), one operator (an economics MPhil student; the graph-refutations repo records no graph-theory background) directed frontier AI systems at three kinds of mathematical target: machine-generated graph conjectures, long-listed human-curated conjectures, and one open question in computational social choice. The systems produced counterexamples, proofs, Lean 4 formalisations and brute-force checks at a pace one person could not match unaided.

Nothing clearly new came out. Of nine written-up results, seven turned out to be already public or a variation of public work, and two (both from the open-question project) have not been checked against the literature. The screen's 1,081 refutations and the eight counterexamples reported as issues are also unchecked for novelty. The part that got cheap was producing and proof-checking a result. The parts that did not were confirming the formal statement matches the intended one, and finding out whether anyone had already done it.

## What was run

| | graph-refutations | wowii-results | approval-q13 (Project Edgeworth) |
|---|---|---|---|
| Target | 6,522 machine-generated conjectures (AutoGraphForge) | Two conjectures from the *Written on the Wall II* list (418b; 247 for cubic graphs) | Lackner–Skowron Open Question 13: justified representation with support monotonicity |
| Dates (commits, UTC) | 29 Nov (repo opened 21:18); corrected 1 Dec | 30 Nov 21:27 to 1 Dec 11:57 (framing edits 2 Dec) | work 30 Nov to 2 Dec; public 2 Dec |
| Models named in the repos | Claude Sonnet 5.5; Claude Opus 5.5 and GPT 6.1 Sol as reviewers | Claude Opus 5.5 (+ a second AI session as referee) | Claude; Codex (GPT 6.1) for re-runs and literature search; the Qualia agent for GPU and exploratory runs |
| Output | Screen of 6,423 testable statements; 5 detailed refutations; 8 issues reported to the source repo | Two proofs, each with Lean 4 (about 3,000 lines of Lean across both) | Two special-case proofs (two seats; seats ≥ voters); a map of failed shortcuts; no resolution |
| Formal / computed checks | 3 Lean files (2,462 lines); independent re-implementation of the screen | Lean, no `sorry`; 418b also tested on all connected graphs up to 9 vertices by the AI referee (unpublished code) | Brute force: two-seat 136,727 profiles / 4,250,188 events; quota-one 37,120 profiles / 2,539,232 events; 0 failures (both re-run for this draft) |
| Search effort | 1,081 refuted of 6,423 (16.8%); about 43 minutes of run time | n/a | Six threads logged: three abandoned, dead or parked, one audit completed, two unresolved (one of them yielded the two special-case proofs) |

## What came out, and whether it was new

| Result | Verdict on novelty | How the prior art was found, and when |
|---|---|---|
| Five Eulerian/burning-number refutations (lines 789, 1952, 945, 944, 575) | 0 of 5 new: 3 already public, 944 is 945 rearranged, 575 is a variation of a public graph | Public repo pushed 27 Nov, two days earlier; found by a later AI review. The first draft said none had been found |
| 1,081 statements refuted by the screen | Unknown: no comparison with other people's refutations was made | Not done |
| 8 counterexamples reported as issues (#9, #10) | No earlier report found in limited searches; maintainer has not confirmed | n/a |
| 418b | Already proved in outline (gist of 23 July 2026) | Found 1 h 41 min after the repo was first published, about 130 days after the gist |
| 247, cubic equality case | The key bound is in a 2018 paper; the equality statement is a short corollary, no source found | Found about 46 minutes (by commit) after the first publish; the paper is about 8.5 years old |
| Two-seat rule (all JR approval maximisers) | Unchecked. The existence step is Aziz et al., Theorem 3 | Literature check run 2 Dec; coverage-limited, no novelty claimed |
| Seats ≥ voters rule | Unchecked | Same |

Seven of the nine written-up results are known or derivative; none is confirmed new.

## What the sprint suggests

1. **Production and proof-checking are cheap.** A Lean file with no `sorry` is a fast, strong guarantee that the written argument is correct. Thousands of lines of Lean, 17 percent of a conjecture set refuted, and millions of brute-force events were all produced in days.
2. **Specification fidelity is not cheap.** Lean checks the proof, not that the definitions match the conjecture. Examples found along the way:
   - 112 of the 1,081 refutations rely on a graph library's single-colour version of rainbow domination; at least one is not a refutation under the textbook definition.
   - One Lean file proves a statement with "planar" replaced by "outerplanar", because the implication was not proved.
   - In the social-choice project, the book's definition (support set may overlap the old ballot) is stronger than the 2019 paper's (disjoint), and an earlier simulation result had to be voided.
3. **Novelty checking is the bottleneck, and AI search was unreliable at it.** Prior art was missed at first in two of the three projects (graph-refutations and wowii-results): in wowii-results it was found only after the first publication, and in graph-refutations only after an earlier draft claimed none existed. The social-choice literature check has not turned up an overlap beyond one existence theorem, but it was coverage-limited. The sources were a gist, a 2018 paper about a different statement, and a repo pushed two days before.
4. **Rediscovery is the expected outcome when many people use the same tools on the same lists.** The sources that already covered these results include other people's public repos from the same week. This sample cannot say whether that generalises, but it is what the cost structure predicts: when solving gets cheap, duplicated effort is the equilibrium, and the scarce things are problem selection off public lists and fast priority-checking.
5. **The open-question project produced a map, not a result.** The two proved cases are the easy corners (two seats; seats at least voters, where JR reduces to covering every voter), and the work recorded several natural shortcuts that fail. No resolution of the general question, and no evidence that bounded search is better than unbounded search: that comparison was not run.

## What this does not show

- One operator, one week, no control group. This is an illustrative case study, not a test.
- The problems were chosen because they were plausible targets for the tools. Rates of success or rediscovery here do not transfer to research in general.
- The AI reviewers are all large language models, so their errors can be correlated. The graph screen's independent checker shares the statement parser with the screen; only the graph calculations are independent. No human mathematician has reviewed any result.
- Several "already public" facts (the public repos' push dates, other repos) come from reviewer reports in the READMEs and were not re-checked here.
- Costs come from local session logs and are a floor. Operator time counts only the operator's own messages, not time spent reading or thinking. Sessions that referenced none of the three repo folders were excluded, as were the Codex "project-euler" sessions (about 25 minutes of operator time; 2.1 M input, 0.3 M output and 73 M cache-read tokens). By title, these look like problem selection and the GPT reviewer for graph-refutations, so the true operator time of the whole experiment is higher than reported here. The Codex token and dollar figures from the usage dashboard do include those sessions. Operator time spent inside the Qualia platform is not recorded either: its export shows 2,243 agent requests across 1 Dec 22:45 to 2 Dec 15:00 UTC but not how many operator messages drove them.

## Costs

Costs are indicative, not reproducible: they vary with caching, model choice, effort and plan, and a rerun would not give the same figures. They support the picture of where the effort went, not the main findings. Two further Claude sessions that look related (one on problem selection, one on the graph-refutations Lean work) were deliberately left out. Operator time and Claude tokens come from local Claude Code session logs; Codex tokens from local logs and the vendor dashboard; Qualia figures from its usage export and compute page. 29 Nov to 2 Dec 2026 (GMT).

| Item | Value |
|---|---|
| Operator interaction time | 10 h 31 min across 217 operator messages, in all recorded Claude and Codex sessions in the three project folders (operator messages merged into blocks; a gap over 15 minutes starts a new block; a single-message block counts as zero) |
| By project (overlapping; do not add) | graph-refutations 3 h 26 min; wowii-results 2 h 09 min; Edgeworth 3 h 11 min, plus 1 h 42 min of publication and repository clean-up in a separate session |
| Machine time | Far larger and mostly unattended: one Codex session ran from 30 Nov 17:49 to 1 Dec 10:52 on 3 operator messages |
| Tokens, Claude (13 sessions) | 2.52 M output; 10.6 M cache write; 416 M cache read; 3,324 uncached input |
| Tokens, Codex (Edgeworth folders) | 2.02 M input (uncached); 0.42 M output; 129 M cache read |
| API-equivalent cost, Claude | About $165 to $187. Mostly Opus 5.5 at medium or high effort, with some Sonnet 5.5 in graph-refutations (operator statement). $187 assumes everything ran on Opus; $165 assumes only the main graph-refutations session (557 k output tokens) ran on Sonnet. Computed from the token counts above at list prices (Opus 5.5: $4 input, $20 output, $0.20 cache read per million tokens; Sonnet 5.5: $2, $10, $0.10; cache writes taken as 1.25× input, a 5-minute-TTL assumption) |
| Codex (all usage in the window) | 207.1 M tokens per the usage dashboard, which agrees with the local logs (206.8 M across the three folders). 94 credits, estimated by the vendor at US$3.77 across Codex, Work and ChatGPT, so an upper bound for Codex alone. Used through a university plan: no marginal cost to the operator |
| Qualia agent (LLM calls) | US$39.84 over 2,646 requests and 341.8 M tokens (98% cached), 1 Dec 22:45 to 2 Dec 15:00 UTC, per the platform's usage export |
| Qualia compute (GPU) | 25.36 credits, about US$25: 8×A100 for 1 h 05 min and L4 for 22 min (CPU time cost 0), drawn from an included allowance of 79 credits |
| Total, API-equivalent | About $234 to $256: Claude 71–73%, Qualia LLM 16–17%, Qualia compute 10–11%, Codex under 2% |
| Derived ratios | About $22 to $24 per recorded operator hour; about $26 to $28 per written-up result (nine written up, none confirmed new) |
| Actual marginal cost | Claude Pro, £18 for the month (a flat fee that does not scale with usage); Codex $0 (university plan); compute from an included allowance |
| Time from "result claimed" to "prior art found", per project | Above: 1 h 41 min (418b), about 46 min (247), within days (graph repo); Edgeworth not yet known |
| Rough human-only estimate for the same output | **[FILL IN]** (state who estimated it and how) |

## Predictions to test next

- A priority check before publishing (not after) should remove most of the lag in the table above. Test: run it on the next project and record how many results survive.
- Choosing targets off public lists should reduce duplication. Test: compare the rediscovery rate of list-based and off-list targets.
- Sending one result to a domain expert should measure how long human review actually takes, which this sprint did not test.
