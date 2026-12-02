#!/usr/bin/env python3
"""Test coverage on the independently replayed full-downset SOME counterexample."""
import asyncio
import json
import subprocess
import sys
from pathlib import Path
import qualia

sys.path.insert(0, 's5/session-30m/some-witness')
from some_failure_replay import TARGET, M, K

async def main():
    n = len(TARGET)
    d = sum(b.bit_count() for b in TARGET)
    cmd = ['s5/session-30m/core-boundary/downset', str(n), str(M), str(K), '1', str(d), '1', '30', '/dev/null', *(str(b) for b in TARGET)]
    result = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=40).stdout)
    result['top_tested'] = list(TARGET)
    Path('s5/session-30m/core-boundary/some-failure-coverage.json').write_text(json.dumps(result, indent=2)+'\n')
    row = {'n':n, 'm':M, 'k':K, 'profiles':result['profiles_checked'],
           'scope':'complete labelled downset containing the independently verified SOME failure',
           'status':result['status'], 'wall_seconds':float(result['wall_seconds'])}
    print(json.dumps(result), flush=True)
    table = qualia.table('q13-full-core-boundary-20261202')
    print('Evidence receipt:', await table.write([row], row_ids=['T-f45ef35d80e7:some-failure-downset']), flush=True)
    hall_failures = result['hall_failures']
    print('Hall evidence:', await qualia.add_evidence('hall_failures', description='Number of quota-matching failures on the complete downset containing the SOME failure'), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
