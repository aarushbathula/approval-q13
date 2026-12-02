#!/usr/bin/env python3
"""Capture saved branching-control diagnostics without rerunning the checks."""
import asyncio
import json
from pathlib import Path
import qualia


async def main():
    result = json.loads(Path('s5/branching/control.json').read_text())
    controls = [f'{key}={value}' for key, value in result.items()]
    print(await qualia.add_evidence('controls', description='Saved branching symbolic versus direct and planted non-JR controls'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
