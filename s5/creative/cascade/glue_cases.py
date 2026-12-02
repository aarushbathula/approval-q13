#!/usr/bin/env python3
"""Check multi-voter extensions with more quota-heavy candidates than seats."""
import asyncio
import itertools
import json
from pathlib import Path

import qualia
from tqdm import tqdm
from trace_cascade import M, K, TARGET, group_jr, subsets, events_for, closure
from check_full import explicit_closure, valid_rule

OUT = Path('s5/creative/cascade/glue-results.json')


def check(label, top):
    profiles = sorted(itertools.product(*(subsets(b) for b in top)),
                      key=lambda p: sum(b.bit_count() for b in p))
    assert len(profiles) == 2 ** sum(b.bit_count() for b in top)
    events = events_for(top, profiles)
    ws = [sum(1 << j for j in c) for c in itertools.combinations(range(M), K)]
    initial = [{w for w in ws if group_jr(p, w)} for p in tqdm(profiles, desc=f'{label} group-JR')]
    ev, _ = closure(initial, events, 'every', [])
    ev_nonempty = all(ev)
    trace = []
    full, rounds = closure(ev, events, 'both', trace) if ev_nonempty else (ev, 0)
    reference, _ = explicit_closure(initial, events)
    nonempty = all(full)
    assert nonempty == all(reference)
    if nonempty:
        assert full == reference and valid_rule(full, events)
        reverse, _ = closure(ev, list(reversed(events)), 'both', [])
        assert reverse == full
    heavy = sum(sum(bool(b & (1 << j)) for b in top) >= 2 for j in range(M))
    record = dict(case=label, approvals=sum(b.bit_count() for b in top), profiles=len(profiles),
                  events=len(events), heavy_candidates=heavy, every_nonempty=ev_nonempty,
                  nonempty=nonempty, all_event_replay=nonempty and valid_rule(full, events),
                  some_deletions=sum(len(e['removed']) for e in trace if e['kind'] == 'some'),
                  cascade_every_deletions=sum(len(e['removed']) for e in trace if e['kind'] == 'every'),
                  affected_profiles=sum(a != b for a, b in zip(ev, full)), rounds=rounds,
                  min_output=min(map(len, full)))
    print(json.dumps(record), flush=True)
    return record


async def main():
    cases = [
        ('v1_e_v6_c', (TARGET[0] | 16,) + TARGET[1:-1] + (TARGET[-1] | 4,)),
        ('v4_e_v6_c', TARGET[:3] + (TARGET[3] | 16,) + TARGET[4:-1] + (TARGET[-1] | 4,)),
        ('v1_e_v4_f', (TARGET[0] | 16,) + TARGET[1:3] + (TARGET[3] | 32,) + TARGET[4:]),
    ]
    results = []
    for label, top in cases:
        results.append(check(label, top))
        OUT.write_text(json.dumps(results, indent=2) + '\n')
    table = qualia.table('some-cascade-glued-heavy', title='SOME cascades in multi-voter heavy-candidate extensions', replace_own=True)
    print('Receipt:', await table.write(results, row_ids=[r['case'] for r in results]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
