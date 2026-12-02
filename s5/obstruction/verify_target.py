import asyncio
import sys
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import qualia

N, M, K = 8, 6, 4
TARGET = tuple(sorted([1, 1, 7, 2, 4, 12, 20, 36]))
COMMITTEES = tuple(sum(1 << x for x in comb) for comb in combinations(range(M), K))

def names(mask):
    return ''.join(chr(ord('a') + i) for i in range(M) if mask & (1 << i))

def jr(profile, w):
    return all(K * sum(bool(b & (1 << c)) and not b & w for b in profile) < N for c in range(M))

@lru_cache(None)
def survivors(profile, depth, book):
    result = tuple(w for w in COMMITTEES if jr(profile, w))
    if depth == 0:
        return result
    forced = 0
    for b in set(profile):
        deleted = b
        while deleted:
            if deleted.bit_count() <= K:
                before = list(profile)
                before.remove(b)
                before.append(b ^ deleted)
                before = tuple(sorted(before))
                prev = survivors(before, depth - 1, book)
                if not prev:
                    return ()
                common = (1 << M) - 1
                for w in prev:
                    common &= w
                if common & deleted == deleted:
                    forced |= deleted | ((common & (b ^ deleted)) if book else 0)
            deleted = (deleted - 1) & b
    return tuple(w for w in result if (w & forced) == forced)

async def main():
    rows, lines = [], []
    for book in (0, 1):
        for depth in (0, 1, 2):
            out = survivors(TARGET, depth, book)
            common = (1 << M) - 1
            for w in out:
                common &= w
            lines.append(f'book={book} depth={depth} committees={[names(w) for w in out]} common={names(common)}')
            rows.append({'book': book, 'depth': depth, 'count': len(out), 'common': names(common), 'committees': ','.join(names(w) for w in out)})
    text = '\n'.join(lines) + '\n'
    Path('s5/obstruction/target-replay.txt').write_text(text)
    print(text)
    if '--record' in sys.argv:
        receipt = await qualia.table('candidate6-seed-predecessor-depth', title='Seed target under exhaustive predecessor pruning').write(rows, row_ids=[f'b{r["book"]}-d{r["depth"]}' for r in rows])
        print('Table receipt:', receipt)

asyncio.run(main())
