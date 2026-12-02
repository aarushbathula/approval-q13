#!/usr/bin/env python3
"""Recover the planted minimization control from its saved artifacts."""
import asyncio
import json
from pathlib import Path
import qualia


async def main():
    original = json.loads(Path('s5/conflict/planted-minimize-input.json').read_text())
    reduced = json.loads(Path('s5/conflict/planted-minimized.json').read_text())
    checked = json.loads(Path('s5/conflict/planted-minimized-check.json').read_text())
    assert checked['sat'] is False and reduced['empty'] > 0
    minimizer_control_profiles = [len(original['profiles']), len(reduced['profiles'])]
    print(await qualia.add_evidence('minimizer_control_profiles', description='Profile counts before and after minimization of the independently verified artificial UNSAT control'), flush=True)


if __name__ == '__main__':
    asyncio.run(main())
