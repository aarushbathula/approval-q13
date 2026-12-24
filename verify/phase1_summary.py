import json
from pathlib import Path
r=Path(__file__).resolve().parent
rows=[]
inputs=sorted(r.glob('A-*-ordered.jsonl'))
if not inputs: raise SystemExit('No A-*-ordered.jsonl inputs; A-comparison.json left unchanged.')
for f in inputs:
 a=[json.loads(x) for x in f.read_text().splitlines()]
 b=[json.loads(x) for x in f.with_name(f.name.replace('ordered','multi')).read_text().splitlines()]
 assert len(a)==len(b)==4
 for x,y in zip(a,b):
  assert x['canonical_hash']==y['canonical_hash']
  assert x['symmetry_mismatches']==0
  assert x['deletions']==y['ordered_weighted_deletions']
  assert bool(x['empty_profiles'])==bool(y['empty_profiles'])
  rows.append({'n':x['n'],'m':x['m'],'k':x['k'],'representation':x['representation'],'version':x['version'],'ordered_deletions':x['deletions'],'multiset_deletions':y['deletions'],'starting_SM':x['starting_SM'],'compatible':not x['empty_profiles'],'orbit_hash_matches':True,'symmetry_mismatches':0})
if len(rows)!=64: raise SystemExit(f'expected 64 cases, found {len(rows)}; A-comparison.json left unchanged.')
(r/'A-comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
print('64 cases; every ordered profile compared with its sorted representative; all orbit hashes and weighted deletion counts agree.')
