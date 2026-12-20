#!/usr/bin/env python3
"""Failure-injection controls on the same external supervisor used by search."""
import ctypes,ctypes.util,json,resource,sys,time
from pathlib import Path
from process_guard import supervise
ROOT=Path(__file__).resolve().parent

def child(kind):
    if kind=='native':
        (ROOT/'native_guard_started.txt').write_text('native child about to hold the Python GIL\n')
        library=ctypes.PyDLL(ctypes.util.find_library('c'))
        library.sleep.argtypes=[ctypes.c_uint];library.sleep.restype=ctypes.c_uint
        library.sleep(60)
    elif kind=='memory':
        data=bytearray(192*1024*1024)
        for i in range(0,len(data),4096):data[i]=1
        time.sleep(60)
    else:
        data=bytearray(16*1024*1024)
        for i in range(0,len(data),4096):data[i]=1
        (ROOT/'normal_child_peak.json').write_text(json.dumps({'own_peak_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})+'\n')

def main():
    start=time.time();rows=[]
    for kind,limit,mem,expected in [('native',1,5*1000**3,'TIMEOUT'),('memory',5,64*1024**2,'MEMORY'),('normal',5,5*1000**3,'EXITED')]:
        result=supervise([sys.executable,__file__,'--child',kind],limit,mem,ROOT/f'guard-{kind}.log',ROOT/f'guard-{kind}.json')
        ok=result['status']==expected
        if kind=='native':ok=ok and (ROOT/'native_guard_started.txt').exists() and result['wall_seconds']<3
        if kind=='memory':ok=ok and result['wall_seconds']<3 and result['peak_memory_bytes']>mem
        if kind=='normal':ok=ok and result['peak_memory_bytes']>=json.loads((ROOT/'normal_child_peak.json').read_text())['own_peak_bytes']
        rows.append(dict(name=kind,expected=expected,actual=result,passed=ok))
        (ROOT/'guard_controls.json').write_text(json.dumps({'status':'PASS' if all(r['passed'] for r in rows) else 'FAILED','checks':rows,'wall_seconds':time.time()-start},indent=2)+'\n')
        print(kind,result['status'],'PASS' if ok else 'FAILED',flush=True)
        if not ok:return 1
    return 0
if __name__=='__main__':
    if '--child' in sys.argv:child(sys.argv[-1])
    else:sys.exit(main())
