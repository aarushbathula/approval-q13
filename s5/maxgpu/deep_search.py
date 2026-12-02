#!/usr/bin/env python3
"""High-support predecessor downsets; each graph includes one known witness."""
import argparse
import asyncio
import json
import random
import sys
from pathlib import Path

import qualia
sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import BASE, OUT, TASK, record, run_batch


def make_tops(approvals, count=8):
    rng = random.Random(20261202 + approvals)
    if approvals >= 18:
        selected = []
        for parent in make_tops(approvals - 1, count):
            choices = []
            for i in range(6):
                for c in range(6):
                    if not parent[i] & (1 << c):
                        top = list(parent)
                        top[i] |= 1 << c
                        heavy = sum(sum(bool(v & (1 << d)) for v in top) >= 2 for d in range(6))
                        choices.append((heavy, rng.random(), tuple(top)))
            for _, _, top in sorted(choices, reverse=True):
                if top not in selected:
                    selected.append(top)
                    break
        return selected
    bases = [BASE, (2, 9, 10, 8, 12, 24)]
    selected = []
    for index in range(count):
        base = bases[index % len(bases)]
        missing = [(i, 1 << c) for i in range(6) for c in range(6) if not base[i] & (1 << c)]
        extra = approvals - sum(x.bit_count() for x in base)
        for _ in range(10000):
            top = list(base)
            for i, bit in rng.sample(missing, extra):
                top[i] |= bit
            top = tuple(top)
            heavy = sum(sum(bool(v & (1 << c)) for v in top) >= 2 for c in range(6))
            if heavy >= 5 and top not in selected:
                selected.append(top)
                break
        else:
            raise ValueError('Could not sample target with five quota-heavy candidates')
    return selected


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--approvals', type=int, choices=[15, 16, 17, 18, 19], required=True)
    parser.add_argument('--count', type=int, default=8)
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    assert 1 <= args.count <= 8
    assert float(Path('/proc/uptime').read_text().split()[0]) < 4500
    name = f'deep-{args.approvals:03d}'
    tops = make_tops(args.approvals, args.count)
    summary_path = OUT / f'{name}-summary.json'
    if summary_path.exists():
        summary = json.loads(summary_path.read_text())
        assert [r['top'] for r in summary['results']] == [list(t) for t in tops]
        snapshot = await qualia.table('q13-maxgpu-search-20261202').read()
        if f'{TASK}:{name}' not in snapshot['row_ids']:
            await record(summary, 'deep-search')
    else:
        summary = run_batch(name, tops, args.workers)
        await record(summary, 'deep-search')
    if not summary['valid']:
        raise SystemExit('Candidate obstruction: stop and independently replay')

if __name__ == '__main__':
    asyncio.run(main())
