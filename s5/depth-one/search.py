#!/usr/bin/env python3
"""Standalone, externally supervised integer search and optional cross-checks."""
import argparse,json,platform,sys,time
from pathlib import Path
from engine import Encoding, ROOT, atomic, peak_bytes
from process_guard import supervise


def cvc5_file(path,timeout,mem_gb=5):
    path=Path(path);duration=min(float(timeout),300)
    if duration<=0:return {'status':'NOT RUN','reason':'query deadline reached'}
    result_path=path.with_suffix('.cvc5.json')
    command=[sys.executable,str(ROOT/'cvc5_check.py'),'--file',str(path),'--out',str(result_path),
             '--internal-ms',str(max(1,int(duration*1000)))]
    guard=supervise(command,duration,int(mem_gb*1000**3),path.with_suffix('.cvc5.log'),path.with_suffix('.guard.json'))
    result=json.loads(result_path.read_text()) if result_path.exists() else {'status':'UNKNOWN'}
    if guard['status']!='EXITED':result.update(status=guard['status'],reason='external process guard')
    result.update(wall_seconds=guard['wall_seconds'],peak_memory_bytes=guard['peak_memory_bytes'],guard=guard)
    atomic(result_path,result)
    return result


def run(args):
    out=Path(args.out)
    if out.exists() and json.loads(out.read_text()).get('finished'):
        print(out.read_text());return
    start_wall=time.time();start_mono=time.monotonic();guards=[]
    elapsed=lambda:max(time.time()-start_wall,time.monotonic()-start_mono)
    remaining=lambda:max(0,args.timeout-elapsed())
    result={'m':args.m,'k':args.k,'definition':args.defn,'n':'unbounded','solver':'Z3',
      'commit':(ROOT/'COMMIT.txt').read_text().strip(),'machine':platform.platform(),
      'status':'RUNNING','finished':False,'timeout_seconds':args.timeout,'mem_gb':args.mem_gb,
      'memory_limit_bytes':int(args.mem_gb*1000**3),'validation_timeout_seconds':300,
      'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(start_wall))}
    atomic(out,result)
    def save(finished=False):
        result.update(finished=finished,wall_seconds=elapsed(),process_guards=guards,
          controller_peak_memory_bytes=peak_bytes(),
          peak_memory_bytes=max([peak_bytes()]+[g['peak_memory_bytes'] for g in guards]))
        atomic(out,result)
    try:
        directory=ROOT/'phases'/f'm{args.m}-k{args.k}-{args.defn}';directory.mkdir(parents=True,exist_ok=True)
        worker_out=directory/'z3.json'
        command=[sys.executable,str(ROOT/'engine.py'),'--m',str(args.m),'--k',str(args.k),'--defn',args.defn,
                 '--timeout',str(max(1,int(remaining()))),'--mem-gb',str(args.mem_gb),'--out',str(worker_out)]
        guard=supervise(command,remaining(),result['memory_limit_bytes'],directory/'z3.log',directory/'z3.guard.json')
        guards.append(guard)
        engine=json.loads(worker_out.read_text()) if worker_out.exists() else {}
        for key in ['solver_version','C3','smt2','sha256','counts','selected','reason','label']:
            if key in engine:result[key]=engine[key]
        status=engine.get('status','UNKNOWN')
        if status not in ('SAT','UNSAT','FAILED') and guard['status']!='EXITED':status=guard['status']
        if status in ('RUNNING','ERROR'):status='UNKNOWN'
        result['status']=status
        if guard['status']!='EXITED':result['reason']='external Z3 process guard: '+guard['status']
        if status!='UNSAT':save(True);return
        result['label']='single-solver (Z3)';save()
        path=ROOT/result['smt2']
        result['cvc5_A']=cvc5_file(path,min(300,remaining()),args.mem_gb)
        if 'guard' in result['cvc5_A']:guards.append(result['cvc5_A']['guard'])
        save()
        if result['cvc5_A']['status']=='SAT':result.update(status='FAILED',reason='Z3/cvc5 A contradiction');save(True);return
        if remaining()>0:
            from encoding_b import write_b
            bp=ROOT/'smt2'/f'B-m{args.m}-k{args.k}-{args.defn}.smt2'
            write_b(args.m,args.k,args.defn,bp)
            result['cvc5_B']=cvc5_file(bp,min(300,remaining()),args.mem_gb)
            if 'guard' in result['cvc5_B']:guards.append(result['cvc5_B']['guard'])
        else:result['cvc5_B']={'status':'NOT RUN','reason':'query deadline reached'}
        if result['cvc5_B']['status']=='SAT':result.update(status='FAILED',reason='A/B contradiction');save(True);return
        if result['cvc5_A']['status']=='UNSAT' and result['cvc5_B']['status']=='UNSAT':
            result['label']='Z3 + cvc5 export A + independent encoding B (cvc5)'
        save(True)
    except Exception as error:
        if result.get('status')!='UNSAT':result['status']='UNKNOWN'
        result['reason']=type(error).__name__+': '+str(error);save(True)
    print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--m',type=int,required=True);p.add_argument('--k',type=int,required=True)
    p.add_argument('--defn',choices=['2019','book'],required=True);p.add_argument('--timeout',type=int,required=True)
    p.add_argument('--mem-gb',type=int,required=True);p.add_argument('--out',required=True)
    run(p.parse_args())
