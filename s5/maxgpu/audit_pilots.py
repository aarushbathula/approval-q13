#!/usr/bin/env python3
"""Compare identical saved pilot inputs and outputs and measure observed speedups."""
import asyncio
import json
from pathlib import Path

import qualia

async def main():
    out = Path('s5/maxgpu')
    results = {}
    for kind in ('pilot', 'pilot-large'):
        one = json.loads((out / f'{kind}-one-summary.json').read_text())
        eight = json.loads((out / f'{kind}-eight-summary.json').read_text())
        for first, second in zip(one['results'], eight['results'], strict=True):
            a, b = (json.loads(Path(r['path']).read_text()) for r in (first, second))
            for key in ('profiles', 'events', 'committees', 'initial', 'winners', 'sat'):
                assert a[key] == b[key], (kind, key)
        results[kind] = {'speedup': one['wall_seconds']/eight['wall_seconds'],
                         'one_sum_rss_gib': one['sum_rss_peak_bytes']/1024**3,
                         'eight_sum_rss_gib': eight['sum_rss_peak_bytes']/1024**3,
                         'eight_sum_reserved_gib': eight['sum_device_peak_reserved_bytes']/1024**3,
                         'eight_device_used_gib': eight['sum_device_current_used_bytes']/1024**3}
    pilot_audit = json.dumps(results, sort_keys=True)
    (out / 'pilot-audit.json').write_text(json.dumps(results, indent=2) + '\n')
    print(pilot_audit, flush=True)
    pilot_speedups = [results['pilot']['speedup'], results['pilot-large']['speedup']]
    pilot_memory_gib = [results['pilot']['eight_sum_rss_gib'], results['pilot-large']['eight_sum_rss_gib'],
                        results['pilot']['eight_device_used_gib'], results['pilot-large']['eight_device_used_gib']]
    print(await qualia.add_evidence('pilot_speedups', description='End-to-end one-GPU divided by eight-GPU elapsed times on matched small and large pilot sets'), flush=True)
    print(await qualia.add_evidence('pilot_memory_gib', description='Small and large pilot eight-GPU sampled aggregate process RSS in GiB, then summed device usage at sample in GiB; RSS double-counts shared pages'), flush=True)
    print('Table:', await qualia.table('q13-maxgpu-search-20261202').read(), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
