"""Check a one-seat JR characterization and full support monotonicity."""
import asyncio
import itertools

import qualia


def jr(profile, winner):
    common = (1 << max(1, max(profile, default=0).bit_length())) - 1
    for ballot in profile:
        common &= ballot
    return not common or any(ballot & winner for ballot in profile)


def direct_jr(profile, winner, m):
    return all(sum(bool(b & (1 << c)) and not bool(b & winner) for b in profile) < len(profile)
               for c in range(m))


def check_domain(n, m):
    profiles = list(itertools.product(range(1 << m), repeat=n))
    choices = {p: {1 << c for c in range(m) if direct_jr(p, 1 << c, m)} for p in profiles}
    events = 0
    for p in profiles:
        for voter in range(n):
            for c in range(m):
                x = 1 << c
                if p[voter] & x:
                    continue
                q = list(p)
                q[voter] |= x
                before, after = choices[p], choices[tuple(q)]
                assert before and after and all(jr(p, w) == (w in before) for w in (1 << j for j in range(m)))
                assert not any(w & x for w in before) or any(w & x for w in after)
                assert not all(w & x for w in before) or all(w & x for w in after)
                events += 1
    return {'n': n, 'm': m, 'profiles': len(profiles), 'events': events, 'all_pass': True}


async def main():
    profile, candidate = (1, 3), 2
    assert direct_jr(profile, candidate, 2) and not all(b & candidate for b in profile)
    counterexample = ['voter ballots {a}, {a,b}', 'committee {b} is JR',
                      'a is unanimous, but b is not unanimously approved']
    print('Counterexample:', counterexample, flush=True)
    print(await qualia.add_evidence('counterexample', description='Exact counterexample to the prior one-seat JR characterization, not to the one-seat support-monotonicity theorem'), flush=True)
    rows = [check_domain(n, m) for n, m in [(1, 2), (2, 2), (2, 3), (3, 3)]]
    print(rows, flush=True)
    table = qualia.table('q13-one-seat-proof-check-20261202', title='One-seat JR and monotonicity checks')
    print(await table.write(rows, row_ids=[f'n{r["n"]}-m{r["m"]}' for r in rows]), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
