#!/usr/bin/env python3
"""Independent exhaustive correspondence replay of the minimized gadget."""
import asyncio
import itertools
import json
from pathlib import Path

import qualia


def powerset_nonempty(items):
    items = sorted(items)
    return [frozenset(items[i] for i in range(len(items)) if bits & (1 << i))
            for bits in range(1, 1 << len(items))]


def enumerate_events(profiles, m, k):
    return [(i, j, x) for i, p in enumerate(profiles) for j, q in enumerate(profiles)
            if i != j for x in range(1, 1 << m)
            if x.bit_count() <= k and p | x == q]


def verify_rule(rule, events, clause):
    for i, j, x in events:
        a = [w for w in rule[i] if w & x == x]
        b = [w for w in rule[j] if w & x == x]
        if clause in ('some', 'both') and a and not b:
            return False
        if clause in ('every', 'both') and len(a) == len(rule[i]) and len(b) != len(rule[j]):
            return False
    return True


def solutions(eligible, events, clause):
    return [rule for rule in itertools.product(*(powerset_nonempty(e) for e in eligible))
            if verify_rule(rule, events, clause)]


async def main():
    data = json.loads(Path('s5/lift/minimized.json').read_text())
    assert all(len(p) == 1 for p in data['profiles'])
    profiles = [p[0] for p in data['profiles']]
    eligible = [set(e) for e in data['eligible']]
    events = enumerate_events(profiles, data['m'], data['k'])
    assert sorted(events) == sorted((a, b, x) for a, b, _, x in data['events'])
    assert all(w in eligible[j] for i, j, x in events for w in eligible[i] if w & x == x)
    counts = {clause: len(solutions(eligible, events, clause)) for clause in ('some', 'every', 'both')}
    assert counts['some'] and counts['every'] and counts['both'] == 0
    deleted_counts = []
    for d in range(len(profiles)):
        subset = [i for i in range(len(profiles)) if i != d]
        subevents = enumerate_events([profiles[i] for i in subset], data['m'], data['k'])
        deleted_counts.append(len(solutions([eligible[i] for i in subset], subevents, 'both')))
    assert all(deleted_counts)
    assert any(not (profiles[i] & w) for i in range(len(profiles)) for w in eligible[i])
    evidence_summary = [f'profiles={profiles}', f'eligible={[sorted(x) for x in eligible]}',
                        f'events={len(events)}', f'counts={counts}', f'deletion_counts={deleted_counts}',
                        'event-wise persistence=pass', 'one-voter JR=fail']
    print('\n'.join(evidence_summary), flush=True)
    print(await qualia.add_evidence('evidence_summary', description='Independent exhaustive nonempty-correspondence replay of the persistent artificial gadget, its profile deletions and event-wise persistence'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
