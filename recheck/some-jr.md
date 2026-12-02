# The all-JR rule satisfies SOME (2019 and book versions)

Let W satisfy JR at A, let X be nonempty with X ⊆ W, and let A' replace A_i by A_i ∪ X. Voter i approves a member of W at A'. Every other ballot is unchanged. So the voters approving no member of W at A' are a subset of those at A, with the same ballots. For any candidate c, the number of them approving c has not increased, so it is still below n/k. Hence W satisfies JR at A' and contains X. Disjointness of X and A_i is not used. ∎

This says nothing about EVERY, or about rules smaller than all-JR. Small-case check: `some_jr.py`, `some_jr.log`. No novelty claim; see Dong and J. Peters (2605.04612, Definition 8).
