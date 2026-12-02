#!/usr/bin/env python3
"""Search artificial eligibility families respecting event-wise persistence."""
import argparse
import asyncio
import itertools
import json
import random
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/full-conflict')
from check_full import every_closure, explicit_closure, sat_check
from find_control import some_only
import verify


def persists(allowed, events):
    return all(w in allowed[b] for a, b, _, x in events
               for w in allowed[a] if w & x == x)


def close_persistence(allowed, events, profiles):
    result = [set(row) for row in allowed]
    ordered = sorted(events, key=lambda event: sum(b.bit_count() for b in profiles[event[0]]))
    for a, b, _, x in ordered:
        result[b].update(w for w in result[a] if w & x == x)
    assert persists(result, events)
    return result


def inspect(profiles, allowed, m, k):
    events = list(verify.events(profiles, m, k))
    if not persists(allowed, events):
        return None
    every = every_closure(allowed, events)
    if not all(every) or not all(some_only(allowed, events)):
        return None
    full, deleted = explicit_closure(allowed, events)
    if all(full):
        return None
    ws = verify.masks(m, k)
    assert not sat_check(allowed, ws, events, full)['sat']
    return {'m': m, 'k': k, 'profiles': profiles,
            'eligible': [sorted(s) for s in allowed],
            'events': events, 'deletions': deleted}


def exhaustive_m3():
    m, k = 3, 2
    ws = verify.masks(m, k)
    subsets = [{w for j, w in enumerate(ws) if bitmask & (1 << j)}
               for bitmask in range(1, 1 << len(ws))]
    examined = persistent = 0
    for size in range(2, 5):
        combos = list(itertools.combinations([(x,) for x in range(8)], size))
        for profiles in tqdm(combos, desc=f'exhaustive {size} profiles'):
            events = list(verify.events(profiles, m, k))
            if not events:
                continue
            for assignment in itertools.product(subsets, repeat=size):
                examined += 1
                if not persists(assignment, events):
                    continue
                persistent += 1
                result = inspect(profiles, assignment, m, k)
                if result:
                    return result, examined, persistent
    return None, examined, persistent


def random_search(trials, seed):
    rng = random.Random(seed)
    cases = [(1, 4, 2), (1, 5, 2), (1, 5, 3), (2, 4, 2)]
    records = []
    for n, m, k in cases:
        ws = verify.masks(m, k)
        universe = list(itertools.product(range(1 << m), repeat=n))
        checked = 0
        for trial in tqdm(range(trials), desc=f'random n{n} m{m} k{k}'):
            profiles = rng.sample(universe, min(len(universe), rng.randint(4, 12)))
            initial = []
            for _ in profiles:
                p = rng.choice([0.15, 0.3, 0.5, 0.8])
                row = {w for w in ws if rng.random() < p}
                initial.append(row or {rng.choice(ws)})
            events = list(verify.events(profiles, m, k))
            allowed = close_persistence(initial, events, profiles)
            checked += 1
            result = inspect(profiles, allowed, m, k)
            if result:
                records.append({'n': n, 'm': m, 'k': k, 'trials': checked, 'found': True})
                return result, records
        records.append({'n': n, 'm': m, 'k': k, 'trials': checked, 'found': False})
    return None, records


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trials', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=42917)
    args = parser.parse_args()
    old_profiles = [(1,), (2,), (3,), (5,)]
    old_allowed = [{5, 6}, {5}, {5, 6}, {6}]
    old_events = list(verify.events(old_profiles, 3, 2))
    assert not persists(old_allowed, old_events)
    assert not all(explicit_closure(old_allowed, old_events)[0])
    all_allowed = [set(verify.masks(3, 2)) for _ in old_profiles]
    assert persists(all_allowed, old_events) and all(explicit_closure(all_allowed, old_events)[0])
    found, examined, persistent = exhaustive_m3()
    records = [{'n': 1, 'm': 3, 'k': 2, 'trials': examined, 'found': bool(found),
                'search': 'exhaustive 2-4 profiles', 'persistent_families': persistent}]
    if not found:
        found, more = random_search(args.trials, args.seed)
        records += [dict(row, search='seeded random', persistent_families=row['trials']) for row in more]
    payload = {'seed': args.seed, 'records': records, 'witness': found}
    Path('s5/lift/search-results.json').write_text(json.dumps(payload, indent=2) + '\n')
    table = qualia.table('s5-persistent-interaction-search', title='Persistence-constrained interaction search', replace_own=True)
    receipt = await table.write(records, row_ids=[f"{row['search']}-n{row['n']}-m{row['m']}-k{row['k']}" for row in records])
    print('Table receipt:', receipt, flush=True)
    print(json.dumps(payload, indent=2), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
