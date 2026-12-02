"""Final bounded continuation: three traps in a closed cycle or fork.

Eight explicit profiles only; every committee in all eight is exactly certified.
No expansion after this experiment.
"""
import json
from pathlib import Path
import time
from couple import LOCAL, mapped
from exact import analyze
from check_certificates import check


def run():
    start=time.monotonic();total=0
    for name,mp3 in [('closed_cycle',(3,7,8,4)),('fork',(4,7,8,1))]:
        maps=[(0,1,2,3),(4,5,6,0),mp3]
        for tt in [(12,4,4),(4,12,4)]:
            raw={}
            for mp,t in zip(maps,tt):
                for a,n in zip(LOCAL,[1,1,t,1,t+2]):
                    aa=mapped(a,mp);raw[aa]=raw.get(aa,0)+n
            ts=sorted(raw);counts=[raw[a] for a in ts]
            for k in [3,4]:
                key='third_'+name+'_'+'_'.join(map(str,tt))+'_k'+str(k)
                z=analyze(key,ts,counts,9,k)
                z['construction']={'maps':maps,'t':tt,'kind':name}
                path=Path(key+'.json');path.write_text(json.dumps(z,indent=2));check(path)
                both=[r['w'] for r in z['committees'] if not r['dominators'] and r['kind']=='price']
                print(json.dumps({'name':key,'n':sum(counts),'m':9,'k':k,'po':sum(not r['dominators'] for r in z['committees']),
                                  'committees':len(z['committees']),'both':both}),flush=True)
                assert both,'exact counterexample: stop and inspect'
                total+=len(z['committees'])
    print(json.dumps({'profiles':8,'committees':total,'seconds':time.monotonic()-start}),flush=True)


if __name__=='__main__':run()
