#!/usr/bin/env python3
"""Independent direct-event SAT encoder and deletion-trace replayer."""
import argparse
import itertools
import json
from pathlib import Path
from pysat.solvers import Solver


def masks(m, k):
    return [sum(1 << j for j in s) for s in itertools.combinations(range(m), k)]


def eligible(p, w, m, k):
    # Independent JR test via all voter subsets, equivalent to the definition.
    n = len(p)
    for group in range(1, 1 << n):
        if k * group.bit_count() < n:
            continue
        common = (1 << m) - 1
        represented = False
        for i in range(n):
            if group & (1 << i):
                common &= p[i]
                represented |= bool(p[i] & w)
        if common and not represented:
            return False
    return True


def events(profiles, m, k):
    # Deliberately examine all ordered profile pairs and every possible X.
    for a, p in enumerate(profiles):
        for b, q in enumerate(profiles):
            diff = [i for i in range(len(p)) if p[i] != q[i]]
            if len(diff) != 1:
                continue
            i = diff[0]
            old, new = p[i], q[i]
            if old & new != old:
                continue
            y = new ^ old
            for x in range(1, 1 << m):
                if x.bit_count() <= k and old | x == new:
                    yield a, b, i, x


def replay(data, initial=None):
    m, k = data['m'], data['k']
    profiles = [tuple(p) for p in data['profiles']]
    ws = masks(m, k)
    sets = [set(w for w in ws if eligible(p, w, m, k)) for p in profiles] if initial is None else [set(s) for s in initial]
    all_events = list(events(profiles, m, k))
    event_set = set(all_events)
    for step, entry in enumerate(data['trace']):
        a, b, i, x = (entry[t] for t in ('source', 'target', 'voter', 'X'))
        assert (a, b, i, x) in event_set, ('bad event', step)
        assert sets[a] and all(w & x == x for w in sets[a]), ('bad antecedent', step)
        for w in entry['removed']:
            assert w in sets[b] and w & x != x, ('bad deletion', step, w)
            sets[b].remove(w)
    assert [sorted(s) for s in sets] == data['survivors']
    if all(sets):
        for a, b, _, x in all_events:
            assert not all(w & x == x for w in sets[a]) or all(w & x == x for w in sets[b]), ('non-fixed', a, b, x)
    return profiles, ws, sets, all_events


def sat(profiles, ws, sets, all_events, m, k, initial=None, exhaustive=False):
    ids = {(a, w): a * len(ws) + j + 1 for a in range(len(profiles)) for j, w in enumerate(ws)}
    allowed = [set(w for w in ws if eligible(p, w, m, k)) for p in profiles] if initial is None else [set(s) for s in initial]
    clause_count = 0
    with Solver(name='glucose3') as solver:
        for a in range(len(profiles)):
            solver.add_clause([ids[a, w] for w in ws if w in allowed[a]])
            clause_count += 1
            for w in ws:
                if w not in allowed[a]:
                    solver.add_clause([-ids[a, w]])
                    clause_count += 1
        for a, b, _, x in all_events:
            outside = [ids[a, w] for w in ws if w & x != x and w in allowed[a]]
            for w in allowed[b]:
                if w & x != x:
                    solver.add_clause(outside + [-ids[b, w]])
                    clause_count += 1
        satisfiable = solver.solve()
        assert satisfiable == all(bool(s) for s in sets)
        checks = 0
        if satisfiable:
            model = set(v for v in solver.get_model() if v > 0)
            chosen = [{w for w in ws if ids[a, w] in model} for a in range(len(profiles))]
            assert all(chosen)
            assert all(chosen[a] <= allowed[a] for a in range(len(profiles)))
            for a, b, _, x in all_events:
                assert not all(w & x == x for w in chosen[a]) or all(w & x == x for w in chosen[b])
            if exhaustive:
                for a in range(len(profiles)):
                    for w in ws:
                        assert solver.solve(assumptions=[ids[a, w]]) == (w in sets[a]), (a, w)
                        checks += 1
    return {'sat': satisfiable, 'clauses': clause_count, 'explicit_events': len(all_events), 'assumption_checks': checks}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('--exhaustive', action='store_true')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text())
    initial = data.get('artificial_initial')
    profiles, ws, sets, all_events = replay(data, initial)
    stats = sat(profiles, ws, sets, all_events, data['m'], data['k'], initial, args.exhaustive)
    stats['input'] = args.input
    Path(args.output).write_text(json.dumps(stats, indent=2) + '\n')
    print(json.dumps(stats), flush=True)


if __name__ == '__main__':
    main()
