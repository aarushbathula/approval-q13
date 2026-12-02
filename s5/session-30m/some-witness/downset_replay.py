#!/usr/bin/env python3
"""Independently verify the full-downset coverage counterexample.

Uses voter-group JR, literal enumeration of book support sets, and iterative
EVERY deletion instead of the separate forward/core implementation.
"""
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia

sys.path.insert(0, 's5/conflict')
from verify import eligible, events, masks
sys.path.insert(0, 's5/full-conflict')
from check_full import every_closure

TOP = (2, 9, 18, 2, 12, 16)
SOURCE = (2, 8, 18, 0, 4, 16)  # b,d,be,empty,c,e
TARGET = (2, 8, 18, 2, 4, 16)  # b,d,be,b,c,e
N, M, K = 6, 5, 3
OLD, SUPPORT = 14, 2  # bcd; b
OUT = Path('s5/session-30m/some-witness/downset-replay-results.json')


def subsets(mask):
    return [part for part in range(1 << M) if part & mask == part]


def run():
    profiles = list(itertools.product(*(subsets(b) for b in TOP)))
    committees = masks(M, K)
    all_events = list(events(profiles, M, K))
    initial = [{w for w in committees if eligible(p, w, M, K)} for p in profiles]
    result = every_closure(initial, all_events)
    assert all(result)
    source, target = profiles.index(SOURCE), profiles.index(TARGET)
    assert OLD in result[source]
    assert (source, target, 3, SUPPORT) in all_events
    assert result[target] == {19, 22, 26}  # abe, bce, bde
    voters = [i for i in range(N) if SOURCE[i] & OLD]
    repairs = [w for w in result[target] if w & SUPPORT == SUPPORT and
               all(TARGET[i] & w for i in voters)]
    assert not repairs
    some_bad = coverage_bad = 0
    for a, b, _, x in all_events:
        for w in result[a]:
            if w & x != x:
                continue
            candidates = [v for v in result[b] if v & x == x]
            some_bad += not candidates
            voters = [i for i in range(N) if profiles[a][i] & w]
            coverage_bad += not any(all(profiles[b][i] & v for i in voters) for v in candidates)
    assert some_bad == 0 and coverage_bad > 0
    return {'profiles': len(profiles), 'literal_events': len(all_events),
            'some_failures': some_bad, 'coverage_failures': coverage_bad,
            'source_winner_survives': OLD in result[source],
            'target_winner_count': len(result[target]), 'witness_coverage_repairs': len(repairs),
            'all_nonempty': all(bool(row) for row in result)}


async def main():
    row = run()
    OUT.write_text(json.dumps(row, indent=2) + '\n')
    print(json.dumps(row), flush=True)
    table = qualia.table('s5-downset-independent-replay', title='Independent literal replay of the full predecessor downset', replace_own=True)
    print('Evidence receipt:', await table.write([row], row_ids=['literal-replay']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
