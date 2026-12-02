#!/usr/bin/env python3
"""Read canonical tables for report assembly without duplicating records."""
import asyncio
import json

import qualia


async def main():
    for name in ('q13-multibranch-20261202', 'q13-multibranch-triples-20261202',
                 'q13-multibranch-rich-20261202', 'q13-multibranch-diagnostics-20261202'):
        result = await qualia.table(name).read()
        rows = result['rows']
        print(name, 'rows', len(rows))
        if name == 'q13-multibranch-20261202':
            print(json.dumps(rows, indent=2))
        elif name == 'q13-multibranch-triples-20261202':
            print('full SAT:', sum(r['full_sat'] for r in rows),
                  'EVERY SOME violation:', sum(r['every_some_violations'] > 0 for r in rows),
                  'SOME deletion:', sum(r['some_deletions'] > 0 for r in rows))
        elif name == 'q13-multibranch-rich-20261202':
            print('profile range:', min(r['profiles'] for r in rows), max(r['profiles'] for r in rows),
                  'full SAT:', sum(r['full_sat'] for r in rows),
                  'EVERY SOME violation:', sum(r['every_some_violations'] > 0 for r in rows),
                  'SOME deletion:', sum(r['some_deletions'] > 0 for r in rows))
        else:
            print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    asyncio.run(main())
