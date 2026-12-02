#!/usr/bin/env python3
"""Verify the explicit k>=3 padding families for JR-constrained AV.

Each candidate and ballot is represented by a bit mask. Output is optional
computational support for the general, hand-proved family, not its proof.
"""
import asyncio
import itertools
import json
from pathlib import Path

import qualia
from tqdm import tqdm

OUT = Path('s5/session-30m/some-witness/score-family-results.json')


def winners(profile, m, k):
    n = len(profile)
    quota = (n + k - 1) // k
    feasible = []
    for group in itertools.combinations(range(m), k):
        committee = sum(1 << c for c in group)
        if all(sum(bool(ballot & (1 << c)) and not bool(ballot & committee)
                   for ballot in profile) < quota for c in range(m)):
            score = sum((ballot & committee).bit_count() for ballot in profile)
            feasible.append((committee, score))
    top = max(score for _, score in feasible)
    return sorted(w for w, score in feasible if score == top), top


def case(k, q, family):
    a, b, c, d = (1 << i for i in range(4))
    padding = [1 << j for j in range(4, k + 1)]
    if family == 'some':
        profile = [a] * q + [b | c | d] * (2 * q)
    else:
        profile = [a] * q + [b] * q + [c | d] * q
    for e in padding:
        profile.extend([e] * q)
    target = profile.copy()
    target[0] |= b
    old, old_score = winners(profile, k + 1, k)
    new, new_score = winners(target, k + 1, k)
    support = a | b
    some_failure = any(w & support == support for w in old) and not any(w & support == support for w in new)
    every_failure = all(w & support == support for w in old) and any(w & support != support for w in new)
    expected_winner = b | c | d | sum(padding)
    assert expected_winner in new
    if family == 'some':
        assert some_failure and new == [expected_winner]
    else:
        assert every_failure
    return {'family': family, 'k': k, 'quota': q, 'n': len(profile), 'm': k + 1,
            'source_winner_count': len(old), 'target_winner_count': len(new),
            'source_score': old_score, 'target_score': new_score,
            'some_violation': some_failure, 'every_violation': every_failure}


async def main():
    cases = list(itertools.product(range(3, 9), range(1, 5), ('some', 'every')))
    rows = [case(k, q, family) for k, q, family in tqdm(cases, desc='Padding cases')]
    OUT.write_text(json.dumps(rows, indent=2) + '\n')
    print(f'Verified {len(rows)} instances.', flush=True)
    table = qualia.table('s5-jr-av-padding', title='JR-constrained approval-score counterexample families', replace_own=True)
    print('Evidence receipt:', await table.write(rows, row_ids=[f"{r['family']}:{r['k']}:{r['quota']}" for r in rows]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
