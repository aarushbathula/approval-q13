import asyncio
import sys
from itertools import combinations
from pathlib import Path
import qualia

C = 'abcdef'
N, K = 8, 4
A = ['a', 'a', 'b', 'b', 'c', 'cd', 'ce', 'cf']
B = A.copy()
B[2] = 'abc'

def uncovered_witness(profile, committee):
    W = set(committee)
    for c in C:
        voters = [i + 1 for i, ballot in enumerate(profile) if c in ballot and W.isdisjoint(ballot)]
        if len(voters) * K >= N:
            return c, voters
    return None

def jr_committees(profile):
    return [''.join(w) for w in combinations(C, K) if uncovered_witness(profile, w) is None]

def intersection(committees):
    return ''.join(c for c in C if all(c in w for w in committees))

async def main():
    ja, jb = jr_committees(A), jr_committees(B)
    forced = intersection(ja)
    lines = [f'n={N}, m={len(C)}, k={K}; A={A}; B={B}',
             'Voter 3 changes {b} to {a,b,c}; threshold 2.',
             f'JR(A)={ja}; intersection={forced}', f'JR(B)={jb}']
    for label, profile in [('A', A), ('B', B)]:
        lines.append(f'Complete JR classification for {label}:')
        for w in map(''.join, combinations(C, K)):
            witness = uncovered_witness(profile, w)
            lines.append(f'  {w}: JR' if witness is None else f'  {w}: fails via candidate {witness[0]}, uncovered voters {witness[1]}')
    rows = []
    for definition, support in [('2019', 'ac'), ('book', 'abc')]:
        remaining = [w for w in jb if set(support).issubset(w)]
        assert all(set(support).issubset(w) for w in ja)
        assert set(A[2]).union(support) == set(B[2])
        assert definition == 'book' or set(A[2]).isdisjoint(support)
        lines.append(f'{definition}: support={support}, permitted target winners={remaining}')
        rows.append({'definition': definition, 'support': support, 'source_jr': len(ja),
                     'target_jr': len(jb), 'target_survivors': len(remaining),
                     'source_intersection': forced, 'target_survivor_list': ','.join(remaining)})
    Path('s5/obstruction/seed-certificate.txt').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    if '--record' in sys.argv:
        receipt = await qualia.table('candidate6-seed-forcing-certificate', title='Seed forcing under two event definitions').write(rows, row_ids=['2019', 'book'])
        print('Table receipt:', receipt)

asyncio.run(main())
