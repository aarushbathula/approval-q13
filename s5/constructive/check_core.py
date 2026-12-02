#!/usr/bin/env python3
"""Test one-pass EVERY forced-core construction; exhaustive labelled candidates.

Run: python s5/constructive/check_core.py
Profiles are sorted voter ballots. All support sets may overlap old ballot.
"""
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
import asyncio
import json
from pathlib import Path
from tqdm import tqdm
import qualia

DOMAINS = [(3, 4, 3), (4, 4, 2), (3, 5, 3)]

def check(n, m, k):
    committees = tuple(sum(1 << i for i in c) for c in combinations(range(m), k))
    profiles = list(combinations_with_replacement(range(1 << m), n))
    @lru_cache(maxsize=None)
    def jr(profile):
        return tuple(w for w in committees if all(k * sum(bool(b & (1 << c)) and not (b & w) for b in profile) < n for c in range(m)))
    def events(profile):
        for old in set(profile):
            for x in range(1, 1 << m):
                if x.bit_count() <= k and x & ~old:
                    updated = list(profile)
                    updated[updated.index(old)] |= x
                    yield x, tuple(sorted(updated))
    core = dict.fromkeys(profiles, 0)
    for p in tqdm(profiles, desc=f'{n}-{m}-{k} core'):
        common = (1 << m) - 1
        for w in jr(p):
            common &= w
        for x, target in events(p):
            if x & common == x:
                core[target] |= x
    rule = {p: tuple(w for w in jr(p) if w & core[p] == core[p]) for p in profiles}
    empty = [p for p in profiles if not rule[p]]
    witnesses = {}
    checked_events = 0
    for p in tqdm(profiles, desc=f'{n}-{m}-{k} verify'):
        for x, target in events(p):
            checked_events += 1
            src, dst = rule[p], rule[target]
            if 'some' not in witnesses and any(w & x == x for w in src) and not any(w & x == x for w in dst):
                witnesses['some'] = {'profile': p, 'x': x, 'target_profile': target, 'source': src, 'target': dst, 'source_core': core[p], 'target_core': core[target]}
            if 'every' not in witnesses and all(w & x == x for w in src) and any(w & x != x for w in dst):
                witnesses['every'] = {'profile': p, 'x': x, 'target_profile': target, 'source': src, 'target': dst, 'source_core': core[p], 'target_core': core[target]}
    row = {'domain': f'{n}-{m}-{k}', 'profiles': len(profiles), 'events': checked_events, 'empty_profiles': len(empty), 'some_violation': 'some' in witnesses, 'every_violation': 'every' in witnesses}
    return row, {'witnesses': witnesses, 'first_empty': empty[0] if empty else None}

async def main():
    rows, witnesses = [], {}
    for n, m, k in DOMAINS:
        row, result = check(n, m, k)
        rows.append(row)
        witnesses[row['domain']] = result
        print(row, flush=True)
    Path('s5/constructive/core_witnesses.json').write_text(json.dumps(witnesses, indent=2) + '\n')
    table = qualia.table('s5-constructive-onepass-core', title='One-pass JR forced-core checks', replace_own=True)
    print(await table.write(rows, row_ids=[r['domain'] for r in rows]), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
