#!/usr/bin/env python3
"""Search induced three-predecessor JR stars for exchange-lemma failures.

The source profile and two other predecessors change different voters. All
book events are enforced. Solver results are checked by a separate explicit
finite-set implementation before being recorded.
"""
import argparse
import asyncio
import itertools
import json
import sys
import time
from pathlib import Path

import qualia
from z3 import And, Bool, BoolVal, If, Implies, Not, Or, Solver, Sum, is_true, sat

sys.path.insert(0, 's5/conflict')
from verify import eligible as group_jr, events, masks
sys.path.insert(0, 's5/full-conflict')
from check_full import every_closure

OUT = Path('s5/session-30m/some-witness')


def run(n, m, k, seconds):
    start = time.monotonic()
    universe = list(range(m))
    committees = [sum(1 << c for c in s) for s in itertools.combinations(universe, k)]
    target = [[Bool(f't_{i}_{c}') for c in universe] for i in range(n)]
    old = [[Bool(f'o_{i}_{c}') for c in universe] for i in range(3)]
    solver = Solver()
    solver.set(timeout=int(seconds * 1000))
    for i in range(3):
        solver.add(*[Implies(old[i][c], target[i][c]) for c in universe])
        solver.add(Or([And(target[i][c], Not(old[i][c])) for c in universe]))
    profiles = []
    for i in range(3):
        profiles.append([old[j] if i == j else target[j] for j in range(n)])
    profiles.append(target)
    quota = (n + k - 1) // k

    def eligible(profile, w):
        represented = [Or([profile[i][c] for c in universe if w & (1 << c)]) for i in range(n)]
        return And([Sum([If(And(profile[i][c], Not(represented[i])), 1, 0)
                          for i in range(n)]) < quota for c in universe])

    jr = [[eligible(p, w) for w in committees] for p in profiles]
    universal = [[And([Not(jr[i][j]) for j, w in enumerate(committees) if not w & (1 << c)])
                  for c in universe] for i in range(3)]
    forced = []
    for c in universe:
        forced.append(Or([And(target[i][c], universal[i][c],
                              And([Implies(And(target[i][d], Not(old[i][d])), universal[i][d])
                                   for d in universe])) for i in range(3)]))
    allowed = [And(jr[3][j], *[Implies(forced[c], BoolVal(bool(w & (1 << c)))) for c in universe])
               for j, w in enumerate(committees)]
    solver.add(Or(allowed))
    actual_core = [And([Not(allowed[j]) for j, w in enumerate(committees) if not w & (1 << c)])
                   for c in universe]
    failure_terms = []
    for pidx, w in enumerate(committees):
        new = [And(target[0][c], Not(old[0][c])) for c in universe]
        x = [Or(new[c], And(BoolVal(bool(w & (1 << c))), old[0][c])) for c in universe]
        src_rep = [Or([profiles[0][i][c] for c in universe if w & (1 << c)]) for i in range(n)]
        unrestricted, restricted = [], []
        for j, v in enumerate(committees):
            contains_x = And([Implies(x[c], BoolVal(bool(v & (1 << c)))) for c in universe])
            covers = And([Implies(src_rep[i], Or([target[i][c] for c in universe if v & (1 << c)]))
                          for i in range(n)])
            union = And([actual_core[c] for c in universe if v & (1 << c) and not w & (1 << c)])
            unrestricted.append(And(allowed[j], contains_x, covers))
            restricted.append(And(allowed[j], contains_x, covers, union))
        failure_terms.append(And(jr[0][pidx],
                                 *[Implies(new[c], BoolVal(bool(w & (1 << c)))) for c in universe],
                                 Or(unrestricted), Not(Or(restricted))))
    solver.add(Or(failure_terms))
    verdict = solver.check()
    row = {'n': n, 'm': m, 'k': k, 'status': str(verdict),
           'seconds': time.monotonic() - start, 'time_limit': seconds, 'witness': None}
    if verdict != sat:
        if str(verdict) == 'unknown':
            row['reason'] = solver.reason_unknown()
        return row
    model = solver.model()
    def decode(ballot):
        return sum(1 << c for c in universe if is_true(model.eval(ballot[c], model_completion=True)))
    concrete = [tuple(decode(ballot) for ballot in p) for p in profiles]
    all_events = list(events(concrete, m, k))
    eligible_sets = [{w for w in masks(m, k) if group_jr(p, w, m, k)} for p in concrete]
    closure = every_closure(eligible_sets, all_events)
    assert all(closure)
    core = (1 << m) - 1
    for v in closure[3]:
        core &= v
    for w in sorted(closure[0]):
        y = concrete[3][0] & ~concrete[0][0]
        if w & y != y:
            continue
        support = y | (w & concrete[0][0])
        voters = [i for i in range(n) if concrete[0][i] & w]
        repairs = [v for v in closure[3] if v & support == support and
                   all(concrete[3][i] & v for i in voters)]
        union_repairs = [v for v in repairs if v & ~(w | core) == 0]
        if repairs and not union_repairs:
            assert (0, 3, 0, support) in all_events
            row['witness'] = {'profiles': concrete, 'source_winner': w, 'support': support,
                              'target_forced': core, 'target_winners': sorted(closure[3]),
                              'coverage_repairs': repairs, 'union_repairs': union_repairs}
            break
    assert row['witness'] is not None, 'symbolic witness failed explicit replay'
    return row


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, required=True)
    parser.add_argument('--m', type=int, required=True)
    parser.add_argument('--k', type=int, required=True)
    parser.add_argument('--seconds', type=int, default=60)
    args = parser.parse_args()
    row = run(args.n, args.m, args.k, args.seconds)
    name = f'star-{args.n}-{args.m}-{args.k}'
    (OUT / f'{name}.json').write_text(json.dumps(row, indent=2) + '\n')
    print(json.dumps(row), flush=True)
    records = [{k: v for k, v in row.items() if k not in ('witness', 'reason')}]
    table = qualia.table('s5-jr-union-star-every-replay', title='Symbolic exchange search with literal EVERY replay')
    print('Evidence receipt:', await table.write(records, row_ids=[name]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
