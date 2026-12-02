#!/usr/bin/env python3
"""Bounded complete-downset checks, with runtime evidence and per-case logs."""
import asyncio
import json
import subprocess
from pathlib import Path

import qualia
from tqdm import tqdm

ROOT = Path('s5/session-30m/core-boundary')
BINARY = str(ROOT / 'downset')
OUT = ROOT / 'campaign-results.jsonl'
TASK = 'T-f45ef35d80e7'
# Each run checks complete labelled predecessor downsets. A case is one
# reproducibly sampled top with the specified number of approvals.
RUNS = [
    ('control-m-equals-k', 4, 2, 2, 1, 4, 1, 10),
    ('small-6-5-3', 6, 5, 3, 160, 17, 101, 25),
    ('n5-5-3', 5, 5, 3, 160, 17, 102, 25),
    ('n7-6-3', 7, 6, 3, 160, 17, 103, 25),
    ('n8-6-4', 8, 6, 4, 160, 17, 104, 25),
    ('n8-6-3', 8, 6, 3, 160, 17, 105, 25),
    ('n9-6-4', 9, 6, 4, 160, 17, 106, 25),
    ('n10-6-4', 10, 6, 4, 160, 17, 107, 25),
    ('n6-6-4', 6, 6, 4, 160, 17, 108, 25),
    ('n9-6-3', 9, 6, 3, 160, 17, 109, 25),
]


async def main():
    table = qualia.table('q13-full-core-boundary-20261202', title='EVERY-only core coverage on complete downsets')
    with OUT.open('w') as out:
        for label, n, m, k, cases, approvals, seed, seconds in tqdm(RUNS, desc='Downset families'):
            proc = subprocess.run([BINARY, *(str(x) for x in (n,m,k,cases,approvals,seed,seconds))],
                                  stdout=subprocess.PIPE, text=True, check=True, timeout=seconds+45)
            result = json.loads(proc.stdout)
            result.update(label=label, seed=seed)
            out.write(json.dumps(result, sort_keys=True) + '\n'); out.flush()
            row = {'n': n, 'm': m, 'k': k, 'profiles': result['profiles_checked'],
                   'scope': f"labelled complete downsets; top approvals={approvals}; completed={result['cases_complete']}; seed={seed}",
                   'status': result['status'], 'wall_seconds': float(result['wall_seconds'])}
            print(label, json.dumps(result, sort_keys=True), flush=True)
            print('Evidence receipt:', await table.write([row], row_ids=[TASK + ':' + label]), flush=True)
            if result['status'] == 'empty' or (result['status'] == 'coverage-failure' and m > k):
                break


if __name__ == '__main__':
    asyncio.run(main())
