#!/usr/bin/env python3
"""Minimize the found persistent interaction witness by induced subgraphs."""
import asyncio
import itertools
import json
from pathlib import Path

import qualia
from search import inspect


async def main():
    original = json.loads(Path('s5/lift/search-results.json').read_text())['witness']
    profiles = [tuple(p) for p in original['profiles']]
    eligible = [set(row) for row in original['eligible']]
    found = None
    for size in range(2, len(profiles) + 1):
        for indices in itertools.combinations(range(len(profiles)), size):
            p = [profiles[i] for i in indices]
            a = [eligible[i] for i in indices]
            found = inspect(p, a, original['m'], original['k'])
            if found:
                break
        if found:
            print('Smallest profile subset:', size, flush=True)
            break
    assert found
    profiles = [tuple(p) for p in found['profiles']]
    eligible = [set(row) for row in found['eligible']]
    changed = True
    while changed:
        changed = False
        for i, row in enumerate(eligible):
            for w in sorted(row):
                candidate = [set(r) for r in eligible]
                candidate[i].remove(w)
                if not candidate[i]:
                    continue
                result = inspect(profiles, candidate, found['m'], found['k'])
                if result:
                    eligible = candidate
                    found = result
                    changed = True
                    break
            if changed:
                break
    Path('s5/lift/minimized.json').write_text(json.dumps(found, indent=2) + '\n')
    minimized_witness = [f'm={found["m"]}, k={found["k"]}',
                         f'profiles={found["profiles"]}', f'eligible={found["eligible"]}',
                         f'events={found["events"]}']
    print(minimized_witness, flush=True)
    print(await qualia.add_evidence('minimized_witness', description='Persistent artificial interaction obstruction minimized over profile subsets and greedily over eligibility; bitmasks label ballots, committees, and support sets'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
