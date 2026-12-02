#!/usr/bin/env python3
"""Exhaustively test candidate rules on small anonymous profiles.

Run: python s5/constructive/check_rules.py
X may overlap the old ballot; committees and ballots are bit masks.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
import asyncio
import json
from pathlib import Path
import qualia

OUT = Path('s5/constructive/rule_witnesses.json')
DOMAINS = [(3, 4, 2), (3, 4, 3), (4, 4, 2)]
RULES = ['all_jr', 'av_jr', 'lex_av_jr', 'pav', 'cc', 'av']

def contains(w, x):
    return w & x == x

def mask_names(mask, m):
    return ''.join(chr(97 + i) for i in range(m) if mask & (1 << i)) or '-'

def run_domain(n, m, k):
    committees = tuple(sum(1 << c for c in s) for s in combinations(range(m), k))
    ballots = range(1 << m)
    profiles = list(combinations_with_replacement(ballots, n))
    weights = [Fraction(0)] + [sum((Fraction(1, j) for j in range(1, r + 1)), Fraction(0)) for r in range(1, k + 1)]
    @lru_cache(maxsize=None)
    def jr(profile, w):
        return all(k * sum(bool(b & (1 << c)) and not (b & w) for b in profile) < n for c in range(m))
    @lru_cache(maxsize=None)
    def winners(profile, rule):
        valid = [w for w in committees if jr(profile, w)]
        if rule == 'all_jr':
            return tuple(valid)
        candidates = valid if rule in ('av_jr', 'lex_av_jr') else committees
        if rule == 'pav':
            score = lambda w: sum(weights[(w & b).bit_count()] for b in profile)
        elif rule == 'cc':
            score = lambda w: sum(bool(w & b) for b in profile)
        else:
            score = lambda w: sum((w & b).bit_count() for b in profile)
        scores = [score(w) for w in candidates]
        best = max(scores)
        result = tuple(w for w, value in zip(candidates, scores) if value == best)
        return result[:1] if rule == 'lex_av_jr' else result
    found = {rule: {} for rule in RULES}
    event_count = 0
    for profile in profiles:
        source = {rule: winners(profile, rule) for rule in RULES}
        for rule in RULES:
            bad = next((w for w in source[rule] if not jr(profile, w)), None)
            if bad is not None and 'jr' not in found[rule]:
                found[rule]['jr'] = {'profile': profile, 'committee': bad}
        for old in set(profile):
            for x in range(1, 1 << m):
                if x.bit_count() > k or not (x & ~old):
                    continue
                changed = tuple(sorted(list(profile[:profile.index(old)]) + [old | x] + list(profile[profile.index(old)+1:])))
                event_count += 1
                for rule in RULES:
                    src = source[rule]
                    dst = winners(changed, rule)
                    exists = any(contains(w, x) for w in src)
                    if exists and not any(contains(w, x) for w in dst) and 'some' not in found[rule]:
                        found[rule]['some'] = {'profile': profile, 'old_ballot': old, 'x': x, 'changed': changed, 'source': src, 'target': dst}
                    if all(contains(w, x) for w in src) and any(not contains(w, x) for w in dst) and 'every' not in found[rule]:
                        found[rule]['every'] = {'profile': profile, 'old_ballot': old, 'x': x, 'changed': changed, 'source': src, 'target': dst}
    return found, len(profiles), event_count

async def main():
    rows, evidence = [], {}
    for n, m, k in DOMAINS:
        found, profiles, events = run_domain(n, m, k)
        domain = f'{n}-{m}-{k}'
        evidence[domain] = found
        for rule in RULES:
            rows.append({'domain': domain, 'rule': rule, 'profiles': profiles, 'events': events,
                         'jr_violation': 'jr' in found[rule], 'some_violation': 'some' in found[rule],
                         'every_violation': 'every' in found[rule]})
        print(domain, profiles, 'profiles;', events, 'events:', {rule: sorted(found[rule]) for rule in RULES}, flush=True)
    OUT.write_text(json.dumps(evidence, indent=2) + '\n')
    table = qualia.table('s5-constructive-rule-tests', title='Exact checks of candidate JR rules', replace_own=True)
    print(await table.write(rows, row_ids=[f"{r['domain']}:{r['rule']}" for r in rows]), flush=True)

if __name__ == '__main__':
    asyncio.run(main())
