#!/usr/bin/env python3
"""Estimate node charges from current VM uptime and the advertised rate."""
import asyncio
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import qualia

async def main():
    uptime = Decimal(Path('/proc/uptime').read_text().split()[0])
    rate = Decimal('22.91')
    observed_cost = (uptime * rate / Decimal(3600)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    with_idle_tail = ((uptime + Decimal(900)) * rate / Decimal(3600)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    observed_vm_uptime_minutes = float(uptime / Decimal(60))
    estimated_cost_at_vm_uptime_dollars = float(observed_cost)
    estimated_cost_including_15_minute_idle_dollars = float(with_idle_tail)
    for name, description in [
        ('observed_vm_uptime_minutes', 'VM uptime in minutes at end of GPU work; provisioning may differ from billed time'),
        ('estimated_cost_at_vm_uptime_dollars', 'Estimated A100 node cost at $22.91/hour from VM uptime, not an actual bill'),
        ('estimated_cost_including_15_minute_idle_dollars', 'Estimated node cost at $22.91/hour including a projected 15-minute idle tail, not an actual bill'),
    ]:
        print(name, await qualia.add_evidence(name, description=description), flush=True)
    print(f'VM uptime {uptime} seconds; current ${observed_cost}; with idle tail ${with_idle_tail}', flush=True)

if __name__ == '__main__':
    asyncio.run(main())
