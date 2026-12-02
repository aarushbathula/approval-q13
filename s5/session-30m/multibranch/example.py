#!/usr/bin/env python3
"""Reconstruct one example, verify all events and record its profile table."""
import argparse
import asyncio
import json
import sys
from pathlib import Path
from importlib import import_module

import qualia

sys.path.insert(0, '.')
branch = import_module('s5.session-30m.multibranch.search')
from check_full import valid_rule, some_violations, sat_check


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = json.loads(Path('s5/session-30m/multibranch/triples-864.json').read_text())['example']
    profiles = [tuple(p) for p in data['profiles']]
    m, k, x, y = data['m'], data['k'], data['x'], data['y']
    ws, allowed, ev, full, _, stats, every, _ = branch.inspect_graph(profiles, m, k)
    assert [sorted(s) for s in allowed] == data['jr_eligible']
    assert [sorted(s) for s in every] == data['every']
    assert [sorted(s) for s in full] == data['full']
    assert {15, 23, 30, 39, 46, 54} == set.intersection(*allowed)
    constant_rule = [set.intersection(*allowed) for _ in profiles]
    assert valid_rule(constant_rule, ev)
    assert any(a == 0 and b == 2 and support == x for a, b, _, support, _ in some_violations(every, ev))
    assert all(w & y == y for w in allowed[1]) and (x | y).bit_count() > k
    assert stats['sat'] and sat_check(allowed, ws, ev, full, assumptions=True)['sat']
    records = [{'profile': label, 'ballot_masks': ','.join(map(str, p)),
                'jr_committee_masks': ','.join(map(str, sorted(allowed[i]))),
                'every_committee_masks': ','.join(map(str, sorted(every[i]))),
                'combined_committee_masks': ','.join(map(str, sorted(full[i]))),
                'n': len(p), 'm': m, 'k': k, 'support_x': x, 'support_y': y}
               for i, (label, p) in enumerate(zip(('P', 'Q', 'T'), profiles))]
    print(json.dumps(records, indent=2), flush=True)
    if not args.record:
        return
    table = qualia.table('q13-multibranch-example-20261202', title='Shared-target JR example')
    print('table receipt:', await table.write(records, row_ids=['T-9119de2127f7:example-' + label for label in ('P','Q','T')]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
