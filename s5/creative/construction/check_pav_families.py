"""Check literal JR and PAV winners for two parameterized counterexample families."""
from fractions import Fraction
from itertools import combinations
import argparse
import asyncio
import qualia
from tqdm import tqdm


def committees(k):
    return tuple(frozenset(c) for c in combinations(range(k + 1), k))


def jr(profile, committee, q):
    for group in combinations(profile, q):
        common = set.intersection(*(set(ballot) for ballot in group))
        if common and all(not (ballot & committee) for ballot in group):
            return False
    return True


def pav(profile, committee):
    return sum((sum((Fraction(1, i) for i in range(1, len(ballot & committee) + 1)), Fraction(0))
                for ballot in profile), Fraction(0))


def winners(profile, k):
    choices = committees(k)
    scores = [pav(profile, w) for w in choices]
    maximum = max(scores)
    return tuple(w for w, score in zip(choices, scores) if score == maximum)


def name(committee):
    return ",".join(chr(97 + c) for c in sorted(committee))


def build(k, q, family):
    a, b, c, d = (frozenset([i]) for i in range(4))
    dummies = [frozenset([i]) for i in range(4, k + 1)]
    if family == "some":
        group = [frozenset(), a | b, c | d]
        support = a | b | c
        changing = q
    else:
        group = [a, b, c | d]
        support = a | b
        changing = 0
    profile = tuple(ballot for ballot in group + dummies for _ in range(q))
    target = profile[:changing] + (profile[changing] | support,) + profile[changing + 1:]
    return profile, target, support


def verify(k, q, family):
    profile, target, support = build(k, q, family)
    old, new = winners(profile, k), winners(target, k)
    old_with = tuple(w for w in old if support <= w)
    new_with = tuple(w for w in new if support <= w)
    all_jr = all(jr(p, w, q) for p, ws in ((profile, old), (target, new)) for w in ws)
    violates = bool(old_with) and not new_with if family == "some" else len(old_with) == len(old) and len(new_with) < len(new)
    assert all_jr and violates, (k, q, family, old, new)
    assert all(len(ballot) == 1 for ballot in profile[3*q:])
    return {"family": family, "k": k, "q": q, "n": len(profile), "m": k + 1,
            "support": name(support), "old_winners": ";".join(map(name, old)),
            "new_winners": ";".join(map(name, new)),
            "winner_jr_checked_by_groups": all_jr, "violation_verified": violates}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    cases = [(k, q, "some") for k in range(3, 9) for q in range(1, 5)]
    cases += [(k, 1, "every") for k in range(3, 9)]
    records = [verify(*case) for case in tqdm(cases, desc="Checking PAV families")]
    print(f"Verified {len(records)} cases", flush=True)
    if args.record:
        table = qualia.table("creative-pav-family-verification", title="PAV counterexample family checks")
        receipt = await table.write(records, row_ids=[f"{r['family']}:k{r['k']}:q{r['q']}" for r in records])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
