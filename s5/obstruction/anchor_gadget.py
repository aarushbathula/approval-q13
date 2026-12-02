import asyncio
import sys
from itertools import combinations
import qualia

async def main():
    rows = []
    for q, k in [(2, 3), (2, 4), (2, 5), (3, 3), (3, 4)]:
        a = 1
        candidates = [1 << i for i in range(k + 1)]
        others = candidates[1:k]
        P = [a] * q
        for c in others:
            P += [c] * (q - 1) + [a | c]
        n = len(P)
        W = [sum(g) for g in combinations(candidates, k)]
        def jr(profile, w):
            return all(sum(bool(ballot & c) and not ballot & w for ballot in profile) * k < n for c in candidates)
        winners = [w for w in W if jr(P, w)]
        required = a
        for i, c in enumerate(others):
            pivot = q + i * q + q - 1
            before = P.copy()
            before[pivot] = c
            source = [w for w in W if jr(before, w)]
            assert source and all(w & (a | c) == (a | c) for w in source)
            required |= a | c
        allowed = [w for w in winners if w & required == required]
        assert n == k * q and len(winners) == k and allowed == [sum(candidates[:k])]
        rows.append({'quota': q, 'k': k, 'n': n, 'm': k + 1, 'target_jr': len(winners), 'after_book_every': len(allowed)})
        print(f'q={q} k={k}: JR={len(winners)}; after book EVERY={len(allowed)}')
    if '--record' in sys.argv:
        receipt = await qualia.table('candidate6-anchor-gadget-checks', title='Singleton-anchor forcing gadget checks').write(rows, row_ids=[f'q{r["quota"]}-k{r["k"]}' for r in rows])
        print('Table receipt:', receipt)

asyncio.run(main())
