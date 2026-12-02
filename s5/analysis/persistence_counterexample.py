"""Test whether generic forward persistence makes EVERY imply SOME.

The eligibility sets are artificial and closed under the same committee
persistence property that JR has. A counterexample rules out only this abstract
proof strategy; it is not a counterexample with actual JR.
"""
import asyncio
import random

import qualia
from core_propagation import core_every, domain, explicit_every


def persistence_close(initial, edges, profiles):
    eligible = [set(row) for row in initial]
    for source, target, _, added in sorted(edges, key=lambda e: sum(b.bit_count() for b in profiles[e[0]])):
        eligible[target].update(w for w in eligible[source] if w & added == added)
    return eligible


def some_violation(choices, edges):
    for source, target, ballot, added in edges:
        for w in choices[source]:
            if w & added == added:
                support = added | (w & ballot)
                if not any(v & support == support for v in choices[target]):
                    return source, target, support, w
    return None


def pretty(mask, m):
    return ''.join(chr(97 + i) for i in range(m) if mask & (1 << i)) or '∅'


async def main():
    random_gen = random.Random(3289)
    total = 0
    for n, m, k in [(1, 3, 2), (1, 4, 2), (2, 3, 2)]:
        profiles, committees, _, edges = domain(n, m, k)
        for trial in range(1, 5001):
            initial = []
            for _ in profiles:
                mask = (1 << random_gen.randrange(len(committees))) if trial % 2 else random_gen.randrange(1, 1 << len(committees))
                initial.append({w for i, w in enumerate(committees) if mask & (1 << i)})
            eligible = persistence_close(initial, edges, profiles)
            choices, empty = core_every(eligible, edges, m)
            total += 1
            if empty:
                continue
            event = some_violation(choices, edges)
            if event:
                reference, reference_empty = explicit_every(eligible, edges, m, k)
                assert not reference_empty and reference == choices
                assert all(w in eligible[target] for source, target, _, added in edges
                           for w in eligible[source] if w & added == added)
                source, target, support, committee = event
                show_profile = lambda p: ','.join(pretty(b, m) for b in p)
                counterexample = [f'n={n},m={m},k={k}', f'profile {show_profile(profiles[source])} -> {show_profile(profiles[target])}',
                                  f'support {pretty(support, m)}, old committee {pretty(committee, m)}',
                                  'eligible: ' + '; '.join(f'{show_profile(p)}:{",".join(sorted(pretty(w, m) for w in ws))}' for p, ws in zip(profiles, eligible)),
                                  'EVERY-only: ' + '; '.join(f'{show_profile(p)}:{",".join(sorted(pretty(w, m) for w in ws))}' for p, ws in zip(profiles, choices))]
                print(f'Found artificial counterexample at trial {total}', flush=True)
                print('\n'.join(counterexample), flush=True)
                print(await qualia.add_evidence('counterexample', description='Artificial eligibility family closed under forward winner persistence where the greatest EVERY-only rule fails SOME; this is not a JR election counterexample'))
                return
        print(f'Completed n={n},m={m},k={k}: {trial} cases', flush=True)
    trials_without_counterexample = total
    print(f'No artificial counterexample in {total} seeded cases', flush=True)
    print(await qualia.add_evidence('trials_without_counterexample', description='Seeded artificial eligibility families tested without finding EVERY-only failure of SOME; no theorem follows'))


if __name__ == '__main__':
    asyncio.run(main())
