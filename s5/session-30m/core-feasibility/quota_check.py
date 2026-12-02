"""Exhaustive anonymous JR EVERY closure and quota-matching checks.

Bit c is candidate c. Enumerate profiles in approval-count topological order;
then compute the full incoming EVERY requirements from already processed
predecessors. Separately use only singleton-JR forces at predecessors.
"""
import argparse
import asyncio
import itertools
import json
import time

import qualia
from tqdm import tqdm


def committees(m, k):
    return [sum(1 << c for c in choice) for choice in itertools.combinations(range(m), k)]


def jr(profile, committee, n, m, k):
    return all(sum(bool(b & (1 << c)) and not bool(b & committee) for b in profile) * k < n
               for c in range(m))


def singleton_core(profile, m, quota):
    return sum(1 << c for c in range(m) if profile.count(1 << c) >= quota)


def common(choices, m):
    result = (1 << m) - 1
    for choice in choices:
        result &= choice
    return result


def hall_violation(profile, core, quota):
    subset = core
    while subset:
        covered = sum(bool(ballot & subset) for ballot in profile)
        if covered < quota * subset.bit_count():
            return {"subset": subset, "covered": covered, "required": quota * subset.bit_count()}
        subset = (subset - 1) & core
    return None


def incoming(profile):
    for ballot in set(profile):
        removed = ballot
        while removed:
            old = ballot & ~removed
            predecessor = list(profile)
            predecessor[predecessor.index(ballot)] = old
            predecessor.sort()
            yield tuple(predecessor), old, removed
            removed = (removed - 1) & ballot


def search(n, m, k, max_seconds):
    quota = (n + k - 1) // k
    cs = committees(m, k)
    profiles = list(itertools.combinations_with_replacement(range(1 << m), n))
    profiles.sort(key=lambda p: sum(b.bit_count() for b in p))
    cores = {}
    first_violation = None
    start = time.monotonic()
    single_max = full_max = checked = 0
    for profile in tqdm(profiles, desc=f"n={n},m={m},k={k}", unit="profile"):
        if time.monotonic() - start > max_seconds:
            break
        eligible = [w for w in cs if jr(profile, w, n, m, k)]
        forced = single_forced = 0
        for prev, old, added in incoming(profile):
            if added.bit_count() > k:
                continue
            prior = cores[prev]
            if added & prior == added:
                forced |= prior & (old | added)
            sc = singleton_core(prev, m, quota)
            if added & sc == added:
                single_forced |= sc & (old | added)
        survivors = [w for w in eligible if w & forced == forced]
        single_survivors = [w for w in eligible if w & single_forced == single_forced]
        if not survivors:
            raise RuntimeError(f"EVERY closure empty: profile={profile}, forced={forced}")
        if not single_survivors or hall_violation(profile, single_forced, quota):
            raise AssertionError(f"Singleton certificate failed: profile={profile}, forced={single_forced}")
        core = common(survivors, m)
        cores[profile] = core
        full_max = max(full_max, core.bit_count())
        single_max = max(single_max, single_forced.bit_count())
        violation = hall_violation(profile, core, quota)
        if violation and first_violation is None:
            first_violation = {"profile": profile, "core": core, "forced": forced,
                               "eligible": eligible, "survivors": survivors, "hall": violation}
        checked += 1
    result = {"n": n, "m": m, "k": k, "quota": quota,
              "profiles_total": len(profiles), "profiles_checked": checked,
              "complete": checked == len(profiles), "max_full_core": full_max,
              "max_singleton_forced": single_max,
              "full_core_hall_counterexample": first_violation,
              "elapsed_s": round(time.monotonic() - start, 4)}
    return result, cores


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
    result, _ = search(args.n, args.m, args.k, args.max_seconds)
    print(json.dumps(result, sort_keys=True), flush=True)
    if args.record:
        witness = result["full_core_hall_counterexample"]
        row = {key: value for key, value in result.items() if key != "full_core_hall_counterexample"}
        row["full_core_hall_violation"] = witness is not None
        row["witness_profile"] = ",".join(map(str, witness["profile"])) if witness else ""
        row["witness_core"] = witness["core"] if witness else 0
        row["witness_subset"] = witness["hall"]["subset"] if witness else 0
        row["witness_covered"] = witness["hall"]["covered"] if witness else 0
        row["witness_required"] = witness["hall"]["required"] if witness else 0
        table = qualia.table("s5-forced-quota-hall", title="Quota matching in EVERY-only JR cores")
        receipt = await table.write([row], row_ids=[f"n{args.n}-m{args.m}-k{args.k}"])
        print("Evidence table:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
