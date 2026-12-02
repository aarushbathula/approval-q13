#!/usr/bin/env python3
"""Build and run exact EVERY-only fixed-point comparisons on finite domains."""
import asyncio
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from tqdm import tqdm
import qualia

DOMAINS = [(2, 4, 2), (3, 4, 3), (4, 4, 2), (5, 4, 3), (3, 5, 3), (4, 5, 3), (3, 6, 3)]
SOURCE = 's5/constructive/every_fixed.cpp'

async def main():
    results = []
    with TemporaryDirectory() as temp:
        binary = str(Path(temp) / 'every_fixed')
        subprocess.run(['g++', '-O3', '-std=c++17', SOURCE, '-o', binary], check=True)
        for n, m, k in tqdm(DOMAINS, desc='EVERY-only domains'):
            run = subprocess.run([binary, str(n), str(m), str(k)], check=True, text=True, stdout=subprocess.PIPE)
            result = json.loads(run.stdout)
            results.append(result)
            print(result, flush=True)
    Path('s5/constructive/every_fixed_results.json').write_text(json.dumps(results, indent=2) + '\n')
    rows = [{'domain': f"{r['n']}-{r['m']}-{r['k']}", 'n': r['n'], 'm': r['m'], 'k': r['k'],
             'profiles': r['profiles'], 'passes': r['passes'], 'deletions': r['deletions'],
             'empty': r['empty'], 'events_checked': r['events_checked'],
             'some_violations': r['some_violations'], 'lost_witnesses': r['lost_witnesses']} for r in results]
    table = qualia.table('s5-jr-every-persistence', title='Persistence after EVERY-only closure', replace_own=True)
    print(await table.write(rows, row_ids=[r['domain'] for r in rows]), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
