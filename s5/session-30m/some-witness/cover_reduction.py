#!/usr/bin/env python3
"""Check the target-core set-cover criterion against EVERY-closure winners."""
import asyncio
import itertools
import json
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

from tqdm import tqdm
import qualia

DOMAINS = [(2, 4, 2), (3, 4, 2), (3, 4, 3), (4, 4, 2), (4, 5, 3)]
OUT = Path('s5/session-30m/some-witness')


def represented(profile, committee):
    return sum(1 << i for i, ballot in enumerate(profile) if ballot & committee)


def key(profile, m):
    value = 0
    for ballot in sorted(profile):
        value = (value << m) | ballot
    return value


def analyze(n, m, k, binary):
    with tempfile.TemporaryDirectory() as tmp:
        dump = Path(tmp) / 'winners.txt'
        result = subprocess.run([binary, str(n), str(m), str(k), str(dump)],
                                check=True, text=True, capture_output=True, timeout=120)
        assert not json.loads(result.stdout)['empty']
        winners = {}
        with dump.open() as source:
            for line in source:
                code, *sets = map(int, line.split())
                winners[code] = sets
    subsets = [x for x in range(1, 1 << m) if x.bit_count() <= k]
    @lru_cache(maxsize=200000)
    def can_cover(profile, core, voters):
        if core.bit_count() > k:
            return False
        seats = k - core.bit_count()
        available = [1 << j for j in range(m) if not core & (1 << j)]
        return any(represented(profile, core | sum(choice)) & voters == voters
                   for choice in itertools.combinations(available, seats))
    checks = mismatches = simple_bound_fails = 0
    first = None
    for profile in tqdm(itertools.combinations_with_replacement(range(1 << m), n),
                        desc=f'{n}-{m}-{k} cover criterion', leave=False):
        source_winners = winners[key(profile, m)]
        for i, ballot in enumerate(profile):
            if i and ballot == profile[i - 1]:
                continue
            for x in subsets:
                if ballot | x == ballot:
                    continue
                target_list = list(profile)
                target_list[i] |= x
                target = tuple(target_list)
                target_winners = winners[key(target, m)]
                forced = (1 << m) - 1
                for w in target_winners:
                    forced &= w
                core = forced | x
                cover_now = represented(target, core)
                for old in source_winners:
                    if old & x != x:
                        continue
                    checks += 1
                    voters = represented(profile, old)
                    actual = any(w & x == x and represented(target, w) & voters == voters
                                 for w in target_winners)
                    predicted = can_cover(target, core, voters)
                    if actual != predicted:
                        mismatches += 1
                    uncovered = (voters & ~cover_now).bit_count()
                    if core.bit_count() > k or uncovered > k - core.bit_count():
                        simple_bound_fails += 1
                        if first is None:
                            first = {'source': profile, 'target': target, 'voter': i,
                                     'support': x, 'source_winner': old, 'forced': forced,
                                     'core': core, 'uncovered_old_voters': uncovered,
                                     'remaining_seats': k - core.bit_count(),
                                     'target_winners': target_winners,
                                     'cover_exists': predicted, 'actual': actual}
    return {'domain': f'{n}-{m}-{k}', 'n': n, 'm': m, 'k': k,
            'source_witness_events': checks, 'criterion_mismatches': mismatches,
            'simple_cardinality_bound_failures': simple_bound_fails,
            'first_simple_bound_failure': first}


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        binary = str(Path(tmp) / 'every_fixed')
        subprocess.run(['g++', '-O3', '-std=c++17', 's5/constructive/every_fixed.cpp', '-o', binary], check=True, timeout=60)
        rows = []
        for domain in DOMAINS:
            row = analyze(*domain, binary)
            rows.append(row)
            print(json.dumps(row), flush=True)
    (OUT / 'cover-reduction-results.json').write_text(json.dumps(rows, indent=2) + '\n')
    records = [{k: v for k, v in row.items() if not k.startswith('first_')} for row in rows]
    table = qualia.table('s5-jr-cover-reduction', title='Set-cover criterion for replacement witnesses', replace_own=True)
    print('Evidence receipt:', await table.write(records, row_ids=[r['domain'] for r in records]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
