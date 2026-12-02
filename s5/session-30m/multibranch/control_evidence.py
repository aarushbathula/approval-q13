#!/usr/bin/env python3
"""Record control results from the completed saved control run."""
import asyncio
import json
from pathlib import Path

import qualia


async def main():
    saved = json.loads(Path('s5/session-30m/multibranch/controls.json').read_text())
    cube_rule_checks = saved['cube_rule_checks']
    print(await qualia.add_evidence('cube_rule_checks', description='Number of nonempty rules compared symbolically and directly on a small cube; recovered from the completed controls artifact'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
