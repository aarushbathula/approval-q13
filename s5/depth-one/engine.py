#!/usr/bin/env python3
"""Full integer Encoding A. Run with the project's venv Python from repo root."""
import argparse, csv, hashlib, itertools, json, os, platform, resource, sys, threading, time
from pathlib import Path
import z3

ROOT = Path(__file__).resolve().parent

def atomic(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n'); tmp.replace(path)

def peak_bytes():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r if sys.platform == 'darwin' else r * 1024

def subsets(mask):
    y = mask
    while y:
        yield y
        y = (y-1) & mask

class Encoding:
    def __init__(self, m, k, defn, timeout=7200, mem_gb=5, mutant=None):
        assert 1 < k < m and defn in ('2019', 'book')
        self.m, self.k, self.defn, self.mutant = m,k,defn,mutant
        self.committees = [sum(1<<c for c in cs) for cs in itertools.combinations(range(m),k)]
        self.x = [z3.Int('x_'+str(d)) for d in range(1<<m)]
        self.n = z3.Sum(self.x)
        self.solver = z3.Solver()
        self.solver.set(timeout=int(timeout*1000))
        z3.set_param('memory_max_size', int(mem_gb*1024))
        self.solver.add(*[v >= 0 for v in self.x], self.n >= 1)
        self.support = {(w,c):[d for d in range(1<<m) if d & (1<<c) and not d&w]
                        for w in self.committees for c in range(m) if not w&(1<<c)}
        self.base = {(w,c):z3.Sum([self.x[d] for d in ds]) for (w,c),ds in self.support.items()}
        self.vx = {w:self.viol(w) for w in self.committees}
        self.sel=[]; self.fs=[]; self.exclusions={w:[] for w in self.committees}
        for b in range(1<<m):
            for y in subsets(b):
                sel=z3.Bool(f's_{b}_{y}'); self.sel.append(sel)
                va={w:self.viol(w, b, y) for w in self.committees}
                self.solver.add(z3.Implies(sel,z3.And(self.x[b]>=1,
                    *[va[w] for w in self.committees if w&y != y])))
                for w in self.committees:
                    if w&y != y: self.exclusions[w].append(sel)
                if defn=='book' and mutant!='drop-f':
                    for c in range(m):
                        if (b^y)&(1<<c):
                            f=z3.Bool(f'f_{b}_{y}_{c}'); self.fs.append(f)
                            self.solver.add(z3.Implies(f,z3.And(sel,
                                *[va[w] for w in self.committees if not w&(1<<c)])))
                            for w in self.committees:
                                if not w&(1<<c): self.exclusions[w].append(f)

    def viol(self,w,b=None,y=None):
        terms=[]
        for c in range(self.m):
            if w&(1<<c): continue
            count=self.base[w,c]
            if b is not None and self.mutant!='use-x':
                # predecessor x - e_B + e_(B\Y), same n
                count=count-int(bool(b&(1<<c)) and not b&w)+int(bool((b^y)&(1<<c)) and not (b^y)&w)
            v=self.k*count
            terms.append(v>self.n if self.mutant=='strict' else v>=self.n)
        return z3.Or(terms)

    def excluded(self,w):
        return z3.BoolVal(False) if self.mutant=='drop-disjuncts' else z3.Or(self.exclusions[w])

    def final(self, artificial=False):
        for w in self.committees:
            self.solver.add(z3.Or(self.vx[w], self.excluded(w),
                z3.BoolVal(artificial and w&5==5)))

    def fixed(self,counts):
        assert len(counts)==len(self.x)
        self.solver.add(*[v==a for v,a in zip(self.x,counts)])

    def disable(self): self.solver.add(*[z3.Not(s) for s in self.sel+self.fs])
    def one_event(self): self.solver.add(z3.PbLe([(s,1) for s in self.sel],1))

    def survivors(self,counts):
        self.solver.push(); self.fixed(counts)
        jr=[]; survive=[]
        n=sum(counts)
        for w in self.committees:
            bad=any((self.k*sum(counts[d] for d in self.support[w,c])>n
                     if self.mutant=='strict' else self.k*sum(counts[d] for d in self.support[w,c])>=n)
                     for c in range(self.m) if not w&(1<<c))
            if bad: continue
            jr.append(w)
            self.solver.push(); self.solver.add(self.excluded(w))
            r=self.solver.check(); self.solver.pop()
            if r==z3.unsat: survive.append(w)
            elif r!=z3.sat: raise RuntimeError('control solver '+str(r)+': '+self.solver.reason_unknown())
        self.solver.pop()
        return jr,survive

    def export(self,path):
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
        from smtlib_serialize import portable
        path.write_text(portable('(set-logic QF_LIA)\n'+self.solver.to_smt2()))
        return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args):
    out=Path(args.out)
    if out.exists():
        old=json.loads(out.read_text())
        if old.get('finished'): print(json.dumps(old)); return
    start=time.monotonic()
    result={'m':args.m,'k':args.k,'definition':args.defn,'n':'unbounded',
        'solver':'Z3','solver_version':z3.get_version_string(),'machine':platform.platform(),
        'commit':(ROOT/'COMMIT.txt').read_text().strip(),'timeout_seconds':args.timeout,'mem_gb':args.mem_gb,
        'status':'RUNNING','finished':False,'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
    atomic(out,result)
    def save(status,**kw):
        result.update(status=status,finished=True,wall_seconds=time.monotonic()-start,
                      peak_memory_bytes=peak_bytes(),**kw); atomic(out,result)
    try:
        e=Encoding(args.m,args.k,args.defn,args.timeout,args.mem_gb)
        e.one_event(); e.final()
        r=e.solver.check(); result['C3']={'status':str(r).upper(),'n':'unbounded','solver':'Z3'}
        atomic(out,result)
        if r==z3.sat: save('FAILED',reason='C3 SAT'); return
        if r!=z3.unsat: save('UNKNOWN',reason='C3 '+e.solver.reason_unknown()); return
        cp=ROOT/'smt2'/f'C3-m{args.m}-k{args.k}-{args.defn}.smt2'
        result['C3'].update(smt2=str(cp.relative_to(ROOT)),sha256=e.export(cp))
        atomic(out,result)
        del e
        e=Encoding(args.m,args.k,args.defn,args.timeout,args.mem_gb); e.final()
        r=e.solver.check()
        if r==z3.sat:
            model=e.solver.model()
            save('SAT',counts=[model.eval(v,model_completion=True).as_long() for v in e.x],
                 selected=[str(v) for v in e.sel+e.fs if z3.is_true(model.eval(v,model_completion=True))]); return
        if r!=z3.unsat:
            reason=e.solver.reason_unknown(); status='TIMEOUT' if 'timeout' in reason else ('MEMORY' if 'memory' in reason else 'UNKNOWN')
            save(status,reason=reason); return
        path=ROOT/'smt2'/f'A-m{args.m}-k{args.k}-{args.defn}.smt2'
        digest=e.export(path)
        # Save the Z3 result immediately, before independent checks.
        result.update(status='UNSAT',label='single-solver (Z3)',smt2=str(path.relative_to(ROOT)),sha256=digest)
        atomic(out,result)
        save('UNSAT')
    except Exception as ex: save('UNSAT' if result.get('status')=='UNSAT' else 'UNKNOWN',reason=type(ex).__name__+': '+str(ex))
    print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--m',type=int,required=True); p.add_argument('--k',type=int,required=True)
    p.add_argument('--defn',choices=['2019','book'],required=True); p.add_argument('--timeout',type=int,required=True)
    p.add_argument('--mem-gb',type=int,required=True); p.add_argument('--out',required=True)
    run(p.parse_args())
