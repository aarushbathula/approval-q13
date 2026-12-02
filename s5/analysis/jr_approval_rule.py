"""Find a book-support-monotonicity violation for JR-constrained AV.

A rule returns all JR committees maximizing total approval score. Search uses
complete anonymous ballot multisets and exact integer arithmetic.
"""
import asyncio
import itertools

import qualia
from core_propagation import domain


def winners(profile, allowed):
    scores = {w: sum((b & w).bit_count() for b in profile) for w in allowed}
    optimum = max(scores.values())
    return {w for w, score in scores.items() if score == optimum}


def find_violation(n, m, k):
    profiles, _, initial, edges = domain(n, m, k)
    results = [winners(p, choices) for p, choices in zip(profiles, initial)]
    for source, target, ballot, added in edges:
        for x in range(1, 1 << m):
            if x.bit_count() > k or (x & ~ballot) != added:
                continue
            before = results[source]
            after = results[target]
            if all(w & x == x for w in before) and any(w & x != x for w in after):
                return profiles[source], profiles[target], x, before, after, 'EVERY'
            if any(w & x == x for w in before) and not any(w & x == x for w in after):
                return profiles[source], profiles[target], x, before, after, 'SOME'
    return None


def format_mask(mask, m):
    return ''.join(chr(ord('a') + i) for i in range(m) if mask & (1 << i)) or '∅'


async def main():
    for n, m, k in [(2, 3, 2), (3, 3, 2), (4, 3, 2), (3, 4, 2), (4, 4, 2), (3, 4, 3), (4, 4, 3)]:
        result = find_violation(n, m, k)
        print(f'Checked n={n} m={m} k={k}: {"violation" if result else "no violation"}', flush=True)
        if result:
            before, after, x, source_winners, target_winners, clause = result
            counterexample = [f'n={n}, m={m}, k={k}, clause={clause}',
                              'Before: ' + ', '.join(format_mask(b, m) for b in before),
                              'After: ' + ', '.join(format_mask(b, m) for b in after),
                              'Support set: ' + format_mask(x, m),
                              'Before winners: ' + ', '.join(sorted(format_mask(w, m) for w in source_winners)),
                              'After winners: ' + ', '.join(sorted(format_mask(w, m) for w in target_winners))]
            print('\n'.join(counterexample), flush=True)
            print(await qualia.add_evidence('counterexample', description='Exact counterexample to maximizing approval score over all JR committees; the support set is added to one ballot under the book definition'))
            break


if __name__ == '__main__':
    asyncio.run(main())
