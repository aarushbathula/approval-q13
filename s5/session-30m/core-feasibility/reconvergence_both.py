"""Independent literal group-JR, SOME and EVERY replay of three profiles."""
import argparse
import asyncio
import itertools

import qualia


def group_jr(profile, committee, k):
    n = len(profile)
    for count in range(1, n + 1):
        if count * k < n:
            continue
        for group in itertools.combinations(range(n), count):
            common = set.intersection(*(set(profile[i]) for i in group))
            if common and not any(set(profile[i]) & set(committee) for i in group):
                return False
    return True


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    source_a = ("b", "ab", "ab")
    source_b = ("a", "ab", "ab")
    target = ("ab", "ab", "ab")
    winner_map = {source_a: ("ab", "ac"), source_b: ("ab", "bc"), target: ("ab",)}
    candidates = "abc"
    committees = ["".join(x) for x in itertools.combinations(candidates, 2)]
    for profile, winners in winner_map.items():
        for committee in winners:
            assert committee in committees and group_jr(profile, committee, 2)
    events = []
    for source in winner_map:
        for voter in range(3):
            for size in (1, 2):
                for support in itertools.combinations(candidates, size):
                    target_ballot = "".join(sorted(set(source[voter]) | set(support)))
                    changed = list(source)
                    changed[voter] = target_ballot
                    destination = tuple(changed)
                    if destination == source or destination not in winner_map:
                        continue
                    before = [set(support) <= set(w) for w in winner_map[source]]
                    after = [set(support) <= set(w) for w in winner_map[destination]]
                    assert not any(before) or any(after)
                    assert not all(before) or all(after)
                    events.append((source, destination, voter, "".join(support), any(before), all(before)))
    assert len(events) == 4
    assert sum(event[-1] for event in events) == 2
    both_example = [
        "Labelled three-profile rule: (b,ab,ab) => {ab,ac}; (a,ab,ab) => {ab,bc}; (ab,ab,ab) => {ab}.",
        "Independent group-enumeration verifies every listed committee is JR.",
        "Literal enumeration verifies all four nonidentity book events satisfy SOME and EVERY.",
        "Source cores a and b each have two supporters; target core ab has only three distinct supporters, below four quota slots.",
        "The rule is restricted to these three profiles and is not a claim about the greatest complete-domain rule.",
    ]
    print("\n".join(both_example), flush=True)
    print("Events:", events, flush=True)
    if args.record:
        receipt = await qualia.add_evidence("both_example", description="Independent literal JR, SOME and EVERY replay of the quota-reconvergence example")
        print("Evidence:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
