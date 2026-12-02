#!/usr/bin/env python3
"""Replay shared-target JR examples after removing each square's lower vertex."""
import argparse
import asyncio
import json
import sys
import time
from importlib import import_module
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, '.')
branch = import_module('s5.session-30m.multibranch.search')
from check_full import some_violations, sat_check

TASK = 'T-9119de2127f7'
ROOT = Path('s5/session-30m/multibranch')


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = json.loads((ROOT / 'direct-some-864.json').read_text())
    start = time.monotonic()
    rows = []
    example = None
    for i, sample in enumerate(tqdm(data['samples'], desc='three-profile checks')):
        profiles = [tuple(sample['profiles'][j]) for j in (1, 2, 3)]
        x, y, m, k = sample['x'], sample['y'], data['m'], data['k']
        ws, allowed, ev, full, deleted, stats, every, _ = branch.inspect_graph(profiles, m, k)
        assert (0, 2, 1, x) in ev and (1, 2, 0, y) in ev
        violations = some_violations(every, ev)
        assert all(every) and stats['sat']
        assert any(a == 0 and b == 2 and z == x for a, b, _, z, _ in violations)
        assert any(w & x == x for w in every[0]) and not any(w & x == x for w in full[0])
        sat_check(allowed, ws, ev, full, assumptions=True)
        rows.append({'sample': i, 'n': len(profiles[0]), 'm': m, 'k': k,
                     'full_sat': stats['sat'], 'every_some_violations': len(violations),
                     'some_deletions': deleted['some'],
                     'eligible_source_x': sum(w & x == x for w in allowed[0]),
                     'every_source_x': sum(w & x == x for w in every[0]),
                     'full_source_x': sum(w & x == x for w in full[0])})
        if example is None:
            example = {'n':len(profiles[0]), 'm':m, 'k':k, 'profiles':profiles,
                       'x':x, 'y':y, 'committees':ws, 'jr_eligible':[sorted(a) for a in allowed],
                       'events':ev, 'every':[sorted(a) for a in every], 'full':[sorted(a) for a in full],
                       'some_violations':violations, 'sat':stats, 'deletions':deleted}
    elapsed = float(time.monotonic() - start)
    result = {'method':'triple-replay', 'n':data['n'], 'm':data['m'], 'k':data['k'],
              'scope':'sampled direct-conflict squares with lower vertex removed',
              'status':'all_sat_every_some_violations', 'cases':len(rows), 'wall_seconds':elapsed,
              'example':example}
    (ROOT / 'triples-864.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'example'}), flush=True)
    if not args.record:
        return
    table = qualia.table('q13-multibranch-20261202', title='Multi-branch JR graph search')
    fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
    print('summary receipt:', await table.write([{key:result[key] for key in fields}],
                                                row_ids=[f'{TASK}:triples-864']), flush=True)
    details = qualia.table('q13-multibranch-triples-20261202', title='Shared-target JR triple checks')
    print('details receipt:', await details.write(rows, row_ids=[f'{TASK}:triple-{i}' for i in range(len(rows))]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
