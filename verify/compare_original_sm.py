import json,re
from pathlib import Path
r=Path(__file__).resolve().parent;out=[]
missing=[f'A-{n}-{m}-{k}-multi.jsonl' for n,m,k in [(2,3,2),(3,3,2),(4,3,2),(6,3,2),(3,4,2),(4,4,2),(5,4,2),(6,4,2),(3,4,3),(4,4,3),(6,4,3),(3,5,2),(4,5,2),(3,5,3),(4,5,3),(4,5,4)] if not (r/f'A-{n}-{m}-{k}-multi.jsonl').exists()]
if missing:
 raise SystemExit('Missing inputs: '+', '.join(missing)+'. Create them with: python verify/run_phase1.py (the multi files come from fixpoint)')
for f in sorted(r.glob('original-sm-*.txt')):
 z=re.search(r'n=(\d+) m=(\d+) k=(\d+) (BOOK|SF19) (JR|EJR).*kills=(\d+).*-> (\w+)',f.read_text())
 assert z,f
 n,m,k,ver,ax,kills,result=z.groups()
 rows=[json.loads(x) for x in (r/f'A-{n}-{m}-{k}-multi.jsonl').read_text().splitlines()]
 x=next(x for x in rows if x['version']==('book' if ver=='BOOK' else '2019') and x['representation']==ax)
 assert int(kills)==x['deletions'] and result=='compatible',f
 out.append({'original_log':f.name,'deletions':int(kills),'match':True})
assert len(out)==64
(r/'original-sm-comparison.json').write_text(json.dumps(out,indent=2)+'\n')
print('64/64 original multiset runs agree exactly')
