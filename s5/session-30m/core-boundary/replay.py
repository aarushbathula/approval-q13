#!/usr/bin/env python3
"""Compare labelled topological sweep against literal-group JR and EVERY deletion."""
import asyncio
import itertools
import json
import subprocess
import sys
from pathlib import Path

import qualia

sys.path.insert(0, 's5/conflict')
from verify import eligible, masks

DUMP = Path('s5/session-30m/core-boundary/replay-dump.txt')
BINARY = 's5/session-30m/core-boundary/downset'


def subsets(x):
    return [i for i in range(x + 1) if i & x == i]


def check(top, m, k):
    n = len(top)
    positions = [(i, c) for i, b in enumerate(top) for c in range(m) if b & (1 << c)]
    d = len(positions)
    argv = [BINARY, str(n), str(m), str(k), '1', str(d), '1', '20', str(DUMP), *(str(b) for b in top)]
    proc = subprocess.run(argv, check=True, capture_output=True, text=True, timeout=40)
    summary = json.loads(proc.stdout)
    assert summary['status'] == 'pass', summary
    profiles = list(itertools.product(*(subsets(x) for x in top)))
    assert len(profiles) == 2 ** d == summary['profiles_checked']
    ws = masks(m, k)
    rows = {p: {w for w in ws if eligible(p, w, m, k)} for p in profiles}
    # Iterate all support sets explicitly, including overlap with the old ballot.
    changed = True
    while changed:
        changed = False
        for p in profiles:
            for i, old in enumerate(p):
                for x in range(1, 1 << m):
                    new = old | x
                    if new == old or new & ~top[i] or x.bit_count() > k:
                        continue
                    if not all(w & x == x for w in rows[p]):
                        continue
                    target = list(p); target[i] = new; target = tuple(target)
                    updated = {w for w in rows[target] if w & x == x}
                    if updated != rows[target]:
                        rows[target] = updated
                        changed = True
    actual = {}
    for line in DUMP.read_text().splitlines():
        idx, force, core, *winners = map(int, line.split())
        p = tuple(sum(1 << c for j, (v, c) in enumerate(positions) if v == i and idx & (1 << j)) for i in range(n))
        actual[p] = set(winners)
        intersection = (1 << m) - 1
        for w in winners:
            intersection &= w
        assert winners and core == intersection
        assert all(w & force == force for w in winners)
    assert len(actual) == len(rows)
    for p in profiles:
        assert actual[p] == rows[p], (p, sorted(actual[p]), sorted(rows[p]))
    if top == (3, 3, 4, 4):
        assert rows[top] == {5, 6}
        assert 5 in rows[(2, 3, 4, 4)] and 6 in rows[(1, 3, 4, 4)]
    if top == (1, 1, 2, 3, 4, 5):
        assert rows[top] == {7}
        assert {w for w in ws if eligible(top, w, m, k)} == {7, 11, 13}
    return {'n': n, 'm': m, 'k': k, 'profiles': len(profiles), 'top': top, 'match': True}


async def main():
    controls = [((2, 9, 18, 2, 12, 16), 5, 3), ((1, 3, 4, 4), 4, 2),
                ((1, 2, 3, 0), 3, 2), ((3, 3, 4, 4), 4, 2),
                ((1, 1, 2, 3, 4, 5), 4, 3)]
    results = [check(*control) for control in controls]
    replay_summary = [json.dumps(row, sort_keys=True) for row in results]
    print(json.dumps(results), flush=True)
    print('Evidence receipt:', await qualia.add_evidence('replay_summary', description='Per-profile agreement with literal JR and EVERY deletion, including planted conditional conflict and full-core forcing controls'), flush=True)
    DUMP.unlink()


if __name__ == '__main__':
    asyncio.run(main())
