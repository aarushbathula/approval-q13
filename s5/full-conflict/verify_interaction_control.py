#!/usr/bin/env python3
"""Standalone exhaustive check of a synthetic, non-JR SOME/EVERY obstruction."""
import asyncio
import itertools
import json
from pathlib import Path

import qualia

PROFILES = [(1,), (2,), (3,), (5,)]
ELIGIBLE = [{5, 6}, {5}, {5, 6}, {6}]
M, K = 3, 2


def all_subsets(values):
    values = sorted(values)
    return [{w for j, w in enumerate(values) if mask & (1 << j)}
            for mask in range(1, 1 << len(values))]


def events(profiles):
    result = []
    for a, p in enumerate(profiles):
        for b, q in enumerate(profiles):
            if a == b:
                continue
            for i in range(len(p)):
                if any(p[j] != q[j] for j in range(len(p)) if j != i):
                    continue
                for x in range(1, 1 << M):
                    if x.bit_count() <= K and p[i] | x == q[i] and p[i] != q[i]:
                        result.append((a, b, i, x))
    return result


def violations(rule, event_list):
    failures = []
    for a, b, i, x in event_list:
        before = [w for w in rule[a] if w & x == x]
        after = [w for w in rule[b] if w & x == x]
        if before and not after:
            failures.append(('SOME', a, b, i, x))
        if len(before) == len(rule[a]) and len(after) != len(rule[b]):
            failures.append(('EVERY', a, b, i, x))
    return failures


def check(indices):
    profiles = [PROFILES[i] for i in indices]
    eligible = [ELIGIBLE[i] for i in indices]
    es = events(profiles)
    counts = {'some': 0, 'every': 0, 'both': 0}
    witnesses = {}
    for rule in itertools.product(*(all_subsets(row) for row in eligible)):
        failed = {kind for kind, *_ in violations(rule, es)}
        for label, forbidden in [('some', {'SOME'}), ('every', {'EVERY'}), ('both', {'SOME', 'EVERY'})]:
            if not failed & forbidden:
                counts[label] += 1
                witnesses.setdefault(label, [sorted(row) for row in rule])
    return {'indices': list(indices), 'events': len(es), 'counts': counts, 'witnesses': witnesses}


async def main():
    whole = check(range(4))
    minimal = [check(indices) for indices in itertools.combinations(range(4), 3)]
    assert whole['counts']['some'] and whole['counts']['every'] and not whole['counts']['both']
    assert all(case['counts']['both'] for case in minimal)
    # A single voter approves b but its only eligible committee ac misses b.
    assert PROFILES[1][0] & 5 == 0
    result = {'profiles': PROFILES, 'eligibility': [sorted(row) for row in ELIGIBLE],
              'book_events': events(PROFILES), 'full': whole, 'each_single_profile_removed': minimal,
              'not_jr_witness': {'profile': 1, 'committee': 5}}
    Path('s5/full-conflict/interaction-verified.json').write_text(json.dumps(result, indent=2) + '\n')
    control = [f"events={whole['events']}", f"full_rule_counts={whole['counts']}",
               f"profile_deletions_both_counts={[case['counts']['both'] for case in minimal]}",
               'artificial eligibility is not JR at profile b, committee ac']
    print('\n'.join(control), flush=True)
    print(await qualia.add_evidence('control', description='Standalone direct exhaustive verification of profile-minimal artificial combined SOME/EVERY contradiction and its separate witnesses'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
