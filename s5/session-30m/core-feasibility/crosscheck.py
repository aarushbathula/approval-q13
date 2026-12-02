"""Compare the topological cores against literal-event EVERY deletion."""
import argparse
import asyncio
import sys

import qualia
from quota_check import common, search

sys.path.insert(0, "s5/analysis")
from core_propagation import domain, explicit_every


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    cases = [(3, 4, 2), (4, 4, 2)]
    crosscheck = []
    for n, m, k in cases:
        summary, calculated = search(n, m, k, 30)
        assert summary["complete"]
        profiles, _, initial, edges = domain(n, m, k)
        explicit, empty = explicit_every(initial, edges, m, k)
        assert not empty
        mismatches = sum(calculated[p] != common(ws, m) for p, ws in zip(profiles, explicit))
        assert mismatches == 0
        crosscheck.append(f"n={n},m={m},k={k}: {len(profiles)} profile cores matched literal-event EVERY deletion; 0 mismatches")
        print(crosscheck[-1], flush=True)
    if args.record:
        receipt = await qualia.add_evidence("crosscheck", description="Independent literal-event deletion matches topological quota-check cores on complete JR domains")
        print("Evidence:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
