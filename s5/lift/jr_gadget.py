#!/usr/bin/env python3
"""Exhaust shared backgrounds for the persistent gadget's ballot pattern."""
import asyncio
import itertools
import json
import math
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/full-conflict')
sys.path.insert(0, 's5/analysis')
from check_full import explicit_closure, every_closure, sat_check, some_violations
from core_propagation import is_jr
import verify


async def main():
    gadget = json.loads(Path('s5/lift/minimized.json').read_text())
    ballots = [p[0] for p in gadget['profiles']]
    rows = []
    witnesses = []
    for m, max_bg in ((4, 6), (5, 4)):
        k = 2
        ws = verify.masks(m, k)
        for size in range(max_bg + 1):
            count = unsat = gaps = invariant_fail = 0
            total = math.comb((1 << m) + size - 1, size)
            for bg in tqdm(itertools.combinations_with_replacement(range(1 << m), size), total=total,
                           desc=f'gadget m{m} bg{size}'):
                profiles = [tuple([ballot] + list(bg)) for ballot in ballots]
                eligible = [{w for w in ws if is_jr(p, w, len(p), m, k)} for p in profiles]
                events = list(verify.events(profiles, m, k))
                every = every_closure(eligible, events)
                full, _ = explicit_closure(eligible, events)
                if count == 0:
                    assert all((w in eligible[i]) == verify.eligible(profile, w, m, k)
                               for i, profile in enumerate(profiles) for w in ws)
                    assert sat_check(eligible, ws, events, full)['sat'] == all(full)
                # Every varied ballot contains d, so committees containing d must
                # have identical JR status throughout the four profiles.
                invariant_fail += any(len({w in r for r in eligible}) > 1 for w in ws if w & 8)
                assert not invariant_fail
                count += 1
                gaps += bool(all(every) and some_violations(every, events))
                if not all(full):
                    unsat += 1
                    assert not sat_check(eligible, ws, events, full)['sat']
                    witnesses.append({'m': m, 'background': bg, 'eligible': [sorted(r) for r in eligible]})
                    break
            row = {'m': m, 'k': k, 'background_voters': size, 'backgrounds': count,
                   'every_some_gaps': gaps, 'combined_unsat': unsat, 'invariant_fail': invariant_fail}
            rows.append(row)
            print(row, flush=True)
            if unsat:
                break
    Path('s5/lift/jr-gadget-results.json').write_text(json.dumps({'rows': rows, 'witnesses': witnesses}, indent=2) + '\n')
    table = qualia.table('s5-persistent-gadget-jr', title='JR eligibility on persistent gadget profiles', replace_own=True)
    print('Table receipt:', await table.write(rows, row_ids=[f"m{r['m']}-t{r['background_voters']}" for r in rows]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
