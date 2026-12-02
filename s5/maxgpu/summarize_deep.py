#!/usr/bin/env python3
"""Recover diagnostics from separately CPU-validated deeper witness files."""
import asyncio
import json
from pathlib import Path

import qualia
from tqdm import tqdm

from deep_search import make_tops

OUT = Path('s5/maxgpu')
TASK = 'T-322c22368b96'

async def main():
    records = []
    for approvals, count in ((15, 1), (16, 8), (17, 8), (18, 8), (19, 8)):
        summary_path = OUT / f'deep-{approvals:03d}-summary.json'
        tops = make_tops(approvals, count)
        if summary_path.exists():
            summary = json.loads(summary_path.read_text())
            results = summary['results']
            assert [r['top'] for r in results] == [list(t) for t in tops]
        else:
            results = []
            for index, top in enumerate(tops):
                receipt_path = OUT / f'deep-{approvals:03d}-{index:03d}.done.json'
                if receipt_path.exists():
                    receipt = json.loads(receipt_path.read_text())
                    assert receipt['top'] == list(top)
                    results.append(receipt)
        for result in tqdm(results, desc=f'Audit {approvals} approvals'):
            data = json.loads(Path(result['path']).read_text())
            assert data['sat'] and all(data['winners'])
            assert len(data['profiles']) == result['profiles'] and len(data['events']) == result['events']
            assert all(set(w) <= set(a) for w, a in zip(data['winners'], data['initial'], strict=True))
            heavy = sum(sum(bool(v & (1 << c)) for v in data['top']) >= 2 for c in range(6))
            assert heavy >= 5
            records.append(dict(case=result['label'], top=','.join(map(str, data['top'])),
                                approvals=approvals, heavy=heavy, profiles=result['profiles'], events=result['events'],
                                deletions=sum(len(a)-len(w) for a,w in zip(data['initial'], data['winners'], strict=True)),
                                nonempty=True))
    if not records:
        return
    table = qualia.table('q13-maxgpu-deep-20261202', title='Deep JR predecessor downset diagnostics')
    print('Evidence receipt:', await table.write(records, row_ids=[f"{TASK}:{r['case']}" for r in records]), flush=True)
    summary = {'graphs': len(records), 'profiles': sum(r['profiles'] for r in records),
               'events': sum(r['events'] for r in records), 'max_profiles': max(r['profiles'] for r in records),
               'heavy_counts': {str(x):sum(r['heavy'] == x for r in records) for x in (5,6)},
               'approvals_counts': {str(x):sum(r['approvals'] == x for r in records) for x in (15,16,17,18,19)}}
    (OUT / 'deep-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
