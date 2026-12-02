#!/usr/bin/env python3
"""Deterministic bounded JR downset campaign with independently checked outputs."""
import argparse
import asyncio
import concurrent.futures
import itertools
import json
import multiprocessing
import random
import resource
import sys
import threading
import time
from pathlib import Path

import psutil
import qualia
from tqdm import tqdm

sys.path.insert(0, 's5/creative/gpu-conflict')
import conflict_search as solver
from check_full import sat_check, valid_rule
import torch

OUT = Path('s5/maxgpu')
TASK = 'T-322c22368b96'
BASE = (2, 9, 10, 8, 12, 56)
SEED = 20261202


def candidate_tops():
    """Small pilots and expanded complete downsets, with deterministic identifiers."""
    existing = [(i, 1 << c) for i in range(6) for c in range(6) if BASE[i] & (1 << c)]
    missing = [(i, 1 << c) for i in range(6) for c in range(6) if not BASE[i] & (1 << c)]
    rng = random.Random(SEED)
    rng.shuffle(existing)
    rng.shuffle(missing)
    pilots = []
    for i, bit in existing[:8]:
        p = list(BASE)
        p[i] &= ~bit
        pilots.append(tuple(p))
    expanded = []
    for size in (1, 2, 3):
        choices = list(itertools.combinations(missing, size))
        rng.shuffle(choices)
        for group in choices[:24]:
            p = list(BASE)
            for i, bit in group:
                p[i] |= bit
            expanded.append(tuple(p))
    return pilots, expanded


def search_tops():
    """Interleave high-conflict downsets around the SOME and quota-block witnesses."""
    bases = [BASE, (2, 9, 10, 8, 12, 24)]
    rng = random.Random(SEED + 77)
    buckets = {}
    for base in bases:
        missing = [(i, 1 << c) for i in range(6) for c in range(6) if not base[i] & (1 << c)]
        pool = []
        for changes in range(1, 5):
            for group in itertools.combinations(missing, changes):
                top = list(base)
                for i, bit in group:
                    top[i] |= bit
                approvals = sum(x.bit_count() for x in top)
                heavy = sum(sum(bool(v & (1 << c)) for v in top) >= 2 for c in range(6))
                if 12 <= approvals <= 14 and heavy >= 4:
                    pool.append(tuple(top))
        rng.shuffle(pool)
        for size in (12, 13, 14):
            buckets[(base, size)] = [x for x in pool if sum(v.bit_count() for v in x) == size][:12]
    tops, seen = [], set(candidate_tops()[1][:8])
    for size in (12, 13, 14):
        for i in range(12):
            for base in bases:
                bucket = buckets[(base, size)]
                if i < len(bucket) and bucket[i] not in seen:
                    tops.append(bucket[i])
                    seen.add(bucket[i])
    return tops


def trace_closure(allowed, events):
    current = [set(v) for v in allowed]
    trace = []
    while all(current):
        changed = False
        for a, b, voter, x in events:
            src, dst = current[a], current[b]
            bad = sorted(w for w in src if w & x == x and not any(v & x == x for v in dst))
            if bad:
                trace.append(dict(clause='some', source=a, target=b, voter=voter, X=x, removed=bad))
                src.difference_update(bad)
                changed = True
                if not src:
                    return current, trace
            bad = sorted(v for v in dst if v & x != x) if all(w & x == x for w in src) else []
            if bad:
                trace.append(dict(clause='every', source=a, target=b, voter=voter, X=x, removed=bad))
                dst.difference_update(bad)
                changed = True
                if not dst:
                    return current, trace
        if not changed:
            break
    return current, trace


def run_case(job):
    label, top, device_id = job
    saved_path = OUT / f'{label}.json'
    receipt_path = OUT / f'{label}.done.json'
    if label.startswith(('search-', 'deep-')) and saved_path.exists() and receipt_path.exists():
        saved = json.loads(saved_path.read_text())
        receipt = json.loads(receipt_path.read_text())
        assert saved['top'] == list(top) and saved['sat'] and receipt['sat']
        assert len(saved['profiles']) == receipt['profiles'] and len(saved['events']) == receipt['events']
        return receipt
    torch.set_num_threads(1)
    torch.cuda.set_device(device_id)
    device = f'cuda:{device_id}'
    torch.cuda.reset_peak_memory_stats(device)
    start = time.perf_counter()
    print(f'{label}: generating profiles and events', flush=True)
    profiles, m, k = solver.graph(top)
    committees = solver.verify.masks(m, k)
    events = solver.fast_events(profiles, m, k)
    print(f'{label}: GPU eligibility and closure, profiles={len(profiles)}, events={len(events)}', flush=True)
    allowed = solver.eligible_gpu(profiles, committees, m, k, device)
    result, rounds, sat = solver.gpu_closure(allowed, committees, events, device, max_seconds=300)
    torch.cuda.synchronize(device)
    device_alloc = torch.cuda.max_memory_allocated(device)
    device_reserved = torch.cuda.max_memory_reserved(device)
    free, total = torch.cuda.mem_get_info(device)
    print(f'{label}: literal group-JR and CPU fixed point', flush=True)
    cpu_allowed, cpu_result = solver.cpu_reference(profiles, m, k, committees, events)
    assert solver.sets(allowed, committees) == cpu_allowed
    assert sat == all(cpu_result)
    winners = solver.sets(result, committees)
    if sat:
        assert winners == cpu_result and valid_rule(cpu_result, events)
        trace = []
        sat_verdict = None
    else:
        traced, trace = trace_closure(cpu_allowed, events)
        assert not all(traced)
        sat_verdict = None
    data = dict(profiles=profiles, m=m, k=k, top=top, events=events, committees=committees,
                initial=[sorted(v) for v in cpu_allowed], winners=[sorted(v) for v in winners],
                sat=sat, rounds=rounds, trace=trace, sat_verdict=sat_verdict)
    path = OUT / f'{label}.json'
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, separators=(',', ':')) + '\n')
    temporary.replace(path)
    saved = json.loads(path.read_text())
    assert saved['top'] == list(top) and saved['sat'] == sat and len(saved['events']) == len(events)
    if not sat:
        assert not sat_check(cpu_allowed, committees, events)['sat']
    receipt = dict(label=label, top=list(top), profiles=len(profiles), events=len(events), sat=sat,
                   rounds=rounds, seconds=time.perf_counter()-start, path=str(path),
                   gpu_peak_allocated_bytes=device_alloc, gpu_peak_reserved_bytes=device_reserved,
                   gpu_current_used_bytes=total-free,
                   max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    receipt_path.write_text(json.dumps(receipt) + '\n')
    return receipt


def memory_monitor(stop, stats):
    root = psutil.Process()
    while not stop.wait(0.25):
        processes = [root] + root.children(recursive=True)
        rss = 0
        for p in processes:
            try:
                rss += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        stats['sum_rss_bytes'] = max(stats['sum_rss_bytes'], rss)


def run_batch(name, tops, workers):
    started = time.perf_counter()
    stats = {'sum_rss_bytes': 0}
    stop = threading.Event()
    monitor = threading.Thread(target=memory_monitor, args=(stop, stats), daemon=True)
    monitor.start()
    ctx = multiprocessing.get_context('spawn')
    jobs = [(f'{name}-{i:03d}', top, i % workers) for i, top in enumerate(tops)]
    completed = []
    try:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as pool:
            for result in tqdm(pool.map(run_case, jobs, chunksize=1), total=len(jobs), desc=name):
                completed.append(result)
                print(json.dumps(result), flush=True)
                if not result['sat']:
                    print('Possible obstruction; stop for independent trace replay and minimization.', flush=True)
                    break
    finally:
        stop.set()
        monitor.join()
    wall = time.perf_counter() - started
    summary = dict(name=name, workers=workers, wall_seconds=wall, graphs=len(completed),
                   profiles=sum(r['profiles'] for r in completed),
                   sum_rss_peak_bytes=stats['sum_rss_bytes'],
                   sum_device_peak_reserved_bytes=sum(sorted((r['gpu_peak_reserved_bytes'] for r in completed), reverse=True)[:workers]),
                   sum_device_current_used_bytes=sum(sorted((r['gpu_current_used_bytes'] for r in completed), reverse=True)[:workers]),
                   valid=all(r['sat'] for r in completed), results=completed)
    (OUT / f'{name}-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print('Batch summary:', json.dumps({k:v for k,v in summary.items() if k != 'results'}), flush=True)
    return summary


async def record(summary, stage):
    table = qualia.table('q13-maxgpu-search-20261202', title='Multi-GPU JR conflict search')
    row = dict(stage=stage, backend=f"{summary['workers']}gpu", scope=summary['name'], n=6, m=6, k=3,
               graphs=summary['graphs'], profiles=summary['profiles'], wall_seconds=float(summary['wall_seconds']),
               valid=True, status='nonempty' if summary['valid'] else 'empty candidate')
    print('Evidence receipt:', await table.write([row], row_ids=[f"{TASK}:{summary['name']}"]), flush=True)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['pilot-one', 'pilot-eight', 'pilot-large-one', 'pilot-large-eight', 'search'], required=True)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--count', type=int, default=8)
    args = parser.parse_args()
    pilots, expanded = candidate_tops()
    if args.mode.startswith('pilot'):
        workers = 1 if args.mode.endswith('one') else 8
        name = args.mode
        tops = expanded[:8] if 'large' in args.mode else pilots
    else:
        workers = args.workers
        name = f'search-{args.start:03d}'
        tops = search_tops()[args.start:args.start + args.count]
    assert tops and len(tops) <= 8
    assert float(Path('/proc/uptime').read_text().split()[0]) < 5100, 'Machine elapsed budget exhausted'
    summary_path = OUT / f'{name}-summary.json'
    if args.mode == 'search' and summary_path.exists():
        summary = json.loads(summary_path.read_text())
        assert [r['top'] for r in summary['results']] == [list(t) for t in tops]
        snapshot = await qualia.table('q13-maxgpu-search-20261202').read()
        if f'{TASK}:{name}' not in snapshot['row_ids']:
            await record(summary, 'search')
        print(f'Resumed completed {name}', flush=True)
    else:
        summary = run_batch(name, tops, workers)
        await record(summary, 'pilot' if args.mode.startswith('pilot') else 'search')
    if not summary['valid']:
        raise SystemExit('Candidate obstruction: stop and independently replay')


if __name__ == '__main__':
    asyncio.run(main())
