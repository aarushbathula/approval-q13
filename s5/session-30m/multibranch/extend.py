#!/usr/bin/env python3
"""Try forcing a directed SOME-support set via all direct predecessors.

Input is the saved directed-solver sample. At its source P we inspect every
predecessor obtained by removing a nonempty subset of X from a single voter.
The support event used is a subset of X, so collected forced bits may combine.
The full-graph verifier checks any candidate obstruction independently.
"""
import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from importlib import import_module

import qualia
from tqdm import tqdm

sys.path.insert(0, '.')
branch = import_module('s5.session-30m.multibranch.search')
from square_search import candidate_jr

TASK = 'T-9119de2127f7'
OUT = Path('s5/session-30m/multibranch')


def submasks(x):
    sub = x
    while sub:
        yield sub
        sub = (sub - 1) & x


def examine(example, m, k):
    profiles = [tuple(p) for p in example['profiles']]
    p = profiles[1]
    x = example['x']
    ws = branch.masks(m, k)
    forced = 0
    predecessors = {}
    checks = 0
    for i, ballot in enumerate(p):
        for removed in submasks(ballot & x):
            source = list(p)
            source[i] = ballot & ~removed
            source = tuple(source)
            choices = [w for w in ws if candidate_jr(source, w, m, k)]
            assert choices
            core = (1 << m) - 1
            for w in choices:
                core &= w
            checks += 1
            if removed & core == removed:
                s = core & x
                assert removed & s == removed and s.bit_count() <= k
                forced |= s
                predecessors[source] = s
    return {'checked_predecessors': checks, 'forced': forced,
            'x': x, 'covered': forced & x == x,
            'predecessors': [(p, s) for p, s in predecessors.items()]}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('--label', required=True)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text())
    start = time.monotonic()
    summaries = []
    witness = None
    for sample in tqdm(data['samples'], desc='predecessor extensions'):
        info = examine(sample, data['m'], data['k'])
        summaries.append({key: value for key, value in info.items() if key != 'predecessors'})
        if info['covered']:
            profiles = list(dict.fromkeys([tuple(p) for p in sample['profiles']] + [p for p, _ in info['predecessors']]))
            ws, allowed, ev, full, deleted, stats, _, _ = branch.inspect_graph(profiles, data['m'], data['k'])
            assert not stats['sat']
            witness = branch.certificate(profiles, data['m'], data['k'])
            break
    result = {'method': 'predecessor-extension', 'n': data['n'], 'm': data['m'], 'k': data['k'],
              'scope': 'saved direct SOME-EVERY sample; all X-subset removals into source',
              'status': 'obstruction_found' if witness else 'no_direct_forcing_found',
              'cases': len(summaries), 'wall_seconds': float(time.monotonic() - start),
              'predecessors_checked': sum(s['checked_predecessors'] for s in summaries),
              'cases_nonzero_forced': sum(bool(s['forced']) for s in summaries),
              'cases_full_x_forced': sum(s['covered'] for s in summaries),
              'summaries': summaries, 'witness': witness}
    (OUT / (args.label + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'summaries'}), flush=True)
    if args.record:
        fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
        table = qualia.table('q13-multibranch-20261202', title='Multi-branch JR graph search')
        print('table receipt:', await table.write([{key: result[key] for key in fields}],
                                                  row_ids=[f'{TASK}:{args.label}']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
