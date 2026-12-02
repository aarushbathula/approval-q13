#!/usr/bin/env python3
"""Extend directed JR triples with every X-subset ballot predecessor of P."""
import argparse
import asyncio
import json
import sys
import time
from importlib import import_module
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, '.')
branch = import_module('s5.session-30m.multibranch.search')
extend = import_module('s5.session-30m.multibranch.extend')
from check_full import some_violations

TASK = 'T-9119de2127f7'
ROOT = Path('s5/session-30m/multibranch')


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    data = json.loads((ROOT / 'direct-some-864.json').read_text())
    start = time.monotonic()
    records = []
    witness = None
    example = None
    for index, sample in enumerate(tqdm(data['samples'], desc='predecessor-rich graphs')):
        p, q, target = [tuple(sample['profiles'][j]) for j in (1, 2, 3)]
        x = sample['x']
        predecessors = []
        for i, ballot in enumerate(p):
            for removed in extend.submasks(ballot & x):
                source = list(p)
                source[i] = ballot & ~removed
                predecessors.append(tuple(source))
        profiles = list(dict.fromkeys([p, q, target, *predecessors]))
        ws, allowed, ev, full, deleted, stats, every, competing = branch.inspect_graph(profiles, data['m'], data['k'])
        violations = some_violations(every, ev) if all(every) else []
        records.append({'sample': index, 'profiles': len(profiles), 'events': len(ev),
                        'full_sat': stats['sat'], 'every_nonempty': all(every),
                        'every_some_violations': len(violations), 'some_deletions': deleted['some'],
                        'every_deletions': deleted['every']})
        if violations and example is None:
            example = {'sample':index, 'profiles':profiles, 'violations':violations,
                       'allowed':[sorted(a) for a in allowed],
                       'every':[sorted(a) for a in every], 'full':[sorted(a) for a in full]}
        if not stats['sat']:
            witness = branch.certificate(profiles, data['m'], data['k'])
            break
    result = {'method':'predecessor-rich', 'n':data['n'], 'm':data['m'], 'k':data['k'],
              'scope':'direct triples plus all X-subset single-voter predecessors of P',
              'status':'obstruction_found' if witness else 'all_sampled_sat',
              'cases':len(records), 'wall_seconds':float(time.monotonic()-start),
              'records':records, 'example':example, 'witness':witness}
    (ROOT / 'rich-864.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','example')}), flush=True)
    if not args.record:
        return
    fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
    table = qualia.table('q13-multibranch-20261202', title='Multi-branch JR graph search')
    print('summary receipt:', await table.write([{key:result[key] for key in fields}], row_ids=[f'{TASK}:rich-864']), flush=True)
    details = qualia.table('q13-multibranch-rich-20261202', title='Predecessor-rich JR graph checks')
    print('details receipt:', await details.write(records, row_ids=[f'{TASK}:rich-{i}' for i in range(len(records))]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
