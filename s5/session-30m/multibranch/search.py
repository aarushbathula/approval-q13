#!/usr/bin/env python3
"""Bounded CEGIS over reconvergent labelled profile graphs with exact JR.

Run from workspace root. Results are graph-restricted; unknown is not SAT/UNSAT.
"""
import argparse
import asyncio
import itertools
import json
import sys
import time
from pathlib import Path

import qualia
from tqdm import tqdm
from z3 import And, Bool, BoolVal, If, Not, Or, Solver, Sum, is_true, sat, unsat

sys.path.insert(0, 's5/branching')
sys.path.insert(0, 's5/jr-synthesis')
sys.path.insert(0, 's5/full-conflict')
sys.path.insert(0, 's5/conflict')
from square_search import candidate_jr
from verify import eligible as group_jr, events, masks
from check_full import explicit_closure, every_closure, some_violations, sat_check, valid_rule

TASK = 'T-9119de2127f7'
OUT = Path('s5/session-30m/multibranch')
TABLE = 'q13-multibranch-20261202'


def setup(n, m, k, shape):
    lengths = {'cube3': [2, 2, 2], 'diamond2': [4, 4]}[shape]
    assert n >= len(lengths)
    solver = Solver()
    axes = [[[Bool(f'v{i}_{s}_{c}') for c in range(m)] for s in range(size)]
            for i, size in enumerate(lengths)]
    bg = [[Bool(f'bg{i}_{c}') for c in range(m)] for i in range(n - len(lengths))]
    for rows in axes:
        if len(rows) == 2:
            old, new = rows
            changed = [And(new[c], Not(old[c])) for c in range(m)]
            solver.add(*[Or(Not(old[c]), new[c]) for c in range(m)])
            solver.add(Or(changed), Sum([If(x, 1, 0) for x in changed]) <= k)
        else:
            a, b, d, u = rows
            solver.add(*[And(Or(Not(a[c]), b[c]), Or(Not(a[c]), d[c]),
                             u[c] == Or(b[c], d[c])) for c in range(m)])
            solver.add(Or([And(b[c], Not(d[c])) for c in range(m)]))
            solver.add(Or([And(d[c], Not(b[c])) for c in range(m)]))
            for upper in (b, d):
                change = [And(upper[c], Not(a[c])) for c in range(m)]
                solver.add(Or(change), Sum([If(x, 1, 0) for x in change]) <= k)
    indices = list(itertools.product(*(range(size) for size in lengths)))
    symbolic = [[axes[i][state] for i, state in enumerate(idx)] + bg for idx in indices]
    ws = masks(m, k)
    threshold = (n + k - 1) // k
    jr = {(a, w): And([Sum([If(And(symbolic[a][i][c],
                    Not(Or([symbolic[a][i][j] for j in range(m) if w & (1 << j)]))), 1, 0)
                    for i in range(n)]) < threshold for c in range(m)])
          for a in range(len(indices)) for w in ws}
    evexpr = {}
    for a, b in itertools.permutations(range(len(indices)), 2):
        diffs = [i for i in range(len(lengths)) if indices[a][i] != indices[b][i]]
        if len(diffs) != 1:
            continue
        voter = diffs[0]
        for x in range(1, 1 << m):
            if x.bit_count() <= k:
                evexpr[a, b, voter, x] = And([
                    symbolic[b][voter][c] == Or(symbolic[a][voter][c], BoolVal(bool(x & (1 << c))))
                    for c in range(m)])
    return solver, axes, bg, indices, jr, evexpr


def decode(model, rows, m):
    return [sum(1 << c for c in range(m) if is_true(model.eval(row[c], model_completion=True))) for row in rows]


def profile_graph(axes, bg, indices):
    return [tuple([axes[i][state] for i, state in enumerate(idx)] + bg) for idx in indices]


def assign(rows, values, m):
    return [bit == BoolVal(bool(mask & (1 << c))) for row, mask in zip(rows, values)
            for c, bit in enumerate(row)]


def fixed_rule_formula(rule, jr, evexpr):
    clauses = [jr[a, w] for a, choices in enumerate(rule) for w in choices]
    for (a, b, _, x), event in evexpr.items():
        if ((any(w & x == x for w in rule[a]) and not any(w & x == x for w in rule[b])) or
            (all(w & x == x for w in rule[a]) and not all(w & x == x for w in rule[b]))):
            clauses.append(Not(event))
    return And(clauses)


def inspect_graph(profiles, m, k):
    ws = masks(m, k)
    allowed = [{w for w in ws if candidate_jr(p, w, m, k)} for p in profiles]
    # All checked graph/committee pairs use an independent group-definition JR test.
    assert all(group_jr(p, w, m, k) == (w in allowed[a])
               for a, p in enumerate(profiles) for w in ws)
    ev = list(events(profiles, m, k))
    full, deleted = explicit_closure(allowed, ev)
    sat_result = sat_check(allowed, ws, ev, full)
    every = every_closure(allowed, ev)
    conflicts = 0
    if all(every):
        for target in range(len(profiles)):
            some = [(a, x) for a, b, _, x in ev if b == target
                    and any(w & x == x for w in every[a])]
            if any(a != b and (x | y).bit_count() > k
                   for (a, x), (b, y) in itertools.combinations(some, 2)):
                conflicts += 1
    return ws, allowed, ev, full, deleted, sat_result, every, conflicts


def competing_example(profiles, choices, ev, k):
    if not all(choices):
        return None
    for target in range(len(profiles)):
        some = [(a, x) for a, b, _, x in ev if b == target
                and any(w & x == x for w in choices[a])]
        for (a, x), (b, y) in itertools.combinations(some, 2):
            if a != b and (x | y).bit_count() > k:
                return {'profiles': profiles, 'source_a': a, 'source_b': b,
                        'target': target, 'support_a': x, 'support_b': y,
                        'source_a_winners': sorted(choices[a]), 'source_b_winners': sorted(choices[b]),
                        'target_winners': sorted(choices[target])}
    return None


def minimize(profiles, m, k):
    remaining = list(profiles)
    while True:
        for i in range(len(remaining)):
            reduced = remaining[:i] + remaining[i+1:]
            if reduced and not inspect_graph(reduced, m, k)[5]['sat']:
                remaining = reduced
                break
        else:
            return remaining


def certificate(profiles, m, k):
    reduced = minimize(profiles, m, k)
    ws, allowed, ev, full, deleted, sat_result, _, _ = inspect_graph(reduced, m, k)
    assert not sat_result['sat']
    assert all(inspect_graph(reduced[:i] + reduced[i+1:], m, k)[5]['sat']
               for i in range(len(reduced)) if len(reduced) > 1)
    return {'profiles': reduced, 'm': m, 'k': k, 'committees': ws,
            'jr_eligible': [sorted(x) for x in allowed], 'events': ev,
            'sat': sat_result, 'deletions': deleted}


def model_check(model, axes, bg, indices, jr, evexpr, n, m, k):
    values = [decode(model, rows, m) for rows in axes]
    background = decode(model, bg, m)
    profiles = profile_graph(values, background, indices)
    result = inspect_graph(profiles, m, k)
    ws, allowed, ev = result[:3]
    assert {key for key, expr in evexpr.items() if is_true(model.eval(expr, model_completion=True))} == set(ev)
    assert all(is_true(model.eval(jr[a, w], model_completion=True)) == (w in allowed[a])
               for a in range(len(profiles)) for w in ws)
    return profiles, result


def controls():
    solver, axes, bg, indices, jr, evexpr = setup(3, 2, 1, 'cube3')
    states = [[0, 1], [0, 2], [0, 1]]
    solver.add(*assign([row for axis in axes for row in axis], [s for axis in states for s in axis], 2))
    assert solver.check() == sat
    model = solver.model()
    profiles, data = model_check(model, axes, bg, indices, jr, evexpr, 3, 2, 1)
    choices = [{1}, {2}, {1, 2}]
    checked = 0
    for rule in itertools.product(choices, repeat=len(profiles)):
        direct = all(group_jr(p, w, 2, 1) for p, winners in zip(profiles, rule) for w in winners) and valid_rule(rule, data[2])
        assert direct == is_true(model.eval(fixed_rule_formula(rule, jr, evexpr), model_completion=True))
        checked += 1
    artificial = json.loads(Path('s5/lift/minimized.json').read_text())
    ap = [tuple(p) for p in artificial['profiles']]
    assert not sat_check([set(a) for a in artificial['eligible']], masks(artificial['m'], artificial['k']),
                         list(events(ap, artificial['m'], artificial['k'])))['sat']
    # Check direct-jump and overlapping events on a two-diamond graph.
    sd, ad, bd, di, dj, de = setup(2, 3, 2, 'diamond2')
    diamond_states = [[0, 1, 2, 3], [0, 1, 4, 5]]
    sd.add(*assign([row for axis in ad for row in axis], [s for axis in diamond_states for s in axis], 3))
    assert sd.check() == sat
    dp, dd = model_check(sd.model(), ad, bd, di, dj, de, 2, 3, 2)
    assert (0, 12, 0, 3) in dd[2] and (4, 12, 0, 3) in dd[2]
    # Common approved candidate: approval-score maximizers provide an explicit planted rule.
    common_axes = [[1, 3], [1, 5], [1, 9]]
    common_profiles = profile_graph(common_axes, [1], indices)
    ws, allowed, ev, _, _, stats, _, _ = inspect_graph(common_profiles, 4, 2)
    rule = []
    for p in common_profiles:
        scores = {w: sum((ballot & w).bit_count() for ballot in p) for w in ws}
        maximum = max(scores.values())
        rule.append({w for w in ws if scores[w] == maximum})
    assert stats['sat'] and all(rule[i] <= allowed[i] for i in range(len(rule))) and valid_rule(rule, ev)
    return {'cube_rule_checks': checked, 'artificial_unsat_control': True,
            'common_candidate_approval_rule_control': True, 'cube_events': len(data[2])}


def cegis(n, m, k, shape, seconds, iterations):
    start = time.monotonic()
    solver, axes, bg, indices, jr, evexpr = setup(n, m, k, shape)
    cases = 0
    result = 'iteration_limit'
    witness = None
    example = None
    diag = {'graphs_every_deletions': 0, 'graphs_every_some_violations': 0,
            'graphs_full_some_deletions': 0, 'graphs_competing_same_target': 0,
            'targets_competing_same_target': 0}
    for _ in tqdm(range(iterations), desc=f'{shape} {n}/{m}/{k}'):
        remaining_ms = int(1000 * (seconds - (time.monotonic() - start)))
        if remaining_ms <= 0:
            result = 'time_limit'
            break
        solver.set(timeout=remaining_ms)
        verdict = solver.check()
        if verdict == unsat:
            result = 'compatible_all'
            break
        if verdict != sat:
            result = 'solver_unknown'
            break
        model = solver.model()
        profiles, data = model_check(model, axes, bg, indices, jr, evexpr, n, m, k)
        ws, allowed, ev, full, deleted, stats, every, competing = data
        cases += 1
        diag['graphs_every_deletions'] += int(sum(map(len, every)) < sum(map(len, allowed)))
        diag['graphs_every_some_violations'] += int(bool(all(every) and some_violations(every, ev)))
        diag['graphs_full_some_deletions'] += int(deleted['some'] > 0)
        diag['graphs_competing_same_target'] += int(competing > 0)
        diag['targets_competing_same_target'] += competing
        if competing and example is None:
            example = competing_example(profiles, every, ev, k)
            assert example is not None
        if not stats['sat']:
            result = 'obstruction_found'
            witness = certificate(profiles, m, k)
            break
        formula = fixed_rule_formula(full, jr, evexpr)
        assert is_true(model.eval(formula, model_completion=True))
        solver.add(Not(formula))
    return {'method': 'symbolic-cegis', 'n': n, 'm': m, 'k': k,
            'scope': f'{shape}; labelled background; all JR committees and book events',
            'status': result, 'cases': cases, 'wall_seconds': float(time.monotonic() - start),
            'diagnostics': diag, 'competing_example': example, 'witness': witness, 'time_limit_seconds': seconds,
            'iteration_limit': iterations}


def anchored(limit):
    start = time.monotonic()
    # q=2,k=4: two a-voters and singleton/paired voters for c1,c2,c3.
    # The first three voters vary from c_i to a+c_i; fourth varies from {a}.
    axes3 = [[2, 3], [4, 5], [8, 9]]
    additions = [x for x in range(1, 64) if not x & 1 and x.bit_count() <= 4]
    indices = list(itertools.product(range(2), repeat=4))
    records = []
    witness = None
    for addition in tqdm(additions[:limit], desc='anchored 4-voter cube'):
        profiles = profile_graph(axes3 + [[1, 1 | addition]], [1, 2, 4, 8], indices)
        ws, allowed, ev, full, deleted, stats, every, competing = inspect_graph(profiles, 6, 4)
        # At the fourth-voter lower state the top node is forced to a+c1+c2+c3.
        assert every[14] == {15}
        records.append({'addition': addition, 'sat': stats['sat'],
                        'every_deletions': sum(map(len, allowed)) - sum(map(len, every)),
                        'every_some_violations': len(some_violations(every, ev)) if all(every) else None,
                        'full_some_deletions': deleted['some'], 'competing_targets': competing})
        if not stats['sat']:
            witness = certificate(profiles, 6, 4)
            break
    return {'method': 'anchored-exhaustive', 'n': 8, 'm': 6, 'k': 4,
            'scope': '4-voter cube; forced-committee seed; additions to fourth voter',
            'status': 'obstruction_found' if witness else ('compatible_all' if len(records) == len(additions) else 'partial_compatible'),
            'cases': len(records), 'wall_seconds': float(time.monotonic() - start),
            'expected': len(additions), 'records': records, 'witness': witness}


async def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['controls', 'cegis', 'anchored'])
    p.add_argument('--shape', choices=['cube3', 'diamond2'], default='cube3')
    p.add_argument('--n', type=int, default=3)
    p.add_argument('--m', type=int, default=2)
    p.add_argument('--k', type=int, default=1)
    p.add_argument('--seconds', type=float, default=60)
    p.add_argument('--iterations', type=int, default=10000)
    p.add_argument('--limit', type=int, default=10000)
    p.add_argument('--label', required=True)
    p.add_argument('--record', action='store_true')
    a = p.parse_args()
    if a.mode == 'controls':
        result = controls()
    elif a.mode == 'cegis':
        result = cegis(a.n, a.m, a.k, a.shape, a.seconds, a.iterations)
    else:
        result = anchored(a.limit)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / (a.label + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)
    if a.record and a.mode != 'controls':
        fields = ['method', 'n', 'm', 'k', 'scope', 'status', 'cases', 'wall_seconds']
        table = qualia.table(TABLE, title='Multi-branch JR graph search')
        receipt = await table.write([{field: result[field] for field in fields}], row_ids=[f'{TASK}:{a.label}'])
        print('table receipt:', receipt, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
