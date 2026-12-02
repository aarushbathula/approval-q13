#!/usr/bin/env python3
"""Independent labelled-profile, literal-event topological verification."""
from itertools import combinations, product
import asyncio
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from tqdm import tqdm
import qualia

DOMAINS = [(2, 4, 2), (3, 4, 3)]

def verify(n, m, k, binary):
    universe = set(range(m))
    ballots = [frozenset(i for i in range(m) if mask & (1 << i)) for mask in range(1 << m)]
    committees = [frozenset(c) for c in combinations(range(m), k)]
    groups = [set(g) for size in range(1, n+1) if k*size >= n for g in combinations(range(n), size)]
    def jr(p, w):
        return all(not set.intersection(*(set(p[i]) for i in group)) or any(p[i] & w for i in group) for group in groups)
    profiles = sorted(product(ballots, repeat=n), key=lambda p: sum(map(len, p)))
    winners = {p: set(w for w in committees if jr(p, w)) for p in profiles}
    events = []
    for p in tqdm(profiles, desc=f'{n}-{m}-{k} labelled'):
        for i in range(n):
            for size in range(1, k+1):
                for subset in combinations(range(m), size):
                    x = frozenset(subset)
                    b = p[i] | x
                    if b == p[i]:
                        continue
                    target = p[:i] + (b,) + p[i+1:]
                    events.append((p, target, x))
                    if all(x <= w for w in winners[p]):
                        winners[target] = {w for w in winners[target] if x <= w}
    with TemporaryDirectory() as temp:
        dump = Path(temp) / 'winners.txt'
        subprocess.run([binary, str(n), str(m), str(k), str(dump)], check=True, stdout=subprocess.DEVNULL)
        decoded = {}
        for line in dump.read_text().splitlines():
            key, *masks = map(int, line.split())
            decoded[key] = set(masks)
        for p in profiles:
            key = 0
            for ballot in sorted(sum(1 << c for c in b) for b in p):
                key = (key << m) | ballot
            assert decoded[key] == {sum(1 << c for c in w) for w in winners[p]}
    empties = sum(not r for r in winners.values())
    some_bad = sum(any(x <= w for w in winners[p]) and not any(x <= w for w in winners[q]) for p, q, x in events)
    every_bad = sum(all(x <= w for w in winners[p]) and any(not x <= w for w in winners[q]) for p, q, x in events)
    row = {'domain': f'{n}-{m}-{k}', 'labelled_profiles': len(profiles), 'literal_events': len(events), 'empty_profiles': empties, 'some_violations': some_bad, 'every_violations': every_bad}
    if n == 2:
        a, b, c = map(frozenset, [{0}, {1}, {2}])
        before = (frozenset(), a|b)
        after = (b, a|b)
        assert b|c in winners[before] and b|c not in winners[after] and a|b in winners[after]
        print('Persistence witness verified:', sorted(map(sorted, winners[before])), '->', sorted(map(sorted, winners[after])), flush=True)
    return row

async def main():
    with TemporaryDirectory() as temp:
        binary = str(Path(temp) / 'every_fixed')
        subprocess.run(['g++', '-O3', '-std=c++17', 's5/constructive/every_fixed.cpp', '-o', binary], check=True)
        rows = [verify(*domain, binary) for domain in DOMAINS]
    print(rows, flush=True)
    Path('s5/constructive/verify_every_results.json').write_text(json.dumps(rows, indent=2) + '\n')
    table = qualia.table('s5-jr-every-independent', title='Independent labelled EVERY closure checks', replace_own=True)
    print(await table.write(rows, row_ids=[r['domain'] for r in rows]), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
