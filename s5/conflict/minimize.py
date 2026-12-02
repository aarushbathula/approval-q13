#!/usr/bin/env python3
"""Greedily shrink an EVERY obstruction to an inclusion-minimal profile set."""
import argparse
import json
from pathlib import Path
from search import run


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text())
    profiles = [tuple(p) for p in data['profiles']]
    initial = data.get('artificial_initial')
    m, k = data['m'], data['k']
    winners, _, _ = run(profiles, m, k, initial)
    assert any(not s for s in winners), 'input is not an obstruction'
    index = 0
    while index < len(profiles):
        trial = profiles[:index] + profiles[index + 1:]
        trial_initial = None if initial is None else initial[:index] + initial[index + 1:]
        survivors, _, _ = run(trial, m, k, trial_initial)
        if any(not s for s in survivors):
            profiles, initial = trial, trial_initial
        else:
            index += 1
    survivors, graph, trace = run(profiles, m, k, initial)
    result = {'n': data['n'], 'm': m, 'k': k, 'profiles': profiles,
              'survivors': [sorted(s) for s in survivors], 'trace': trace,
              'edges': sum(map(len, graph)), 'empty': sum(not s for s in survivors),
              'deletions': sum(len(e['removed']) for e in trace), 'steps': len(trace)}
    if initial is not None:
        result['artificial_initial'] = initial
    Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('profiles', 'survivors', 'trace', 'artificial_initial')}))


if __name__ == '__main__':
    main()
