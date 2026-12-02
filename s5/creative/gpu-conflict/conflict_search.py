#!/usr/bin/env python3
"""Exact integer GPU/CPU JR and support-clause closure on finite profile graphs."""
import argparse
import asyncio
import itertools
import json
import resource
import sys
import time
import uuid
from pathlib import Path

import qualia
import torch
from tqdm import tqdm

sys.path.insert(0, 's5/conflict')
import verify
sys.path.insert(0, 's5/full-conflict')
from check_full import explicit_closure, sat_check, valid_rule

OUT = Path('s5/creative/gpu-conflict')
TASK = 'T-f8b769475300'


def graph(top):
    m, k = 6, 3
    sub = lambda b: [v for v in range(1 << m) if v & b == v]
    profiles = sorted(itertools.product(*(sub(b) for b in top)), key=lambda p: sum(x.bit_count() for x in p))
    assert len(profiles) == 2 ** sum(b.bit_count() for b in top)
    return profiles, m, k


def fast_events(profiles, m, k):
    ids = {p: i for i, p in enumerate(profiles)}
    result = []
    for a, p in enumerate(profiles):
        for i, old in enumerate(p):
            for x in range(1, 1 << m):
                if x.bit_count() > k:
                    continue
                new = old | x
                if new == old:
                    continue
                q = p[:i] + (new,) + p[i + 1:]
                if q in ids:
                    result.append((a, ids[q], i, x))
    return result


def eligible_gpu(profiles, committees, m, k, device):
    p = torch.tensor(profiles, dtype=torch.int64, device=device)
    w = torch.tensor(committees, dtype=torch.int64, device=device)
    unrepresented = (p[:, None, :] & w[None, :, None]) == 0
    eligible = torch.ones((len(profiles), len(committees)), dtype=torch.bool, device=device)
    for c in range(m):
        counts = (unrepresented & ((p[:, None, :] & (1 << c)) != 0)).sum(dim=2)
        eligible &= counts * k < len(profiles[0])
    return eligible


def gpu_closure(allowed, committees, events, device, max_seconds=120):
    start = time.monotonic()
    current = allowed.clone()
    w = torch.tensor(committees, dtype=torch.int64, device=device)
    e = torch.tensor(events, dtype=torch.int64, device=device)
    src, dst, x = e[:, 0], e[:, 1], e[:, 3]
    contains = (w[None, :] & x[:, None]) == x[:, None]
    nc = len(committees)
    srci = src[:, None] * nc + torch.arange(nc, device=device)[None, :]
    dsti = dst[:, None] * nc + torch.arange(nc, device=device)[None, :]
    rounds = 0
    while True:
        s, d = current[src], current[dst]
        bad_some = s & contains & ~(d & contains).any(dim=1)[:, None]
        bad_every = d & ~contains & ~(s & ~contains).any(dim=1)[:, None]
        bad = torch.zeros(current.numel(), dtype=torch.int32, device=device)
        bad.index_add_(0, srci.reshape(-1), bad_some.reshape(-1).to(torch.int32))
        bad.index_add_(0, dsti.reshape(-1), bad_every.reshape(-1).to(torch.int32))
        updated = current & (bad.reshape(current.shape) == 0)
        rounds += 1
        if not bool(updated.any(dim=1).all().item()):
            return updated, rounds, False
        if torch.equal(current, updated):
            return updated, rounds, True
        current = updated
        if time.monotonic() - start > max_seconds:
            raise TimeoutError('GPU fixed point timed out')


def sets(tensor, committees):
    return [{committees[j] for j, value in enumerate(row) if value} for row in tensor.cpu().tolist()]


def cpu_reference(profiles, m, k, committees, events):
    allowed = [{w for w in committees if verify.eligible(p, w, m, k)} for p in profiles]
    closure, _ = explicit_closure(allowed, events)
    return allowed, closure


def gpu_case(profiles, m, k, initial=None, verify_events=False):
    committees = verify.masks(m, k)
    events = fast_events(profiles, m, k)
    if verify_events:
        assert set(events) == set(verify.events(profiles, m, k))
    gpu_allowed = eligible_gpu(profiles, committees, m, k, 'cuda')
    cpu_allowed = [{w for w in committees if verify.eligible(p, w, m, k)} for p in profiles]
    assert sets(gpu_allowed, committees) == cpu_allowed
    if initial is not None:
        gpu_allowed = torch.tensor([[w in row for w in committees] for row in initial], device='cuda')
        cpu_allowed = initial
    gpu_result, rounds, sat = gpu_closure(gpu_allowed, committees, events, 'cuda')
    cpu_result, _ = explicit_closure(cpu_allowed, events)
    assert sat == all(cpu_result)
    if sat:
        assert sets(gpu_result, committees) == cpu_result
        assert valid_rule(cpu_result, events)
    assert sat_check(cpu_allowed, committees, events)['sat'] == sat
    return {'profiles': [list(p) for p in profiles], 'm': m, 'k': k,
            'committees': committees, 'events': events, 'initial': [sorted(row) for row in cpu_allowed],
            'winners': [sorted(row) for row in sets(gpu_result, committees)], 'sat': sat, 'rounds': rounds}


def smoke():
    # Real JR full downset, plus the SAT/UNSAT artificial interaction controls.
    profiles, m, k = graph((2, 9, 2, 8, 4, 0))
    real = gpu_case(profiles, m, k, verify_events=True)
    assert real['sat']
    planted_profiles = [(1,), (2,), (3,), (5,)]
    unsat_initial = [{5, 6}, {5}, {5, 6}, {6}]
    unsat = gpu_case(planted_profiles, 3, 2, initial=unsat_initial, verify_events=True)
    assert not unsat['sat']
    sat_profiles = [(2,), (3,)]
    sat_initial = [{3, 6}, {5, 6}]
    sat = gpu_case(sat_profiles, 3, 2, initial=sat_initial, verify_events=True)
    assert sat['sat'] and sat['winners'] == [[6], [5, 6]]
    for name, witness in [('real-smoke', real), ('artificial-sat', sat), ('artificial-unsat', unsat)]:
        (OUT / f'{name}.json').write_text(json.dumps(witness, indent=2) + '\n')
    print('Smoke: JR, all literal events, CPU/SAT closures and artificial controls agree', flush=True)


def benchmark(top, label):
    profiles, m, k = graph(top)
    committees = verify.masks(m, k)
    events = fast_events(profiles, m, k)
    print(f'{label}: {len(profiles)} profiles, {len(events)} events', flush=True)
    # Timings use identical profiles/events and include JR and closure; graph generation excluded.
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    start = time.perf_counter()
    gpu_initial = eligible_gpu(profiles, committees, m, k, 'cuda')
    gpu_result, rounds, sat = gpu_closure(gpu_initial, committees, events, 'cuda', max_seconds=120)
    torch.cuda.synchronize()
    gpu_seconds = time.perf_counter() - start
    gpu_peak = torch.cuda.max_memory_allocated() / 1024**2
    start = time.perf_counter()
    cpu_initial_tensor = eligible_gpu(profiles, committees, m, k, 'cpu')
    cpu_result_tensor, cpu_rounds, cpu_sat = gpu_closure(cpu_initial_tensor, committees, events, 'cpu', max_seconds=120)
    cpu_seconds = time.perf_counter() - start
    cpu_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    cpu_initial, cpu_result = cpu_reference(profiles, m, k, committees, events)
    assert sets(gpu_initial, committees) == sets(cpu_initial_tensor, committees) == cpu_initial
    assert sat == cpu_sat == all(cpu_result) and rounds == cpu_rounds
    if sat:
        assert sets(gpu_result, committees) == sets(cpu_result_tensor, committees) == cpu_result
        assert valid_rule(cpu_result, events)
    witness = {'profiles': [list(p) for p in profiles], 'm': m, 'k': k, 'events': events,
               'committees': committees, 'initial': [sorted(row) for row in cpu_initial],
               'winners': [sorted(row) for row in sets(gpu_result, committees)], 'sat': sat, 'rounds': rounds}
    (OUT / f'{label}.json').write_text(json.dumps(witness, indent=2) + '\n')
    rows = [{'backend': 'gpu', 'workload': label, 'profiles': len(profiles), 'seconds': gpu_seconds,
             'valid': True, 'peak_memory_mb': gpu_peak},
            {'backend': 'cpu-single-core', 'workload': label, 'profiles': len(profiles), 'seconds': cpu_seconds,
             'valid': True, 'peak_memory_mb': cpu_peak}]
    print(json.dumps({'rows': rows, 'events': len(events), 'rounds': rounds, 'sat': sat}), flush=True)
    return rows


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['smoke', 'benchmark'], required=True)
    args = parser.parse_args()
    torch.set_num_threads(1)
    assert torch.cuda.is_available()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.mode == 'smoke':
        smoke()
        smoke_passed = True
        print('Evidence receipt:', await qualia.add_evidence('smoke_passed', description='GPU and independent CPU JR eligibility, full event sets and closure agree on a real downset and planted SAT/UNSAT controls'), flush=True)
    else:
        # Warm GPU allocations and kernels before representative same-input timing.
        smoke()
        workloads = [('downset-512', (2, 9, 10, 8, 12, 8)),
                     ('downset-2048', (2, 9, 10, 8, 12, 56))]
        table = qualia.table('q13-gpu-conflict-20261202', title='GPU and CPU conflict-search benchmark')
        run_id = uuid.uuid4().hex[:12]
        for label, top in tqdm(workloads, desc='Benchmark downsets'):
            rows = benchmark(top, label)
            print('Evidence receipt:', await table.write(rows, row_ids=[f'{TASK}:{run_id}:{label}:{r["backend"]}' for r in rows]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
