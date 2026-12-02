#!/usr/bin/env python3
"""Recover per-graph diagnostics from validated campaign witness files."""
import asyncio
import json
from pathlib import Path

import qualia

from search import search_tops

OUT = Path('s5/maxgpu')
TASK = 'T-322c22368b96'

async def main():
    tops = search_tops()
    records = []
    for start in range(0, len(tops), 8):
        summary_path = OUT / f'search-{start:03d}-summary.json'
        assert summary_path.exists(), summary_path
        summary = json.loads(summary_path.read_text())
        expected = tops[start:start+8]
        assert [r['top'] for r in summary['results']] == [list(t) for t in expected]
        for result in summary['results']:
            data = json.loads(Path(result['path']).read_text())
            assert data['sat'] and all(data['winners'])
            assert len(data['profiles']) == result['profiles']
            assert len(data['events']) == result['events']
            assert all(set(w) <= set(a) for w, a in zip(data['winners'], data['initial'], strict=True))
            heavy = sum(sum(bool(v & (1 << c)) for v in data['top']) >= 2 for c in range(6))
            assert heavy >= 4
            deletions = sum(len(a)-len(w) for a, w in zip(data['initial'], data['winners'], strict=True))
            records.append(dict(case=result['label'], top=','.join(map(str, data['top'])),
                                approvals=sum(v.bit_count() for v in data['top']), heavy=heavy,
                                profiles=result['profiles'], events=result['events'],
                                deletions=deletions, nonempty=True))
    table = qualia.table('q13-maxgpu-graph-diagnostics-20261202', title='Targeted JR downset diagnostics')
    receipt = await table.write(records, row_ids=[f"{TASK}:{r['case']}" for r in records])
    print('Evidence receipt:', receipt, flush=True)
    summary = dict(graphs=len(records), profile_occurrences=sum(r['profiles'] for r in records),
                   event_occurrences=sum(r['events'] for r in records),
                   deleted_committee_occurrences=sum(r['deletions'] for r in records),
                   graphs_with_deletions=sum(r['deletions'] > 0 for r in records),
                   approval_counts={str(x):sum(r['approvals'] == x for r in records) for x in (12, 13, 14)},
                   heavy_counts={str(x):sum(r['heavy'] == x for r in records) for x in (4, 5, 6)})
    (OUT / 'campaign-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
