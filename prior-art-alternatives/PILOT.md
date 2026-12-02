# Priceability + Pareto optimality: exact finite pilot

**Date:** 30 November 2026 (Europe/London). This is a bounded attempt at the [Peters–Skowron question](https://arxiv.org/abs/1911.11747), following the [prior-art review](REVIEW.md). It found **no counterexample** in three complete finite domains. It does not establish existence for arbitrary numbers of voters, candidates, or seats. No novelty claim is made.

## Question and domain

Voter `i` approves ballot `A_i`; a size-`k` committee `W` gives her utility `|A_i ∩ W|`. Pareto optimality means no other size-`k` committee weakly improves every utility and strictly improves one. Priceability is exactly the payment feasibility predicate used in the existing [exact checker](../verify/common.hpp): a common positive budget `b`; nonnegative payments only from voters to approved winners; each winner receives 1; each voter spends at most `b`; supporters of any loser have total unspent budget at most 1. The program checks **every** Pareto-optimal committee, not just the first one found.

The search includes empty voter ballots and all **covered** profiles, meaning each candidate has at least one approver. Coverage is a substantive restriction: the unrestricted question has trivial failures if fewer than `k` candidates have any support. Voters are anonymous for this existential question, so enumerating sorted ballot multisets is complete; candidate labels are retained. There are `C(2^m+n-1,n)` voter multisets before the coverage filter.

## Results

| `(n,m,k)` | All voter multisets | Covered multisets | PO committees checked by exact LP | Priceable PO committees | Minimum per covered profile | Result |
|---|---:|---:|---:|---:|---:|---|
| `(3,6,3)` | 45,760 | 19,973 | 96,540 | 81,520 | 1 | No counterexample |
| `(4,6,2)` | 766,480 | 504,356 | 2,046,225 | 1,861,830 | 1 | No counterexample |
| `(4,6,3)` | 766,480 | 504,356 | 2,514,240 | 2,419,440 | 1 | No counterexample |

The last two rows extend the earlier project's complete covered `(4,5,2)` check to six candidates and two committee sizes. Each row is complete for the stated labelled-candidate domain up to voter permutation. `minimum per covered profile = 1` means some covered profiles have exactly one jointly acceptable committee, so the check is nonvacuous. Raw outputs: [3-6-3.log](3-6-3.log), [4-6-2.log](4-6-2.log), [4-6-3.log](4-6-3.log).

## Reproduction and limits

Compile from project root:

```sh
clang++ -O3 -std=c++17 prior-art-alternatives/price_pilot.cpp -o prior-art-alternatives/price_pilot
prior-art-alternatives/price_pilot 3 6 3
prior-art-alternatives/price_pilot 4 6 2
prior-art-alternatives/price_pilot 4 6 3
```

The [pilot source](price_pilot.cpp) uses the existing rational simplex and exact Pareto comparisons from `verify/common.hpp`. Every feasible LP returns a rational payment system checked by `price_valid`. No floating feasibility decisions or solver tolerances are used. The three logged runs exited successfully, with no reported overflow or pivot limit. The combined solver time recorded in the logs is about 129 seconds. No independent implementation was run for these new cells; confidence in the LP routine draws on the project's [earlier independent verification](../verify/REPORT.md), which compared 145,394 committee checks and replayed rational witnesses. This pilot does not retain a payment certificate for every profile, and an LP infeasibility is not saved as a Farkas certificate.

The observed finite pattern does not distinguish a general existence theorem from a counterexample at larger dimensions. A next search should use a different method, such as adversarial profile synthesis or structural reductions, rather than merely increasing uniform random samples. Any claimed new finite boundary needs a dated literature check against the prior-art ledger.
