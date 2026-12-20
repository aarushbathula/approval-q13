"""One cvc5 export check in an externally supervised child process."""
import argparse,json,time
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--file',required=True);p.add_argument('--out',required=True)
    p.add_argument('--internal-ms',type=int,default=300000);args=p.parse_args()
    out=Path(args.out);start=time.monotonic()
    row={'status':'RUNNING','phase':'import'}
    def save():out.write_text(json.dumps(row,indent=2)+'\n')
    save()
    try:import cvc5
    except ImportError:row.update(status='NOT RUN',reason='cvc5 unavailable');save();return
    row.update(version=cvc5.__version__,phase='parse');save()
    s=cvc5.Solver();s.setOption('tlimit-per',str(args.internal_ms))
    parser=cvc5.InputParser(s);parser.setFileInput(cvc5.InputLanguage.SMT_LIB_2_6,args.file)
    try:
        while True:
            command=parser.nextCommand()
            if command.isNull():break
            if command.getCommandName()=='check-sat':row['phase']='check-sat';save()
            answer=command.invoke(s,parser.getSymbolManager()).strip()
            if answer in ('sat','unsat','unknown'):row['status']=answer.upper()
        if row['status']=='RUNNING':row.update(status='UNKNOWN',reason='no result returned')
    except Exception as error:row.update(status='UNKNOWN',reason=type(error).__name__+': '+str(error))
    row['wall_seconds']=time.monotonic()-start;save()
if __name__=='__main__':main()
