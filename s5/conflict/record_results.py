#!/usr/bin/env python3
"""Recover the logged search and verification observations into one table."""
import asyncio
import json
import sys
from pathlib import Path
import qualia


async def main():
    records = []
    ids = []
    for name in (arg for arg in sys.argv[1:] if arg != '--controls'):
        source = json.loads(Path(f's5/conflict/{name}.json').read_text())
        check_path = f's5/conflict/{name}-verification.json' if 'smoke' in name else f's5/conflict/{name}-check.json'
        verified = json.loads(Path(check_path).read_text())
        assert verified['input'] == f's5/conflict/{name}.json'
        records.append({'case': name, 'n': source['n'], 'm': source['m'], 'k': source['k'],
                        'seed': source['seed'], 'strategy': source.get('strategy', 'bfs'),
                        'profiles': len(source['profiles']), 'edges': source['edges'],
                        'explicit_events': verified['explicit_events'], 'deletions': source['deletions'],
                        'deletion_steps': source['steps'], 'empty_profiles': source['empty'],
                        'sat': verified['sat'], 'assumption_checks': verified['assumption_checks'],
                        'search_seconds': float(source['elapsed_s'])})
        ids.append(name)
    table = qualia.table('s5-every-conflict-graphs-20261201', title='Restricted EVERY search results')
    receipt = await table.write(records, row_ids=ids)
    print('table receipt:', receipt, flush=True)
    print('table read:', await table.read(), flush=True)
    if '--controls' in sys.argv:
        controls = json.loads(Path('s5/conflict/controls.json').read_text())
        control_results = [f"{r['name']}:sat={r['sat']},deletions={r['deletions']}" for r in controls]
        print('control receipt:', await qualia.add_evidence('control_results', description='Planted non-JR controls of propagation and independent SAT replay'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
