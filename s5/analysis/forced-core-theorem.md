# Forced-core propagation for EVERY

This note concerns the EVERY clause of support monotonicity without additional voters. It does not resolve whether a rule also satisfying SOME and justified representation (JR) exists.

## Setting

Fix finite voters, candidates, and committee size. Let `D` be any finite set of approval profiles. At each profile `P`, let `J(P)` be a specified nonempty set of eligible committees; in the application, it is the set of all JR committees. A rule assigns a nonempty subset of `J(P)` to each `P` in `D`. Consider every support event with both endpoints in `D`: in `P`, voter `i` has ballot `B`; `Q` replaces it by `B ∪ X`. The book definition permits `X` to overlap `B`. EVERY says that if every winner at `P` contains `X`, every winner at `Q` contains `X`.

For each `P`, initialize a required set `F(P)` to the empty set. Let `R_F(P) = {W in J(P) : F(P) ⊆ W}`. If any `R_F(P)` is empty, stop with an impossibility certificate. Otherwise let `I_F(P)` be the intersection of the committees in `R_F(P)`.

For each changed ballot, put `Y = X \ B`, so `Y` is the set of genuinely added approvals. For each nonempty `Y` disjoint from `B` with `|Y| ≤ k` and corresponding endpoint `Q` in `D`, if `Y ⊆ I_F(P)`, add

```
I_F(P) ∩ (B ∪ Y)
```

to `F(Q)`. Repeat until no required set changes, stopping immediately if any output is empty. No transitions need be added for `Y = ∅`, since then `P = Q` and EVERY is tautological.

## Theorem

If the procedure stops on an empty output, no nonempty rule on `D` with winners in `J` can satisfy EVERY on the selected events. Otherwise, the stabilized `R_F` is the greatest such rule, ordered by pointwise set inclusion. This theorem applies to arbitrary fixed eligibility sets `J`; it does not assume JR's special structure.

## Proof

For a given event from `P` to `Q` with genuinely added set `Y`, an event set `X` that produces `Q` obeys `X \ B = Y`. Its EVERY antecedent is true exactly when `X ⊆ I_F(P)`. Such an event can exist only if `Y ⊆ I_F(P)`. When that holds, the largest possible triggering set is `X_max = I_F(P) ∩ (B ∪ Y)`. It is contained in each size-`k` committee in `R_F(P)`, so `|X_max| ≤ k`; it produces the same `Q` and is itself admissible. Every other triggering `X` is a subset of `X_max`. Thus all EVERY consequences of this transition together say exactly that every winner at `Q` must contain `X_max`.

Let `H` be any nonempty eligible rule satisfying EVERY. Initially `H(P) ⊆ R_F(P)` everywhere. If this remains true before a propagation, the intersection of `H(P)` contains `I_F(P)`. Hence, whenever the propagation adds `X_max` at `Q`, EVERY for `H` requires every `H(Q)` winner to contain it. The containment invariant continues to hold. If an `R_F(P)` becomes empty, it cannot contain the nonempty `H(P)`, so no such `H` exists.

Every strict update adds at least one candidate to a finite `F(P)`, so the procedure terminates. If it ends with no empty output, every applicable event has its maximal triggering set in the target's required set. Each smaller triggering set is therefore contained in every target winner. Thus `R_F` satisfies EVERY. The containment invariant shows every other eligible EVERY rule is included in it, proving greatestness. ∎

## Checks and limitations

The implementation compares explicit deletion using all book events with this compressed procedure on four complete anonymous JR domains; it also checks that both versions reject a deliberately inconsistent artificial eligibility family. Their surviving correspondences agree in those domains. [[claim:C-c673a8eac2da]]

Separately, exhaustive and sampled artificial eligibility families test the abstract propagation claim, including cases with no valid rule; these are algorithmic controls, not approval-election evidence. [[claim:C-5f7701779957]] [[claim:C-fc903db9d6b1]]

Failure on a restricted graph gives a valid impossibility for any larger domain containing the same profiles and events. Success on a restricted graph establishes only EVERY compatibility on that graph. In particular, no result here establishes SOME, a rule on all profile sizes, or novelty relative to existing fixed-point methods.

Reproduce from the workspace root with `python s5/analysis/core_propagation.py` and `python s5/analysis/validate_core_controls.py`.
