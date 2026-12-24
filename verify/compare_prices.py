import ast,json,itertools,subprocess,time
from pathlib import Path
root=Path(__file__).resolve().parent
import sys
EXPECTED_CHECKS=145394 # for the five committed certificate files; update if they are regenerated with other settings
if not (root/'price-queries').exists():
 sys.exit('price-queries is missing. Run: sh verify/build.sh')
source=root.parent/'audit-checks/price.py'
# Execute original imports/functions exactly, excluding only top-level search driver.
tree=ast.parse(source.read_text(),filename=str(source))
allowed=[x for x in tree.body if isinstance(x,(ast.Import,ast.ImportFrom,ast.FunctionDef))]
ns={};exec(compile(ast.Module(body=allowed,type_ignores=[]),str(source),'exec'),ns)
proc=subprocess.Popen([str(root/'price-queries')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
start=time.monotonic();results=[];total=0;infeasible=0
with (root/'price-mismatches.jsonl').open('w') as mismatch:
 for path in sorted(root.glob('C-*-certificates.jsonl')):
  if path.name=='C-exhaust-certificates.jsonl':n,m,k=4,5,2
  else:n,m,k=map(int,path.name.split('-')[1:4])
  checks=0;neg=0;mm=0;profiles=0
  for line in path.open():
   z=json.loads(line);p=z['p'];profiles+=1
   cols=[sum(bool(a>>c&1)<<i for i,a in enumerate(p)) for c in range(m)]
   # Every original receives exactly the same saved profile and accepted committee.
   # First 256 profiles/domain additionally exercise all committees including rejects.
   masks=[sum(1<<c for c in cc) for cc in itertools.combinations(range(m),k)] if profiles<=256 else [z['w']]
   for w in masks:
    W=tuple(c for c in range(m) if w>>c&1)
    proc.stdin.write(' '.join(map(str,[n,m,k,w,*p]))+'\n');proc.stdin.flush()
    exact=int(proc.stdout.readline());original=ns['priceable'](cols,n,W)
    checks+=1;neg+=not exact
    if bool(exact)!=original:
     mm+=1;mismatch.write(json.dumps({'p':p,'w':w,'n':n,'m':m,'k':k,'exact':exact,'original':original})+'\n');mismatch.flush()
  result={'file':path.name,'identical_profiles':profiles,'committee_checks':checks,'exact_infeasible':neg,'mismatches':mm}
  results.append(result);print(json.dumps(result),flush=True);total+=checks;infeasible+=neg
proc.stdin.close();assert proc.wait()==0
print(json.dumps({'total_checks':total,'exact_infeasible':infeasible,'seconds':time.monotonic()-start,'results':results}),flush=True)
if any(x['mismatches'] for x in results): sys.exit(1)
if total!=EXPECTED_CHECKS: sys.exit(f'expected {EXPECTED_CHECKS} checks, ran {total}: certificate files are missing or incomplete')
