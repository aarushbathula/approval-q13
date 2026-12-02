#!/usr/bin/env python3
"""Eight-profile reconvergent JR graphs: exhaustive and symbolic searches.

Run from workspace root. Profiles are (voter-0 diamond state, voter-1
chain state, fixed labelled background). Every admissible event is enforced.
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

sys.path.insert(0, 's5/jr-synthesis')
from square_search import candidate_jr, transitions
from verify import eligible as group_jr, events, masks
from check_full import explicit_closure, sat_check, valid_rule

TASK = 'T-126e3c517e9e'
SCOPE = 'eight-profile diamond x chain, labelled background, all book events'


def profiles_from_states(diamond, chain, bg):
    return [(a, b, *bg) for a in diamond for b in chain]


def diamonds(m, k):
    for a, b, c in itertools.product(range(1 << m), repeat=3):
        if a & b == a and a & c == a and b & ~c and c & ~b:
            if (b ^ a).bit_count() <= k and (c ^ a).bit_count() <= k:
                yield (a, b, c, b | c)


def setup(n, m, k):
    first = [[Bool(f'first_{i}_{c}') for c in range(m)] for i in range(4)]
    second = [[Bool(f'second_{i}_{c}') for c in range(m)] for i in range(2)]
    bg = [[Bool(f'bg_{i}_{c}') for c in range(m)] for i in range(n - 2)]
    solver = Solver()
    for c in range(m):
        a, b, d, u = (first[i][c] for i in range(4))
        solver.add(Or(Not(a), b), Or(Not(a), d), u == Or(b, d))
        solver.add(Or(Not(second[0][c]), second[1][c]))
    solver.add(Or([And(first[1][c], Not(first[2][c])) for c in range(m)]))
    solver.add(Or([And(first[2][c], Not(first[1][c])) for c in range(m)]))
    changes1 = [[And(first[i][c], Not(first[0][c])) for c in range(m)] for i in (1, 2)]
    changes2 = [And(second[1][c], Not(second[0][c])) for c in range(m)]
    for change in [*changes1, changes2]:
        solver.add(Or(change), Sum([If(t, 1, 0) for t in change]) <= k)
    profiles = [[first[i], second[j], *bg] for i in range(4) for j in range(2)]
    ws = masks(m, k)
    threshold = (n + k - 1) // k
    jr = {(a, w): And([Sum([If(And(profiles[a][i][c],
                      Not(Or([profiles[a][i][j] for j in range(m) if w & (1 << j)]))), 1, 0)
                      for i in range(n)]) < threshold for c in range(m)])
          for a in range(8) for w in ws}
    event_expr = {}
    for a, b in itertools.permutations(range(8), 2):
        ai, aj = divmod(a, 2); bi, bj = divmod(b, 2)
        if ai != bi and aj == bj:
            voter = 0
        elif ai == bi and aj != bj:
            voter = 1
        else:
            continue
        for x in range(1, 1 << m):
            if x.bit_count() <= k:
                event_expr[a, b, voter, x] = And([
                    profiles[b][voter][c] == Or(profiles[a][voter][c], BoolVal(bool(x & (1 << c))))
                    for c in range(m)])
    return solver, first, second, bg, jr, event_expr


def valid_formula(rule, jr, event_expr):
    clauses = [jr[a, w] for a, choices in enumerate(rule) for w in choices]
    for (a, b, _, x), event in event_expr.items():
        src_some = any(w & x == x for w in rule[a])
        dst_some = any(w & x == x for w in rule[b])
        src_all = all(w & x == x for w in rule[a])
        dst_all = all(w & x == x for w in rule[b])
        if (src_some and not dst_some) or (src_all and not dst_all):
            clauses.append(Not(event))
    return And(clauses)


def assign(rows, values, m):
    return [bit == BoolVal(bool(value & (1 << c))) for row, value in zip(rows, values)
            for c, bit in enumerate(row)]


def decode(model, rows, m):
    return [sum(1 << c for c in range(m) if is_true(model.eval(row[c], model_completion=True))) for row in rows]


def check_graph(profiles, m, k, assumption_checks=False):
    ws = masks(m, k)
    allowed = [{w for w in ws if candidate_jr(p, w, m, k)} for p in profiles]
    assert all(group_jr(p, w, m, k) == (w in allowed[a])
               for a, p in enumerate(profiles) for w in ws)
    ev = list(events(profiles, m, k))
    closure, deletions = explicit_closure(allowed, ev)
    stats = sat_check(allowed, ws, ev, closure, assumptions=assumption_checks and all(closure))
    return ws, allowed, ev, closure, deletions, stats


def minimized(profiles, m, k):
    remaining = list(profiles)
    changed = True
    while changed:
        changed = False
        for i in range(len(remaining)):
            candidate = remaining[:i] + remaining[i+1:]
            if candidate and not check_graph(candidate, m, k)[-1]['sat']:
                remaining = candidate; changed = True; break
    return remaining


def control():
    n, m, k = 2, 2, 1
    solver, first, second, bg, jr, evexpr = setup(n, m, k)
    ws = masks(m, k)
    choices = [{w for j, w in enumerate(ws) if mask & (1 << j)} for mask in range(1, 1 << len(ws))]
    graphs = checks = 0
    for diamond, chain in itertools.product(diamonds(m, k), transitions(m, k)):
        p = profiles_from_states(diamond, chain, [])
        solver.push(); solver.add(*assign([*first, *second], [*diamond, *chain], m))
        assert solver.check() == sat
        model = solver.model()
        symbolic_events = {key for key, expr in evexpr.items() if is_true(model.eval(expr, model_completion=True))}
        direct_events = set(events(p, m, k))
        assert symbolic_events == direct_events
        check_graph(p, m, k, assumption_checks=True)
        # Every possible nonempty correspondence for one graph; all graphs get event and SAT checks.
        if graphs == 0:
            for rule in itertools.product(choices, repeat=8):
                direct = all(group_jr(row, w, m, k) for row, winners in zip(p, rule) for w in winners) and valid_rule(rule, direct_events)
                assert direct == is_true(model.eval(valid_formula(rule, jr, evexpr), model_completion=True))
                checks += 1
        solver.pop(); graphs += 1
    # A k=2 diamond has a direct jump and book events overlapping the old ballot.
    solver2, first2, second2, _, jr2, expr2 = setup(2, 3, 2)
    d2, t2 = (0, 1, 2, 3), (4, 5)
    p2 = profiles_from_states(d2, t2, [])
    solver2.add(*assign([*first2, *second2], [*d2, *t2], 3))
    assert solver2.check() == sat
    model2 = solver2.model()
    direct2 = set(events(p2, 3, 2))
    assert {key for key, expr in expr2.items() if is_true(model2.eval(expr, model_completion=True))} == direct2
    assert (2, 6, 0, 3) in direct2 and (0, 6, 0, 3) in direct2
    check_graph(p2, 3, 2, assumption_checks=True)
    ws2 = masks(3, 2)
    for shift in range(len(ws2)):
        rule = [{ws2[(i + shift) % len(ws2)]} for i in range(8)]
        direct = all(group_jr(row, w, 3, 2) for row, winners in zip(p2, rule) for w in winners) and valid_rule(rule, direct2)
        assert direct == is_true(model2.eval(valid_formula(rule, jr2, expr2), model_completion=True))
    artificial = json.loads(Path('s5/lift/minimized.json').read_text())
    ap = [tuple(p) for p in artificial['profiles']]
    assert not sat_check([set(a) for a in artificial['eligible']], masks(artificial['m'], artificial['k']), list(events(ap, artificial['m'], artificial['k'])))['sat']
    return {'diamond_graphs': graphs, 'rule_validity_checks': checks, 'artificial_unsat_detected': True}


def exhaustive(n, m, k):
    start = time.monotonic()
    ds = list(diamonds(m, k)); ts = transitions(m, k)
    total = len(ds) * len(ts) * (1 << (m * (n - 2)))
    count = 0; witness = None
    generator = itertools.product(ds, ts, itertools.product(range(1 << m), repeat=n-2))
    for d, t, bg in tqdm(generator, total=total, desc=f'exhaustive {n}/{m}/{k}'):
        p = profiles_from_states(d, t, bg)
        _, _, _, closure, _, stats = check_graph(p, m, k)
        count += 1
        if not stats['sat']:
            witness = minimized(p, m, k); break
    return {'method':'exhaustive', 'n':n, 'm':m, 'k':k, 'scope':SCOPE,
            'status':'obstruction_found' if witness else 'compatible_all', 'cases':count,
            'wall_seconds':float(time.monotonic()-start), 'expected':total, 'witness':witness}


def cegis(n, m, k, seconds, iterations):
    start = time.monotonic()
    solver, first, second, bg, jr, evexpr = setup(n, m, k)
    rounds = 0; result = 'iteration_limit'; witness = None; deletion_totals = {'some':0, 'every':0}
    for _ in tqdm(range(iterations), desc=f'CEGIS {n}/{m}/{k}'):
        remaining = int(1000 * (seconds - (time.monotonic()-start)))
        if remaining <= 0:
            result = 'time_limit'; break
        solver.set(timeout=remaining)
        verdict = solver.check()
        if verdict == unsat:
            result = 'compatible_all'; break
        if verdict != sat:
            result = 'solver_unknown'; break
        model = solver.model()
        d = decode(model, first, m); t = decode(model, second, m); background = decode(model, bg, m)
        p = profiles_from_states(d, t, background)
        ws, allowed, ev, closure, deletions, stats = check_graph(p, m, k)
        for key in deletion_totals: deletion_totals[key] += deletions[key]
        assert {key for key, expr in evexpr.items() if is_true(model.eval(expr, model_completion=True))} == set(ev)
        assert all(is_true(model.eval(jr[a, w], model_completion=True)) == (w in allowed[a]) for a in range(8) for w in ws)
        if not stats['sat']:
            result = 'obstruction_found'; witness = minimized(p, m, k); break
        formula = valid_formula(closure, jr, evexpr)
        assert is_true(model.eval(formula, model_completion=True))
        solver.add(Not(formula)); rounds += 1
    return {'method':'cegis', 'n':n, 'm':m, 'k':k, 'scope':SCOPE, 'status':result,
            'cases':rounds, 'wall_seconds':float(time.monotonic()-start), 'witness':witness,
            'deletions':deletion_totals, 'time_limit':seconds, 'iteration_limit':iterations}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['control','exhaustive','cegis'])
    parser.add_argument('--n', type=int, default=2); parser.add_argument('--m', type=int, default=2); parser.add_argument('--k', type=int, default=1)
    parser.add_argument('--seconds', type=float, default=60); parser.add_argument('--iterations', type=int, default=10000)
    parser.add_argument('--label', required=True); parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    if args.mode == 'control': result = control()
    elif args.mode == 'exhaustive': result = exhaustive(args.n, args.m, args.k)
    else: result = cegis(args.n, args.m, args.k, args.seconds, args.iterations)
    print(json.dumps(result), flush=True)
    Path(f's5/branching/{args.label}.json').write_text(json.dumps(result, indent=2) + '\n')
    if args.record and args.mode != 'control':
        fields = ['method','n','m','k','scope','status','cases','wall_seconds']
        table = qualia.table('q13-branching-20261201', title='Branching JR graph synthesis')
        print('table receipt:', await table.write([{field:result[field] for field in fields}], row_ids=[f'{TASK}:{args.label}']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
