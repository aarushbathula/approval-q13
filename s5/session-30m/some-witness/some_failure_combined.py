#!/usr/bin/env python3
"""Check both clauses on the complete downset containing the SOME failure."""
import asyncio
import itertools
import json
import sys
from pathlib import Path

import qualia
from some_failure_replay import M, K, SOURCE, TARGET, OLD, group_jr, literal_events, subsets

sys.path.insert(0, 's5/full-conflict')
from check_full import explicit_closure, valid_rule

OUT = Path('s5/session-30m/some-witness/some-failure-combined.json')


def run():
    profiles = sorted(itertools.product(*(subsets(ballot) for ballot in TARGET)),
                      key=lambda p: sum(b.bit_count() for b in p))
    ids = {p: i for i, p in enumerate(profiles)}
    committees = [sum(1 << c for c in cs) for cs in itertools.combinations(range(M), K)]
    initial = [{w for w in committees if group_jr(p, w)} for p in profiles]
    events = [(ids[p], ids[target], voter, support)
              for p in profiles for voter, support, target in literal_events(p)]
    result, deletions = explicit_closure(initial, events)
    nonempty = all(bool(winners) for winners in result)
    if nonempty:
        assert valid_rule(result, events)
    source_survives = OLD in result[ids[SOURCE]]
    return {'profiles': len(profiles), 'literal_events': len(events),
            'combined_rule_exists': nonempty, 'source_winner_survives': source_survives,
            'some_deletions': deletions['some'], 'every_deletions': deletions['every']}


async def main():
    row = run()
    OUT.write_text(json.dumps(row, indent=2) + '\n')
    print(json.dumps(row), flush=True)
    table = qualia.table('s5-some-failure-combined', title='Combined-rule feasibility on the complete failure downset', replace_own=True)
    print('Evidence receipt:', await table.write([row], row_ids=['n6-m6-k3']), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
