"""Verify a restricted JR+EVERY rule whose target core fails quota matching.

Candidates a,b,c are bits 1,2,4; voter order is fixed. This intentionally
constructs an eligible rule, not the greatest rule on the complete domain.
"""
import argparse
import asyncio
import itertools

import qualia
from quota_check import committees, common, hall_violation, jr


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    n, m, k, quota = 3, 3, 2, 2
    source_a = (2, 3, 3)
    source_b = (1, 3, 3)
    target = (3, 3, 3)
    profiles = (source_a, source_b, target)
    winners = {source_a: {3, 5}, source_b: {3, 6}, target: {3}}
    for profile in profiles:
        assert all(jr(profile, w, n, m, k) for w in winners[profile])
    cores = {profile: common(winners[profile], m) for profile in profiles}
    assert not hall_violation(source_a, cores[source_a], quota)
    assert not hall_violation(source_b, cores[source_b], quota)
    violation = hall_violation(target, cores[target], quota)
    assert violation == {"subset": 3, "covered": 3, "required": 4}
    triggering = []
    for source, destination in itertools.product(profiles, repeat=2):
        for voter in range(n):
            for support in range(1, 1 << m):
                if support.bit_count() > k:
                    continue
                changed = list(source)
                changed[voter] |= support
                if tuple(changed) != destination or destination == source:
                    continue
                if all(w & support == support for w in winners[source]):
                    assert all(w & support == support for w in winners[destination])
                    triggering.append((source, destination, voter, support))
    assert triggering == [(source_a, target, 0, 1), (source_b, target, 0, 2)]
    assert all(w in committees(m, k) for ws in winners.values() for w in ws)
    example = [
        "n=3,m=3,k=2,q=2; candidates a=1,b=2,c=4",
        "source A ballots (b,ab,ab), JR winners ab and ac, core a",
        "source B ballots (a,ab,ab), JR winners ab and bc, core b",
        "target ballots (ab,ab,ab), JR winner ab, core ab",
        "source cores each have two disjoint quota supporters; target core ab has only three supporters for four required slots",
        "literal enumeration checks both nonidentity book-EVERY antecedents and all source and target committees for JR",
    ]
    print("\n".join(example), flush=True)
    print("Triggering events:", triggering, flush=True)
    if args.record:
        receipt = await qualia.add_evidence("example", description="Actual JR restricted-domain EVERY rule showing conditional quota matching need not survive reconvergence")
        print("Evidence:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
