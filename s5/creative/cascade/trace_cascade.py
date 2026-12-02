#!/usr/bin/env python3
"""Trace the full monotonicity fixed point after the greatest EVERY-only closure."""
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/session-30m/some-witness')
from some_failure_replay import M, K, SOURCE, TARGET, OLD, group_jr, subsets
sys.path.insert(0, 's5/full-conflict')
from check_full import explicit_closure, valid_rule, controls

OUT = Path('s5/creative/cascade/cascade-results.json')


def events_for(top, profiles):
    ids = {p: i for i, p in enumerate(profiles)}
    events = []
    for p in profiles:
        for voter, ballot in enumerate(p):
            for add in subsets(top[voter] & ~ballot):
                if not add:
                    continue
                target = list(p)
                target[voter] |= add
                for overlap in subsets(ballot):
                    support = add | overlap
                    if support.bit_count() <= K:
                        events.append((ids[p], ids[tuple(target)], voter, support))
    return events


def closure(current, events, mode, trace):
    current = [set(w) for w in current]
    for iteration in itertools.count(1):
        changed = False
        for a, b, voter, x in events:
            src, dst = current[a], current[b]
            before_src, before_dst = sorted(src), sorted(dst)
            if mode == 'both' and not any(v & x == x for v in dst):
                bad = {w for w in src if w & x == x}
                if bad:
                    src.difference_update(bad)
                    trace.append(dict(kind='some', iteration=iteration, source=a, target=b,
                                      voter=voter, support=x, removed=sorted(bad),
                                      source_before=before_src, target_before=before_dst))
                    changed = True
                    if not src:
                        return current, iteration
            if all(w & x == x for w in src):
                bad = {w for w in dst if w & x != x}
                if bad:
                    dst.difference_update(bad)
                    if mode == 'both':
                        trace.append(dict(kind='every', iteration=iteration, source=a, target=b,
                                          voter=voter, support=x, removed=sorted(bad),
                                          source_before=sorted(src), target_before=before_dst))
                    changed = True
                    if not dst:
                        return current, iteration
        if not changed:
            return current, iteration


def profile_name(p):
    return [''.join(chr(97 + j) for j in range(M) if b & (1 << j)) or '-' for b in p]


def execute(top, label, detailed=False):
    profiles = sorted(itertools.product(*(subsets(b) for b in top)),
                      key=lambda p: sum(b.bit_count() for b in p))
    assert len(profiles) == 2 ** sum(b.bit_count() for b in top)
    events = events_for(top, profiles)
    ws = [sum(1 << j for j in c) for c in itertools.combinations(range(M), K)]
    initial = [{w for w in ws if group_jr(p, w)} for p in tqdm(profiles, desc=f'{label} group-JR')]
    ev, _ = closure(initial, events, 'every', [])
    assert all(ev) and valid_rule(ev, [])
    trace = []
    full, rounds = closure(ev, events, 'both', trace)
    assert all(full) and valid_rule(full, events)
    reference, _ = explicit_closure(initial, events)
    assert full == reference
    reverse, _ = closure(ev, list(reversed(events)), 'both', [])
    assert full == reverse
    some = [e for e in trace if e['kind'] == 'some']
    every = [e for e in trace if e['kind'] == 'every']
    rows = dict(case=label, approvals=sum(b.bit_count() for b in top), profiles=len(profiles),
                events=len(events), some_deletions=sum(len(e['removed']) for e in some),
                cascade_every_deletions=sum(len(e['removed']) for e in every),
                cascade_every_events=len(every), rounds=rounds,
                affected_profiles=sum(a != b for a, b in zip(ev, full)),
                nonempty=all(full), all_event_replay=valid_rule(full, events),
                schedule_agrees=full == reverse and full == reference,
                min_output=min(map(len, full)))
    print(json.dumps(rows), flush=True)
    if detailed:
        for e in trace:
            e['source_profile'] = profile_name(profiles[e['source']])
            e['target_profile'] = profile_name(profiles[e['target']])
        ids = {p: i for i, p in enumerate(profiles)}
        rows.update(source_every=sorted(ev[ids[SOURCE]]), source_full=sorted(full[ids[SOURCE]]),
                    target_every=sorted(ev[ids[TARGET]]), target_full=sorted(full[ids[TARGET]]),
                    trace=trace)
    return rows


async def main():
    control = controls()
    print('Controls:', json.dumps(control), flush=True)
    assert control['unsat_control'] and control['every_only_control']
    cases = [('base', TARGET, True),
             ('v1_add_e', (TARGET[0] | 16,) + TARGET[1:], False),
             ('v4_add_e', TARGET[:3] + (TARGET[3] | 16,) + TARGET[4:], False),
             ('v6_add_c', TARGET[:-1] + (TARGET[-1] | 4,), False)]
    results = []
    for label, top, detailed in cases:
        results.append(execute(top, label, detailed))
        OUT.write_text(json.dumps({'controls': control, 'cases': results}, indent=2) + '\n')
    records = [{k: v for k, v in r.items() if isinstance(v, (str, int, bool))} for r in results]
    table = qualia.table('some-cascade-downset-expansions', title='SOME cascades on predecessor-downset expansions', replace_own=True)
    print('Receipt:', await table.write(records, row_ids=[r['case'] for r in results]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
