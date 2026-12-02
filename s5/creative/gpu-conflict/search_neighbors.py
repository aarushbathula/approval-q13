#!/usr/bin/env python3
"""Bounded, reproducible complete-downset search near a known JR example."""
import asyncio
import itertools
import json
import random
import sys
import time
import uuid
from pathlib import Path

import qualia
import torch
from tqdm import tqdm

from conflict_search import OUT, TASK, cpu_reference, eligible_gpu, fast_events, gpu_closure, graph, sets
from check_full import sat_check, valid_rule
import verify

BASE = (2, 9, 10, 8, 12, 56)
SEED = 20261202


def selected_tops():
    moves = [(i, 1 << c) for i in range(6) for c in range(6) if not BASE[i] & (1 << c)]
    rng = random.Random(SEED)
    singles = rng.sample(moves, 6)
    pairs = rng.sample(list(itertools.combinations(moves, 2)), 3)
    for changes in [(x,) for x in singles] + pairs:
        top = list(BASE)
        for i, bit in changes:
            top[i] |= bit
        yield tuple(top)


async def main():
    torch.set_num_threads(1)
    assert torch.cuda.is_available()
    OUT.mkdir(parents=True, exist_ok=True)
    table = qualia.table('q13-gpu-neighbor-search-20261202', title='Expanded JR predecessor downset search')
    started = time.monotonic()
    run_id = uuid.uuid4().hex[:12]
    records = []
    for index, top in enumerate(tqdm(list(selected_tops()), desc='Expanded downsets')):
        if time.monotonic() - started > 300:
            print('Five-minute search budget reached; remaining tops untested.', flush=True)
            break
        case_start = time.monotonic()
        profiles, m, k = graph(top)
        committees = verify.masks(m, k)
        events = fast_events(profiles, m, k)
        eligibility = eligible_gpu(profiles, committees, m, k, 'cuda')
        result, rounds, sat = gpu_closure(eligibility, committees, events, 'cuda', max_seconds=100)
        cpu_eligible, cpu_result = cpu_reference(profiles, m, k, committees, events)
        assert sets(eligibility, committees) == cpu_eligible and sat == all(cpu_result)
        if sat:
            assert sets(result, committees) == cpu_result and valid_rule(cpu_result, events)
        else:
            # Independent SAT check is mandatory for any proposed contradiction.
            assert not sat_check(cpu_eligible, committees, events)['sat']
        witness = {'profiles': [list(p) for p in profiles], 'm': m, 'k': k, 'top': list(top),
                   'events': events, 'committees': committees, 'initial': [sorted(x) for x in cpu_eligible],
                   'winners': [sorted(x) for x in sets(result, committees)], 'sat': sat, 'rounds': rounds}
        path = OUT / f'neighbor-{index:02}.json'
        path.write_text(json.dumps(witness, separators=(',', ':')) + '\n')
        row = {'case': index, 'top': ','.join(map(str, top)), 'profiles': len(profiles), 'events': len(events),
               'nonempty': sat, 'rounds': rounds, 'seconds': time.monotonic() - case_start,
               'cpu_reference_agrees': True, 'witness': str(path)}
        records.append(row)
        print(json.dumps(row), flush=True)
        print('Evidence receipt:', await table.write([row], row_ids=[f'{TASK}:{run_id}:neighbor-{index:02}']), flush=True)
        (OUT / 'search-checkpoint.json').write_text(json.dumps(records, indent=2) + '\n')
        if not sat:
            print('Possible obstruction: stop for independent exact replay and minimization.', flush=True)
            break


if __name__ == '__main__':
    asyncio.run(main())
