#!/usr/bin/env python3
"""Exhaustive tiny direct-query checks and positive planted controls."""
import argparse
import asyncio
import itertools
import json
import sys
from importlib import import_module
from pathlib import Path

import qualia
from tqdm import tqdm
from z3 import BoolVal, sat, unsat

sys.path.insert(0, '.')
direct = import_module('s5.session-30m.multibranch.direct')
branch = import_module('s5.session-30m.multibranch.search')
from square_search import assignment_constraints, formula_setup, profiles_from_states, transitions
from verify import eligible, events, masks
from check_full import sat_check


def direct_predicate(profiles, m, k, kind):
    ws = masks(m, k)
    allowed = [{w for w in ws if eligible(p, w, m, k)} for p in profiles]
    ev = list(events(profiles, m, k))
    left = [x for a, b, i, x in ev if (a, b, i) == (1, 3, 1)]
    right = [y for a, b, i, y in ev if (a, b, i) == (2, 3, 0)]
    for x, y in itertools.product(left, right):
        if (x | y).bit_count() <= k:
            continue
        first = all(w & x == x for w in allowed[1]) if kind == 'both-every' else any(w & x == x for w in allowed[1])
        if first and all(w & y == y for w in allowed[2]):
            return True
    return False


def exhaustive_tiny():
    n, m, k = 2, 3, 2
    trans = transitions(m, k)
    comparisons = 0
    positive = {'some-every': 0, 'both-every': 0}
    for kind in positive:
        solver, old, new, bg, jr, _ = formula_setup(n, m, k)
        direct.add_conditions(solver, old, new, jr, m, k, kind)
        for a, b in tqdm(itertools.product(trans, repeat=2), total=len(trans)**2, desc=f'control {kind}'):
            states = [*a, *b]
            profiles = profiles_from_states(states, [])
            expected = direct_predicate(profiles, m, k, kind)
            solver.push()
            solver.add(*assignment_constraints(old, new, bg, states, [], m))
            verdict = solver.check()
            solver.pop()
            assert verdict in (sat, unsat)
            assert (verdict == sat) == expected
            comparisons += 1
            positive[kind] += int(expected)
    return comparisons, positive


def artificial_control():
    n, m, k = 2, 3, 2
    solver, old, new, bg, _, _ = formula_setup(n, m, k)
    ws = masks(m, k)
    # Non-JR eligibilities intentionally plant incompatible unanimous forces.
    allowed = [set(ws), {3}, {6}, set(ws)]
    fake_jr = {(a, w): BoolVal(w in allowed[a]) for a in range(4) for w in ws}
    x, y = direct.add_conditions(solver, old, new, fake_jr, m, k, 'both-every')
    states = [4, 6, 2, 3]
    solver.add(*assignment_constraints(old, new, bg, states, [], m))
    solver.add(*[x[c] == BoolVal(bool(3 & (1 << c))) for c in range(m)])
    solver.add(*[y[c] == BoolVal(bool(6 & (1 << c))) for c in range(m)])
    assert solver.check() == sat
    profiles = profiles_from_states(states, [])
    assert not sat_check(allowed, ws, list(events(profiles, m, k)))['sat']
    return True


def real_control():
    data = json.loads(Path('s5/session-30m/multibranch/direct-some-864.json').read_text())
    row = data['samples'][0]
    profiles = [tuple(p) for p in row['profiles']]
    assert direct_predicate(profiles, 6, 4, 'some-every')
    solver, old, new, bg, jr, _ = formula_setup(8, 6, 4)
    x, y = direct.add_conditions(solver, old, new, jr, 6, 4, 'some-every')
    states = [profiles[0][0], profiles[1][0], profiles[0][1], profiles[2][1]]
    solver.add(*assignment_constraints(old, new, bg, states, list(profiles[0][2:]), 6))
    solver.add(*[x[c] == BoolVal(bool(row['x'] & (1 << c))) for c in range(6)])
    solver.add(*[y[c] == BoolVal(bool(row['y'] & (1 << c))) for c in range(6)])
    assert solver.check() == sat
    return True


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    comparisons, positives = exhaustive_tiny()
    artificial = artificial_control()
    real = real_control()
    result = {'tiny_square_comparisons': comparisons, 'tiny_positive': positives,
              'planted_artificial_both_every_sat_and_full_unsat': artificial,
              'real_some_every_sat': real}
    Path('s5/session-30m/multibranch/direct-controls.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    if args.record:
        control_results = [f'{k}={v}' for k, v in result.items()]
        print('evidence:', await qualia.add_evidence('control_results', description='Independent exhaustive tiny-square direct-query comparison and real and artificial positive controls'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
