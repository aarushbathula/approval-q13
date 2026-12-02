"""Two individually coverage-certified local cores can conflict at a target.

The source restrictions are hypothetical, not shown forced by a full-domain
rule. A constant JR+EVERY rule exists on the three-profile graph.
"""
import argparse
import asyncio

import qualia
from quota_check import committees, common, jr


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    n, m, k = 4, 4, 2
    quota = (n + k - 1) // k
    source_a, source_b, target = (2, 3, 4, 4), (1, 3, 4, 4), (3, 3, 4, 4)
    choices = committees(m, k)
    jrsets = {p: [w for w in choices if jr(p, w, n, m, k)] for p in (source_a, source_b, target)}
    forced_a, forced_b = 1, 2
    selected_a = [w for w in jrsets[source_a] if w & forced_a == forced_a]
    selected_b = [w for w in jrsets[source_b] if w & forced_b == forced_b]
    core_a, core_b = common(selected_a, m), common(selected_b, m)
    assert selected_a == [5] and selected_b == [6]
    assert core_a == 5 and core_b == 6
    for profile, forced in ((source_a, forced_a), (source_b, forced_b)):
        unrepresented = sum(not bool(ballot & forced) for ballot in profile)
        assert unrepresented < quota * (k - forced.bit_count() + 1)
    requirement_a = core_a & target[0]
    requirement_b = core_b & target[0]
    assert requirement_a == 1 and requirement_b == 2
    combined = requirement_a | requirement_b
    target_survivors = [w for w in jrsets[target] if w & combined == combined]
    assert not target_survivors
    assert all(5 in jrsets[p] for p in jrsets)  # Constant {a,c} satisfies both support clauses.
    example = [
        "n=4,m=4,k=2,q=2; a=1,b=2,c=4,d=8",
        "sources (b,ab,c,c) and (a,ab,c,c); target (ab,ab,c,c)",
        "conditional requirements {a} and {b} satisfy the coverage certificate at their respective sources",
        "the conditional JR source cores are {a,c} and {b,c}, and adding a or b requires target a or b respectively",
        "target a,b cannot be JR because the two c-only voters are unrepresented, so the conditional requirements conflict",
        "the source restrictions are not derived universally; the constant {a,c} rule is JR and satisfies both support clauses on this graph",
    ]
    print("\n".join(example), flush=True)
    print("JR sets:", jrsets, "target survivors:", target_survivors, flush=True)
    if args.record:
        receipt = await qualia.add_evidence("example", description="Locally coverage-certified conditional JR cores conflict after EVERY reconvergence, without proving an unconditional obstruction")
        print("Evidence:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
