#!/usr/bin/env python3
import hashlib, json, random, subprocess, sys, time
from pathlib import Path
import z3
from search import Encoding, ROOT, atomic, peak_bytes, cvc5_file
from brute import evaluate

BASE=[1,1,7,2,4,12,20,36]
EXPECTED_JR=[15,23,39,29,45,53,57]
EXPECTED={'2019':[15,23,39,29,45,53], 'book':[15,23,39]}

def counts(bs): return [bs.count(d) for d in range(64)]

def main():
    start=time.monotonic()
    data={'status':'RUNNING','commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),
          'source_hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['search.py','engine.py','process_guard.py','cvc5_check.py','encoding_b.py','smtlib_serialize.py','brute.py','rerun_controls.py']},
          'solver':'Z3','solver_version':z3.get_version_string(),'checks':[], 'failures':[], 'changes_after_results':[]}
    def save():
        data['wall_seconds']=time.monotonic()-start; data['peak_memory_bytes']=peak_bytes(); atomic(ROOT/'controls.json',data)
    def check(name,actual,expected,**kw):
        ok=actual==expected
        data['checks'].append(dict(name=name,actual=actual,expected=expected,passed=ok,**kw)); save()
        print(name, 'PASS' if ok else 'FAIL',flush=True)
        if not ok:
            data['status']='FAILED'; data['failures'].append(name); save(); raise RuntimeError(name)
    try:
        for defn in ('2019','book'):
            e=Encoding(6,4,defn); jr,s=e.survivors(counts(BASE))
            check('C1-JR-'+defn,jr,EXPECTED_JR,m=6,k=4,definition=defn,n=8)
            check('C1-survivors-'+defn,s,EXPECTED[defn],m=6,k=4,definition=defn,n=8)
            bj,bs=evaluate(BASE,6,4,defn)
            check('C1-brute-'+defn,[bj,bs],[jr,s],m=6,k=4,definition=defn,n=8)
        for m in range(3,6):
            for k in range(2,m):
                for defn in ('2019','book'):
                    e=Encoding(m,k,defn); e.one_event(); e.final()
                    check(f'C3-{m}-{k}-{defn}',str(e.solver.check()),'unsat',m=m,k=k,definition=defn,n='unbounded')
                    e.export(ROOT/'control_smt2'/f'C3-{m}-{k}-{defn}.smt2')
        for defn in ('2019','book'):
            for disabled in (False,True):
                e=Encoding(6,4,defn); e.fixed(counts(BASE)); e.final(artificial=True)
                if disabled: e.disable()
                check(f'C4-{defn}-disabled={disabled}',str(e.solver.check()),'unsat' if disabled else 'sat',m=6,k=4,definition=defn,n=8)
                path=ROOT/'control_smt2'/f'C4-{defn}-{disabled}.smt2'; e.export(path)
                check(f'C4-cvc5-export-{defn}-disabled={disabled}',cvc5_file(path,7200)['status'],'UNSAT' if disabled else 'SAT',m=6,k=4,definition=defn,n=8)
            for mutant in ('use-x','drop-f','strict','drop-disjuncts'):
                e=Encoding(6,4,defn,mutant=mutant); jr,s=e.survivors(counts(BASE))
                expected=15 if mutant=='strict' else (6 if mutant=='drop-f' else 7)
                check(f'C5-{defn}-{mutant}',[len(jr),len(s)],[expected if mutant=='strict' else 7,expected],m=6,k=4,definition=defn,n=8)
                bj,bs=evaluate(BASE,6,4,defn,mutant)
                check(f'C5-brute-{defn}-{mutant}',[jr,s],[bj,bs],m=6,k=4,definition=defn,n=8)
        # Same fixed-profile solver API as C1; independent labelled-voter checker.
        rng=random.Random(20261130)
        es={d:Encoding(6,4,d) for d in ('2019','book')}
        nontrivial={d:0 for d in es}; attempts={d:0 for d in es}
        raw=ROOT/'control_profiles.jsonl'
        with raw.open('w') as log:
            while min(nontrivial.values())<1000:
                ballots=BASE[:]
                flips=rng.randrange(3)
                for _ in range(flips):
                    voter=rng.randrange(8); candidate=rng.randrange(6); ballots[voter]^=1<<candidate
                for defn,e in es.items():
                    if nontrivial[defn]>=1000: continue
                    attempts[defn]+=1
                    jr,s=e.survivors(counts(ballots)); bj,bs=evaluate(ballots,6,4,defn)
                    row=dict(index=attempts[defn],definition=defn,ballots=ballots,flips=flips,jr=jr,survivors=s,brute_jr=bj,brute_survivors=bs)
                    log.write(json.dumps(row)+'\n'); log.flush()
                    if jr!=bj or s!=bs:
                        data['C2']=dict(nontrivial=nontrivial,attempts=attempts)
                        check('C2-mismatch',row,{},m=6,k=4,definition=defn,n=8)
                    if len(s)<len(jr): nontrivial[defn]+=1
                    if not s:
                        atomic(ROOT/'C2-witness.json',row)
                        data['status']='SAT-C2'; data['C2']=dict(nontrivial=nontrivial,attempts=attempts); save(); return 2
                if sum(attempts.values())%100==0:
                    data['C2']=dict(nontrivial=nontrivial.copy(),attempts=attempts.copy()); save()
                    print('C2',data['C2'],flush=True)
        data['C2']=dict(nontrivial=nontrivial,attempts=attempts,seed=20261130,raw=str(raw.name))
        for d in es: check('C2-'+d,nontrivial[d],1000,m=6,k=4,definition=d,n=8)
        data['status']='PASS'; save(); return 0
    except Exception as ex:
        data['status']='FAILED'; data['exception']=repr(ex); save(); print(repr(ex),flush=True); return 1

if __name__=='__main__': sys.exit(main())
