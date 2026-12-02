#!/usr/bin/env python3
"""Verify selected score-rule family instances with literal JR voter groups."""
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia

sys.path.insert(0, 's5/conflict')
from verify import eligible, masks
from score_family import winners

OUT = Path('s5/session-30m/some-witness/score-family-replay.json')


def run(k, q, family):
    a, b, c, d = (1 << i for i in range(4))
    if family == 'some':
        source = [a] * q + [b | c | d] * (2 * q)
    else:
        source = [a] * q + [b] * q + [c | d] * q
    for j in range(4, k + 1):
        source.extend([1 << j] * q)
    target = source.copy()
    target[0] |= b
    result = []
    for profile in (source, target):
        allowed = [w for w in masks(k + 1, k) if eligible(profile, w, k + 1, k)]
        scores = {w: sum((ballot & w).bit_count() for ballot in profile) for w in allowed}
        top = max(scores.values())
        selected = sorted(w for w in allowed if scores[w] == top)
        assert (selected, top) == winners(profile, k + 1, k)
        result.append(selected)
    support = a | b
    some_bad = any(w & support == support for w in result[0]) and not any(w & support == support for w in result[1])
    every_bad = all(w & support == support for w in result[0]) and any(w & support != support for w in result[1])
    assert some_bad if family == 'some' else every_bad
    return {'family': family, 'k': k, 'quota': q, 'n': len(source), 'm': k + 1,
            'group_jr_agrees': True, 'some_violation': some_bad, 'every_violation': every_bad}


async def main():
    rows = [run(k, q, family) for k, q, family in itertools.product((3, 4, 5), (1, 2), ('some', 'every'))]
    OUT.write_text(json.dumps(rows, indent=2) + '\n')
    print(json.dumps(rows), flush=True)
    table = qualia.table('s5-score-family-literal-replay', title='Voter-group replay of approval-score counterexamples', replace_own=True)
    print('Evidence receipt:', await table.write(rows, row_ids=[f"{r['family']}:{r['k']}:{r['quota']}" for r in rows]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
