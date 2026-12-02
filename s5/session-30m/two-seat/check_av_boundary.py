#!/usr/bin/env python3
"""Check the two-seat approval-voting boundary on complete anonymous domains.

Scores, JR, and book events are evaluated directly; voter support is represented
by bit masks to independently check the even-electorate characterization.
"""
import argparse
import asyncio
import itertools
import json
import time
from pathlib import Path

import qualia
from tqdm import tqdm


def winners_and_scores(profile, m):
    counts = [sum(bool(ballot & (1 << c)) for ballot in profile) for c in range(m)]
    committees = [((1 << a) | (1 << b)) for a, b in itertools.combinations(range(m), 2)]
    scores = [sum(counts[c] for c in range(m) if committee & (1 << c)) for committee in committees]
    best = max(scores)
    return tuple(w for w, score in zip(committees, scores) if score == best), counts


def check_case(n, m, check_events):
    start = time.perf_counter()
    profiles = list(itertools.combinations_with_replacement(range(1 << m), n))
    quota = (n + 1) // 2
    winners = {}
    jr_winners = {}
    bad_profiles = bad_committees = characterization_mismatches = events = 0
    for profile in tqdm(profiles, desc=f"JR n={n}, m={m}", mininterval=2):
        selected, scores = winners_and_scores(profile, m)
        winners[profile] = selected
        supports = [sum((1 << i) for i, ballot in enumerate(profile) if ballot & (1 << c)) for c in range(m)]
        bad_here = False
        eligible = []
        for committee in selected:
            uncovered = sum((1 << i) for i, ballot in enumerate(profile) if not ballot & committee)
            jr_failure = any((support & uncovered).bit_count() >= quota for support in supports)
            a, b = [c for c in range(m) if committee & (1 << c)]
            predicted = (n % 2 == 0 and max(scores) == quota
                         and supports[a] == supports[b] and scores[a] == quota
                         and any(support == (((1 << n) - 1) ^ supports[a]) for support in supports))
            characterization_mismatches += int(jr_failure != predicted)
            bad_committees += int(jr_failure)
            bad_here |= jr_failure
            if not jr_failure:
                eligible.append(committee)
        assert eligible
        jr_winners[profile] = tuple(eligible)
        bad_profiles += int(bad_here)
    assert characterization_mismatches == 0
    if n % 2:
        assert bad_profiles == 0
    some_failures = every_failures = jr_some_failures = jr_every_failures = 0
    if check_events:
        xs = [x for x in range(1, 1 << m) if x.bit_count() <= 2]
        for profile in tqdm(profiles, desc=f"Events n={n}, m={m}", mininterval=2):
            before = winners[profile]
            for ballot in set(profile):
                for x in xs:
                    after_ballot = ballot | x
                    if after_ballot == ballot:
                        continue
                    updated = list(profile)
                    updated[updated.index(ballot)] = after_ballot
                    after = winners[tuple(sorted(updated))]
                    before_has = [w & x == x for w in before]
                    after_has = [w & x == x for w in after]
                    some_failures += int(any(before_has) and not any(after_has))
                    every_failures += int(all(before_has) and not all(after_has))
                    jr_before = [w & x == x for w in jr_winners[profile]]
                    jr_after = [w & x == x for w in jr_winners[tuple(sorted(updated))]]
                    jr_some_failures += int(any(jr_before) and not any(jr_after))
                    jr_every_failures += int(all(jr_before) and not all(jr_after))
                    events += 1
        assert some_failures == every_failures == jr_some_failures == jr_every_failures == 0
    row = {"n": n, "m": m, "k": 2, "profiles": len(profiles),
           "av_jr_failure_profiles": bad_profiles, "av_jr_failure_committees": bad_committees,
           "characterization_mismatches": characterization_mismatches,
           "book_events_checked": events, "some_failures": some_failures,
           "every_failures": every_failures, "jr_some_failures": jr_some_failures,
           "jr_every_failures": jr_every_failures, "seconds": time.perf_counter() - start}
    print(json.dumps(row), flush=True)
    return row


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    cases = [(1, 3, True), (2, 3, True), (3, 3, True)] if args.smoke else [
        (1, 4, True), (2, 4, True), (3, 4, True), (4, 4, True),
        (5, 4, True), (6, 4, True), (4, 5, True), (7, 3, False), (9, 3, False)]
    rows = [check_case(*case) for case in cases]
    if args.record:
        table = qualia.table("s5-two-seat-av-boundary", title="Two-seat approval-voting boundary checks", replace_own=True)
        receipt = await table.write(rows, row_ids=[f"n{r['n']}-m{r['m']}" for r in rows])
        print("Table receipt:", receipt, flush=True)
        Path("s5/session-30m/two-seat/av-boundary-results.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    asyncio.run(main())
