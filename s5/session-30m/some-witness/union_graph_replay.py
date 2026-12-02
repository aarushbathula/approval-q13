#!/usr/bin/env python3
"""Test restricted-candidate exchange repairs on independently replayed graphs."""
import asyncio
import json
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/conflict')
from verify import replay

INPUTS = ['s5/conflict/targeted-7.json', 's5/conflict/targeted-23.json',
          's5/conflict/targeted-41.json', 's5/conflict/targeted-1500.json',
          's5/conflict/targeted-m7.json', 's5/conflict/bfs-7.json']
OUT = Path('s5/session-30m/some-witness/union-graph-results.json')


def represented(profile, committee):
    return sum(1 << i for i, ballot in enumerate(profile) if ballot & committee)


def analyze(path):
    data = json.loads(Path(path).read_text())
    profiles, _, survivors, events = replay(data)
    count = failed = 0
    first = None
    for source, target, voter, support in tqdm(events, desc=Path(path).stem, leave=False):
        target_core = (1 << data['m']) - 1
        for w in survivors[target]:
            target_core &= w
        for old in survivors[source]:
            if old & support != support:
                continue
            count += 1
            voters = represented(profiles[source], old)
            candidate_repairs = [w for w in survivors[target] if w & support == support and
                                 represented(profiles[target], w) & voters == voters]
            if not any(w & ~(old | target_core) == 0 for w in candidate_repairs):
                failed += 1
                if first is None:
                    first = {'source': profiles[source], 'target': profiles[target],
                             'voter': voter, 'support': support, 'old': old,
                             'target_core': target_core, 'candidate_repairs': candidate_repairs,
                             'target_winners': sorted(survivors[target])}
    return {'graph': Path(path).stem, 'n': data['n'], 'm': data['m'], 'k': data['k'],
            'profiles': len(profiles), 'events': len(events), 'source_witness_events': count,
            'union_repair_failures': failed, 'first_failure': first}


async def main():
    rows = []
    for path in INPUTS:
        row = analyze(path)
        rows.append(row)
        print(json.dumps(row), flush=True)
    OUT.write_text(json.dumps(rows, indent=2) + '\n')
    records = [{k: v for k, v in row.items() if k != 'first_failure'} for row in rows]
    table = qualia.table('s5-union-graph-repairs', title='Restricted-candidate repairs on selected graphs', replace_own=True)
    print('Evidence receipt:', await table.write(records, row_ids=[r['graph'] for r in records]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
