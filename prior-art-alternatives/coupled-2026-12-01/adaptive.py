"""Target the remaining PO escape on four overlapping two-trap couplings.

Use exact dual rays from adversarial scale/shape vertices. A maximum-coverage
MILP seeks parameter values rejecting as many PO committees as possible. Each
incumbent is fully rationally certified and independently replayed; no numerical
status is a proof of absence. Fixed budget: 4 supports x 2 rounds x 4s MILP.
"""
from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import time
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint
from couple import models, setup, profile, retain
from exact import matrix, rational, farkas


def run(name,mapping,k):
    ts,m,ws,U,dom,po,systems,P,escapes=setup(mapping,k)
    pools={w:{} for w in po}; calls=0
    def add(counts):
        nonlocal calls
        for w in po:
            A,b,B,_,_=matrix(ts,counts,m,w)
            af,bf=np.array(A,dtype=float),np.array(b,dtype=float)
            r=linprog(np.zeros(af.shape[1]),A_ub=af,b_ub=bf,method='highs');calls+=1
            if r.success:continue
            d=linprog(np.ones(af.shape[0]),A_ub=np.vstack([-af.T,bf]),
                      b_ub=np.r_[np.zeros(af.shape[1]),-1],method='highs')
            assert d.success
            y=rational(d.x)
            assert farkas(A,b,y)
            h=[sum(yy*B[i][t] for i,yy in enumerate(y)) for t in range(len(ts))]
            scale=max(abs(z) for z in h);h=tuple(z/scale for z in h)
            pools[w][h]=list(map(str,y))
    probes=[(1,4,1,4),(1,12,1,4),(1,4,1,12)]
    for s1,s2 in [(1,32),(32,1)]:
        for q1,q2 in itertools.product([4,16],repeat=2):probes.append((s1,s1*q1,s2,s2*q2))
    for pars in probes:add(profile(mapping,pars)[1])
    for rnd in range(2):
        rays=[]
        for w in po:
            for h in pools[w]:
                g=[sum(h[t]*P[t][j] for t in range(len(ts))) for j in range(4)]
                scale=max(abs(z) for z in g)
                if scale:rays.append((w,[z/scale for z in g]))
        D=4+len(po)+len(rays)
        lo=np.r_[[1,4,1,4],np.zeros(len(po)+len(rays))]
        hi=np.r_[[32,512,32,512],np.ones(len(po)+len(rays))]
        rows=[];lb=[];ub=[]
        def row(v,l,u):rows.append(v);lb.append(l);ub.append(u)
        for s,t in [(0,1),(2,3)]:
            v=np.zeros(D);v[t]=1;v[s]=-4;row(v,0,np.inf)
            v=np.zeros(D);v[t]=1;v[s]=-16;row(v,-np.inf,0)
        for j,(w,g) in enumerate(rays):
            v=np.zeros(D);v[:4]=list(map(float,g));v[4+len(po)+j]=1100
            row(v,-np.inf,1100-.001)
        for q,w in enumerate(po):
            v=np.zeros(D);v[4+q]=1
            for j,(a,g) in enumerate(rays):
                if a==w:v[4+len(po)+j]=-1
            row(v,-np.inf,0)
        obj=np.zeros(D);obj[4:4+len(po)]=-1
        result=milp(obj,integrality=np.ones(D),bounds=Bounds(lo,hi),
                    constraints=LinearConstraint(np.array(rows),lb,ub),
                    options={'time_limit':4.,'mip_rel_gap':0.})
        rec={'model':name,'mapping':mapping,'k':k,'round':rnd,'po':len(po),
             'ray_count':len(rays),'milp_status':int(result.status),'message':result.message}
        if result.x is None:
            print(json.dumps(rec),flush=True);break
        pars=list(map(round,result.x[:4]))
        assert all(1<=pars[s]<=32 and 4*pars[s]<=pars[t]<=16*pars[s] for s,t in [(0,1),(2,3)])
        counts=profile(mapping,pars)[1]
        record={'model':name+'_r'+str(rnd),'mapping':mapping,'k':k,'m':m,'types':ts,'counts':counts,'parameters':pars}
        both=retain(record,'adaptive')
        rec.update(parameters=pars,counts=counts,both=both,
                   numeric_exclusion_objective=float(-result.fun))
        print(json.dumps(rec),flush=True)
        if not both:raise RuntimeError('exact counterexample retained: stop and inspect')
        add(counts)
    key='adaptive_'+name+'_k'+str(k)
    Path(key+'_rays.json').write_text(json.dumps([
        {'w':w,'h':list(map(str,h)),'y':y} for w in po for h,y in pools[w].items()],indent=2))
    with Path('dual-meta.jsonl').open('a') as f:f.write(json.dumps({'name':key,'types':ts,'m':m,'k':k})+'\n')
    print(json.dumps({'finished':key,'primal_calls':calls,'saved_rays':sum(map(len,pools.values()))}),flush=True)


if __name__=='__main__':
    start=time.monotonic();mm=dict(models())
    for name,k in [('share_a_d',3),('share_d_a',3),('shared_rows',4),('cycle_a_d',3)]:run(name,mm[name],k)
    print(json.dumps({'total_seconds':time.monotonic()-start}),flush=True)
