#!/usr/bin/env python3
"""Sample complete predecessor downsets for failures of SOME after EVERY closure.

A discovered event survives in the full-domain sweep if all of that global
construction's outputs are nonempty. This search is bounded and not exhaustive.
"""
import argparse
import asyncio
import itertools
import json
import random
import time
from pathlib import Path

import qualia
from tqdm import tqdm

N, M, K = 6, 5, 3
Q = (N + K - 1) // K
OUT = Path('s5/session-30m/some-witness/sampled-downsets.json')


def submasks(mask):
    out = []
    sub = mask
    while True:
        out.append(sub)
        if not sub:
            return out
        sub = (sub - 1) & mask


def check(top):
    profiles = sorted(itertools.product(*(submasks(x) for x in top)), key=lambda p: sum(x.bit_count() for x in p))
    assert len(profiles) == 2 ** sum(x.bit_count() for x in top)
    committees = [sum(1 << c for c in cs) for cs in itertools.combinations(range(M), K)]
    def jr(p, w):
        return all(sum(bool(ballot & (1 << c)) and not ballot & w for ballot in p) < Q for c in range(M))
    rows = {p: {w for w in committees if jr(p, w)} for p in profiles}
    for source in profiles:
        if not rows[source]:
            return {'profiles': len(profiles), 'empty': True, 'some_failure': False, 'witness': None}
        common = (1 << M) - 1
        for w in rows[source]:
            common &= w
        for i, ballot in enumerate(source):
            for y in submasks(top[i] & ~ballot):
                if not y or y.bit_count() > K or y & common != y:
                    continue
                target = list(source); target[i] |= y; target = tuple(target)
                required = y | (common & ballot)
                rows[target] = {w for w in rows[target] if w & required == required}
    if any(not row for row in rows.values()):
        return {'profiles': len(profiles), 'empty': True, 'some_failure': False, 'witness': None}
    for source in profiles:
        for i, ballot in enumerate(source):
            for y in submasks(top[i] & ~ballot):
                if not y or y.bit_count() > K:
                    continue
                target = list(source); target[i] |= y; target = tuple(target)
                for w in rows[source]:
                    if w & y != y:
                        continue
                    x = y | (w & ballot)
                    if not any(v & x == x for v in rows[target]):
                        witness = {'source': source, 'target': target, 'voter': i, 'support': x,
                                   'source_winner': w, 'source_winners': sorted(rows[source]),
                                   'target_winners': sorted(rows[target])}
                        return {'profiles': len(profiles), 'empty': False, 'some_failure': True, 'witness': witness}
    return {'profiles': len(profiles), 'empty': False, 'some_failure': False, 'witness': None}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', type=int, default=100)
    parser.add_argument('--seconds', type=int, default=120)
    parser.add_argument('--seed', type=int, default=37)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    started = time.monotonic()
    seen, results = set(), []
    for case in tqdm(range(args.cases), desc='Complete downsets'):
        if time.monotonic() - started >= args.seconds:
            break
        while True:
            count = rng.randint(8, 11)
            chosen = rng.sample(range(N * M), count)
            top = tuple(sum(1 << (v % M) for v in chosen if v // M == i) for i in range(N))
            if top not in seen:
                seen.add(top)
                break
        result = check(top)
        result.update({'case': case, 'top': top, 'approvals': count, 'n': N, 'm': M, 'k': K})
        results.append(result)
        OUT.write_text(json.dumps(results, indent=2) + '\n')
        print(json.dumps(result), flush=True)
        if result['empty'] or result['some_failure']:
            break
    records = [{k: v for k, v in row.items() if k not in ('witness', 'top')} for row in results]
    table = qualia.table('s5-sampled-complete-downsets-corrected', title='Corrected sampled complete predecessor downsets', replace_own=True)
    print('Evidence receipt:', await table.write(records, row_ids=[f"seed-{args.seed}-case-{r['case']}" for r in records]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
