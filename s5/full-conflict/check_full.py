#!/usr/bin/env python3
"""Explicit book events: full deletion, independent SAT, and directed audits."""
import argparse
import asyncio
import itertools
import json
import random
import sys
import time
from pathlib import Path

import qualia
from pysat.solvers import Solver

sys.path.insert(0, 's5/conflict')
import search
import verify


def explicit_closure(allowed, events):
    current = [set(s) for s in allowed]
    deletions = {'some': 0, 'every': 0}
    while all(current):
        changed = False
        for a, b, _, x in events:
            src, dst = current[a], current[b]
            bad = {w for w in src if w & x == x and not any(v & x == x for v in dst)}
            if bad:
                src.difference_update(bad)
                deletions['some'] += len(bad)
                changed = True
                if not src:
                    return current, deletions
            if all(w & x == x for w in src):
                bad = {v for v in dst if v & x != x}
                if bad:
                    dst.difference_update(bad)
                    deletions['every'] += len(bad)
                    changed = True
                    if not dst:
                        return current, deletions
        if not changed:
            break
    return current, deletions


def every_closure(allowed, events):
    current = [set(s) for s in allowed]
    while all(current):
        changed = False
        for a, b, _, x in events:
            if all(w & x == x for w in current[a]):
                bad = {v for v in current[b] if v & x != x}
                if bad:
                    current[b].difference_update(bad)
                    changed = True
                    if not current[b]:
                        return current
        if not changed:
            break
    return current


def some_violations(choices, events):
    return [(a, b, i, x, w) for a, b, i, x in events for w in choices[a]
            if w & x == x and not any(v & x == x for v in choices[b])]


def sat_check(allowed, ws, events, expected=None, assumptions=False):
    ids = {(a, w): a * len(ws) + j + 1 for a in range(len(allowed)) for j, w in enumerate(ws)}
    clauses = 0
    with Solver(name='glucose3') as solver:
        for a, choices in enumerate(allowed):
            solver.add_clause([ids[a, w] for w in choices]); clauses += 1
            for w in ws:
                if w not in choices:
                    solver.add_clause([-ids[a, w]]); clauses += 1
        for a, b, _, x in events:
            source_containing = [w for w in allowed[a] if w & x == x]
            target_containing = [ids[b, w] for w in allowed[b] if w & x == x]
            outside = [ids[a, w] for w in allowed[a] if w & x != x]
            for w in source_containing:
                solver.add_clause([-ids[a, w]] + target_containing); clauses += 1
            for w in allowed[b]:
                if w & x != x:
                    solver.add_clause(outside + [-ids[b, w]]); clauses += 1
        sat = solver.solve()
        if expected is not None:
            assert sat == all(expected), 'SAT and full deletion disagree'
        checks = 0
        if sat:
            model = set(v for v in solver.get_model() if v > 0)
            chosen = [{w for w in ws if ids[a, w] in model} for a in range(len(allowed))]
            assert all(chosen) and all(chosen[a] <= allowed[a] for a in range(len(allowed)))
            for a, b, _, x in events:
                assert not any(w & x == x for w in chosen[a]) or any(w & x == x for w in chosen[b])
                assert not all(w & x == x for w in chosen[a]) or all(w & x == x for w in chosen[b])
            if assumptions:
                for a in range(len(allowed)):
                    for w in ws:
                        assert solver.solve(assumptions=[ids[a, w]]) == (w in expected[a]), (a, w)
                        checks += 1
    return {'sat': sat, 'clauses': clauses, 'assumption_checks': checks}


def valid_rule(rule, events):
    for a, b, _, x in events:
        if any(w & x == x for w in rule[a]) and not any(w & x == x for w in rule[b]):
            return False
        if all(w & x == x for w in rule[a]) and not all(w & x == x for w in rule[b]):
            return False
    return True


def controls():
    profiles = [(0,), (1,), (2,), (3,)]
    ws = verify.masks(2, 1)
    events = list(verify.events(profiles, 2, 1))
    subsets = [set(w for j, w in enumerate(ws) if mask & (1 << j)) for mask in range(1, 1 << len(ws))]
    count, satisfiable, checks = 0, 0, 0
    for assignment in itertools.product(subsets, repeat=len(profiles)):
        allowed = [set(x) for x in assignment]
        closure, _ = explicit_closure(allowed, events)
        models = [rule for rule in itertools.product(*[[s for s in subsets if s <= row] for row in allowed]) if valid_rule(rule, events)]
        assert bool(models) == all(closure)
        if models:
            union = [set().union(*(rule[i] for rule in models)) for i in range(len(profiles))]
            assert union == closure
        stats = sat_check(allowed, ws, events, closure, assumptions=bool(models))
        count += 1; satisfiable += bool(models); checks += stats['assumption_checks']
    profiles2 = [(2,), (3,)]
    events2 = list(verify.events(profiles2, 3, 2))
    allowed2 = [{3, 6}, {5, 6}]
    ev = every_closure(allowed2, events2)
    assert ev == allowed2 and some_violations(ev, events2)
    full, deletions = explicit_closure(allowed2, events2)
    assert full == [{6}, {5, 6}] and deletions['some']
    sat_check(allowed2, verify.masks(3, 2), events2, full, assumptions=True)
    # Distinct clause controls: inclusion vs universal inclusion trigger.
    assert not valid_rule([{3, 6}, {5, 6}], events2)
    assert valid_rule([{6}, {6}], events2)
    every_allowed = [{3}, {3, 5}]
    assert not some_violations(every_allowed, events2)
    every_full, every_deletions = explicit_closure(every_allowed, events2)
    assert every_full == [{3}, {3}] and every_deletions['every'] == 1
    sat_check(every_allowed, verify.masks(3, 2), events2, every_full, assumptions=True)
    unsat = [{1}, {2}]
    unsat_events = list(verify.events([(0,), (1,)], 2, 1))
    assert not all(explicit_closure(unsat, unsat_events)[0])
    assert not sat_check(unsat, ws, unsat_events)['sat']
    return {'cases': count, 'sat_cases': satisfiable, 'assumption_checks': checks,
            'interaction_every_nonempty': all(ev), 'interaction_some_violations': len(some_violations(ev, events2)),
            'interaction_some_deletions': deletions['some'], 'interaction_every_deletions': deletions['every'],
            'every_only_control': every_deletions['every'] == 1, 'unsat_control': True}


def audit(path):
    data = json.loads(Path(path).read_text())
    profiles = [tuple(p) for p in data['profiles']]
    m, k = data['m'], data['k']
    ws = verify.masks(m, k)
    allowed = [{w for w in ws if verify.eligible(p, w, m, k)} for p in profiles]
    events = list(verify.events(profiles, m, k))
    prior = [set(s) for s in data['survivors']]
    every = every_closure(allowed, events)
    assert every == prior and all(every)
    violations = some_violations(every, events)
    closure, deleted = explicit_closure(allowed, events)
    stats = sat_check(allowed, ws, events, closure)
    return {'name': Path(path).stem, 'n': len(profiles[0]), 'm': m, 'k': k, 'profiles': len(profiles),
            'events': len(events), 'every_some_violations': len(violations),
            'full_some_deletions': deleted['some'], 'full_every_deletions': deleted['every'],
            'sat': stats['sat'], 'clauses': stats['clauses'], 'violations': violations[:10]}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['controls', 'audit'])
    parser.add_argument('inputs', nargs='*')
    parser.add_argument('--output', required=True)
    parser.add_argument('--record', action='store_true', help='Append audit results to the knowledge table')
    args = parser.parse_args()
    if args.mode == 'controls':
        result = controls()
        print(json.dumps(result), flush=True)
        Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
        control_summary = [f'{key}={value}' for key, value in result.items()]
        receipt = await qualia.add_evidence('control_summary', description='Exhaustive full-clause artificial controls, SAT assumptions, and planted SOME violation under EVERY-only closure')
        print(receipt, flush=True)
    else:
        records = []
        for path in args.inputs:
            start = time.monotonic()
            row = audit(path)
            print(json.dumps(dict(row, elapsed_s=round(time.monotonic() - start, 2))), flush=True)
            records.append({k: v for k, v in row.items() if k != 'violations'})
            Path(args.output).write_text(json.dumps(records, indent=2) + '\n')
        if args.record:
            import uuid
            table = qualia.table('full-conflict-existing-graphs', title='Full support-monotonicity on existing profile graphs')
            run_id = uuid.uuid4().hex[:8]
            receipt = await table.write(records, row_ids=[f"{r['name']}-{run_id}" for r in records])
            print(receipt, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
