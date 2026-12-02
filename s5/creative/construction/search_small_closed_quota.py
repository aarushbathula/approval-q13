"""Exhaustive anonymous profile/event checks for quota-closed rule."""
from itertools import combinations, combinations_with_replacement
import argparse
import asyncio
import qualia
from tqdm import tqdm


def name(mask, m):
    return "".join(chr(97 + c) for c in range(m) if mask & (1 << c)) or "-"


def run_domain(n, m, k):
    q = (n + k - 1) // k
    committees = tuple(sum(1 << c for c in group) for group in combinations(range(m), k))
    subsets = [s for s in range(1 << m) if s.bit_count() <= k]
    profiles = tuple(combinations_with_replacement(range(1 << m), n))

    def matchable(p, mask):
        choices = []
        for c in range(m):
            if not mask & (1 << c):
                continue
            voters = [i for i, b in enumerate(p) if b & (1 << c) and not b & ~mask]
            choices.append(tuple(sum(1 << i for i in group) for group in combinations(voters, q)))
        choices.sort(key=len)
        def match(i, used):
            return i == len(choices) or any(not block & used and match(i + 1, used | block) for block in choices[i])
        return match(0, 0)

    def election(p):
        core = 0
        for mask in subsets:
            if matchable(p, mask):
                core |= mask
        assert core.bit_count() <= k
        winners = tuple(w for w in committees if w & core == core and
                        all(sum(bool(b & (1 << c)) and not b & w for b in p) < q for c in range(m)))
        assert winners
        return core, winners

    elections = {p: election(p) for p in profiles}
    checked = 0
    for p in profiles:
        core, old = elections[p]
        for i, ballot in enumerate(p):
            for x in subsets[1:]:
                nb = ballot | x
                if nb == ballot:
                    continue
                target = tuple(sorted(p[:i] + (nb,) + p[i+1:]))
                target_core, new = elections[target]
                old_with = tuple(w for w in old if w & x == x)
                new_with = tuple(w for w in new if w & x == x)
                checked += 1
                clause = ("some" if old_with and not new_with else
                          "every" if len(old_with) == len(old) and len(new_with) != len(new) else "")
                if clause:
                    return {"n": n, "m": m, "k": k, "q": q, "profiles": len(profiles),
                            "events_checked": checked, "status": clause,
                            "source": ",".join(name(b, m) for b in p),
                            "target": ",".join(name(b, m) for b in target),
                            "changed_ballot": name(ballot, m), "support": name(x, m),
                            "source_closed_core": name(core, m), "target_closed_core": name(target_core, m),
                            "old_winners": ",".join(name(w, m) for w in old),
                            "new_winners": ",".join(name(w, m) for w in new)}
    return {"n": n, "m": m, "k": k, "q": q, "profiles": len(profiles),
            "events_checked": checked, "status": "pass",
            "source": "", "target": "", "changed_ballot": "", "support": "",
            "source_closed_core": "", "target_closed_core": "", "old_winners": "", "new_winners": ""}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    domains = [(3, 3, 2), (3, 4, 2), (4, 3, 2), (4, 4, 2), (4, 4, 3), (5, 3, 2), (5, 4, 2), (5, 4, 3)]
    results = []
    for domain in tqdm(domains, desc="Small anonymous domains"):
        record = run_domain(*domain)
        results.append(record)
        print(record, flush=True)
    if args.record:
        table = qualia.table("creative-quota-closed-small-domains", title="Small-domain checks of quota-closed construction")
        receipt = await table.write(results, row_ids=[f"n{r['n']}:m{r['m']}:k{r['k']}" for r in results])
        print("Table receipt:", receipt, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
