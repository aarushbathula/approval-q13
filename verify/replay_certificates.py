"""Independent exact replay of saved price witnesses and Pareto comparisons."""
import json,itertools,time
from fractions import Fraction as F
from pathlib import Path
root=Path(__file__).resolve().parent
start=time.monotonic();results=[]
for path in sorted(root.glob('C-*-certificates.jsonl')):
 if path.name=='C-exhaust-certificates.jsonl':n,m,k=4,5,2
 else:n,m,k=map(int,path.name.split('-')[1:4])
 ws=[sum(1<<c for c in cc) for cc in itertools.combinations(range(m),k)]
 count=0
 for line in path.open():
  z=json.loads(line);p=z['p'];w=z['w'];b=F(z['b']);assert b>0 and len(p)==n and w in ws
  payments=[[F(0) for c in range(m)] for i in range(n)]
  for i,c,v in z['payments']:
   v=F(v);assert v>=0 and (not v or p[i]>>c&1)
   payments[i][c]+=v
  spent=list(map(sum,payments));assert all(s<=b for s in spent)
  for c in range(m):
   assert sum(payments[i][c] for i in range(n))==bool(w>>c&1)
   if not w>>c&1: assert sum(b-spent[i] for i in range(n) if p[i]>>c&1)<=1
  u=[(a&w).bit_count() for a in p] if hasattr(int,'bit_count') else [bin(a&w).count('1') for a in p]
  for v in ws:
   other=[bin(a&v).count('1') for a in p]
   assert not(all(x>=y for x,y in zip(other,u)) and any(x>y for x,y in zip(other,u)))
  count+=1
 results.append({'file':path.name,'verified':count})
print(json.dumps({'results':results,'seconds':time.monotonic()-start},indent=2))
