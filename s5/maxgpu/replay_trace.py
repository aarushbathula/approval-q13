#!/usr/bin/env python3
"""Independent literal event/JR replay and optional greedy SAT profile reduction."""
import argparse
import json
import sys
import time
from pathlib import Path

from tqdm import tqdm

sys.path.insert(0, 's5/creative/gpu-conflict')
from replay_witness import literal_events
import verify
from check_full import sat_check


def check(data, artificial=False):
    profiles = [tuple(p) for p in data['profiles']]
    m, k = data['m'], data['k']
    committees = verify.masks(m, k)
    events = literal_events(profiles, m, k)
    assert set(events) == set(map(tuple, data['events']))
    eligible = [{w for w in committees if verify.eligible(p, w, m, k)} for p in profiles]
    initial = [set(s) for s in data['initial']] if artificial else eligible
    if not artificial:
        assert initial == [set(s) for s in data['initial']]
    current = [set(s) for s in initial]
    event_set = set(events)
    checked_invariance = set()
    for step in data['trace']:
        a, b, voter, x = (step[t] for t in ('source', 'target', 'voter', 'X'))
        assert (a, b, voter, x) in event_set
        if not artificial and (a, b, voter) not in checked_invariance:
            for w in committees:
                if profiles[a][voter] & w and profiles[b][voter] & w:
                    assert (w in eligible[a]) == (w in eligible[b])
            checked_invariance.add((a, b, voter))
        src, dst = current[a], current[b]
        assert src and dst
        removed = set(step['removed'])
        assert removed
        if step['clause'] == 'some':
            assert not any(w & x == x for w in dst)
            assert removed <= {w for w in src if w & x == x}
            src.difference_update(removed)
        else:
            assert step['clause'] == 'every' and all(w & x == x for w in src)
            assert removed <= {w for w in dst if w & x != x}
            dst.difference_update(removed)
        if not all(current):
            break
    assert not all(current), 'trace does not empty a profile'
    assert not sat_check(initial, committees, events)['sat'], 'SAT contradicts trace'
    return profiles, committees, initial, events, len(checked_invariance)


def minimize(profiles, committees, initial, events, seconds):
    deadline = time.monotonic() + seconds
    keep = list(range(len(profiles)))
    # Arbitrary labelled rules, retaining every induced event, without imposing symmetry.
    progress = tqdm(total=len(keep), desc='SAT profile reductions')
    for drop in list(keep):
        if time.monotonic() >= deadline:
            break
        trial = [v for v in keep if v != drop]
        ids = {old: new for new, old in enumerate(trial)}
        trial_events = [(ids[a], ids[b], i, x) for a, b, i, x in events if a in ids and b in ids]
        trial_initial = [initial[i] for i in trial]
        if not sat_check(trial_initial, committees, trial_events)['sat']:
            keep = trial
        progress.update(1)
    progress.close()
    return keep


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('path')
    parser.add_argument('--artificial', action='store_true')
    parser.add_argument('--minimize-seconds', type=int, default=0)
    args = parser.parse_args()
    data = json.loads(Path(args.path).read_text())
    profiles, committees, initial, events, invariance = check(data, args.artificial)
    result = {'trace_verified': True, 'sat_unsat': True, 'profiles': len(profiles),
              'events': len(events), 'represented_voter_pairs_checked': invariance}
    if args.minimize_seconds:
        keep = minimize(profiles, committees, initial, events, args.minimize_seconds)
        result['retained_indices'] = keep
    dest = Path(args.path).with_suffix('.replay.json')
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)

if __name__ == '__main__':
    main()
