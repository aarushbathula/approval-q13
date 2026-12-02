#!/usr/bin/env python3
"""Exhaust the complete labelled downset of the exchange-counterexample target.

Every predecessor of a profile in this downset remains in the downset; hence,
if the global forward EVERY construction is nonempty, its outputs here equal
these outputs. The event scan uses maximal source-winner support sets.
"""
import asyncio
import itertools
import json
from pathlib import Path

import qualia
from tqdm import tqdm

TOP = (2, 9, 18, 2, 12, 16)  # b, ad, be, b, cd, e
SOURCE = (0, 9, 18, 2, 12, 16)
WITNESS = 7  # abc
M, K = 5, 3
OUT = Path('s5/session-30m/some-witness/downset-results.json')


def subsets(mask):
    sub = mask
    while True:
        yield sub
        if sub == 0:
            return
        sub = (sub - 1) & mask


def represented(profile, committee):
    return sum(1 << i for i, ballot in enumerate(profile) if ballot & committee)


def jr(profile, committee):
    q = (len(profile) + K - 1) // K
    return all(sum(bool(ballot & (1 << c)) and not bool(ballot & committee) for ballot in profile) < q
               for c in range(M))


def strict_edges(profile):
    for voter, old in enumerate(profile):
        available = TOP[voter] & ~old
        for added in subsets(available):
            if added and added.bit_count() <= K:
                target = list(profile)
                target[voter] |= added
                yield voter, added, tuple(target)


def analyze():
    committees = [sum(1 << c for c in selection) for selection in itertools.combinations(range(M), K)]
    profiles = sorted(itertools.product(*(list(subsets(ballot)) for ballot in TOP)), key=lambda p: sum(b.bit_count() for b in p))
    winners = {p: {w for w in committees if jr(p, w)} for p in profiles}
    deletions = 0
    empty = None
    for source in tqdm(profiles, desc='Downset closure'):
        if not winners[source]:
            empty = source
            break
        common = (1 << M) - 1
        for w in winners[source]:
            common &= w
        for voter, added, target in strict_edges(source):
            if added & common != added:
                continue
            required = added | (common & source[voter])
            old_size = len(winners[target])
            winners[target] = {w for w in winners[target] if w & required == required}
            deletions += old_size - len(winners[target])
    assert empty is None and all(winners.values()), 'A downset output became empty'
    edge_witnesses = some_bad = coverage_bad = union_bad = 0
    first_some = first_coverage = first_union = None
    for source in tqdm(profiles, desc='Downset witnesses'):
        for voter, added, target in strict_edges(source):
            target_winners = winners[target]
            forced = (1 << M) - 1
            for w in target_winners:
                forced &= w
            for old in winners[source]:
                if old & added != added:
                    continue
                edge_witnesses += 1
                support = added | (old & source[voter])
                candidates = [v for v in target_winners if v & support == support]
                source_voters = represented(source, old)
                coverage = [v for v in candidates if represented(target, v) & source_voters == source_voters]
                union = [v for v in coverage if v & ~(old | forced) == 0]
                witness = {'source': source, 'target': target, 'voter': voter, 'support': support,
                           'source_winner': old, 'target_winners': sorted(target_winners),
                           'target_core': forced, 'coverage_repairs': coverage, 'union_repairs': union}
                if not candidates:
                    some_bad += 1
                    first_some = first_some or witness
                if not coverage:
                    coverage_bad += 1
                    first_coverage = first_coverage or witness
                if not union:
                    union_bad += 1
                    first_union = first_union or witness
    return {'n': len(TOP), 'm': M, 'k': K, 'profiles': len(profiles), 'deletions': deletions,
            'source_witness_events': edge_witnesses, 'some_failures': some_bad,
            'coverage_failures': coverage_bad, 'union_failures': union_bad,
            'original_source_winner_survives': WITNESS in winners[SOURCE],
            'original_source_winners': sorted(winners[SOURCE]), 'top_winners': sorted(winners[TOP]),
            'first_some_failure': first_some, 'first_coverage_failure': first_coverage,
            'first_union_failure': first_union}


async def main():
    result = analyze()
    OUT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    record = {k: v for k, v in result.items() if isinstance(v, (int, bool))}
    table = qualia.table('s5-witness-full-downset', title='Complete predecessor closure for exchange example', replace_own=True)
    print('Evidence receipt:', await table.write([record], row_ids=['six-voter-downset']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
