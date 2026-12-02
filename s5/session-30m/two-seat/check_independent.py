#!/usr/bin/env python3
"""Independently verify the k=2 rule using labelled profiles and voter groups."""
import argparse
import asyncio
import itertools
import json
from functools import lru_cache

import qualia
from tqdm import tqdm


def verify_domain(n, m):
    candidates = range(m)
    ballots = range(1 << m)
    committees = [sum(1 << c for c in pair) for pair in itertools.combinations(candidates, 2)]
    support_sets = committees + [1 << c for c in candidates]
    groups = {ell: list(itertools.combinations(range(n), (ell * n + 1) // 2)) for ell in (1, 2)}

    def ejr(profile, committee, ell):
        for group in groups[ell]:
            common = (1 << m) - 1
            for voter in group:
                common &= profile[voter]
            if common.bit_count() >= ell and all((profile[voter] & committee).bit_count() < ell for voter in group):
                return False
        return True

    @lru_cache(maxsize=None)
    def result(profile):
        scores = {w: sum((ballot & w).bit_count() for ballot in profile) for w in committees}
        best = max(scores.values())
        selected = tuple(w for w in committees if scores[w] == best and ejr(profile, w, 1))
        assert selected, f"Empty output: {profile}"
        assert all(ejr(profile, w, 2) for w in selected), f"EJR failure: {profile}"
        return selected

    events = 0
    profiles = itertools.product(ballots, repeat=n)
    for profile in tqdm(profiles, total=(1 << m) ** n, desc=f"Labelled n={n} m={m}", mininterval=2):
        before = result(profile)
        for voter in range(n):
            for support in support_sets:
                if not (support & ~profile[voter]):
                    continue
                target = list(profile)
                target[voter] |= support
                after = result(tuple(target))
                was = [support & w == support for w in before]
                now = [support & w == support for w in after]
                assert not any(was) or any(now), (profile, voter, support, before, after, "SOME")
                assert not all(was) or all(now), (profile, voter, support, before, after, "EVERY")
                events += 1
    row = {"n": n, "m": m, "k": 2, "labelled_profiles": (1 << m) ** n,
           "book_events": events, "nonempty_jr_ejr_outputs": True,
           "some_every_passed": True}
    print(json.dumps(row), flush=True)
    return row


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    cases = [(2, 3)] if args.smoke else [(4, 2), (5, 2), (2, 4), (3, 4), (4, 3), (2, 5)]
    rows = [verify_domain(*case) for case in cases]
    if args.record:
        table = qualia.table("s5-two-seat-labelled-check", title="Independent labelled two-seat checks", replace_own=True)
        print("Table receipt:", await table.write(rows, row_ids=[f"n{r['n']}-m{r['m']}" for r in rows]), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
