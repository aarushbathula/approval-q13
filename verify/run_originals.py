import subprocess,sys,time,concurrent.futures,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent;BASE=ROOT.parent
DOMAINS=[(2,3,2),(3,3,2),(4,3,2),(6,3,2),(3,4,2),(4,4,2),(5,4,2),(6,4,2),(3,4,3),(4,4,3),(6,4,3),(3,5,2),(4,5,2),(3,5,3),(4,5,3),(4,5,4)]
def run(cmd,name,limit):
 # Write beside the committed log and replace it only if the job succeeds.
 t=time.monotonic();log=ROOT/name;partial=ROOT/(name+'.partial')
 with partial.open('w') as f:
  try:
   p=subprocess.run(list(map(str,cmd)),stdout=f,stderr=subprocess.STDOUT,timeout=limit,cwd=ROOT)
   result={'command':list(map(str,cmd)),'log':name,'returncode':p.returncode,'seconds':time.monotonic()-t}
  except subprocess.TimeoutExpired:result={'command':list(map(str,cmd)),'log':name,'timeout':limit,'seconds':time.monotonic()-t}
 if result.get('returncode')==0:partial.replace(log)
 with (ROOT/'original-runs.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
 return result
if __name__=='__main__':
 subprocess.run(['clang++','-O3','-std=c++17',str(BASE/'audit-checks/sm.cpp'),'-o',str(ROOT/'original-sm')],check=True)
 jobs=[(['python3',BASE/'audit-checks'/f],f'original-{f}.txt',600) for f in ['hand6.py','ef1prop.py','price.py']]
 for n,m,k in DOMAINS:
  for ver in [0,1]:
   for ax in [1,3]:jobs.append(([ROOT/'original-sm',n,m,k,ver,ax],f'original-sm-{n}-{m}-{k}-{ver}-{ax}.txt',240))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  results=[]
  for r in pool.map(lambda job:run(*job),jobs):results.append(r);print(r,flush=True)
 failed=[r['log'] for r in results if r.get('returncode')!=0]
 if failed:sys.exit(f'{len(failed)} of {len(results)} jobs failed or timed out; their committed logs are unchanged: '+', '.join(failed))
