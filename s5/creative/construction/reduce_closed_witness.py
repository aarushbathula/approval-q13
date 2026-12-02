"""Replay the known quota-block witness under voter and candidate deletions."""
from itertools import combinations
import argparse
import asyncio
import qualia


def check(profile, target, m, k, support):
    n = len(profile)
    q = (n + k - 1) // k
    committees = [sum(1 << c for c in group) for group in combinations(range(m), k)]
    def winners(ballots):
        core = 0
        for mask in range(1 << m):
            if mask.bit_count() > k:
                continue
            choices = []
            for c in range(m):
                if mask & (1 << c):
                    eligible = [i for i, b in enumerate(ballots) if b & (1 << c) and not b & ~mask]
                    choices.append([sum(1 << i for i in block) for block in combinations(eligible, q)])
            def matching(i, used):
                return i == len(choices) or any(not block & used and matching(i + 1, used | block) for block in choices[i])
            if matching(0, 0):
                core |= mask
        ans = [w for w in committees if w & core == core and all(
            sum(bool(b & (1 << c)) and not b & w for b in ballots) < q for c in range(m))]
        return core, ans
    f, old = winners(profile)
    g, new = winners(target)
    old_with = [w for w in old if w & support == support]
    new_with = [w for w in new if w & support == support]
    return f, old, g, new, bool(old_with) and not new_with, len(old_with) == len(old) and len(new_with) != len(new)


def name(mask, m):
    return "".join(chr(97 + i) for i in range(m) if mask & (1 << i)) or "-"


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    profile = (2, 9, 2, 8, 12, 24)
    target = (2, 9, 10, 8, 12, 24)
    support = 10
    records = []
    for m in (5, 6):
        for removed in (-1, 0, 1, 3, 4, 5):
            p = tuple(b for i, b in enumerate(profile) if i != removed)
            t = tuple(b for i, b in enumerate(target) if i != removed)
            f, old, g, new, some, every = check(p, t, m, 3, support)
            record = {"n": len(p), "m": m, "k": 3, "removed_voter": removed + 1,
                      "source": ",".join(name(b, m) for b in p), "target": ",".join(name(b, m) for b in t),
                      "support": name(support, m), "source_core": name(f, m), "target_core": name(g, m),
                      "source_winners": ",".join(name(w, m) for w in old), "target_winners": ",".join(name(w, m) for w in new),
                      "some_fails": some, "every_fails": every}
            records.append(record)
            print(record, flush=True)
    if args.record:
        table = qualia.table("creative-quota-closed-witness-reductions", title="Quota-closed witness reductions")
        receipt = await table.write(records, row_ids=[f"m{r['m']}:removed{r['removed_voter']}" for r in records])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
