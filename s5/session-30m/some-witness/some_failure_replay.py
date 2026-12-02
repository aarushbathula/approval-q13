#!/usr/bin/env python3
"""Literal group-JR and literal EVERY replay of a complete SOME-failure downset."""
import asyncio
import itertools
import json
from pathlib import Path

import qualia
from tqdm import tqdm

M, K = 6, 3
SOURCE = (2, 9, 10, 8, 12, 0)  # b, ad, bd, d, cd, empty
TARGET = (2, 9, 10, 8, 12, 56)  # b, ad, bd, d, cd, def
OLD, SUPPORT = 56, 56
OUT = Path('s5/session-30m/some-witness/some-failure-replay.json')


def subsets(mask):
    return [x for x in range(1 << M) if x & mask == x]


def group_jr(profile, committee):
    for i, j in itertools.combinations(range(len(profile)), 2):
        if profile[i] & profile[j] and not (profile[i] | profile[j]) & committee:
            return False
    return True


def literal_events(profile):
    for voter, old in enumerate(profile):
        for added in subsets(TARGET[voter] & ~old):
            if not added:
                continue
            for overlap in subsets(old):
                support = added | overlap
                if support.bit_count() > K:
                    continue
                new = list(profile)
                new[voter] |= added
                yield voter, support, tuple(new)


def run():
    committees = [sum(1 << c for c in cs) for cs in itertools.combinations(range(M), K)]
    profiles = sorted(itertools.product(*(subsets(ballot) for ballot in TARGET)),
                      key=lambda p: sum(b.bit_count() for b in p))
    assert len(profiles) == 2 ** sum(b.bit_count() for b in TARGET)
    winners = {p: {w for w in committees if group_jr(p, w)} for p in profiles}
    target_forcing_events = []
    events = 0
    for source in tqdm(profiles, desc='Literal EVERY downset'):
        assert winners[source], f'empty source: {source}'
        for voter, support, target in literal_events(source):
            events += 1
            if all(w & support == support for w in winners[source]):
                if target == TARGET and support & 2:
                    target_forcing_events.append({'source': source, 'voter': voter,
                                                  'support': support,
                                                  'source_winners': sorted(winners[source])})
                winners[target] = {w for w in winners[target] if w & support == support}
    assert all(winners.values())
    assert OLD in winners[SOURCE]
    assert all(w & SUPPORT != SUPPORT for w in winners[TARGET])
    assert winners[TARGET] == {11, 14, 26, 42}
    assert target_forcing_events
    return {'profiles': len(profiles), 'literal_events': events, 'all_nonempty': True,
            'source_winner_survives': True, 'target_support_winners': 0,
            'source_winners': sorted(winners[SOURCE]), 'target_winners': sorted(winners[TARGET]),
            'target_forcing_events': target_forcing_events}


async def main():
    result = run()
    OUT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    records = [{k: v for k, v in result.items() if isinstance(v, (int, bool))}]
    table = qualia.table('s5-full-downset-some-failure', title='Literal replay of a complete-downset SOME failure', replace_own=True)
    print('Evidence receipt:', await table.write(records, row_ids=['n6-m6-k3']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
