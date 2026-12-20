"""Tiny parser diagnostic: unary addition versus its identical single term."""
import json
from pathlib import Path
import cvc5
results=[]
for expr in ['(+ q)','q']:
    s=cvc5.Solver(); p=cvc5.InputParser(s)
    p.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6,'(set-logic QF_LIA) (declare-const q Int) (assert (= '+expr+' 1)) (check-sat)','diagnostic')
    row={'expression':expr}
    try:
        while True:
            c=p.nextCommand()
            if c.isNull():break
            a=c.invoke(s,p.getSymbolManager()).strip()
            if a: row['answer']=a
    except Exception as e: row['error']=str(e)
    results.append(row)
Path(__file__).with_name('parser_diagnostic.json').write_text(json.dumps(results,indent=2)+'\n')
