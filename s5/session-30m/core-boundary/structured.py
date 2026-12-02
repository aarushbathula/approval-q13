#!/usr/bin/env python3
"""Complete-downset searches around quota-singleton anchored profile tops."""
import asyncio
import json
import random
import subprocess
import time
from pathlib import Path
import qualia
from tqdm import tqdm

ROOT = Path('s5/session-30m/core-boundary')
TASK = 'T-f45ef35d80e7'


def build_top(n, m, k, seed):
    q = (n + k - 1) // k
    rng = random.Random(seed)
    # Each candidate gets q-1 singleton supporters; remaining ballots are
    # dense and forced to include one of those candidates.
    ballots = [1 << c for c in range(k) for _ in range(q - 1)]
    while len(ballots) < n:
        anchor = len(ballots) % k
        size = min(m, 4 if n in (8, 9) else 5)
        chosen = [anchor] + rng.sample([c for c in range(m) if c != anchor], size - 1)
        ballots.append(sum(1 << c for c in chosen))
    rng.shuffle(ballots)
    return ballots


async def main():
    configs = [(8,6,4),(9,6,3),(10,6,4),(7,6,3)]
    table = qualia.table('q13-full-core-boundary-20261202')
    with (ROOT / 'structured-results.jsonl').open('w') as out:
        for n,m,k in tqdm(configs, desc='Structured families'):
            for rep in range(5):
                seed = 1000 + 100*n + 10*k + rep
                top = build_top(n,m,k,seed)
                d = sum(x.bit_count() for x in top)
                assert d <= 20
                cmd = [str(ROOT/'downset'), *(str(x) for x in (n,m,k,1,d,seed,30)), '/dev/null', *(str(b) for b in top)]
                started = time.monotonic()
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=True)
                row = json.loads(proc.stdout)
                row.update(seed=seed, selected_top=top)
                out.write(json.dumps(row, sort_keys=True)+'\n'); out.flush()
                label = f'structured-n{n}-m{m}-k{k}-seed{seed}'
                record = {'n':n,'m':m,'k':k,'profiles':row['profiles_checked'],
                          'scope':f"labelled complete downset; singleton anchors; top approvals={d}; seed={seed}",
                          'status':row['status'],'wall_seconds':float(time.monotonic()-started)}
                print(label, json.dumps(row, sort_keys=True), flush=True)
                print('Evidence receipt:', await table.write([record], row_ids=[TASK+':'+label]), flush=True)
                if row['status'] != 'pass':
                    return

if __name__ == '__main__':
    asyncio.run(main())
