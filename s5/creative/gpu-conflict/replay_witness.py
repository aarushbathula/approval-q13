#!/usr/bin/env python3
"""Independently consume a saved finite-domain witness with literal event checks."""
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia

sys.path.insert(0, 's5/conflict')
import verify
sys.path.insert(0, 's5/full-conflict')
from check_full import explicit_closure, sat_check, valid_rule


def literal_events(profiles, m, k):
    ids = {p: i for i, p in enumerate(profiles)}
    events = []
    for a, p in enumerate(profiles):
        for i, old in enumerate(p):
            # Enumerate target ballots, then every overlapping book support set.
            for new in range(1 << m):
                if new == old or old & new != old:
                    continue
                target = p[:i] + (new,) + p[i+1:]
                if target not in ids:
                    continue
                for x in range(1, 1 << m):
                    if x.bit_count() <= k and old | x == new:
                        events.append((a, ids[target], i, x))
    return events


async def main():
    replays_passed = []
    for filename in sys.argv[1:]:
        data = json.loads(Path(filename).read_text())
        profiles = [tuple(p) for p in data['profiles']]
        m, k = data['m'], data['k']
        committees = verify.masks(m, k)
        assert committees == data['committees']
        events = literal_events(profiles, m, k)
        assert len(events) == len(data['events']) and set(events) == set(map(tuple, data['events']))
        initial = [set(s) for s in data['initial']]
        if 'artificial' not in filename:
            eligible = [{w for w in committees if verify.eligible(p, w, m, k)} for p in profiles]
            assert initial == eligible
        closure, _ = explicit_closure(initial, events)
        assert bool(all(closure)) == data['sat']
        if data['sat']:
            winners = [set(s) for s in data['winners']]
            assert winners == closure and valid_rule(winners, events)
        if 'smoke' in filename or 'artificial' in filename:
            assert sat_check(initial, committees, events)['sat'] == data['sat']
        print(f'{filename}: independent replay passed; profiles={len(profiles)}, events={len(events)}, sat={data["sat"]}', flush=True)
        replays_passed.append(filename)
    print('Evidence receipt:', await qualia.add_evidence('replays_passed', description='Saved witnesses consumed by independent literal event, group-JR and CPU fixed-point replay'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
