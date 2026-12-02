"""Validate EVERY-only core propagation against direct event deletion.

Synthetic eligibility families test the abstract algorithm, not JR existence.
"""
import asyncio
import itertools
import random

import qualia
from core_propagation import domain, explicit_every, core_every


def compare(initial, edges, m, k):
    ref, ref_empty = explicit_every(initial, edges, m, k)
    core, core_empty = core_every(initial, edges, m)
    assert ref_empty == core_empty
    if not ref_empty:
        assert ref == core
    return ref_empty


async def main():
    profiles, committees, _, edges = domain(1, 2, 1)
    eligibility_sets = [{committees[i] for i in range(len(committees)) if mask & (1 << i)}
                        for mask in range(1, 1 << len(committees))]
    tiny = list(itertools.product(eligibility_sets, repeat=len(profiles)))
    tiny_empty = sum(compare(x, edges, 2, 1) for x in tiny)
    random_gen = random.Random(8126)
    profiles3, committees3, _, edges3 = domain(1, 3, 2)
    sampled = []
    for _ in range(1000):
        family = []
        for _ in profiles3:
            mask = random_gen.randrange(1, 1 << len(committees3))
            family.append({w for i, w in enumerate(committees3) if mask & (1 << i)})
        sampled.append(family)
    sampled_empty = sum(compare(x, edges3, 3, 2) for x in sampled)
    synthetic_cases = len(tiny) + len(sampled)
    synthetic_empty_cases = tiny_empty + sampled_empty
    print(f"Synthetic eligibility cases: {synthetic_cases}; "
          f"detected impossible: {synthetic_empty_cases}; mismatches: 0", flush=True)
    print(await qualia.add_evidence("synthetic_cases", description="Synthetic nonempty eligibility families where explicit EVERY deletion and core propagation agreed; includes exhaustive one-voter m=2,k=1 and seeded one-voter m=3,k=2 cases"))
    print(await qualia.add_evidence("synthetic_empty_cases", description="Synthetic eligibility families detected impossible by both procedures in the validation sample"))


if __name__ == "__main__":
    asyncio.run(main())
