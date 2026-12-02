from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path
R=Path(__file__).resolve().parent

def jr(p,w,k):
 n=len(p)
 return all(sum(not(a&w) and bool(a>>c&1) for a in p)*k<n for c in range(6))
names='x c y u v w'.split();p=[1,1,2,2,4,12,20,36];pp=p.copy();pp[2]|=5
ws=[sum(1<<i for i in c) for c in combinations(range(6),4)]
res={}
for label,prof in [('before',p),('after',pp)]:
 res[label]=[[names[c] for c in range(6) if w>>c&1] for w in ws if jr(prof,w,4)]
x=5
res['SM']={'X':['x','y'],'2019_eligible':p[2]&x==0,'book_eligible':True,'some_violation':any((w&x)==x and jr(p,w,4) for w in ws) and not any((w&x)==x and jr(pp,w,4) for w in ws),'every_violation':all((w&x)==x for w in ws if jr(p,w,4)) and not all((w&x)==x for w in ws if jr(pp,w,4))}
(R/'B.json').write_text(json.dumps(res,indent=2)+'\n')

def check(bundles):
 n=len(bundles);a=bundles[0];s=sum(a);t=sum(map(sum,bundles))/n;outside=sum(bundles[1:],[])
 ef1=all(s>=sum(b)-max(b) for b in bundles[1:])
 swap=s-min(a)+max(outside)
 return ef1,s>=t or swap>=t,t-swap
rows=[]
for n in range(2,6):
 for k in range(2,8):
  # Exhaust all breakpoints of the exact piecewise-linear upper envelope.
  choices=[]
  for t in map(F,[0,k-2,k-1,k]):
   f=((n-2)*min(t+1,k)+min(t+1,k-1)-(n-1)*t)/n+t/k-1
   choices.append((f,t))
  best,t=max(choices);positive=max(F(0),best)
  row={'n':n,'k':k,'largest_positive_shortfall':str(positive),'EF1_implies_PROPf1':positive==0,'breakpoint_values':[[str(v),str(t)] for v,t in choices]}
  if positive:
   # Choose t+1 total per ordinary bundle, all entries <=1; one outside zero.
   def fill(total,slots):
    b=[]
    for _ in range(slots):
     a=min(F(1),total);b.append(a);total-=a
    assert total==0
    return b
   bundles=[[t/k]*k]+[fill(min(t+1,k),k) for _ in range(n-2)]+[[F(0)]+fill(min(t+1,k-1),k-1)]
   ef,prop,short=check(bundles)
   assert ef and not prop and short==positive and min(sum(bundles,[]))==0
   row['counterexample']=[[str(x) for x in b] for b in bundles]
  rows.append(row)
(R/'D.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps({'B':res,'D':[{k:v for k,v in r.items() if k not in ['breakpoint_values','counterexample']} for r in rows]},indent=2))
