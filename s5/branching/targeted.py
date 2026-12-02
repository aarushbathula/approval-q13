#!/usr/bin/env python3
"""Embed the known JR EVERY failure into reconvergent eight-profile graphs."""
import argparse
import asyncio
import itertools
import json
import time
from pathlib import Path

import qualia
from tqdm import tqdm

from branch_search import TASK, SCOPE, check_graph, minimized, profiles_from_states
from check_full import every_closure, some_violations


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    start = time.monotonic()
    # x=1,c=2,y=4,u=8,v=16,w=32; voter c changes to c+x+y.
    bg = (1, 2, 4, 12, 20, 36)
    additions = [s for s in range(1, 64) if not s & 1 and s.bit_count() <= 4]
    records = []
    witness = None
    pairs = itertools.product((8, 16, 32), additions)
    count = min(args.limit, 3*len(additions)) if args.limit else 3*len(additions)
    for extra, addition in tqdm(itertools.islice(pairs, count), total=count, desc='anchored JR graphs'):
        profiles = profiles_from_states((2, 7, 2 | extra, 7 | extra), (1, 1 | addition), bg)
        ws, allowed, ev, full, deletions, stats = check_graph(profiles, 6, 4)
        assert (0, 2, 0, 5) in ev
        assert all(w & 5 == 5 for w in allowed[0])
        assert any(w & 5 != 5 for w in allowed[2])
        every = every_closure(allowed, ev)
        every_deletions = sum(len(a)-len(b) for a, b in zip(allowed, every))
        violations = len(some_violations(every, ev)) if all(every) else None
        competing = False
        if all(every):
            for source in range(len(profiles)):
                some = [(b, x) for a, b, _, x in ev if a == source and any(w & x == x for w in every[a])]
                if any(b != d and (x | y).bit_count() > 4 for (b, x), (d, y) in itertools.combinations(some, 2)):
                    competing = True; break
        records.append({'branch_extra':extra, 'second_addition':addition, 'sat':stats['sat'],
                        'every_deletions':every_deletions, 'every_some_violations':violations,
                        'full_some_deletions':deletions['some'], 'competing_some':competing})
        if not stats['sat']:
            witness = minimized(profiles, 6, 4)
            assert not check_graph(witness, 6, 4)[-1]['sat']
            print('minimized witness:', witness, flush=True)
            break
    elapsed = float(time.monotonic()-start)
    diagnostics = [f"graphs={len(records)}", f"expected={3*len(additions)}",
                   f"sat={sum(r['sat'] for r in records)}",
                   f"graphs_every_deletions={sum(r['every_deletions'] > 0 for r in records)}",
                   f"graphs_some_violations={sum((r['every_some_violations'] or 0) > 0 for r in records)}",
                   f"graphs_full_some_deletions={sum(r['full_some_deletions'] > 0 for r in records)}",
                   f"graphs_competing_some={sum(r['competing_some'] for r in records)}"]
    path = 's5/branching/targeted-864.json' if args.limit is None else 's5/branching/targeted-smoke.json'
    Path(path).write_text(json.dumps({'records':records, 'diagnostics':diagnostics, 'witness':witness}, indent=2) + '\n')
    print(diagnostics, flush=True)
    if not args.record:
        return
    assert args.limit is None, 'record only the full planned family'
    receipt = await qualia.add_evidence('diagnostics', description='Diagnostics over real-JR branching graphs anchored on a known EVERY failure; graph-level counts')
    print('diagnostic receipt:', receipt, flush=True)
    row = {'method':'anchored-exhaustive', 'n':8, 'm':6, 'k':4,
           'scope':SCOPE + '; known EVERY-failure seed',
           'status':'compatible_all' if all(r['sat'] for r in records) else 'obstruction_found',
           'cases':len(records), 'wall_seconds':elapsed}
    table = qualia.table('q13-branching-20261201', title='Branching JR graph synthesis')
    print('table receipt:', await table.write([row], row_ids=[f'{TASK}:targeted-864']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
