#!/usr/bin/env python3
"""Recover target core diagnostics from the independently replayed SOME counterexample."""
import asyncio
import json
import sys
from functools import reduce
from pathlib import Path
import qualia

sys.path.insert(0, 's5/session-30m/some-witness')
from some_failure_replay import TARGET

async def main():
    result = json.loads(Path('s5/session-30m/some-witness/some-failure-replay.json').read_text())
    winners = result['target_winners']
    target_core_mask = reduce(int.__and__, winners)
    target_unrepresented_voters = sum(not (b & target_core_mask) for b in TARGET)
    for name in ('target_core_mask','target_unrepresented_voters'):
        print(name, await qualia.add_evidence(name, description='Computed from the independently replayed SOME-failure target winners and its profile'), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
