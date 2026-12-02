#!/usr/bin/env python3
"""Search complete downsets extending the known coverage-failure top profile."""
import argparse
import asyncio
import itertools
import json
import random
import time
from pathlib import Path

import qualia
from tqdm import tqdm

N, M, K = 6, 6, 3
QUOTA = 2
BASE = (2, 9, 18, 2, 12, 16)
OUT = Path('s5/session-30m/some-witness/targeted-m6-results.json')


def subsets(mask):
    sub = mask
    while True:
        yield sub
        if sub == 0:
            return
        sub = (sub - 1) & mask


def check(top):
    profiles = sorted(itertools.product(*(list(subsets(b)) for b in top)),
                      key=lambda p: sum(b.bit_count() for b in p))
    assert len(profiles) == 2 ** sum(b.bit_count() for b in top)
    committees = [sum(1 << c for c in cs) for cs in itertools.combinations(range(M), K)]
    def eligible(p, w):
        return all(sum(bool(ballot & (1 << c)) and not bool(ballot & w) for ballot in p) < QUOTA
                   for c in range(M))
    winners = {p: {w for w in committees if eligible(p, w)} for p in profiles}
    for source in profiles:
        if not winners[source]:
            return {'profiles': len(profiles), 'empty': True, 'some_failure': False, 'witness': None}
        core = (1 << M) - 1
        for w in winners[source]:
            core &= w
        for voter, ballot in enumerate(source):
            for new in subsets(top[voter] & ~ballot):
                if not new or new.bit_count() > K or new & core != new:
                    continue
                target = list(source); target[voter] |= new; target = tuple(target)
                required = new | (core & ballot)
                winners[target] = {w for w in winners[target] if w & required == required}
    if any(not row for row in winners.values()):
        return {'profiles': len(profiles), 'empty': True, 'some_failure': False, 'witness': None}
    events = 0
    for source in profiles:
        for voter, ballot in enumerate(source):
            for new in subsets(top[voter] & ~ballot):
                if not new or new.bit_count() > K:
                    continue
                target = list(source); target[voter] |= new; target = tuple(target)
                events += 1
                for w in winners[source]:
                    if w & new != new:
                        continue
                    support = new | (w & ballot)
                    if not any(v & support == support for v in winners[target]):
                        return {'profiles': len(profiles), 'empty': False, 'some_failure': True,
                                'events': events,
                                'witness': {'source': source, 'target': target, 'voter': voter,
                                            'support': support, 'old_winner': w,
                                            'old_winners': sorted(winners[source]),
                                            'target_winners': sorted(winners[target])}}
    return {'profiles': len(profiles), 'empty': False, 'some_failure': False,
            'events': events, 'witness': None}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', type=int, default=100)
    parser.add_argument('--seconds', type=int, default=120)
    parser.add_argument('--seed', type=int, default=71)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    missing = [(i, c) for i in range(N) for c in range(M) if not BASE[i] & (1 << c)]
    valid = []
    for count in (2, 3, 4):
        for extra in itertools.combinations(missing, count):
            if not any(c == 5 for _, c in extra):
                continue
            if not any(i == 3 and c in (2, 3) for i, c in extra):
                continue
            top = list(BASE)
            for i, c in extra:
                top[i] |= 1 << c
            valid.append(tuple(top))
    rng.shuffle(valid)
    results = []
    start = time.monotonic()
    for case, top in enumerate(tqdm(valid[:args.cases], desc='Targeted six-candidate downsets')):
        if time.monotonic() - start >= args.seconds:
            break
        row = check(top)
        row.update({'case': case, 'top': top, 'n': N, 'm': M, 'k': K,
                    'approvals': sum(x.bit_count() for x in top)})
        results.append(row)
        OUT.write_text(json.dumps(results, indent=2) + '\n')
        print(json.dumps(row), flush=True)
        if row['empty'] or row['some_failure']:
            break
    records = [{k: v for k, v in row.items() if k not in ('top', 'witness')} for row in results]
    table = qualia.table('s5-targeted-m6-complete-downsets', title='Targeted six-candidate predecessor downsets', replace_own=True)
    print('Evidence receipt:', await table.write(records, row_ids=[f"seed-{args.seed}-case-{r['case']}" for r in records]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
