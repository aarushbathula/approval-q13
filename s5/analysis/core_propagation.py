"""Compare EVERY-only candidate-core propagation with explicit rule deletion.

The profiles are anonymous ballot multisets; both procedures use the same
complete finite domain and the book definition of support monotonicity.
"""
import argparse
import asyncio
import itertools
import time

import qualia


def committee_masks(m, k):
    return [sum(1 << c for c in cs) for cs in itertools.combinations(range(m), k)]


def is_jr(profile, committee, n, m, k):
    return all(sum(bool(ballot & (1 << c)) and not bool(ballot & committee)
                   for ballot in profile) * k < n for c in range(m))


def domain(n, m, k):
    ballots = range(1 << m)
    committees = committee_masks(m, k)
    profiles = list(itertools.combinations_with_replacement(ballots, n))
    ids = {profile: i for i, profile in enumerate(profiles)}
    initial = [{w for w in committees if is_jr(profile, w, n, m, k)}
               for profile in profiles]
    edges = []
    for pi, profile in enumerate(profiles):
        for ballot in set(profile):
            for added in range(1, 1 << m):
                if added & ballot or added.bit_count() > k:
                    continue
                target = list(profile)
                target[target.index(ballot)] |= added
                target.sort()
                edges.append((pi, ids[tuple(target)], ballot, added))
    return profiles, committees, initial, edges


def common(committees, all_candidates):
    result = all_candidates
    for committee in committees:
        result &= committee
    return result


def explicit_every(initial, edges, m, k):
    """Direct event-by-event deletion; stop as soon as any output empties."""
    choices = [set(allowed) for allowed in initial]
    if any(not allowed for allowed in choices):
        return choices, True
    changes = True
    while changes:
        changes = False
        for source, target, ballot, added in edges:
            for x in range(1, 1 << m):
                if x.bit_count() > k or (x & ~ballot) != added:
                    continue
                if all(w & x == x for w in choices[source]):
                    survivors = {w for w in choices[target] if w & x == x}
                    if survivors != choices[target]:
                        choices[target] = survivors
                        changes = True
                        if not survivors:
                            return choices, True
    return choices, False


def core_every(initial, edges, m):
    """Maintain only forced candidates, recomputing JR intersections."""
    forced = [0] * len(initial)
    all_candidates = (1 << m) - 1
    if any(not allowed for allowed in initial):
        return [], True
    changes = True
    while changes:
        changes = False
        for source, target, ballot, added in edges:
            choices = [w for w in initial[source] if w & forced[source] == forced[source]]
            if not choices:
                return [], True
            intersection = common(choices, all_candidates)
            if added & intersection == added:
                required = intersection & (ballot | added)
                expanded = forced[target] | required
                if expanded != forced[target]:
                    forced[target] = expanded
                    changes = True
                    if not any(w & expanded == expanded for w in initial[target]):
                        return [], True
    return [{w for w in allowed if w & f == f} for allowed, f in zip(initial, forced)], False


def run_case(n, m, k):
    start = time.perf_counter()
    profiles, committees, initial, edges = domain(n, m, k)
    reference, reference_empty = explicit_every(initial, edges, m, k)
    compressed, compressed_empty = core_every(initial, edges, m)
    assert reference_empty == compressed_empty
    if not reference_empty:
        assert reference == compressed
    deleted = sum(len(a) - len(b) for a, b in zip(initial, reference)) if not reference_empty else -1
    row = {"n": n, "m": m, "k": k, "profile_count": len(profiles),
           "committee_count": len(committees), "edge_count": len(edges),
           "empty_detected": reference_empty, "outputs_match": True,
           "deleted_pairs": deleted, "runtime_s": float(time.perf_counter() - start)}
    print(row, flush=True)
    return row


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--record-table", help="Name of a new evidence table for this run")
    args = parser.parse_args()
    profiles, committees, _, edges = domain(1, 2, 1)
    satisfiable = [set(committees) for _ in profiles]
    ref, ref_empty = explicit_every(satisfiable, edges, 2, 1)
    compressed, compressed_empty = core_every(satisfiable, edges, 2)
    assert not ref_empty and not compressed_empty and ref == compressed
    impossible = [set(committees) for _ in profiles]
    impossible[profiles.index((0,))] = {1}
    impossible[profiles.index((1,))] = {2}
    assert explicit_every(impossible, edges, 2, 1)[1]
    assert core_every(impossible, edges, 2)[1]
    print("Artificial satisfiable and impossible controls: passed", flush=True)
    cases = [(2, 3, 2)] if args.smoke else [(2, 3, 2), (3, 3, 2), (3, 4, 2), (3, 4, 3)]
    rows = [run_case(*case) for case in cases]
    if args.record_table:
        results = qualia.table(args.record_table, title="EVERY-only core propagation validation")
        receipt = await results.write(rows, row_ids=[f"n{r['n']}-m{r['m']}-k{r['k']}" for r in rows])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
