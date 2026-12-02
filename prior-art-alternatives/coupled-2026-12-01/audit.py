"""Independent replay and explicit accounting of actual profile certificates."""
import contextlib
import copy
from fractions import Fraction
import io
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'attempt-2026-11-30'))
from check_certificates import check

files=[]
for p in sorted(Path('.').glob('*.json')):
    z=json.loads(p.read_text())
    if isinstance(z,dict) and 'committees' in z:
        files.append((p,z))
for p,z in files:check(p)
rows=[r for p,z in files for r in z['committees']]
unique={json.dumps([z['m'],z['k'],z['types'],z['counts']]):z for p,z in files}
record={'certificate_files':len(files),'distinct_labelled_profiles':len(unique),
        'committee_records':len(rows),
        'distinct_profile_committee_pairs':sum(len(z['committees']) for z in unique.values()),
        'price_witnesses':sum(r['kind']=='price' for r in rows),
        'farkas_witnesses':sum(r['kind']=='infeasible' for r in rows),
        'po_committees':sum(not r['dominators'] for r in rows),
        'joint_committees':sum(not r['dominators'] and r['kind']=='price' for r in rows)}
base=json.loads(Path('retained_share_a_d_k3.json').read_text())
mutants={}
z=copy.deepcopy(base);z['committees'].pop();mutants['missing_committee']=z
z=copy.deepcopy(base)
next(r for r in z['committees'] if r['kind']=='price')['x'][0]='0'
mutants['zero_price']=z
z=copy.deepcopy(base)
r=next(r for r in z['committees'] if r['kind']=='infeasible')
r['y']=['0']*len(r['y']);mutants['zero_farkas']=z
z=copy.deepcopy(base)
next(r for r in z['committees'] if r['dominators'])['dominators']=[]
mutants['missing_dominator']=z
with tempfile.TemporaryDirectory() as tmp:
    for name,z in mutants.items():
        p=Path(tmp)/'mutant.json';p.write_text(json.dumps(z))
        try:
            with contextlib.redirect_stdout(io.StringIO()):check(p)
        except AssertionError:
            print(json.dumps({'mutant':name,'rejected':True}))
        else:raise AssertionError('invalid certificate accepted')
record['mutants_rejected']=len(mutants)
Path('audit.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record))
