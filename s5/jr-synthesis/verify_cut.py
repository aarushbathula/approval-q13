#!/usr/bin/env python3
"""Exhaustively check the two JR structural cuts in a small full domain."""
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/conflict')
from verify import eligible, masks


async def main():
    n, m, k = 3, 3, 2
    profiles = list(itertools.product(range(1 << m), repeat=n))
    committees = masks(m, k)
    jr = {(p, w): eligible(p, w, m, k) for p in profiles for w in committees}
    invariant_tests = directional_tests = 0
    for p in tqdm(profiles, desc='JR multi-voter invariance'):
        for q in profiles:
            changed = [i for i in range(n) if p[i] != q[i]]
            for w in committees:
                if all(p[i] & w and q[i] & w for i in changed):
                    assert jr[p, w] == jr[q, w]
                    invariant_tests += 1
        for i in range(n):
            for b in range(1 << m):
                if p[i] & b != p[i] or p[i] == b:
                    continue
                q = p[:i] + (b,) + p[i+1:]
                for w in committees:
                    before, after = jr[p, w], jr[q, w]
                    if p[i] & w:
                        assert before == after
                    elif b & w:
                        assert not before or after
                    else:
                        assert before or not after
                    directional_tests += 1
    result = {'n': n, 'm': m, 'k': k, 'invariance_checks': invariant_tests,
              'directional_checks': directional_tests, 'failed_checks': 0}
    Path('s5/jr-synthesis/cut-checks.json').write_text(json.dumps(result, indent=2) + '\n')
    cut_check_summary = [f'{key}={value}' for key, value in result.items()]
    print(result, flush=True)
    print(await qualia.add_evidence('cut_check_summary', description='Exhaustive small-domain checks of multi-voter invariance and JR transition directions'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
