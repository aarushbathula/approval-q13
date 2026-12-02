#!/usr/bin/env python3
"""Recover diagnostics from saved directed-search and extension artifacts."""
import argparse
import asyncio
import json
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/conflict')
from verify import eligible, events, masks

TASK = 'T-9119de2127f7'
ROOT = Path('s5/session-30m/multibranch')


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    direct = json.loads((ROOT / 'direct-some-864.json').read_text())
    extension = json.loads((ROOT / 'extension-864.json').read_text())
    all_witnesses = cut_witnesses = removed_at_source = every_nonempty = compatible = 0
    for sample in tqdm(direct['samples'], desc='verify represented cut'):
        profiles = [tuple(p) for p in sample['profiles']]
        m, k, x, y = direct['m'], direct['k'], sample['x'], sample['y']
        allowed = [{w for w in masks(m, k) if eligible(p, w, m, k)} for p in profiles]
        assert [sorted(a) for a in allowed] == sample['allowed']
        assert (1, 3, 1, x) in events(profiles, m, k)
        assert (2, 3, 0, y) in events(profiles, m, k)
        assert (x | y).bit_count() > k and all(w & y == y for w in allowed[2])
        witnesses = [w for w in allowed[1] if w & x == x]
        assert witnesses
        for w in witnesses:
            all_witnesses += 1
            assert not eligible(profiles[2], w, m, k)
            assert eligible(profiles[3], w, m, k)
            assert not profiles[2][0] & w and profiles[3][0] & w
            assert (profiles[3][0] & ~profiles[2][0]) & y & w
            cut_witnesses += 1
        every_nonempty += int(all(sample['every']))
        removed_at_source += int(not any(w & x == x for w in sample['every'][1]))
        compatible += int(sample['sat'])
    assert extension['cases'] == len(direct['samples'])
    record = {'samples': len(direct['samples']), 'initial_source_witnesses': all_witnesses,
              'witnesses_passing_represented_cut': cut_witnesses,
              'squares_with_nonempty_every': every_nonempty,
              'squares_every_removed_source_x': removed_at_source,
              'squares_full_sat': compatible,
              'extensions_predecessors_checked': extension['predecessors_checked'],
              'extensions_nonzero_partial_forcing': extension['cases_nonzero_forced'],
              'extensions_all_x_forced': extension['cases_full_x_forced']}
    (ROOT / 'diagnostics-864.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record), flush=True)
    if not args.record:
        return
    table = qualia.table('q13-multibranch-diagnostics-20261202', title='Direct conflict diagnostics')
    print('table receipt:', await table.write([record], row_ids=[f'{TASK}:direct-diagnostics-864']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
