#!/usr/bin/env python3
"""Search two-voter squares for incompatible direct support obligations.

Actual JR eligibility, arbitrary shared background and all book-style events.
No committee is artificially excluded. Each concrete graph is independently
checked against group-JR and full-event SAT.
"""
import argparse
import asyncio
import json
import sys
import time
from importlib import import_module
from pathlib import Path

import qualia
from tqdm import tqdm
from z3 import And, Bool, BoolVal, If, Implies, Not, Or, Sum, is_true, sat, unsat

sys.path.insert(0, 's5/jr-synthesis')
sys.path.insert(0, 's5/branching')
from square_search import formula_setup, decoded, profiles_from_states, masks
sys.path.insert(0, '.')
multibranch = import_module('s5.session-30m.multibranch.search')
inspect_graph, certificate = multibranch.inspect_graph, multibranch.certificate

TASK = 'T-9119de2127f7'
OUT = Path('s5/session-30m/multibranch')


def support_subset(bits, w, m):
    return And([Not(bits[c]) for c in range(m) if not w & (1 << c)])


def add_conditions(solver, old, new, jr, m, k, kind):
    x = [Bool(f'direct_x_{c}') for c in range(m)]
    y = [Bool(f'direct_y_{c}') for c in range(m)]
    ws = masks(m, k)
    # Square vertices: 1=(new0,old1), 2=(old0,new1), 3=(new0,new1).
    # x supports 1->3, y supports 2->3.
    for bits, voter in ((x, 1), (y, 0)):
        solver.add(Or(bits), Sum([If(z, 1, 0) for z in bits]) <= k)
        solver.add(*[new[voter][c] == Or(old[voter][c], bits[c]) for c in range(m)])
    solver.add(Sum([If(Or(x[c], y[c]), 1, 0) for c in range(m)]) > k)
    contains_x = {w: support_subset(x, w, m) for w in ws}
    contains_y = {w: support_subset(y, w, m) for w in ws}
    solver.add(*[Implies(jr[2, w], contains_y[w]) for w in ws])
    if kind == 'both-every':
        solver.add(*[Implies(jr[1, w], contains_x[w]) for w in ws])
    else:
        solver.add(Or([And(jr[1, w], contains_x[w]) for w in ws]))
    return x, y


def solve(n, m, k, kind, seconds, limit):
    start = time.monotonic()
    solver, old, new, bg, jr, _ = formula_setup(n, m, k)
    x, y = add_conditions(solver, old, new, jr, m, k, kind)
    samples = []
    status = 'sample_limit'
    witness = None
    for _ in tqdm(range(limit), desc=f'direct {kind} {n}/{m}/{k}'):
        remaining = int(1000 * (seconds - (time.monotonic() - start)))
        if remaining <= 0:
            status = 'time_limit'
            break
        solver.set(timeout=remaining)
        verdict = solver.check()
        if verdict == unsat:
            status = 'no_more_models' if samples else 'condition_unsat'
            break
        if verdict != sat:
            status = 'solver_unknown'
            break
        model = solver.model()
        states, background = decoded(model, old, new, bg, m)
        profiles = profiles_from_states(states, background)
        xmask = sum(1 << c for c in range(m) if is_true(model.eval(x[c], model_completion=True)))
        ymask = sum(1 << c for c in range(m) if is_true(model.eval(y[c], model_completion=True)))
        ws, allowed, ev, full, deleted, stats, every, competing = inspect_graph(profiles, m, k)
        assert (1, 3, 1, xmask) in ev and (2, 3, 0, ymask) in ev
        assert (xmask | ymask).bit_count() > k
        assert all(w & ymask == ymask for w in allowed[2])
        assert any(w & xmask == xmask for w in allowed[1])
        if kind == 'both-every':
            assert all(w & xmask == xmask for w in allowed[1])
            assert not stats['sat']
        if not stats['sat']:
            status = 'obstruction_found'
            witness = certificate(profiles, m, k)
        samples.append({'profiles': profiles, 'x': xmask, 'y': ymask,
                        'allowed': [sorted(s) for s in allowed],
                        'every': [sorted(s) for s in every],
                        'full': [sorted(s) for s in full], 'sat': stats['sat'],
                        'some_deletions': deleted['some'], 'competing_targets': competing})
        if witness:
            break
        # Exclude the entire labelled square, irrespective of support witnesses.
        rows = [old[0], new[0], old[1], new[1], *bg]
        values = [*states, *background]
        solver.add(Or([bit != BoolVal(bool(mask & (1 << c)))
                       for row, mask in zip(rows, values) for c, bit in enumerate(row)]))
    return {'method': 'direct-symbolic', 'n': n, 'm': m, 'k': k,
            'scope': f'two-voter square; {kind}; same target; |X union Y|>k; all JR and book events',
            'status': status, 'cases': len(samples), 'wall_seconds': float(time.monotonic() - start),
            'time_limit_seconds': seconds, 'limit': limit, 'samples': samples, 'witness': witness}


async def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, required=True)
    p.add_argument('--m', type=int, required=True)
    p.add_argument('--k', type=int, required=True)
    p.add_argument('--kind', choices=['both-every', 'some-every'], required=True)
    p.add_argument('--seconds', type=float, default=60)
    p.add_argument('--limit', type=int, default=100)
    p.add_argument('--label', required=True)
    p.add_argument('--record', action='store_true')
    a = p.parse_args()
    result = solve(a.n, a.m, a.k, a.kind, a.seconds, a.limit)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / (a.label + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'samples'}), flush=True)
    if a.record:
        fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
        table = qualia.table('q13-multibranch-20261202', title='Multi-branch JR graph search')
        print('table receipt:', await table.write([{key: result[key] for key in fields}],
                                                  row_ids=[f'{TASK}:{a.label}']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
