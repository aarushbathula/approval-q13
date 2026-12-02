#!/usr/bin/env python3
"""Independently replay saved JR graphs and check voter-preserving SOME witnesses."""
import asyncio
import json
import sys
from pathlib import Path

from tqdm import tqdm
import qualia

sys.path.insert(0, 's5/conflict')
from verify import replay

INPUTS = ['s5/conflict/targeted-7.json', 's5/conflict/targeted-23.json',
          's5/conflict/targeted-41.json', 's5/conflict/targeted-1500.json',
          's5/conflict/targeted-m7.json', 's5/conflict/bfs-7.json']
OUT = Path('s5/session-30m/some-witness')


def represented(profile, committee):
    return sum(1 << i for i, ballot in enumerate(profile) if ballot & committee)


def check(path):
    data = json.loads(Path(path).read_text())
    profiles, _, survivors, event_list = replay(data)
    total = coverage_fail = some_fail = 0
    first_failure = None
    for source, target, voter, support in tqdm(event_list, desc=Path(path).stem, leave=False):
        target_candidates = [w for w in survivors[target] if w & support == support]
        for old in survivors[source]:
            if old & support != support:
                continue
            total += 1
            if not target_candidates:
                some_fail += 1
            old_voters = represented(profiles[source], old)
            if not any(represented(profiles[target], w) & old_voters == old_voters
                       for w in target_candidates):
                coverage_fail += 1
                if first_failure is None:
                    first_failure = {'source': profiles[source], 'target': profiles[target],
                                     'voter': voter, 'support': support, 'source_winner': old,
                                     'target_winners': sorted(survivors[target])}
    return {'graph': Path(path).stem, 'n': data['n'], 'm': data['m'], 'k': data['k'],
            'profiles': len(profiles), 'events': len(event_list), 'source_witness_events': total,
            'some_failures': some_fail, 'coverage_failures': coverage_fail,
            'first_failure': first_failure}


async def main():
    results = []
    for path in INPUTS:
        row = check(path)
        results.append(row)
        print(json.dumps(row), flush=True)
    (OUT / 'graph-coverage-results.json').write_text(json.dumps(results, indent=2) + '\n')
    records = [{k: v for k, v in row.items() if k != 'first_failure'} for row in results]
    receipt = await qualia.table('s5-some-graph-coverage', title='Replacement witnesses on saved profile graphs', replace_own=True).write(records, row_ids=[r['graph'] for r in records])
    print('Evidence receipt:', receipt, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
