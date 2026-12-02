#!/usr/bin/env python3
"""Recover auxiliary Hall diagnostics from saved campaign output, without rerunning."""
import asyncio
import json
from pathlib import Path
import qualia

async def main():
    rows = [json.loads(line) for line in Path('s5/session-30m/core-boundary/campaign-results.jsonl').read_text().splitlines()]
    sampled = [r for r in rows if r['m'] > r['k']]
    run_labels = [r['label'] for r in sampled]
    hall_failures_by_run = [r['hall_failures'] for r in sampled]
    sampled_downsets = sum(r['cases_complete'] for r in sampled)
    sampled_profile_occurrences = sum(r['profiles_checked'] for r in sampled)
    for name in ('run_labels', 'hall_failures_by_run', 'sampled_downsets', 'sampled_profile_occurrences'):
        print(name, await qualia.add_evidence(name, description='Recovered from the saved complete-downset campaign output; profile occurrences include repeats across downsets'), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
