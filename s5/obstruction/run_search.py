import asyncio
import sys
import re
import subprocess
from pathlib import Path
import qualia

CASES = [(6, 0, 1, 13, 102), (6, 1, 2, 13, 103),
         (7, 0, 1, 13, 104), (7, 1, 1, 13, 105), (7, 1, 2, 13, 106)]

async def main():
    table = qualia.table('candidate6-every-forced-search', title='Bounded EVERY-only forced-set searches')
    for m, book, depth, seconds, seed in CASES:
        command = ['s5/obstruction/force_search', '8', str(m), '4', str(book), str(depth), str(seconds), str(seed), '100000000']
        print('Running:', ' '.join(command), flush=True)
        p = subprocess.run(command, text=True, stdout=subprocess.PIPE, check=True)
        print(p.stdout, flush=True)
        if '--record' in sys.argv:
            output_path = Path(f's5/obstruction/search-m{m}-book{book}-d{depth}-seed{seed}.txt')
            with output_path.open('x') as output:
                output.write(p.stdout)
        summary = next(line for line in p.stdout.splitlines() if line.startswith('SUMMARY '))
        fields = dict(re.findall(r'(\w+)=(\d+)', summary))
        row = {key: int(fields[key]) for key in ('n', 'm', 'k', 'book', 'depth', 'seed', 'checked', 'narrowed', 'bestJ', 'bestR', 'calls')}
        row['obstruction'] = 'OBSTRUCTION' in p.stdout
        row['profile'] = next(line[5:] for line in p.stdout.splitlines() if line.startswith('BEST '))
        if '--record' in sys.argv:
            receipt = await table.write([row], row_ids=[f'm{m}-b{book}-d{depth}-seed{seed}'])
            print('Table receipt:', receipt, flush=True)

asyncio.run(main())
