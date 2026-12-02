"""Test a stronger, deliberately conjectural Hall invariant for JR cores.

Given a quota-matchable forced set F, test whether the intersection of all
JR committees containing F is quota-matchable. Enumerates all profiles and F
until the first counterexample; the strong condition is not assumed true.
"""
import argparse
import asyncio
import itertools
import json
import time

import qualia
from tqdm import tqdm
from quota_check import committees, hall_violation, jr, common


def test(n, m, k, seconds):
    quota = (n + k - 1) // k
    cs = committees(m, k)
    start = time.monotonic()
    checked = profiles_checked = 0
    first = None
    complete = True
    for profile in tqdm(itertools.combinations_with_replacement(range(1 << m), n),
                        desc=f"conditional n={n},m={m},k={k}", unit="profile"):
        if time.monotonic() - start > seconds:
            complete = False
            break
        eligible = [w for w in cs if jr(profile, w, n, m, k)]
        profiles_checked += 1
        for forced in range(1 << m):
            if forced.bit_count() > k or hall_violation(profile, forced, quota):
                continue
            survivors = [w for w in eligible if w & forced == forced]
            if not survivors:
                raise AssertionError((profile, forced))
            intersection = common(survivors, m)
            bad = hall_violation(profile, intersection, quota)
            checked += 1
            if bad:
                first = {"profile": list(profile), "forced": forced, "core": intersection,
                         "eligible": eligible, "survivors": survivors, "hall": bad}
                complete = False
                break
        if first:
            break
    return {"n": n, "m": m, "k": k, "quota": quota, "profiles_checked": profiles_checked,
            "forced_sets_checked": checked, "complete": complete,
            "counterexample": first, "elapsed_s": round(time.monotonic() - start, 4)}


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
    result = test(args.n, args.m, args.k, args.max_seconds)
    print(json.dumps(result, sort_keys=True), flush=True)
    if args.record:
        witness = result["counterexample"]
        row = {key: value for key, value in result.items() if key != "counterexample"}
        row["violation"] = witness is not None
        row["witness_profile"] = ",".join(map(str, witness["profile"])) if witness else ""
        row["forced"] = witness["forced"] if witness else 0
        row["core"] = witness["core"] if witness else 0
        row["violating_subset"] = witness["hall"]["subset"] if witness else 0
        table = qualia.table("s5-conditional-jr-quota-hall", title="Conditional JR core quota-matching checks")
        receipt = await table.write([row], row_ids=[f"n{args.n}-m{args.m}-k{args.k}"])
        print("Evidence table:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
