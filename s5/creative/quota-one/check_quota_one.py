#!/usr/bin/env python3
"""Exhaustively check closed-matching rule with literal overlapping events."""
import argparse
import asyncio
import itertools
import os

os.environ["OMP_NUM_THREADS"] = "1"
import qualia
from tqdm import tqdm


def submasks(mask):
    s = mask
    while s:
        yield s
        s = (s - 1) & mask


def closed_matchable(candidates, ballots):
    eligible = [b for b in ballots if b and not (b & ~candidates)]
    order = sorted(submasks_singletons(candidates), key=lambda c: sum(bool(c & b) for b in eligible))

    def assign(pos, used):
        if pos == len(order):
            return True
        return any(not (used >> i & 1) and b & order[pos] and assign(pos + 1, used | 1 << i)
                   for i, b in enumerate(eligible))

    return assign(0, 0)


def submasks_singletons(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask -= bit


def core(ballots, m):
    result = 0
    for candidates in range(1 << m):
        if closed_matchable(candidates, ballots):
            result |= candidates
    assert closed_matchable(result, ballots)
    return result


def analyze(n, m, k):
    committees = [sum(1 << c for c in cc) for cc in itertools.combinations(range(m), k)]
    profiles = list(itertools.product(range(1 << m), repeat=n))
    outcomes = {}
    for profile in tqdm(profiles, desc=f"Profiles {n},{m},{k}"):
        forced = core(profile, m)
        winners = [w for w in committees if w & forced == forced and all(not b or b & w for b in profile)]
        assert winners, (profile, forced)
        intersection = (1 << m) - 1
        for w in winners:
            intersection &= w
        if m > k:
            assert intersection == forced, (profile, forced, intersection)
        outcomes[profile] = winners
    events = some_failures = every_failures = 0
    for profile in tqdm(profiles, desc=f"Events {n},{m},{k}"):
        old = outcomes[profile]
        for i, ballot in enumerate(profile):
            available = ((1 << m) - 1) ^ ballot
            for added in submasks(available):
                target_ballot = ballot | added
                target = profile[:i] + (target_ballot,) + profile[i + 1:]
                new = outcomes[target]
                for already in [0, *submasks(ballot)]:
                    support = added | already
                    events += 1
                    some_failures += int(any(w & support == support for w in old) and
                                         not any(w & support == support for w in new))
                    every_failures += int(all(w & support == support for w in old) and
                                          not all(w & support == support for w in new))
    return {"n": n, "m": m, "k": k, "profiles": len(profiles), "events": events,
            "some_failures": some_failures, "every_failures": every_failures}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true", help="replace this script's evidence rows")
    args = parser.parse_args()
    results = [analyze(*case) for case in [(2, 4, 3), (3, 4, 3), (3, 5, 4)]]
    print("Exact results:", results, flush=True)
    assert all(not r["some_failures"] and not r["every_failures"] for r in results)
    if args.record:
        table = qualia.table("quota-one-closed-matching-check", title="Quota-one exhaustive support-event checks", replace_own=True)
        print("Evidence receipt:", await table.write(results))


if __name__ == "__main__":
    asyncio.run(main())
