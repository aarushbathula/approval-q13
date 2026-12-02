"""Exact book-axiom counterexample search for small approval elections.

Run: python s5/creative/construction/check_rules.py [--record]
Profiles are ordered; every support set, including overlapping sets, is tested.
"""
from itertools import combinations, product
import argparse
import asyncio
import math
import qualia

N, M, K = 3, 4, 3
CANDIDATES = tuple(range(M))
COMMITTEES = tuple(sum(1 << x for x in c) for c in combinations(CANDIDATES, K))
BALLOTS = range(1 << M)
QUOTA = (N + K - 1) // K
DENOMINATOR = math.lcm(*range(1, K + 1))
HARMONIC = tuple(sum(DENOMINATOR // j for j in range(1, t + 1)) for t in range(K + 1))


def jr(profile, committee):
    return all(sum(bool(ballot & (1 << c)) and not bool(ballot & committee)
                   for ballot in profile) < QUOTA for c in CANDIDATES)


def scores(profile, committee):
    counts = tuple((ballot & committee).bit_count() for ballot in profile)
    return {
        "pav": (sum(HARMONIC[t] for t in counts),),
        "pav_av": (sum(HARMONIC[t] for t in counts), sum(counts)),
        "jr_leximin": tuple(sorted(counts)),
        "jr_coverage_av": (sum(t > 0 for t in counts), sum(counts)),
    }


def elect(profile, rule):
    eligible = [w for w in COMMITTEES if jr(profile, w)]
    ranked = [(scores(profile, w)[rule], w) for w in eligible]
    best = max(score for score, _ in ranked)
    return tuple(w for score, w in ranked if score == best)


def format_mask(mask):
    return "".join(chr(ord("a") + c) for c in CANDIDATES if mask & (1 << c)) or "-"


def search():
    rules = ("pav", "pav_av", "jr_leximin", "jr_coverage_av")
    profiles = tuple(product(BALLOTS, repeat=N))
    elections = {rule: {p: elect(p, rule) for p in profiles} for rule in rules}
    found = {}
    for p in profiles:
        for voter, ballot in enumerate(p):
            for x in range(1, 1 << M):
                new_ballot = ballot | x
                if new_ballot == ballot or x.bit_count() > K:
                    continue
                target = p[:voter] + (new_ballot,) + p[voter + 1:]
                for rule in rules:
                    old, new = elections[rule][p], elections[rule][target]
                    old_with = [w for w in old if w & x == x]
                    new_with = [w for w in new if w & x == x]
                    for clause, violated in (("some", bool(old_with) and not new_with),
                                             ("every", len(old_with) == len(old) and len(new_with) != len(new))):
                        key = (rule, clause)
                        if violated and key not in found:
                            found[key] = {
                                "rule": rule, "clause": clause,
                                "profile": ",".join(map(format_mask, p)),
                                "target": ",".join(map(format_mask, target)),
                                "voter": voter + 1, "support": format_mask(x),
                                "old_winners": ",".join(map(format_mask, old)),
                                "new_winners": ",".join(map(format_mask, new)),
                                "n": N, "m": M, "k": K,
                            }
                if len(found) == len(rules) * 2:
                    return list(found.values())
    return list(found.values())


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    records = search()
    for record in records:
        print(record, flush=True)
    print(f"{len(records)} of 8 rule/clause combinations found", flush=True)
    if args.record:
        table = qualia.table("creative-rule-counterexamples-n3-m4-k3", title="Small exact counterexamples to candidate JR rules")
        receipt = await table.write(records, row_ids=[f"{r['rule']}:{r['clause']}" for r in records])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
