#!/usr/bin/env python3
"""Recover and independently replay saved EVERY-only square witnesses."""
import argparse
import asyncio
import json
import sys
from importlib import import_module
from pathlib import Path

import qualia

sys.path.insert(0, '.')
branch = import_module('s5.session-30m.multibranch.search')
from check_full import some_violations


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    rows = []
    for label in ('653', '864'):
        data = json.loads(Path(f's5/session-30m/multibranch/square-witness-{label}.json').read_text())
        ex = data['example']
        profiles = [tuple(p) for p in ex['profiles']]
        ws, allowed, ev, full, _, stats, every, _ = branch.inspect_graph(profiles, data['m'], data['k'])
        selected = [set(a) for a in ex['selected']]
        assert all(selected) and all(selected[i] <= allowed[i] for i in range(len(profiles)))
        assert all(not all(w & x == x for w in selected[a]) or all(w & x == x for w in selected[b]) for a, b, _, x in ev)
        selected_violations = len(some_violations(selected, ev))
        greatest_violations = len(some_violations(every, ev)) if all(every) else -1
        assert selected_violations and stats['sat']
        rows.append({'n':data['n'], 'm':data['m'], 'k':data['k'],
                     'selected_some_violations':selected_violations,
                     'greatest_some_violations':greatest_violations, 'full_sat':stats['sat']})
    print(json.dumps(rows), flush=True)
    if not args.record:
        return
    table = qualia.table('q13-every-subrules-20261202', title='EVERY-only square rule checks')
    print('table receipt:', await table.write(rows, row_ids=['T-9119de2127f7:subrule-653','T-9119de2127f7:subrule-864']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
