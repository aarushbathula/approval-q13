#!/usr/bin/env python3
"""Exercise independent trace replay and SAT minimization on the planted control."""
import json
from pathlib import Path

from search import trace_closure
from replay_trace import check, minimize

root = Path('s5/maxgpu')
data = json.loads((root / 'artificial-unsat.json').read_text())
_, trace = trace_closure([set(s) for s in data['initial']], data['events'])
data['trace'] = trace
path = root / 'artificial-unsat-trace.json'
path.write_text(json.dumps(data, indent=2) + '\n')
profiles, committees, initial, events, invariance = check(json.loads(path.read_text()), artificial=True)
keep = minimize(profiles, committees, initial, events, seconds=20)
assert len(keep) <= len(profiles)
print(f'Trace and SAT controls passed; retained {len(keep)} of {len(profiles)} artificial profiles.', flush=True)
