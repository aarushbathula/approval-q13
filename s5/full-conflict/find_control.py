#!/usr/bin/env python3
"""Find artificial eligibility with nonempty EVERY-only but empty combined closure."""
import asyncio
import itertools
import json
from pathlib import Path

import qualia
from check_full import explicit_closure, every_closure, sat_check
import verify


def some_only(allowed, events):
    current = [set(row) for row in allowed]
    while all(current):
        changed = False
        for a, b, _, x in events:
            bad = {w for w in current[a] if w & x == x and not any(v & x == x for v in current[b])}
            if bad:
                current[a].difference_update(bad)
                changed = True
                if not current[a]:
                    return current
        if not changed:
            break
    return current


async def main():
    m, k = 3, 2
    ws = verify.masks(m, k)
    universe = [(i,) for i in range(1 << m)]
    subsets = [{w for j, w in enumerate(ws) if bits & (1 << j)} for bits in range(1, 1 << len(ws))]
    count = 0
    found = None
    for length in [3, 4]:
        for profiles in itertools.combinations(universe, length):
            events = list(verify.events(profiles, m, k))
            if len(events) < 2:
                continue
            for assignment in itertools.product(subsets, repeat=length):
                count += 1
                every = every_closure(assignment, events)
                if not all(every):
                    continue
                full, deleted = explicit_closure(assignment, events)
                if not all(full) and all(some_only(assignment, events)):
                    sat = sat_check(assignment, ws, events, full)
                    assert not sat['sat']
                    found = {'profiles': profiles, 'eligible': [sorted(row) for row in assignment],
                             'every': [sorted(row) for row in every], 'full': [sorted(row) for row in full],
                             'deletions': deleted, 'events': len(events), 'searched': count, 'sat': sat['sat']}
                    break
            if found:
                break
        print(f'profiles_per_graph={length} checked={count} found={bool(found)}', flush=True)
        if found:
            break
    Path('s5/full-conflict/interaction-control.json').write_text(json.dumps(found, indent=2) + '\n')
    control_outcome = [f'searched={count}', f'found={bool(found)}']
    if found:
        control_outcome += [f'profiles={found["profiles"]}', f'eligible={found["eligible"]}',
                            f'every={found["every"]}', f'combined={found["full"]}']
    print(control_outcome, flush=True)
    print(await qualia.add_evidence('control_outcome', description='Exhaustive artificial-family search for a nonempty SOME-only and EVERY-only rule but no combined rule on a selected one-voter profile graph'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
