#!/usr/bin/env python3
"""Search arbitrary EVERY-only SOME violations on two-voter squares."""
import argparse
import asyncio
import json
import sys
import time
from importlib import import_module
from pathlib import Path

import qualia
from z3 import And, Bool, BoolVal, If, Implies, Not, Or, Sum, is_true, sat, unsat

sys.path.insert(0, '.')
direct = import_module('s5.session-30m.multibranch.direct')
branch = import_module('s5.session-30m.multibranch.search')
persistent = import_module('s5.session-30m.multibranch.persistent')
from square_search import formula_setup, decoded, profiles_from_states, assignment_constraints
from verify import masks, events
from check_full import some_violations

TASK = 'T-9119de2127f7'
ROOT = Path('s5/session-30m/multibranch')


def constraints(solver, old, new, jr, evexpr, m, k):
    x = [Bool(f'general_x_{c}') for c in range(m)]
    solver.add(Or(x), Sum([If(z, 1, 0) for z in x]) <= k)
    solver.add(*[new[1][c] == Or(old[1][c], x[c]) for c in range(m)])
    selected = persistent.add_rule(solver, jr, evexpr, x, m, k)
    for w in masks(m, k):
        solver.add(Implies(selected[3, w], Not(direct.support_subset(x, w, m))))
    return x, selected


def control():
    n, m, k = 2, 3, 2
    solver, old, new, bg, _, evexpr = formula_setup(n, m, k)
    ws = masks(m, k)
    allowed = [set(ws), {3, 6}, {6}, {6}]
    fake = {(a, w): BoolVal(w in allowed[a]) for a in range(4) for w in ws}
    x, selected = constraints(solver, old, new, fake, evexpr, m, k)
    solver.add(*assignment_constraints(old, new, bg, [4, 6, 2, 3], [], m))
    solver.add(*[x[c] == BoolVal(bool(3 & (1 << c))) for c in range(m)])
    assert solver.check() == sat
    model = solver.model()
    rule = [{w for w in ws if is_true(model.eval(selected[a, w], model_completion=True))} for a in range(4)]
    ev = list(events(profiles_from_states([4, 6, 2, 3], []), m, k))
    assert any(a == 1 and b == 3 and support == 3 for a, b, _, support, _ in some_violations(rule, ev))
    return {'artificial_control':True, 'selected':[sorted(r) for r in rule]}


def search(n, m, k, seconds):
    start = time.monotonic()
    solver, old, new, bg, jr, evexpr = formula_setup(n, m, k)
    x, selected = constraints(solver, old, new, jr, evexpr, m, k)
    remaining = int(1000 * (seconds - (time.monotonic() - start)))
    if remaining <= 0:
        verdict = None
    else:
        solver.set(timeout=remaining)
        verdict = solver.check()
    result = {'method':'square-witness-symbolic', 'n':n, 'm':m, 'k':k,
              'scope':'arbitrary strict two-voter square; all JR and EVERY events; SOME violation',
              'status':'solver_unknown' if verdict is None or verdict not in (sat, unsat) else ('conflict_found' if verdict == sat else 'condition_unsat'),
              'cases':1 if verdict == sat else 0, 'wall_seconds':float(time.monotonic() - start),
              'time_limit_seconds':seconds, 'example':None, 'witness':None}
    if verdict == sat:
        model = solver.model()
        states, background = decoded(model, old, new, bg, m)
        profiles = profiles_from_states(states, background)
        xmask = sum(1 << c for c in range(m) if is_true(model.eval(x[c], model_completion=True)))
        ws, allowed, ev, full, deletions, stats, every, _ = branch.inspect_graph(profiles, m, k)
        rule = [{w for w in ws if is_true(model.eval(selected[a, w], model_completion=True))} for a in range(4)]
        assert all(rule) and all(rule[a] <= allowed[a] for a in range(4))
        for a, b, _, support in ev:
            assert not all(w & support == support for w in rule[a]) or all(w & support == support for w in rule[b])
        assert (1, 3, 1, xmask) in ev
        assert any(a == 1 and b == 3 and support == xmask for a, b, _, support, _ in some_violations(rule, ev))
        greatest_violation = any(a == 1 and b == 3 and support == xmask for a, b, _, support, _ in some_violations(every, ev)) if all(every) else False
        result['example'] = {'profiles':profiles, 'x':xmask, 'greatest_every_some_violation':greatest_violation, 'allowed':[sorted(a) for a in allowed],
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
    result = control() if a.control else search(a.n, a.m, a.k, a.seconds)
    (ROOT / (a.label + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    if a.record and not a.control:
        fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
        table = qualia.table('q13-multibranch-20261202', title='Multi-branch JR graph search')
        print('table receipt:', await table.write([{key:result[key] for key in fields}], row_ids=[f'{TASK}:{a.label}']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
