#!/usr/bin/env python3
"""Bounded labelled-profile EVERY search; exact restricted-graph propagation."""
import argparse
import itertools
import json
import random
import time
from collections import deque
from pathlib import Path


def committees(m, k):
    return [sum(1 << i for i in x) for x in itertools.combinations(range(m), k)]


def jr(profile, committee, m, k):
    return all(k * sum(bool(b & (1 << c)) and not (b & committee) for b in profile) < len(profile)
               for c in range(m) if not (committee & (1 << c)))


def subsets(mask):
    x = mask
    while x:
        yield x
        x = (x - 1) & mask


def changed(profile, i, ballot):
    return profile[:i] + (ballot,) + profile[i + 1:]


def neighbors(profile, m, k):
    full = (1 << m) - 1
    for i, ballot in enumerate(profile):
        for y in subsets(ballot):
            if y.bit_count() <= k:
                yield changed(profile, i, ballot & ~y)
        for y in subsets(full ^ ballot):
            if y.bit_count() <= k:
                yield changed(profile, i, ballot | y)


def build_profiles(root, m, k, cap, seed):
    rng = random.Random(seed)
    nodes = [root]
    seen = {root}
    # The seed graph contains the known all-JR EVERY failure.
    if root == (1, 1, 2, 2, 4, 12, 20, 36) and m >= 6 and k == 4:
        extra = changed(root, 2, root[2] | 1 | 4)
        nodes.append(extra)
        seen.add(extra)
    queue = deque(nodes)
    while queue and len(nodes) < cap:
        source = queue.popleft()
        candidates = list(neighbors(source, m, k))
        rng.shuffle(candidates)
        # Bounded branching makes depth >1 possible before exhausting the budget.
        for q in candidates[:12]:
            if q not in seen:
                seen.add(q)
                nodes.append(q)
                queue.append(q)
                if len(nodes) == cap:
                    break
    return nodes


def edges(nodes, m, k):
    ids = {p: i for i, p in enumerate(nodes)}
    full = (1 << m) - 1
    out = [[] for _ in nodes]
    for src, p in enumerate(nodes):
        for i, old in enumerate(p):
            for y in subsets(full ^ old):
                if y.bit_count() > k:
                    continue
                q = changed(p, i, old | y)
                if q in ids:
                    out[src].append((ids[q], i, y))
    return out


def run(nodes, m, k, initial=None):
    ws = committees(m, k)
    all_winners = [[w for w in ws if jr(p, w, m, k)] for p in nodes] if initial is None else initial
    survivors = [set(x) for x in all_winners]
    graph = edges(nodes, m, k)
    pending = deque(range(len(nodes)))
    queued = set(pending)
    trace = []
    while pending:
        a = pending.popleft()
        queued.remove(a)
        if not survivors[a]:
            break
        intersection = (1 << m) - 1
        for w in survivors[a]:
            intersection &= w
        for b, voter, y in graph[a]:
            if y & intersection != y:
                continue
            x = y | (nodes[a][voter] & intersection)
            removed = sorted(w for w in survivors[b] if w & x != x)
            if removed:
                trace.append({'source': a, 'target': b, 'voter': voter, 'X': x, 'removed': removed})
                survivors[b].difference_update(removed)
                if not survivors[b]:
                    return survivors, graph, trace
                if b not in queued:
                    pending.append(b)
                    queued.add(b)
    return survivors, graph, trace


def targeted_profiles(root, m, k, cap, seed):
    rng = random.Random(seed)
    nodes = [root]
    if root == (1, 1, 2, 2, 4, 12, 20, 36) and m >= 6 and k == 4:
        nodes.append(changed(root, 2, root[2] | 1 | 4))
    cache = {}
    ws = committees(m, k)
    def initial(p):
        if p not in cache:
            cache[p] = [w for w in ws if jr(p, w, m, k)]
        return cache[p]
    def intersection(winners):
        r = (1 << m) - 1
        for w in winners:
            r &= w
        return r
    while len(nodes) < cap:
        surviving, _, _ = run(nodes, m, k)
        if any(not s for s in surviving):
            break
        ranked = sorted(range(len(nodes)), key=lambda i: (len(initial(nodes[i])) - len(surviving[i]), intersection(surviving[i]).bit_count(), rng.random()), reverse=True)
        selected = ranked[:8] + rng.sample(range(len(nodes)), min(4, len(nodes)))
        scores = {}
        seen = set(nodes)
        for idx in set(selected):
            p = nodes[idx]
            for q in neighbors(p, m, k):
                if q in seen:
                    continue
                changed_index = next(i for i in range(len(p)) if p[i] != q[i])
                if p[changed_index] & q[changed_index] == p[changed_index]:
                    src, dst, src_set, dst_set = p, q, surviving[idx], initial(q)
                else:
                    src, dst, src_set, dst_set = q, p, initial(q), surviving[idx]
                if not src_set:
                    continue
                inter = intersection(src_set)
                y = dst[changed_index] ^ src[changed_index]
                x = y | (src[changed_index] & inter)
                loss = sum((w & x) != x for w in dst_set) if y & inter == y else 0
                score = (loss, inter.bit_count(), rng.random())
                if q not in scores or score > scores[q]:
                    scores[q] = score
        if not scores:
            break
        ordered = sorted(scores, key=scores.get, reverse=True)
        nodes.extend(ordered[:min(40, cap - len(nodes))])
    return nodes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=8)
    parser.add_argument('--m', type=int, default=6)
    parser.add_argument('--k', type=int, default=4)
    parser.add_argument('--cap', type=int, default=250)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--strategy', choices=('targeted', 'bfs'), default='targeted')
    parser.add_argument('--root', help='Comma-separated integer bitmasks, one per labelled voter')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    assert 0 < args.k <= args.m and args.n > 0 and args.m <= 12
    if args.root:
        root = tuple(int(x) for x in args.root.split(','))
        assert len(root) == args.n and all(0 <= b < (1 << args.m) for b in root)
    elif (args.n, args.m, args.k) == (8, 6, 4):
        root = (1, 1, 2, 2, 4, 12, 20, 36)
    else:
        rng = random.Random(args.seed)
        root = tuple(rng.randrange(1 << args.m) for _ in range(args.n))
    t0 = time.perf_counter()
    nodes = (targeted_profiles if args.strategy == 'targeted' else build_profiles)(root, args.m, args.k, args.cap, args.seed)
    survivors, graph, trace = run(nodes, args.m, args.k)
    result = {'n': args.n, 'm': args.m, 'k': args.k, 'seed': args.seed, 'cap': args.cap, 'strategy': args.strategy,
              'profiles': nodes, 'survivors': [sorted(s) for s in survivors], 'trace': trace,
              'edges': sum(map(len, graph)), 'empty': sum(not x for x in survivors),
              'deletions': sum(len(t['removed']) for t in trace), 'steps': len(trace),
              'elapsed_s': time.perf_counter() - t0}
    Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('profiles', 'survivors', 'trace')}), flush=True)


if __name__ == '__main__':
    main()
