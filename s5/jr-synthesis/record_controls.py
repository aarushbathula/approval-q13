#!/usr/bin/env python3
"""Recover the saved control run as runtime evidence, without rerunning it."""
import asyncio
import json
from pathlib import Path
import qualia


async def main():
    result = json.loads(Path('s5/jr-synthesis/controls.json').read_text())
    control_checks = [f'{key}={value}' for key, value in result.items()]
    print(await qualia.add_evidence('control_checks', description='Recovered control run: direct symbolic rule-validity comparisons and planted artificial UNSAT detection'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
