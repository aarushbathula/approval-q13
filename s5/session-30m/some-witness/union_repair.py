#!/usr/bin/env python3
"""Check if all old represented voters can be retained using W ∪ target core."""
import asyncio
import itertools
import json
import subprocess
import tempfile
from pathlib import Path

import qualia
from tqdm import tqdm

DOMAINS = [(2, 4, 2), (3, 4, 2), (3, 4, 3), (4, 4, 2), (4, 5, 3)]
OUT = Path('s5/session-30m/some-witness/union-repair-results.json')


def represented(profile, committee):
    return sum(1 << i for i, ballot in enumerate(profile) if ballot & committee)


def key(profile, m):
    code = 0
    for ballot in sorted(profile):
        code = (code << m) | ballot
    return code


def analyze(n, m, k, binary):
    with tempfile.TemporaryDirectory() as tmp:
        dump = Path(tmp) / 'winners.txt'
        command = subprocess.run([binary, str(n), str(m), str(k), str(dump)],
                                 check=True, text=True, capture_output=True, timeout=120)
        assert not json.loads(command.stdout)['empty']
        winners = {}
        with dump.open() as file:
            for line in file:
                profile_id, *committees = map(int, line.split())
                winners[profile_id] = committees
    subsets = [x for x in range(1, 1 << m) if x.bit_count() <= k]
    count = failures = 0
    first_failure = None
    for profile in tqdm(itertools.combinations_with_replacement(range(1 << m), n),
                        desc=f'{n}-{m}-{k} union repair', leave=False):
        for i, ballot in enumerate(profile):
            if i and ballot == profile[i - 1]:
                continue
            for x in subsets:
                if ballot | x == ballot:
                    continue
                changed = list(profile)
                changed[i] |= x
                target = tuple(changed)
                target_winners = winners[key(target, m)]
                forced = (1 << m) - 1
                for committee in target_winners:
                    forced &= committee
                for old in winners[key(profile, m)]:
                    if old & x != x:
                        continue
                    count += 1
                    voters = represented(profile, old)
                    all_repairs = [w for w in target_winners if w & x == x and
                                   represented(target, w) & voters == voters]
                    repairs = [w for w in all_repairs if w & ~(old | forced) == 0]
                    if not repairs:
                        failures += 1
                        if first_failure is None:
                            first_failure = {'profile': profile, 'target': target, 'voter': i,
                                             'x': x, 'old': old, 'forced': forced,
                                             'target_winners': target_winners,
                                             'coverage_repairs': all_repairs}
    return {'domain': f'{n}-{m}-{k}', 'n': n, 'm': m, 'k': k,
            'source_witness_events': count, 'union_repair_failures': failures,
            'first_failure': first_failure}


async def main():
    with tempfile.TemporaryDirectory() as temp:
        binary = str(Path(temp) / 'every_fixed')
        subprocess.run(['g++', '-O3', '-std=c++17', 's5/constructive/every_fixed.cpp', '-o', binary], check=True, timeout=60)
        rows = []
        for domain in DOMAINS:
            row = analyze(*domain, binary)
            rows.append(row)
            print(json.dumps(row), flush=True)
    OUT.write_text(json.dumps(rows, indent=2) + '\n')
    records = [{key: val for key, val in row.items() if key != 'first_failure'} for row in rows]
    table = qualia.table('s5-some-union-repair', title='Restricted replacement-candidate checks', replace_own=True)
    print('Evidence receipt:', await table.write(records, row_ids=[r['domain'] for r in records]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
