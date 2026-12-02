#!/usr/bin/env python3
"""Record the saved result of the prior C++ complete-domain sweep."""
import asyncio
import json
import sys
from pathlib import Path

import qualia


async def main():
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('s5/session-30m/some-witness/full-653-result.json')
    result = json.loads(input_path.read_text())
    keys = ('n', 'm', 'k', 'profiles', 'passes', 'deletions', 'empty', 'events_checked',
            'some_violations', 'lost_witnesses')
    row = {key: result[key] for key in keys}
    if len(sys.argv) > 1:
        print('Smoke result validated:', row, flush=True)
        return
    assert (row['n'], row['m'], row['k']) == (6, 5, 3)
    table = qualia.table('s5-some-full-653', title='Complete six-voter, five-candidate EVERY sweep', replace_own=True)
    print('Evidence receipt:', await table.write([row], row_ids=['n6-m5-k3']), flush=True)
    print(row, flush=True)


if __name__ == '__main__':
    asyncio.run(main())
