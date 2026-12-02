"""Independent standard-library replay of constructed (not search) witnesses."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json

rows=json.loads(Path('chain-witnesses.json').read_text())
for z in rows:
    m,k,w,p=z['m'],z['k'],z['w'],Q(z['p'])
    ballots,counts=z['types'],z['counts']
    pay=[list(map(Q,row)) for row in z['payments']]
    assert p>0 and bin(w).count('1')==k and len(pay)==len(ballots)==len(counts)
    for a,n,row in zip(ballots,counts,pay):
        assert len(row)==m and min(row)>=0 and sum(row)<=n
        assert all(x==0 or (a&w)>>c&1 for c,x in enumerate(row))
    for c in range(m):
        if w>>c&1:assert sum(row[c] for row in pay)==p
        else:assert sum(n-sum(row) for a,n,row in zip(ballots,counts,pay) if a>>c&1)<=p
    u=[bin(a&w).count('1') for a in ballots]
    for cc in combinations(range(m),k):
        v=sum(1<<c for c in cc);uv=[bin(a&v).count('1') for a in ballots]
        assert uv==u or any(x<y for x,y in zip(uv,u))
print(json.dumps({'exact_constructed_witnesses_checked':len(rows),'all_po':True,'all_priceable':True}))
