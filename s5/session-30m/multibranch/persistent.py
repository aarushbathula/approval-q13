#!/usr/bin/env python3
"""Search complete two-voter squares for a surviving EVERY-only SOME conflict."""
import argparse
import asyncio
import json
import sys
import time
from importlib import import_module
from pathlib import Path

import qualia
from z3 import And, Bool, BoolVal, Implies, Not, Or, is_true, sat, unsat

sys.path.insert(0, '.')
direct = import_module('s5.session-30m.multibranch.direct')
branch = import_module('s5.session-30m.multibranch.search')
from square_search import formula_setup, decoded, profiles_from_states, assignment_constraints
from verify import masks, events
from check_full import valid_rule, some_violations

TASK = 'T-9119de2127f7'
ROOT = Path('s5/session-30m/multibranch')


def add_rule(solver, jr, evexpr, xbits, m, k):
    ws = masks(m, k)
    selected = {(a, w): Bool(f'selected_{a}_{w}') for a in range(4) for w in ws}
    for a in range(4):
        solver.add(Or([selected[a, w] for w in ws]))
        solver.add(*[Implies(selected[a, w], jr[a, w]) for w in ws])
    for (a, b, support), event in evexpr.items():
        outside_source = Or([selected[a, w] for w in ws if w & support != support])
        for w in ws:
            if w & support != support:
                solver.add(Or(Not(event), outside_source, Not(selected[b, w])))
    solver.add(Or([And(selected[1, w], direct.support_subset(xbits, w, m)) for w in ws]))
    return selected


def controls():
    n, m, k = 2, 3, 2
    solver, old, new, bg, _, evexpr = formula_setup(n, m, k)
    ws = masks(m, k)
    allowed = [set(ws), {3, 6}, {6}, {6}]
    fake_jr = {(a, w): BoolVal(w in allowed[a]) for a in range(4) for w in ws}
    x, y = direct.add_conditions(solver, old, new, fake_jr, m, k, 'some-every')
    selected = add_rule(solver, fake_jr, evexpr, x, m, k)
    solver.add(*assignment_constraints(old, new, bg, [4, 6, 2, 3], [], m))
    solver.add(*[x[c] == BoolVal(bool(3 & (1 << c))) for c in range(m)])
    solver.add(*[y[c] == BoolVal(bool(6 & (1 << c))) for c in range(m)])
    assert solver.check() == sat
    model = solver.model()
    rule = [{w for w in ws if is_true(model.eval(selected[a, w], model_completion=True))} for a in range(4)]
    profiles = profiles_from_states([4, 6, 2, 3], [])
    ev = list(events(profiles, m, k))
    assert any(a == 1 and b == 3 and support == 3 for a, b, _, support, _ in some_violations(rule, ev))
    for a, b, _, support in ev:
        assert not all(w & support == support for w in rule[a]) or all(w & support == support for w in rule[b])
    return {'planted_artificial_every_rule': [sorted(r) for r in rule], 'control_passed': True}


def search(n, m, k, seconds):
    start = time.monotonic()
    solver, old, new, bg, jr, evexpr = formula_setup(n, m, k)
    x, y = direct.add_conditions(solver, old, new, jr, m, k, 'some-every')
    selected = add_rule(solver, jr, evexpr, x, m, k)
    remaining = int(1000 * (seconds - (time.monotonic() - start)))
    if remaining <= 0:
        verdict = None
    else:
        solver.set(timeout=remaining)
        verdict = solver.check()
    result = {'method':'persistent-symbolic', 'n':n, 'm':m, 'k':k,
              'scope':'two-voter square; all JR/book EVERY; selected SOME witness survives',
              'status':'solver_unknown' if verdict is None or verdict not in (sat, unsat) else ('conflict_found' if verdict == sat else 'condition_unsat'),
              'cases':1 if verdict == sat else 0, 'wall_seconds':float(time.monotonic() - start),
              'time_limit_seconds':seconds, 'example':None, 'witness':None}
    if verdict == sat:
        model = solver.model()
        states, background = decoded(model, old, new, bg, m)
        profiles = profiles_from_states(states, background)
        xmask = sum(1 << c for c in range(m) if is_true(model.eval(x[c], model_completion=True)))
        ymask = sum(1 << c for c in range(m) if is_true(model.eval(y[c], model_completion=True)))
        ws, allowed, ev, full, deletions, stats, every, _ = branch.inspect_graph(profiles, m, k)
        rule = [{w for w in ws if is_true(model.eval(selected[a, w], model_completion=True))} for a in range(4)]
        assert all(rule) and all(rule[a] <= allowed[a] for a in range(4))
        for a, b, _, support in ev:
            assert not all(w & support == support for w in rule[a]) or all(w & support == support for w in rule[b])
        assert (1, 3, 1, xmask) in ev and (2, 3, 0, ymask) in ev
        assert any(a == 1 and b == 3 and support == xmask for a, b, _, support, _ in some_violations(rule, ev))
        assert any(a == 1 and b == 3 and support == xmask for a, b, _, support, _ in some_violations(every, ev))
        result['example'] = {'profiles':profiles, 'x':xmask, 'y':ymask,
                             'allowed':[sorted(a) for a in allowed],
                             'every':[sorted(a) for a in every], 'full':[sorted(a) for a in full],
                             'selected':[sorted(a) for a in rule], 'full_sat':stats['sat'],
                             'some_deletions':deletions['some']}
        if not stats['sat']:
            result['status'] = 'obstruction_found'
            result['witness'] = branch.certificate(profiles, m, k)
    return result


async def main():
    p = argparse.ArgumentParser()
    p.add_argument('--control', action='store_true')
    p.add_argument('--n', type=int, default=8)
    p.add_argument('--m', type=int, default=6)
    p.add_argument('--k', type=int, default=4)
    p.add_argument('--seconds', type=float, default=120)
    p.add_argument('--label', required=True)
    p.add_argument('--record', action='store_true')
    a = p.parse_args()
    result = controls() if a.control else search(a.n, a.m, a.k, a.seconds)
    (ROOT / (a.label + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    if a.record and a.control:
        control_passed = result['control_passed']
        print('control evidence:', await qualia.add_evidence('control_passed', description='Planted artificial square satisfies EVERY but violates SOME under persistent-witness encoding'), flush=True)
    if a.record and not a.control:
        fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
        table = qualia.table('q13-multibranch-20261202', title='Multi-branch JR graph search')
        print('table receipt:', await table.write([{key:result[key] for key in fields}], row_ids=[f'{TASK}:{a.label}']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
