import subprocess,time,json,concurrent.futures,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
import sys
if not all((ROOT/b).exists() for b in ('fixpoint','price','nonvacuity')):
 sys.exit('fixpoint, price and nonvacuity are missing. Run: sh verify/build.sh')
DOMAINS=[(2,3,2),(3,3,2),(4,3,2),(6,3,2),(3,4,2),(4,4,2),(5,4,2),(6,4,2),(3,4,3),(4,4,3),(6,4,3),(3,5,2),(4,5,2),(3,5,3),(4,5,3),(4,5,4)]
def run(args,log,limit):
 # Write beside the committed outputs (the log and any certificate path) and replace them only if the job succeeds.
 t=time.monotonic()
 outputs=[ROOT/log,*(a for a in args if isinstance(a,pathlib.Path))]
 partial={p:p.with_name(p.name+'.partial') for p in outputs}
 with open(partial[ROOT/log],'w') as out:
  try:
   p=subprocess.run([str(ROOT/args[0]),*(str(partial.get(a,a)) for a in args[1:])],stdout=out,stderr=subprocess.STDOUT,timeout=limit)
   result={'command':list(map(str,args)),'log':log,'returncode':p.returncode,'seconds':time.monotonic()-t}
  except subprocess.TimeoutExpired: result={'command':list(map(str,args)),'log':log,'timeout':limit,'seconds':time.monotonic()-t}
 if result.get('returncode')==0:
  for final,tmp in partial.items():tmp.replace(final)
 with open(ROOT/'runs.jsonl','a') as out: out.write(json.dumps(result)+'\n')
 return result
if __name__=='__main__':
 jobs=[]
 for n,m,k in DOMAINS:
  for mode in ['multi','ordered']: jobs.append((['fixpoint',n,m,k,mode],f'A-{n}-{m}-{k}-{mode}.jsonl',240 if mode=='ordered' else 120))
 jobs.append((['price','exhaust',4,5,2,0,0,ROOT/'C-exhaust-certificates.jsonl'],'C-exhaust.json',900))
 for j,(n,m,k) in enumerate([(5,6,3),(6,6,3),(6,7,3),(7,7,4)]):
  jobs.append((['price','random',n,m,k,202611300731+j*100003,20000,ROOT/f'C-{n}-{m}-{k}-certificates.jsonl'],f'C-{n}-{m}-{k}.json',1200))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  futures=[pool.submit(run,*j) for j in jobs]
  for f in concurrent.futures.as_completed(futures):print(f.result(),flush=True)
 if any(f.result().get('returncode')!=0 for f in futures):sys.exit(1)
