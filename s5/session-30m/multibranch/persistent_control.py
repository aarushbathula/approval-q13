#!/usr/bin/env python3
"""Check persistent-square symbolic predicate against explicit EVERY closure."""
import argparse
import asyncio
import itertools
import json
import sys
from importlib import import_module
from pathlib import Path

import qualia
from tqdm import tqdm
from z3 import sat, unsat

sys.path.insert(0, '.')
direct = import_module('s5.session-30m.multibranch.direct')
persistent = import_module('s5.session-30m.multibranch.persistent')
branch = import_module('s5.session-30m.multibranch.search')
from square_search import formula_setup, assignment_constraints, profiles_from_states, transitions


def explicit(profiles, m, k):
    _, allowed, ev, _, _, _, every, _ = branch.inspect_graph(profiles, m, k)
    assert all(every)
    xs = [x for a, b, voter, x in ev if (a, b, voter) == (1, 3, 1)]
    ys = [y for a, b, voter, y in ev if (a, b, voter) == (2, 3, 0)]
    return any((x | y).bit_count() > k and all(w & y == y for w in allowed[2])
               and any(w & x == x for w in every[1]) for x, y in itertools.product(xs, ys))


def compare(n, m, k, graphs, desc):
    solver, old, new, bg, jr, evexpr = formula_setup(n, m, k)
    x, _ = direct.add_conditions(solver, old, new, jr, m, k, 'some-every')
    persistent.add_rule(solver, jr, evexpr, x, m, k)
    checked = positive = 0
    for states, background in tqdm(graphs, desc=desc):
        profiles = profiles_from_states(states, background)
        expected = explicit(profiles, m, k)
        solver.push()
        solver.add(*assignment_constraints(old, new, bg, states, background, m))
        solver.set(timeout=10000)
        verdict = solver.check()
        solver.pop()
        assert verdict in (sat, unsat) and (verdict == sat) == expected
        checked += 1
        positive += int(expected)
    return checked, positive


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    trans = transitions(3, 2)
    tiny = [([*a, *b], []) for a, b in itertools.product(trans, repeat=2)]
    saved = json.loads(Path('s5/session-30m/multibranch/direct-some-864.json').read_text())
    real = []
    for sample in saved['samples']:
        p = sample['profiles']
        states = [p[0][0], p[1][0], p[0][1], p[2][1]]
        real.append((states, p[0][2:]))
    tiny_count, tiny_positive = compare(2, 3, 2, tiny, 'tiny squares')
    real_count, real_positive = compare(8, 6, 4, real, 'sample squares')
    record = {'tiny_squares_checked':tiny_count, 'tiny_positive':tiny_positive,
              'real_squares_checked':real_count, 'real_positive':real_positive}
    print(json.dumps(record), flush=True)
    if not args.record:
        return
    table = qualia.table('q13-persistent-controls-20261202', title='Persistent solver cross-checks')
    print('table receipt:', await table.write([record], row_ids=['T-9119de2127f7:persistent-control']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
