#!/usr/bin/env python3
"""Exhaust fixed background voter multisets for a four-profile pattern."""
import argparse
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/full-conflict')
sys.path.insert(0, 's5/analysis')
from check_full import explicit_closure, every_closure, sat_check, some_violations
from core_propagation import is_jr
import verify


def evaluate_background(background, m, k):
    profiles = [tuple([v] + list(background)) for v in (1, 2, 3, 5)]
    ws = verify.masks(m, k)
    eligible = [{w for w in ws if is_jr(p, w, len(p), m, k)} for p in profiles]
    events = list(verify.events(profiles, m, k))
    every = every_closure(eligible, events)
    full, deletions = explicit_closure(eligible, events)
    return profiles, ws, eligible, events, every, full, deletions


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-background', type=int, default=5)
    args = parser.parse_args()
    rows = []
    witnesses = []
    for m in (3, 4):
        for k in (2,):
            for size in range(args.max_background + 1):
                profiles_checked = unsat = some_gaps = every_empty = 0
                combinations = itertools.combinations_with_replacement(range(1 << m), size)
                total = __import__('math').comb((1 << m) + size - 1, size)
                for bg in tqdm(combinations, total=total, desc=f'JR m{m} k{k} background {size}'):
                    p, ws, eligible, events, every, full, deletions = evaluate_background(bg, m, k)
                    if profiles_checked == 0:
                        assert all((w in eligible[i]) == verify.eligible(profile, w, m, k)
                                   for i, profile in enumerate(p) for w in ws)
                        assert sat_check(eligible, ws, events, full)['sat'] == all(full)
                    assert all(w in eligible[b] for a, b, _, x in events
                               for w in eligible[a] if w & x == x)
                    profiles_checked += 1
                    every_empty += not all(every)
                    some_gaps += bool(all(every) and some_violations(every, events))
                    if not all(full):
                        unsat += 1
                        assert not sat_check(eligible, ws, events, full)['sat']
                        witnesses.append({'m': m, 'k': k, 'background': bg, 'profiles': p,
                                          'eligible': [sorted(x) for x in eligible],
                                          'events': events, 'deletions': deletions})
                        break
                row = {'m': m, 'k': k, 'background_voters': size, 'backgrounds': profiles_checked,
                       'empty_every': every_empty, 'every_some_gaps': some_gaps, 'combined_unsat': unsat}
                rows.append(row)
                print(row, flush=True)
                if unsat:
                    break
    Path('s5/lift/jr-background-results.json').write_text(json.dumps({'rows': rows, 'witnesses': witnesses}, indent=2) + '\n')
    table = qualia.table('s5-lift-jr-backgrounds', title='JR fixed-background gadget search', replace_own=True)
    receipt = await table.write(rows, row_ids=[f"m{row['m']}-k{row['k']}-t{row['background_voters']}" for row in rows])
    print('Table receipt:', receipt, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
