#!/usr/bin/env python3
"""Test replacement-witness coverage on full finite JR domains.

The fixed-point implementation being tested is the prior constructive code;
this script independently evaluates represented voters and literal support sets.
"""
import asyncio
import itertools
import json
import subprocess
import tempfile
from pathlib import Path

from tqdm import tqdm
import qualia

DOMAINS = [(2, 4, 2), (3, 4, 2), (3, 4, 3), (4, 4, 2), (4, 5, 3)]
ROOT = Path('s5/session-30m/some-witness')


def represented(profile, committee):
    return sum(1 << i for i, ballot in enumerate(profile) if ballot & committee)


def key(profile, m):
    out = 0
    for ballot in sorted(profile):
        out = (out << m) | ballot
    return out


def analyze(n, m, k, binary):
    with tempfile.TemporaryDirectory() as tmp:
        dump = Path(tmp) / 'winners.txt'
        run = subprocess.run([binary, str(n), str(m), str(k), str(dump)],
                             check=True, text=True, capture_output=True, timeout=120)
        summary = json.loads(run.stdout)
        if summary['empty']:
            raise RuntimeError(f'Empty closure in {n,m,k}: {summary}')
        winners = {}
        with dump.open() as source:
            for line in source:
                profile_id, *committees = map(int, line.split())
                winners[profile_id] = committees
    subsets = [mask for mask in range(1, 1 << m) if mask.bit_count() <= k]
    total, coverage_fail, bound_fail, missing = 0, 0, 0, 0
    first_coverage, first_bound = None, None
    profiles = itertools.combinations_with_replacement(range(1 << m), n)
    for profile in tqdm(profiles, desc=f'{n}-{m}-{k} profiles', leave=False):
        source_winners = winners[key(profile, m)]
        for i, ballot in enumerate(profile):
            if i and ballot == profile[i - 1]:
                continue
            for x in subsets:
                new_ballot = ballot | x
                if new_ballot == ballot:
                    continue
                target = list(profile)
                target[i] = new_ballot
                target = tuple(target)
                target_winners = winners[key(target, m)]
                forced = (1 << m) - 1
                for target_winner in target_winners:
                    forced &= target_winner
                union = forced | x
                unrepresented = n - represented(target, union).bit_count()
                for old_winner in source_winners:
                    if old_winner & x != x:
                        continue
                    total += 1
                    candidates = [v for v in target_winners if v & x == x]
                    if not candidates:
                        missing += 1
                    old_voters = represented(profile, old_winner)
                    covering = [v for v in candidates
                                if represented(target, v) & old_voters == old_voters]
                    witness = {'profile': list(profile), 'voter': i, 'x': x,
                               'target': list(target), 'source_winner': old_winner,
                               'target_winners': target_winners, 'forced': forced,
                               'source_represented_mask': old_voters}
                    if not covering:
                        coverage_fail += 1
                        if first_coverage is None:
                            first_coverage = witness
                    q = (n + k - 1) // k
                    bound_ok = union.bit_count() <= k and unrepresented < q * (k - union.bit_count() + 1)
                    if not bound_ok:
                        bound_fail += 1
                        if first_bound is None:
                            first_bound = witness | {'union': union, 'unrepresented': unrepresented, 'quota': q}
    return {'domain': f'{n}-{m}-{k}', 'n': n, 'm': m, 'k': k,
            'source_witness_events': total, 'some_failures': missing,
            'coverage_failures': coverage_fail, 'greedy_bound_failures': bound_fail,
            'first_coverage_failure': first_coverage, 'first_bound_failure': first_bound}


async def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        binary = str(Path(tmp) / 'every_fixed')
        subprocess.run(['g++', '-O3', '-std=c++17', 's5/constructive/every_fixed.cpp', '-o', binary], check=True, timeout=60)
        results = []
        for domain in DOMAINS:
            result = analyze(*domain, binary)
            print(json.dumps(result), flush=True)
            results.append(result)
    (ROOT / 'coverage-results.json').write_text(json.dumps(results, indent=2) + '\n')
    rows = [{key: value for key, value in result.items() if not key.startswith('first_')} for result in results]
    table = qualia.table('s5-some-witness-coverage', title='Replacement-witness coverage checks', replace_own=True)
    receipt = await table.write(rows, row_ids=[r['domain'] for r in rows])
    print('Evidence receipt:', receipt, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
