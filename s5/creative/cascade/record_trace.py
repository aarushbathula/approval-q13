#!/usr/bin/env python3
# Recover the saved trace as structured evidence without re-running the sweep.
import asyncio
import itertools
import json
from functools import reduce
from pathlib import Path

import qualia


def letters(mask):
    return ''.join(chr(97 + bit) for bit in range(6) if mask & (1 << bit)) or '-'


async def main():
    saved = json.loads(Path('s5/creative/cascade/cascade-results.json').read_text())
    trace = saved['cases'][0]['trace']
    records = []
    for event in trace:
        assert event['kind'] == 'some' and len(event['removed']) == 1
        before = event['source_before']
        removed = event['removed'][0]
        after = [w for w in before if w != removed]
        lost = [x for size in range(1, 4) for c in itertools.combinations(range(6), size)
                if (x := sum(1 << bit for bit in c)) & removed == x
                and not any(w & x == x for w in after)]
        records.append({'source_profile': '/'.join(event['source_profile']),
                        'target_profile': '/'.join(event['target_profile']),
                        'support': letters(event['support']), 'removed': letters(removed),
                        'source_winners_before': ','.join(map(letters, before)),
                        'source_winners_after': ','.join(map(letters, after)),
                        'source_intersection_before': letters(reduce(int.__and__, before)),
                        'source_intersection_after': letters(reduce(int.__and__, after)),
                        'lost_support_sets': ','.join(map(letters, lost)),
                        'target_winners': ','.join(map(letters, event['target_before']))})
    table = qualia.table('some-cascade-four-certificates', title='Four SOME deletion certificates', replace_own=True)
    print('Receipt:', await table.write(records, row_ids=[r['source_profile'] for r in records]), flush=True)
    print(json.dumps(records, indent=2), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
