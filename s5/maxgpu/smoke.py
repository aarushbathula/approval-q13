#!/usr/bin/env python3
"""Run the prior verified solver's literal CPU/GPU/SAT controls without overwriting its artifacts."""
import asyncio
import json
import sys
import time
from pathlib import Path

import qualia
import torch

sys.path.insert(0, 's5/creative/gpu-conflict')
import conflict_search as solver

OUT = Path('s5/maxgpu')
TASK = 'T-322c22368b96'

async def main():
    torch.set_num_threads(1)
    start = time.perf_counter()
    solver.OUT = OUT
    solver.smoke()
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    table = qualia.table('q13-maxgpu-search-20261202', title='Multi-GPU JR conflict search')
    row = dict(stage='smoke', backend='1gpu+cpu+sat', scope='real downset and planted controls', n=6, m=6, k=3, graphs=3, profiles=0, wall_seconds=float(elapsed), valid=True, status='passed')
    row['profiles'] = sum(len(json.loads((OUT / f'{name}.json').read_text())['profiles']) for name in ('real-smoke', 'artificial-sat', 'artificial-unsat'))
    print('Evidence receipt:', await table.write([row], row_ids=[f'{TASK}:smoke']), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
