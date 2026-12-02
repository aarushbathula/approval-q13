#!/usr/bin/env python3
"""Expand a saved JR graph toward competing SOME support-set obligations."""
import argparse
import asyncio
import json
import random
import sys
import uuid
from pathlib import Path

import qualia
sys.path.insert(0, 's5/conflict')
import search
from check_full import audit


def score_candidate(q, nodes, surviving, ws, m, k, score_mode):
    index = {p: j for j, p in enumerate(nodes)}
    allowed = {w for w in ws if search.jr(q, w, m, k)}
    forced = 0
    supports = set()
    for i, new in enumerate(q):
        for y in search.subsets(new):
            if y.bit_count() > k:
                continue
            old = new & ~y
            p = search.changed(q, i, old)
            if p not in index:
                continue
            source = surviving[index[p]]
            inter = (1 << m) - 1
            for w in source:
                inter &= w
                if w & y == y:
                    supports.add(y | (old & w))
            if y & inter == y:
                forced |= y | (old & inter)
    target = {w for w in allowed if w & forced == forced}
    missing = sum(not any(w & x == x for w in target) for x in supports)
    witness_counts = [sum(w & x == x for w in target) for x in supports]
    tight = sum(v == 1 for v in witness_counts)
    support_list = sorted(supports)
    witness_by_support = {x: {w for w in target if w & x == x} for x in support_list}
    pairs = [(x, y) for j, x in enumerate(support_list) for y in support_list[j + 1:]
             if not (witness_by_support[x] & witness_by_support[y])]
    tight_pairs = sum(len(witness_by_support[x]) <= 2 and len(witness_by_support[y]) <= 2 for x, y in pairs)
    if score_mode == 'all-pairs':
        return missing, len(pairs), tight, len(supports), -len(target)
    return missing, tight_pairs, -len(target), len(pairs), tight, len(supports)


def expand(source, cap, seed, score_mode):
    data = json.loads(Path(source).read_text())
    nodes = [tuple(p) for p in data['profiles']]
    m, k = data['m'], data['k']
    ws = search.committees(m, k)
    rng = random.Random(seed)
    while len(nodes) < cap:
        surviving, graph, trace = search.run(nodes, m, k)
        if not all(surviving):
            break
        ranked = sorted(range(len(nodes)), key=lambda j: (len(surviving[j]), rng.random()))
        selected = ranked[:24] + rng.sample(range(len(nodes)), min(24, len(nodes)))
        candidates = set()
        seen = set(nodes)
        for j in set(selected):
            candidates.update(q for q in search.neighbors(nodes[j], m, k) if q not in seen)
        candidates = rng.sample(sorted(candidates), min(2000, len(candidates)))
        if not candidates:
            break
        scores = {q: score_candidate(q, nodes, surviving, ws, m, k, score_mode) for q in candidates}
        chosen = sorted(candidates, key=lambda q: (scores[q], rng.random()), reverse=True)[:min(20, cap - len(nodes))]
        nodes.extend(chosen)
        print(f'profiles={len(nodes)} candidates={len(candidates)} best={scores[chosen[0]]}', flush=True)
    surviving, graph, trace = search.run(nodes, m, k)
    return {'n': len(nodes[0]), 'm': m, 'k': k, 'seed': seed, 'strategy': 'some-witness-directed', 'score_mode': score_mode,
            'profiles': nodes, 'survivors': [sorted(s) for s in surviving], 'trace': trace,
            'edges': sum(map(len, graph)), 'empty': sum(not s for s in surviving),
            'deletions': sum(len(t['removed']) for t in trace)}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', required=True)
    parser.add_argument('--cap', type=int, default=600)
    parser.add_argument('--seed', type=int, default=340)
    parser.add_argument('--output', required=True)
    parser.add_argument('--score-mode', choices=['all-pairs', 'tight-pairs'], default='tight-pairs')
    parser.add_argument('--record', action='store_true', help='Append results to the knowledge table')
    args = parser.parse_args()
    result = expand(args.source, args.cap, args.seed, args.score_mode)
    Path(args.output).write_text(json.dumps(result, indent=2) + '\n')
    if result['empty']:
        print('EVERY obstruction requires independent verification', flush=True)
        return
    stats = audit(args.output)
    print('Independent full SAT and deletion:', json.dumps(stats), flush=True)
    row = {k: v for k, v in stats.items() if k != 'violations'}
    if args.record:
        table = qualia.table('full-conflict-witness-search', title='Witness-directed full support-monotonicity checks')
        receipt = await table.write([row], row_ids=[f"{row['name']}-seed-{args.seed}-{uuid.uuid4().hex[:8]}"])
        print(receipt, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
