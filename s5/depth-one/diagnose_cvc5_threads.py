"""Bounded diagnostic: Python heartbeat during native check-sat."""
import json, os, subprocess, sys, threading, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def child():
    import cvc5
    beats=[]; stop=threading.Event()
    def beat():
        while not stop.wait(0.05): beats.append(time.monotonic())
    thread=threading.Thread(target=beat,daemon=True);thread.start()
    solver=cvc5.Solver();solver.setOption('tlimit-per','3000')
    parser=cvc5.InputParser(solver);parser.setFileInput(cvc5.InputLanguage.SMT_LIB_2_6,str(ROOT/'smt2/A-m7-k3-book.smt2'))
    diagnostics=[]
    while True:
        command=parser.nextCommand()
        if command.isNull():break
        if command.getCommandName()=='check-sat':
            time.sleep(0.1)
            start=time.monotonic();answer=command.invoke(solver,parser.getSymbolManager()).strip();end=time.monotonic()
            time.sleep(0.1)
            diagnostics.append(dict(start=start,end=end,answer=answer,beats_during=sum(start<b<end for b in beats)))
        else:command.invoke(solver,parser.getSymbolManager())
    stop.set();thread.join()
    (ROOT/'cvc5_thread_child.json').write_text(json.dumps({'checks':diagnostics,'beats':beats},indent=2)+'\n')

def parent():
    start=time.monotonic()
    with (ROOT/'cvc5_thread_diagnostic.log').open('w') as log:
        p=subprocess.Popen([sys.executable,__file__,'--child'],stdout=log,stderr=subprocess.STDOUT)
        timed_out=False
        try:p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            timed_out=True;p.kill();p.wait()
    row={'elapsed_seconds':time.monotonic()-start,'external_cap_seconds':15,'external_cap_reached':timed_out,'exit_code':p.returncode}
    path=ROOT/'cvc5_thread_child.json'
    if path.exists():row['child']=json.loads(path.read_text())
    (ROOT/'cvc5_thread_diagnostic.json').write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps({k:v for k,v in row.items() if k!='child'}))
    if 'child' in row:print(row['child']['checks'])
if __name__=='__main__':child() if '--child' in sys.argv else parent()
