#!/usr/bin/env python3
"""CEGIS and exhaustive checks on two-voter support-addition squares.

Run from workspace root. Each profile has both varying voters and a shared
labelled background; both support additions are strict and have size <= k.
Every size-k committee and every book support event is represented.
"""
import argparse
import asyncio
import itertools
import json
import math
import sys
import time
from pathlib import Path

import qualia
from tqdm import tqdm
from z3 import And, Bool, BoolVal, If, Not, Or, Solver, Sum, is_true, sat, unsat

sys.path.insert(0, 's5/conflict')
sys.path.insert(0, 's5/full-conflict')
from verify import eligible as group_jr, events, masks
from check_full import explicit_closure, sat_check, valid_rule

TASK = 'T-a2d777484f41'


def profiles_from_states(states, background):
    a0, a1, b0, b1 = states
    return [(a0, b0, *background), (a1, b0, *background),
            (a0, b1, *background), (a1, b1, *background)]


def candidate_jr(profile, committee, m, k):
    threshold = (len(profile) + k - 1) // k
    return all(sum(bool(ballot & (1 << c)) and not ballot & committee
                   for ballot in profile) < threshold for c in range(m))


def actual_rule(profiles, m, k):
    committees = masks(m, k)
    allowed = [{w for w in committees if candidate_jr(p, w, m, k)} for p in profiles]
    all_events = list(events(profiles, m, k))
    closure, _ = explicit_closure(allowed, all_events)
    if all(closure):
        assert valid_rule(closure, all_events)
    return committees, allowed, all_events, closure


def formula_setup(n, m, k):
    old = [[Bool(f'old_{i}_{c}') for c in range(m)] for i in range(2)]
    new = [[Bool(f'new_{i}_{c}') for c in range(m)] for i in range(2)]
    bg = [[Bool(f'bg_{i}_{c}') for c in range(m)] for i in range(n - 2)]
    solver = Solver()
    for i in range(2):
        changes = [And(new[i][c], Not(old[i][c])) for c in range(m)]
        solver.add(*[Or(Not(old[i][c]), new[i][c]) for c in range(m)])
        solver.add(Or(changes), Sum([If(t, 1, 0) for t in changes]) <= k)
    p = [[old[0], old[1], *bg], [new[0], old[1], *bg],
         [old[0], new[1], *bg], [new[0], new[1], *bg]]
    ws = masks(m, k)
    threshold = (n + k - 1) // k
    jr = {(a, w): And([Sum([If(And(p[a][i][c],
                         Not(Or([p[a][i][j] for j in range(m) if w & (1 << j)]))), 1, 0)
                         for i in range(n)]) < threshold for c in range(m)])
          for a in range(4) for w in ws}
    event_expr = {}
    for a, b, voter in ((0, 1, 0), (2, 3, 0), (0, 2, 1), (1, 3, 1)):
        for x in range(1, 1 << m):
            if x.bit_count() <= k:
                event_expr[a, b, x] = And([new[voter][c] == Or(old[voter][c], BoolVal(bool(x & (1 << c))))
                                             for c in range(m)])
    return solver, old, new, bg, jr, event_expr


def fixed_rule_validity(rule, jr, event_expr):
    clauses = [jr[a, w] for a, choices in enumerate(rule) for w in choices]
    for (a, b, x), event in event_expr.items():
        source_some = any(w & x == x for w in rule[a])
        target_some = any(w & x == x for w in rule[b])
        source_all = all(w & x == x for w in rule[a])
        target_all = all(w & x == x for w in rule[b])
        if (source_some and not target_some) or (source_all and not target_all):
            clauses.append(Not(event))
    return And(clauses)


def decoded(model, old, new, bg, m):
    def bitmask(row):
        return sum((1 << c) for c in range(m) if is_true(model.eval(row[c], model_completion=True)))
    return [bitmask(old[0]), bitmask(new[0]), bitmask(old[1]), bitmask(new[1])], [bitmask(row) for row in bg]


def assignment_constraints(old, new, bg, states, background, m):
    rows = [old[0], new[0], old[1], new[1], *bg]
    vals = [*states, *background]
    return [bit == BoolVal(bool(mask & (1 << c))) for row, mask in zip(rows, vals)
            for c, bit in enumerate(row)]


def transitions(m, k):
    return [(a, b) for a in range(1 << m) for b in range(1 << m)
            if a != b and a & b == a and (a ^ b).bit_count() <= k]


def exhaustive(n, m, k):
    start = time.monotonic()
    tr = transitions(m, k)
    total = len(tr) ** 2 * (1 << (m * (n - 2)))
    count = bad = 0
    for first, second, bg in tqdm(itertools.product(tr, tr, itertools.product(range(1 << m), repeat=n-2)),
                                  total=total, desc=f'exhaustive {n}/{m}/{k}'):
        profiles = profiles_from_states((*first, *second), bg)
        ws, allowed, ev, closure = actual_rule(profiles, m, k)
        assert all(group_jr(p, w, m, k) == (w in allowed[a])
                   for a, p in enumerate(profiles) for w in ws)
        if not all(closure):
            assert not sat_check(allowed, ws, ev)['sat']
            bad += 1
        count += 1
    return {'method': 'exhaustive', 'n': n, 'm': m, 'k': k,
            'scope': 'strict square, labelled backgrounds, all events and committees',
            'status': 'compatible_all' if not bad else 'obstruction_found', 'cases': count,
            'wall_seconds': time.monotonic() - start, 'obstructions': bad, 'expected': total}


def cegis(n, m, k, max_iterations, seconds):
    start = time.monotonic()
    solver, old, new, bg, jr, event_expr = formula_setup(n, m, k)
    rounds = 0
    status = 'unknown'
    witness = None
    for iteration in tqdm(range(max_iterations), desc=f'CEGIS {n}/{m}/{k}'):
        remaining_ms = int(1000 * (seconds - (time.monotonic() - start)))
        if remaining_ms <= 0:
            status = 'time_limit'; break
        solver.set(timeout=remaining_ms)
        verdict = solver.check()
        if verdict == unsat:
            status = 'compatible_all'; break
        if verdict != sat:
            status = 'solver_unknown'; break
        model = solver.model()
        states, background = decoded(model, old, new, bg, m)
        profiles = profiles_from_states(states, background)
        ws, allowed, all_events, closure = actual_rule(profiles, m, k)
        # Check every symbolic JR literal against the independent group definition.
        for a, p in enumerate(profiles):
            for w in ws:
                assert is_true(model.eval(jr[a, w], model_completion=True)) == group_jr(p, w, m, k)
        if not all(closure):
            assert not sat_check(allowed, ws, all_events)['sat']
            status = 'obstruction_found'
            witness = {'profiles': profiles, 'allowed': [sorted(x) for x in allowed],
                       'events': all_events, 'n': n, 'm': m, 'k': k}
            break
        formula = fixed_rule_validity(closure, jr, event_expr)
        assert is_true(model.eval(formula, model_completion=True)), 'symbolic rule validity mismatch'
        solver.add(Not(formula))
        rounds += 1
    else:
        status = 'iteration_limit'
    return {'method': 'cegis', 'n': n, 'm': m, 'k': k,
            'scope': 'strict square, labelled backgrounds, all events and committees',
            'status': status, 'cases': rounds, 'wall_seconds': time.monotonic() - start,
            'witness': witness, 'max_iterations': max_iterations, 'time_limit': seconds}


def controls():
    # Cross-check symbolic validity for all candidate rules on a tiny fixed
    # square, including invalid rules, and compare independent JR calculations.
    n, m, k = 2, 2, 1
    solver, old, new, bg, jr, event_expr = formula_setup(n, m, k)
    ws = masks(m, k)
    subsets = [{w for j, w in enumerate(ws) if mask & (1 << j)} for mask in range(1, 1 << len(ws))]
    checked = 0
    for first, second in itertools.product(transitions(m, k), repeat=2):
        states = [*first, *second]
        profiles = profiles_from_states(states, [])
        ev = list(events(profiles, m, k))
        solver.push()
        solver.add(*assignment_constraints(old, new, bg, states, [], m))
        assert solver.check() == sat
        model = solver.model()
        for a, p in enumerate(profiles):
            for w in ws:
                assert is_true(model.eval(jr[a, w], model_completion=True)) == group_jr(p, w, m, k)
        for rule in itertools.product(subsets, repeat=4):
            explicit = all(group_jr(p, w, m, k) for p, row in zip(profiles, rule) for w in row) and valid_rule(rule, ev)
            symbolic = is_true(model.eval(fixed_rule_validity(rule, jr, event_expr), model_completion=True))
            assert explicit == symbolic
            checked += 1
        solver.pop()
    # A true impossible artificial eligibility family verifies the independent
    # full-event SAT checker, using the saved persistent four-profile control.
    data = json.loads(Path('s5/lift/minimized.json').read_text())
    p = [tuple(x) for x in data['profiles']]
    allowed = [set(x) for x in data['eligible']]
    control_unsat = not sat_check(allowed, masks(data['m'], data['k']), list(events(p, data['m'], data['k'])))['sat']
    assert control_unsat
    return {'symbolic_vs_direct_rule_checks': checked, 'artificial_unsat_detected': control_unsat}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['controls', 'exhaustive', 'cegis'])
    ap.add_argument('--n', type=int, default=2); ap.add_argument('--m', type=int, default=2); ap.add_argument('--k', type=int, default=1)
    ap.add_argument('--seconds', type=float, default=60); ap.add_argument('--iterations', type=int, default=10000)
    ap.add_argument('--label', required=True); ap.add_argument('--record', action='store_true')
    args = ap.parse_args()
    if args.mode == 'controls':
        result = controls()
    elif args.mode == 'exhaustive':
        result = exhaustive(args.n, args.m, args.k)
    else:
        result = cegis(args.n, args.m, args.k, args.iterations, args.seconds)
    print(json.dumps(result), flush=True)
    Path(f's5/jr-synthesis/{args.label}.json').write_text(json.dumps(result, indent=2) + '\n')
    if args.record and args.mode != 'controls':
        fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
        row = {field: result[field] for field in fields}
        table = qualia.table('q13-jr-synthesis-20261201', title='JR multi-voter synthesis results')
        print('table receipt:', await table.write([row], row_ids=[f'{TASK}:{args.label}']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
