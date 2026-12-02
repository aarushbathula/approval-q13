#!/usr/bin/env python3
"""Planted abstract eligibility controls; not JR counterexamples."""
import json
from pathlib import Path
from search import run
from verify import replay, sat


def check(name, profiles, m, k, initial, expected, expected_deleted):
    survivors, graph, trace = run(profiles, m, k, initial)
    data = {'n': len(profiles[0]), 'm': m, 'k': k, 'profiles': profiles,
            'artificial_initial': initial, 'survivors': [sorted(x) for x in survivors], 'trace': trace}
    ps, ws, sets, all_events = replay(data, initial)
    result = sat(ps, ws, sets, all_events, m, k, initial, exhaustive=expected)
    assert result['sat'] == expected
    assert sum(len(step['removed']) for step in trace) == expected_deleted
    result.update(name=name, deletions=expected_deleted, trace=trace)
    return result


results = [
    check('planted-unsat', [(0,), (1,)], 2, 1, [[1], [2]], False, 1),
    check('planted-sat', [(0,), (1,)], 2, 1, [[1, 2], [1, 2]], True, 0),
    check('overlap-required', [(2,), (3,)], 3, 2, [[3], [3, 5]], True, 1),
]
assert results[2]['trace'][0]['X'] == 3
planted = {'n': 1, 'm': 2, 'k': 1, 'profiles': [(0,), (1,), (2,)], 'artificial_initial': [[1], [2], [1]]}
Path('s5/conflict/planted-minimize-input.json').write_text(json.dumps(planted, indent=2) + '\n')
Path('s5/conflict/controls.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results), flush=True)
