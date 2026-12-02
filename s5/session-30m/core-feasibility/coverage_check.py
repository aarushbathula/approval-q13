"""Enumerate all required candidate sets and check the JR coverage bound."""
import argparse
import asyncio
import itertools
import time

import qualia
from tqdm import tqdm
from quota_check import committees, common, hall_violation, jr


def check(n, m, k, seconds):
    quota = (n + k - 1) // k
    choices = committees(m, k)
    start = time.monotonic()
    profiles_checked = sets_checked = coverage_certified = outside_hall = 0
    infeasible = tight_infeasible = 0
    witness = None
    complete = True
    for profile in tqdm(itertools.combinations_with_replacement(range(1 << m), n),
                        desc=f"coverage n={n},m={m},k={k}", unit="profile"):
        if time.monotonic() - start > seconds:
            complete = False
            break
        eligible = [w for w in choices if jr(profile, w, n, m, k)]
        profiles_checked += 1
        for forced in range(1 << m):
            if forced.bit_count() > k:
                continue
            sets_checked += 1
            u = sum(not bool(b & forced) for b in profile)
            threshold = quota * (k - forced.bit_count() + 1)
            coverage = u < threshold
            works = any(w & forced == forced for w in eligible)
            assert not coverage or works, (profile, forced, u, threshold)
            if coverage and m > k:
                selected = [w for w in eligible if w & forced == forced]
                core = common(selected, m)
                core_unrepresented = sum(not bool(b & core) for b in profile)
                assert core_unrepresented < quota * (k - core.bit_count() + 1), (profile, forced, core)
            coverage_certified += coverage
            outside_hall += coverage and bool(hall_violation(profile, forced, quota))
            if not works:
                infeasible += 1
                if u == threshold:
                    tight_infeasible += 1
                    if witness is None:
                        witness = (profile, forced, u, threshold)
    return {"n": n, "m": m, "k": k, "quota": quota, "profiles_checked": profiles_checked,
            "sets_checked": sets_checked, "coverage_certified": coverage_certified,
            "coverage_but_not_quota_matchable": outside_hall, "infeasible": infeasible,
            "tight_infeasible": tight_infeasible, "complete": complete,
            "tight_witness": str(witness) if witness else "",
            "elapsed_s": round(time.monotonic() - start, 4)}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int)
    parser.add_argument("m", type=int)
    parser.add_argument("k", type=int)
    parser.add_argument("--max-seconds", type=float, default=60)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.n < 1 or args.k < 1 or args.k > args.m or args.m > 8:
        parser.error("Require n>=1, 1<=k<=m<=8")
    result = check(args.n, args.m, args.k, args.max_seconds)
    print(result, flush=True)
    if args.record:
        table = qualia.table("s5-jr-coverage-core-bound", title="JR coverage completion and core bound")
        receipt = await table.write([result], row_ids=[f"n{args.n}-m{args.m}-k{args.k}"])
        print("Evidence table:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
