#!/usr/bin/env python3
"""Bounded brute-force check of the two-seat rule in s5/session-30m/two-seat/TWO-SEAT-PROOF.md.

Rule F(A): the approval-score-maximising pairs (over all pairs of candidates) that satisfy JR.
Checked on every anonymous profile (a multiset of ballots) with n voters and m candidates, for
the (n, m) bounds listed in DOMAINS:
  1. F(A) is nonempty.
  2. Every winner in F(A) satisfies EJR (for l = 1 and l = 2; JR is the l = 1 case).
     Checked twice, by voter coalitions and by candidate sets, and the two tests must agree on
     every pair of candidates, winning or not. The rule itself uses only the first.
  3. SOME and EVERY for every ballot change B -> B ∪ X with nonempty X, |X| <= 2 and X not inside B.
Ballots are bitmasks over candidates. Only standard-library Python is used.
"""
import itertools
import sys

K = 2
DOMAINS = [(n, m) for m in (2, 3, 4) for n in range(1, 7)] + [(n, 5) for n in range(1, 5)]


def pop(x):
    return bin(x).count("1")


def ejr_ok(pair, ballots, n, ell):
    """EJR at level ell for committee `pair` (bitmask). Coalitions are subsets of voters."""
    for mask in range(1, 1 << n):
        members = [i for i in range(n) if mask >> i & 1]
        if len(members) * K < ell * n:          # need |N*| >= ell * n / k
            continue
        inter = ballots[members[0]]
        for i in members[1:]:
            inter &= ballots[i]
        if pop(inter) < ell:
            continue
        if not any(pop(ballots[i] & pair) >= ell for i in members):
            return False
    return True


def ejr_ok_by_candidates(pair, ballots, m, ell):
    """The same EJR test, written separately: loop over the ell-candidate sets a group could agree on.

    A violating group agreeing on T exists iff the voters who approve all of T and have fewer than
    ell approved winners are numerous enough by themselves.
    """
    n = len(ballots)
    unhappy = [b for b in ballots if pop(b & pair) < ell]
    if len(unhappy) * K < ell * n:
        return True
    for T in itertools.combinations(range(m), ell):
        T = sum(1 << c for c in T)
        if sum(b & T == T for b in unhappy) * K >= ell * n:
            return False
    return True


def rule(ballots, m):
    """F(A) for a tuple of ballots; returns a list of winning pairs (bitmasks)."""
    score = [sum(1 for b in ballots if b >> c & 1) for c in range(m)]
    pairs = [(1 << a) | (1 << c) for a, c in itertools.combinations(range(m), 2)]
    scored = [(sum(score[c] for c in range(m) if p >> c & 1), p) for p in pairs]
    best = max(s for s, _ in scored)
    av = [p for s, p in scored if s == best]
    return [p for p in av if ejr_ok(p, ballots, len(ballots), 1)]


def main():
    total_profiles = 0
    total_events = 0
    failures = []
    for n, m in DOMAINS:
        ballots_all = range(0, 1 << m)  # all ballots, including the empty ballot
        cache = {}

        def F(profile):
            if profile not in cache:
                cache[profile] = rule(profile, m)
            return cache[profile]

        profiles = [tuple(sorted(p)) for p in itertools.combinations_with_replacement(ballots_all, n)]
        pairs = [(1 << a) | (1 << c) for a, c in itertools.combinations(range(m), 2)]
        Xs = [x for x in range(1, 1 << m) if pop(x) <= K]
        for P in profiles:
            total_profiles += 1
            W = F(P)
            for pair in pairs:
                for ell in (1, 2):
                    if ejr_ok(pair, P, n, ell) != ejr_ok_by_candidates(pair, P, m, ell):
                        failures.append(("EJR tests disagree", n, m, P, pair, ell))
            if not W:
                failures.append(("empty", n, m, P))
                continue
            for W_ in W:
                for ell in (1, 2):
                    if not ejr_ok_by_candidates(W_, P, m, ell):
                        failures.append(("EJR", n, m, P, W_, ell))
            for B in set(P):
                i = P.index(B)
                for X in Xs:
                    if X & B == X:           # X inside B: no change to the profile
                        continue
                    Q = list(P)
                    Q[i] = B | X
                    Q = tuple(sorted(Q))
                    total_events += 1
                    W2 = F(Q)
                    # SOME: an old winner containing X implies a new winner containing X
                    if any(w & X == X for w in W) and not any(w & X == X for w in W2):
                        failures.append(("SOME", n, m, P, B, X))
                    # EVERY: all old winners containing X implies all new winners containing X
                    if all(w & X == X for w in W) and not all(w & X == X for w in W2):
                        failures.append(("EVERY", n, m, P, B, X))
        print(f"n={n} m={m}: profiles so far {total_profiles}, events so far {total_events}, failures {len(failures)}", flush=True)
    print("DOMAINS:", DOMAINS)
    print("profiles checked:", total_profiles)
    print("support events checked:", total_events)
    print("failures:", len(failures))
    for f in failures[:10]:
        print("  ", f)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
