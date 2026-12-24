#!/usr/bin/env python3
"""Ordered, sequential search with a cumulative wall-time budget."""
import json, subprocess, sys, time
from pathlib import Path
from search import ROOT, atomic

def main():
    plan=json.loads((ROOT/'plan.json').read_text())
    controls=json.loads((ROOT/'controls.json').read_text())
    assert controls['status']=='PASS', 'controls must pass before search'
    assert json.loads((ROOT/'guard_controls.json').read_text())['status']=='PASS', 'external guard controls must pass'
    import hashlib
    for file,sha in controls['source_hashes'].items():
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==sha, 'control source changed: '+file
    raw=ROOT/'raw'; raw.mkdir(exist_ok=True)
    prior=plan.get('prior_wall_seconds',0)+controls.get('wall_seconds',0)+sum(json.loads(p.read_text()).get('wall_seconds',0) for p in raw.glob('*.json'))
    start=time.monotonic()
    for m,k,d in plan['domains']:
        out=raw/f'm{m}-k{k}-{d}.json'
        if out.exists():
            old=json.loads(out.read_text())
            if old.get('finished'):
                if old['status'] in ('SAT','FAILED'):
                    print(m,k,d,old['status'],'(stored result)',flush=True)
                    return int(old['status']=='FAILED')
                continue
        remaining=int(plan['total_search_seconds']-prior-(time.monotonic()-start))
        if remaining<1: break
        args=[sys.executable,str(ROOT/'search.py'),'--m',str(m),'--k',str(k),'--defn',d,
              '--timeout',str(min(plan['query_timeout_seconds'],remaining)), '--mem-gb',str(plan['mem_gb']),'--out',str(out)]
        with (raw/f'm{m}-k{k}-{d}.log').open('a') as log:
            proc=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT)
        if proc.returncode or not out.exists():
            atomic(ROOT/'batch_failure.json',dict(domain=[m,k,d],exit_code=proc.returncode))
            print(m,k,d,'search failed; see batch_failure.json',file=sys.stderr); return 1
        result=json.loads(out.read_text())
        print(m,k,d,result['status'],result.get('wall_seconds'),flush=True)
        # history.json is a report input that is not published; a clean clone keeps the stored report.
        if (ROOT/'history.json').exists(): subprocess.run([sys.executable,str(ROOT/'make_report.py')],check=True)
        if result['status'] in ('SAT','FAILED'): return int(result['status']=='FAILED')
    atomic(ROOT/'batch_complete.json',dict(wall_seconds=time.monotonic()-start,prior_seconds=prior))
    return 0

if __name__=='__main__': sys.exit(main())
