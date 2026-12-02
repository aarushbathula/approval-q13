"""Exhaustive anonymous EVERY search for the quota-closed rule."""
from itertools import combinations, combinations_with_replacement
import argparse
import asyncio
import qualia
from tqdm import tqdm


def search(n, m, k):
    q = (n + k - 1) // k
    committees = tuple(sum(1 << c for c in group) for group in combinations(range(m), k))
    subsets = [mask for mask in range(1 << m) if mask.bit_count() <= k]
    def matchable(p, mask):
        choices = []
        for c in range(m):
            if mask & (1 << c):
                eligible = [i for i, b in enumerate(p) if b & (1 << c) and not b & ~mask]
                if len(eligible) < q:
                    return False
                choices.append(tuple(sum(1 << i for i in group) for group in combinations(eligible, q)))
        choices.sort(key=len)
        def match(i, used):
            return i == len(choices) or any(not block & used and match(i + 1, used | block) for block in choices[i])
        return match(0, 0)
    def election(p):
        core = 0
        for mask in subsets:
            if matchable(p, mask):
                core |= mask
        ws = tuple(w for w in committees if w & core == core and all(
            sum(bool(b & (1 << c)) and not b & w for b in p) < q for c in range(m)))
        assert ws
        return core, ws
    def fmt(mask):
        return "".join(chr(97 + c) for c in range(m) if mask & (1 << c)) or "-"
    total = 0
    events = 0
    for p in tqdm(combinations_with_replacement(range(1 << m), n), desc=f"n{n} m{m} k{k}"):
        total += 1
        core, old = election(p)
        intersection = (1 << m) - 1
        for w in old:
            intersection &= w
        if intersection & ~core == 0:
            continue
        for ballot in set(p):
            i = p.index(ballot)
            for x in subsets[1:]:
                if x & ~intersection or ballot | x == ballot:
                    continue
                t = tuple(sorted(p[:i] + (ballot | x,) + p[i+1:]))
                new_core, new = election(t)
                events += 1
                if any(w & x != x for w in new):
                    return {"n": n, "m": m, "k": k, "q": q, "profiles_checked": total, "events_checked": events,
                            "status": "every", "source": ",".join(fmt(b) for b in p), "target": ",".join(fmt(b) for b in t),
                            "support": fmt(x), "source_core": fmt(core), "target_core": fmt(new_core),
                            "old_winners": ",".join(fmt(w) for w in old), "new_winners": ",".join(fmt(w) for w in new)}
    return {"n": n, "m": m, "k": k, "q": q, "profiles_checked": total, "events_checked": events,
            "status": "pass", "source": "", "target": "", "support": "", "source_core": "", "target_core": "",
            "old_winners": "", "new_winners": ""}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=int)
    parser.add_argument("m", type=int)
    parser.add_argument("k", type=int)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    record = search(args.n, args.m, args.k)
    print(record, flush=True)
    if args.record:
        table = qualia.table("creative-quota-closed-targeted-every", title="Targeted quota-closed EVERY checks")
        receipt = await table.write([record], row_ids=[f"n{args.n}:m{args.m}:k{args.k}"])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
