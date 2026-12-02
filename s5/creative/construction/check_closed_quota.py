"""Test the direct quota-block extension of closed-matchable cores on a downset."""
from itertools import combinations, product
import argparse
import asyncio
import qualia
from tqdm import tqdm

N, M, K, Q = 6, 6, 3, 2
COMMITTEES = tuple(sum(1 << i for i in c) for c in combinations(range(M), K))
TOP = (2, 9, 10, 8, 12, 56)


def submasks(bits):
    return [mask for mask in range(1 << M) if mask & ~bits == 0]


def closed_matchable(profile, mask):
    candidates = [c for c in range(M) if mask & (1 << c)]
    choices = []
    for c in candidates:
        voters = [i for i, b in enumerate(profile) if b & (1 << c) and not b & ~mask]
        choices.append(tuple(sum(1 << i for i in group) for group in combinations(voters, Q)))
    choices.sort(key=len)
    def match(i, used):
        return i == len(choices) or any(not block & used and match(i + 1, used | block) for block in choices[i])
    return match(0, 0)


def core(profile):
    result = 0
    for mask in range(1 << M):
        if mask.bit_count() <= K and closed_matchable(profile, mask):
            result |= mask
    return result


def jr(profile, w):
    return all(sum(bool(b & (1 << c)) and not bool(b & w) for b in profile) < Q for c in range(M))


def election(profile):
    f = core(profile)
    return f, tuple(w for w in COMMITTEES if w & f == f and jr(profile, w))


def format_mask(mask):
    return "".join(chr(97 + c) for c in range(M) if mask & (1 << c)) or "-"


def scan():
    profiles = tuple(product(*(submasks(b) for b in TOP)))
    elections = {p: election(p) for p in tqdm(profiles, desc="Quota-closed elections")}
    assert all(ws for _, ws in elections.values())
    found = {}
    for p in tqdm(profiles, desc="Quota-closed events"):
        f, old = elections[p]
        for i, b in enumerate(p):
            for x in range(1, 1 << M):
                if x.bit_count() > K or b | x == b or (b | x) & ~TOP[i]:
                    continue
                t = p[:i] + (b | x,) + p[i+1:]
                tf, new = elections[t]
                old_with = [w for w in old if w & x == x]
                new_with = [w for w in new if w & x == x]
                for clause, bad in (("some", bool(old_with) and not new_with),
                                    ("every", len(old_with) == len(old) and len(new_with) != len(new))):
                    if bad and clause not in found:
                        found[clause] = {"clause": clause, "n": N, "m": M, "k": K, "q": Q,
                            "source": ",".join(map(format_mask, p)), "target": ",".join(map(format_mask, t)),
                            "voter": i + 1, "support": format_mask(x), "source_core": format_mask(f),
                            "target_core": format_mask(tf), "old_winners": ",".join(map(format_mask, old)),
                            "new_winners": ",".join(map(format_mask, new))}
                if len(found) == 2:
                    return list(found.values())
    return list(found.values())


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    records = scan()
    for record in records:
        print(record, flush=True)
    print(f"Recorded {len(records)} counterexample clauses", flush=True)
    if args.record and records:
        table = qualia.table("creative-quota-closed-direct-extension", title="Direct quota-closed extension counterexamples")
        receipt = await table.write(records, row_ids=[r["clause"] for r in records])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
